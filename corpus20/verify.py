"""Recount every JSONL record and verify the immutable release using only Python 3.11+."""
import argparse
import collections
import gzip
import hashlib
import json
import subprocess
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote

from common import HERE, SOURCES, SPLITS, TARGET, digest_file, encode, save_json, sentence_hash, split_of, text_id


def check(condition, message):
    if not condition:
        raise ValueError(message)


def official_url(row, sources):
    source = row["source"]
    prefix = SOURCES[source][1]
    doc = row["doc_id"].removeprefix(source + ":")
    if source == "uvw":
        return prefix + quote(doc.replace(" ", "_"), safe="")
    if source == "tatoeba":
        check(doc.isdecimal(), "invalid Tatoeba sentence ID")
        return prefix + doc
    revision = sources[source]["revision"]
    if source == "kubernetes":
        check(doc.startswith(("content/vi/docs/", "content/vi/blog/")), "unexpected technical source path")
        return prefix + revision + "/" + quote(doc)
    return prefix + revision + "/corpus/vie-vie1934.txt#L" + str(row["part"])


def verify(root, target=TARGET, deep=None):
    manifest = json.loads((root / "manifest.json").read_bytes())
    lock = HERE / "sources.lock.json"
    check(digest_file(lock) == manifest["sources_lock_sha256"], "source lock differs from the release")
    sources = json.loads(lock.read_bytes())["sources"]
    check(manifest["dataset"] == "Vcorplus-20M" and manifest["version"] == "1.0.0", "wrong release")
    check(manifest["target_words"] == target, "declared word target differs")
    seen, locations, groups, sentences = set(), set(), {}, {}
    stats = collections.defaultdict(collections.Counter)
    partitions = collections.defaultdict(collections.Counter)
    files = manifest["files"]
    paths = [f["path"] for f in files]
    check(set(paths) == {p.relative_to(root).as_posix() for p in root.rglob("*.jsonl.gz")}
          and len(paths) == len(set(paths)), "missing, unlisted, or repeated shards")
    sums = "".join(f"{f['sha256']}  {f['path']}\n" for f in files)
    check((root / "SHA256SUMS").read_bytes() == sums.encode(), "SHA256SUMS differs")
    shard_numbers = collections.Counter()
    for f in files:
        split, _, name = f["path"].partition("/")
        check(split in SPLITS and name == f"part-{shard_numbers[split]:05d}.jsonl.gz", "invalid shard sequence")
        shard_numbers[split] += 1
        path = root / f["path"]
        check(path.stat().st_size == f["bytes"] and digest_file(path) == f["sha256"], f"bad shard: {name}")
        raw_hash = hashlib.sha256()
        records, words = 0, 0
        with gzip.open(path, "rb") as reader:
            for line in reader:
                raw_hash.update(line)
                r = json.loads(line)
                source, doc, text = r["source"], r["doc_id"], r["text"]
                check(source in SOURCES and doc.startswith(source + ":") and doc != source + ":", "unknown provenance")
                check(r["license"] == SOURCES[source][0] == sources[source]["license"]
                      and r["attribution"].strip() and r["url"] == official_url(r, sources), "source or license mismatch")
                check(isinstance(r["part"], int) and r["part"] >= 0, "missing source position")
                location = (doc, r["part"])
                check(location not in locations, "duplicate upstream position")
                locations.add(location)
                check(split == r["split"] == split_of(doc) and groups.setdefault(doc, split) == split, "document split leakage")
                check(text and text == " ".join(text.split()) and unicodedata.is_normalized("NFC", text), "text normalization")
                identifier = text_id(text)
                check(identifier == r["id"] and identifier not in seen, "duplicate or invalid content ID")
                seen.add(identifier)
                segmented = r["segmented"].split("\n")
                check(all(segmented), "empty segmentation")
                # Independent count from the published tokens, without trusting the row counters.
                counts = [sum(any(c.isalpha() for c in tok) for tok in s.split()) for s in segmented]
                n = sum(counts)
                check(n == r["words"] and n >= 3 and len(text.split()) == r["space_units"], "count mismatch")
                for s, length in zip(segmented, counts):
                    if length >= 10:
                        sig = sentence_hash(s)
                        check(sentences.setdefault(sig, split) == split, "held-out sentence in another split")
                if deep:
                    deep(r, segmented)
                inc = dict(records=1, sentences=len(segmented), words=n, space_units=r["space_units"])
                stats[source].update(inc)
                partitions[split].update(inc)
                records += 1
                words += n
        check((records, words, raw_hash.hexdigest()) == (f["rows"], f["words"], f["jsonl_sha256"]), "shard totals mismatch")
    for doc in groups:
        stats[doc.split(":", 1)[0]]["documents"] += 1
    totals = dict(sum(stats.values(), collections.Counter()))
    check(totals == manifest["totals"] and totals["words"] == target, "release totals mismatch")
    check(dict(stats) == manifest["by_source"] and dict(partitions) == manifest["by_split"], "distribution mismatch")
    if target == TARGET:
        check(set(stats) == set(SOURCES) and set(partitions) == set(SPLITS), "incomplete production mix")
    return dict(result="PASS", mode="deep" if deep else "standard", **totals, shards=len(files),
                duplicate_content_ids=0, documents_in_multiple_splits=0, shared_sentences_at_least_10_words=0,
                sources_lock_sha256=manifest["sources_lock_sha256"], manifest_sha256=digest_file(root / "manifest.json"))


@contextmanager
def deep_checks(cache, binary):
    from build import Segmenter, text_reason
    from sources import ANALYSIS_FILES, benchmark, fetch
    fetch(cache, ANALYSIS_FILES)
    blocklist = benchmark(cache)
    segment = Segmenter(cache)
    with subprocess.Popen([str(binary.resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        def examine(row, sentences):
            check(not text_reason(row), "structural quality filter")
            proc.stdin.write(encode(dict(text=row["text"], short=row["source"] in {"tatoeba", "vie1934"})))
            proc.stdin.flush()
            check(json.loads(proc.stdout.readline()).get("text") == row["text"], "language, PII or duplicate filter")
            check(segment.sentences(row["text"]) == sentences, "segmenter output differs")
            check(all(sentence_hash(s) not in blocklist for s in sentences), "UD VTB held-out overlap")

        try:
            yield examine, dict(ud_vtb_dev_test_overlap=0, ud_heldout_sentence_hashes=len(blocklist),
                                segmentation_mismatches=0, rejected_by_language_pii_or_dedup=0)
        finally:
            proc.stdin.close()
        check(proc.wait() == 0, "filter process failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path("data/v1"))
    parser.add_argument("--words", type=int, default=TARGET)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--deep", action="store_true", help="also repeat language, PII, near-duplicate, UD and segmentation checks")
    parser.add_argument("--cache", type=Path, default=Path(".vcor-cache"))
    parser.add_argument("--filter", type=Path)
    args = parser.parse_args()
    if args.deep and not args.filter:
        parser.error("--deep requires --filter")
    if args.deep:
        with deep_checks(args.cache, args.filter) as (deep, extra):
            report = verify(args.root, args.words, deep)
            report.update(extra)
    else:
        report = verify(args.root, args.words)
    if args.report:
        save_json(args.report, report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
