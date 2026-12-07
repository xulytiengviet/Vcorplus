"""Exercise the two published representations with Hugging Face Datasets and Tokenizers."""
import argparse
import itertools
import json
from pathlib import Path

import pyarrow.compute as pc
from datasets import load_dataset
from tokenizers import Tokenizer, models, pre_tokenizers, trainers

from common import SPLITS, save_json


def run(root):
    manifest = json.loads((root / "manifest.json").read_bytes())
    paths = {s: [str(root / f["path"]) for f in manifest["files"] if f["path"].startswith(s + "/")] for s in SPLITS}
    data = load_dataset("json", data_files=paths)
    for split, ds in data.items():
        expected = manifest["by_split"][split]
        if ds.num_rows != expected["records"] or pc.sum(ds.data.column("words")).as_py() != expected["words"]:
            raise ValueError(f"Hugging Face totals differ for {split}")
    # Use train only for fitting. A bounded deterministic sample makes the smoke check fast.
    sample = data["train"].shuffle(seed=27).select(range(min(2048, len(data["train"]))))
    bpe = Tokenizer(models.BPE(unk_token="[UNK]"))
    bpe.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    trainer = trainers.BpeTrainer(vocab_size=1024, initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
                                  special_tokens=["[UNK]"], show_progress=False)
    bpe.train_from_iterator(sample["text"], trainer=trainer)
    held_out = list(itertools.islice(data["test"]["text"], 64))
    if not held_out or any(not encoded.ids for encoded in bpe.encode_batch(held_out)):
        raise ValueError("BPE produced an empty sequence on a test record")
    windows = {3: 0, 5: 0}
    for passage in sample["segmented"]:
        for sentence in passage.splitlines():
            tokens = sentence.split()
            for n in windows:
                windows[n] += max(0, len(tokens) - n + 1)
    if not all(windows.values()):
        raise ValueError("training sample has no trigram or 5-gram windows")
    return dict(result="PASS", rows={s: data[s].num_rows for s in SPLITS}, train_sample_rows=len(sample),
                bpe_vocabulary=bpe.get_vocab_size(), encoded_test_rows=len(held_out),
                trigram_windows=windows[3], fivegram_windows=windows[5])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path("data/v1"))
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = run(args.root)
    if args.report:
        save_json(args.report, report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
