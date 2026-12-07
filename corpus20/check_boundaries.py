"""Measure agreement of automatic lexical word spans with pinned UD Vietnamese VTB annotation."""
import argparse
import json
import re
import unicodedata
from pathlib import Path

from build import Segmenter
from common import lexical, save_json
from sources import ANALYSIS_FILES, LOCK, fetch


def gold_sentences(path):
    text, words = "", []
    with path.open(encoding="utf8") as stream:
        for line in stream:
            if not line.strip():
                if words:
                    if not text:
                        raise ValueError("missing UD sentence text")
                    yield text, words
                text, words = "", []
            elif line.startswith("#"):
                match = re.match(r"^#\s*text\s*=\s*(.+)", line)
                if match:
                    text = match[1].strip()
            else:
                parts = line.rstrip("\n").split("\t")
                if parts[0].isdecimal():
                    words.append(parts[1])
    if words:
        if not text:
            raise ValueError("missing final UD sentence text")
        yield text, words


def spans(words):
    chunks, ranges = [], set()
    pos = 0
    for token in words:
        surface = "".join(unicodedata.normalize("NFC", token).split())
        end = pos + len(surface)
        if lexical(surface):
            ranges.add((pos, end))
        chunks.append(surface)
        pos = end
    return "".join(chunks), ranges


def score(segment, path):
    total = aligned = predicted = gold_count = matched = exact = 0
    for text, gold in gold_sentences(path):
        predicted_words = [t.replace("_", " ") for sent in segment.sentences(text) for t in sent.split()]
        surface, proposed = spans(predicted_words)
        reference, wanted = spans(gold)
        total += 1
        predicted += len(proposed)
        gold_count += len(wanted)
        if surface == reference:
            aligned += 1
            matched += len(proposed & wanted)
            exact += proposed == wanted
    if not total or not predicted or not gold_count:
        raise ValueError("empty benchmark")
    # A sentence with unalignable surfaces earns zero matches. Both denominators
    # include it, so normalization failures cannot inflate the aggregate score.
    return dict(sentences=total, aligned_sentences=aligned, exact_sentences=exact,
                predicted_words=predicted, reference_words=gold_count, matched_words=matched,
                precision=round(matched / predicted, 6), recall=round(matched / gold_count, 6),
                micro_f1=round(2 * matched / (predicted + gold_count), 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".vcor-cache"))
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    fetch(args.cache, ANALYSIS_FILES)
    segment = Segmenter(args.cache)
    result = {"reference": LOCK["evaluation_only"]["ud_vtb"]["revision"],
              "segmenter": LOCK["tools"]["vncorenlp"]["revision"],
              "metric": "micro lexical word-span F1; all sentences, zero matches if surfaces differ",
              "splits": {s: score(segment, args.cache / f"vi_vtb-ud-{s}.conllu") for s in ("dev", "test")}}
    if args.report:
        save_json(args.report, result)
    print(json.dumps(result, indent=2))
