"""Stream records from a single split. No third-party dependencies."""
import argparse
import gzip
import itertools
import json
import sys
from pathlib import Path

from common import SOURCES, SPLITS


def rows(root, split, source=None):
    if split not in SPLITS:
        raise ValueError(f"unknown split {split!r}")
    if source is not None and source not in SOURCES:
        raise ValueError(f"unknown source {source!r}")
    manifest = json.loads((root / "manifest.json").read_bytes())
    for entry in manifest["files"]:
        if entry["path"].split("/", 1)[0] != split:
            continue
        with gzip.open(root / entry["path"], "rt", encoding="utf8") as f:
            for line in f:
                row = json.loads(line)
                if source is None or row["source"] == source:
                    yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/v1"))
    parser.add_argument("--split", choices=SPLITS, default="train")
    parser.add_argument("--source", choices=tuple(SOURCES))
    parser.add_argument("--field", choices=("text", "segmented", "jsonl"), default="text")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be non-negative")
    stream = rows(args.root, args.split, args.source)
    for row in itertools.islice(stream, args.limit):
        value = json.dumps(row, ensure_ascii=False) if args.field == "jsonl" else row[args.field]
        sys.stdout.buffer.write((value + "\n").encode("utf8"))


if __name__ == "__main__":
    main()
