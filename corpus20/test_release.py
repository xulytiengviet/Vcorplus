import tempfile
import unittest
from pathlib import Path

from build import ShardWriter, text_reason
from common import HERE, count_words, digest_file, save_json, sentence_hash, split_of, text_id
from read import rows
from sources import benchmark
from verify import verify


class CorpusTest(unittest.TestCase):
    def test_vietnamese_words_and_benchmark_keys(self):
        segmented = "Việt_Nam đang phát_triển trí_tuệ_nhân_tạo 123 ."
        self.assertEqual(count_words(segmented), 4)
        self.assertEqual(sentence_hash("Việt Nam có trí tuệ."), sentence_hash("việt_nam có trí_tuệ !"))
        self.assertTrue(text_reason({"text": "Đây là một đoạn {{có mẫu}}."}))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "vi_vtb-ud-dev.conllu").write_text("# text = Một câu.\n", encoding="utf8")
            (root / "vi_vtb-ud-test.conllu").write_text("# text =Không có khoảng cách.\n", encoding="utf8")
            self.assertEqual(benchmark(root), {sentence_hash("Một câu."), sentence_hash("Không có khoảng cách.")})

    def test_one_shard_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = "tatoeba:12345"
            split = split_of(doc)
            text = "Việt Nam đang phát triển."
            row = dict(id=text_id(text), doc_id=doc, source="tatoeba", part=0, text=text, title="", words=3,
                       space_units=5, segmented="Việt_Nam đang phát_triển .", split=split, license="CC-BY-2.0-FR",
                       attribution="Fixture", url="https://tatoeba.org/en/sentences/show/12345")
            writer = ShardWriter(root, split)
            writer.write(row)
            writer.close()
            sums = dict(words=3, records=1, sentences=1, space_units=5)
            totals = dict(sums, documents=1)
            shard = writer.files[0]
            save_json(root / "manifest.json", dict(dataset="Vcorplus-20M", version="1.0.0", target_words=3,
                      totals=totals, by_source={"tatoeba": totals}, by_split={split: sums}, files=[shard],
                      sources_lock_sha256=digest_file(HERE / "sources.lock.json")))
            (root / "SHA256SUMS").write_bytes(f"{shard['sha256']}  {shard['path']}\n".encode())
            self.assertEqual(verify(root, 3)["words"], 3)
            self.assertEqual(list(rows(root, split)), [row])
            with (root / shard["path"]).open("ab") as f:
                f.write(b"x")
            with self.assertRaisesRegex(ValueError, "bad shard"):
                verify(root, 3)


if __name__ == "__main__":
    unittest.main()
