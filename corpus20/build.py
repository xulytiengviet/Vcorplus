"""Build the Vcorplus distribution atomically from its locked inputs."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from contextlib import ExitStack

from common import HERE, SOURCES, SPLITS, TARGET, count_words, digest_file, encode, save_json, sentence_hash, split_of, text_id
from sources import RESIDUE, benchmark, candidates, fetch

SHARD_WORDS = 250_000


class Segmenter:
    def __init__(self, cache):
        import jpype
        jpype.startJVM("-Xmx640m", "-XX:ActiveProcessorCount=2",
                       classpath=[str((cache / "VnCoreNLP-1.2.jar").resolve())], convertStrings=True)
        self.tokenizer = jpype.JClass("vn.corenlp.tokenizer.Tokenizer")
        self.segmenter = jpype.JClass("vn.corenlp.wordsegmenter.WordSegmenter").initialize()

    def sentences(self, text):
        tokens = self.tokenizer.tokenize(text)
        return [self.segmenter.segmentTokenizedString(s) for s in self.tokenizer.joinSentences(tokens) if s.strip()]


class ShardWriter:
    def __init__(self, root, split):
        self.root, self.split = root, split
        self.files = []
        self.stream = None
        self.words = 0
        (root / split).mkdir()

    def write(self, row):
        if self.stream is None or self.words >= SHARD_WORDS:
            self.close()
            self.path = self.root / self.split / f"part-{len(self.files):05d}.jsonl.gz"
            self.handle = self.path.open("xb")
            self.stream = gzip.GzipFile(filename="", mode="wb", fileobj=self.handle, mtime=0, compresslevel=5)
            self.plain = hashlib.sha256()
            self.words, self.rows = 0, 0
        line = encode(row)
        self.stream.write(line)
        self.plain.update(line)
        self.words += row["words"]
        self.rows += 1

    def close(self):
        if self.stream is not None:
            self.stream.close()
            self.handle.close()
            self.files.append(dict(path=self.path.relative_to(self.root).as_posix(), rows=self.rows,
                                   words=self.words, bytes=self.path.stat().st_size,
                                   sha256=digest_file(self.path), jsonl_sha256=self.plain.hexdigest()))
            self.stream = None


def text_reason(row):
    text = row["text"]
    if len(text) < 8 or len(text) > 4000 or not text.strip() or RESIDUE.search(text):
        return "length_or_markup"
    if not all(c.isprintable() or c.isspace() for c in text):
        return "control_character"
    return ""


def build(cache, tmp, work, binary, target):
    # All source files, including the segmenter and dataset of evaluation exclusions,
    # are verified before opening the first output shard.
    fetch(cache)
    excluded = benchmark(cache)
    segmenter = Segmenter(cache)
    seen_sentences = {}
    total = 0
    drops = collections.Counter()
    summaries = collections.defaultdict(collections.Counter)
    split_stats = collections.defaultdict(collections.Counter)
    documents = {k: set() for k in SOURCES}
    writers = {s: ShardWriter(tmp, s) for s in SPLITS}
    milestone = 0
    with ExitStack() as stack:
        for w in writers.values():
            stack.callback(w.close)
        engine = stack.enter_context(subprocess.Popen([str(binary.resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE))
        stack.callback(engine.stdin.close)
        for row in candidates(cache, work):
            source = row["source"]
            reason = text_reason(row)
            if reason:
                drops[source + "/" + reason] += 1
                continue
            engine.stdin.write(encode({"text": row["text"], "short": source in {"tatoeba", "vie1934"}}))
            engine.stdin.flush()
            answer = engine.stdout.readline()
            if not answer:
                raise RuntimeError(f"vcor-filter stopped ({engine.poll()})")
            result = json.loads(answer)
            if "drop" in result:
                drops[source + "/" + result["drop"]] += 1
                continue
            text = result["text"]
            sentences = segmenter.sentences(text)
            lengths = [count_words(s) for s in sentences]
            words = sum(lengths)
            remaining = target - total - words
            if words < 3 or remaining < 0 or 0 < remaining < 16:
                drops[source + "/length_or_budget"] += 1
                continue
            split = split_of(row["doc_id"])
            keys = [sentence_hash(s) for s in sentences]
            if any(k in excluded for k in keys):
                drops[source + "/ud_heldout"] += 1
                continue
            long_keys = [k for k, n in zip(keys, lengths) if n >= 10]
            if any(seen_sentences.get(k, split) != split for k in long_keys):
                drops[source + "/cross_split_sentence"] += 1
                continue
            for k in long_keys:
                seen_sentences[k] = split
            row.update(id=text_id(text), text=text, segmented="\n".join(sentences),
                       license=SOURCES[source][0], words=words, space_units=len(text.split()), split=split)
            writers[split].write(row)
            increment = dict(records=1, words=words, space_units=row["space_units"], sentences=len(sentences))
            summaries[source].update(increment)
            split_stats[split].update(increment)
            documents[source].add(row["doc_id"])
            total += words
            if total // 1_000_000 != milestone:
                milestone = total // 1_000_000
                print(f"{total:,}/{target:,} words", flush=True)
            if total == target:
                break
        if total != target:
            raise ValueError(f"insufficient eligible whole passages: {total}/{target}")
        engine.stdin.close()
        if engine.wait() != 0:
            raise RuntimeError("vcor-filter exited with an error")

    for source, stats in summaries.items():
        stats["documents"] = len(documents[source])
    all_counts = sum(summaries.values(), collections.Counter())
    manifest = dict(dataset="Vcorplus-20M", version="1.0.0", language="vi",
                    developer="Dai-Long Ngo-Hoàng (Long Ngo)", target_words=target,
                    totals=dict(all_counts), by_source=summaries, by_split=split_stats,
                    rejected=dict(drops), ud_heldout_sentence_hashes=len(excluded),
                    sources_lock_sha256=digest_file(HERE / "sources.lock.json"),
                    files=[item for s in SPLITS for item in writers[s].files])
    save_json(tmp / "manifest.json", manifest)
    (tmp / "SHA256SUMS").write_bytes("".join(
        f"{item['sha256']}  {item['path']}\n" for item in manifest["files"]).encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".vcor-cache"))
    parser.add_argument("--out", type=Path, default=Path("data/v1"))
    parser.add_argument("--filter", type=Path, required=True, help="Go vcor-filter executable")
    parser.add_argument("--words", type=int, default=TARGET, help="Use a different empty directory for a small development build")
    args = parser.parse_args()
    if args.words < 16:
        parser.error("--words must be at least 16")
    if args.out.exists():
        parser.error("output exists; verify it or build in a new directory")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".vcor-build-", dir=args.out.parent) as staging:
        root = Path(staging)
        out = root / "output"
        out.mkdir()
        build(args.cache, out, root, args.filter, args.words)
        from verify import verify
        verify(out, args.words)
        out.rename(args.out)
    print(f"Published {args.words:,} words to {args.out}", flush=True)


if __name__ == "__main__":
    main()
