# Vcorplus — Vietnamese Corpus & Linguistic Infrastructure

**Academic research blueprint 2006–2026.** [Tổng quan 20 năm](research/LANDSCAPE.md) · [Ma trận GAP / Open-9](research/landscape.json) · [Dashboard](https://xulytiengviet.github.io/Vcorplus/#gaps).

VTB + VCor + VGT-20M là phương trình định vị tri thức mục tiêu, không phải phép cộng dữ liệu đã nhập. CLC VTB/VCor là tham chiếu lịch sử ngoài; VGT-20M là đề án GOLD chưa xác minh đầy đủ; bản 20M hiện hữu độc lập với PAP_NER. Tổng quan chọn lọc, chưa phải systematic review. Mã MIT, Long Ngo phát triển; giữ giấy phép và ghi công nguồn.

[Bản thảo IMRaD](research/PAPER.md) · [Trang bài báo](https://xulytiengviet.github.io/Vcorplus/) · [Developer Lab](https://xulytiengviet.github.io/Vcorplus/developer.html).

## v2.0 — reference preview / working draft

VLRIF/Open-9, VLIR schema và runtime PAP_NER / UD-basic. 20 requirement IDs; 20/20 fixture JS chạy trong isolate, chưa xác nhận Node CI đa nền tảng. Không phải chứng nhận TCVN/ISO. Dữ liệu v1 bất biến.

[Đặc tả](spec/VLRIF-WD.md) · [Schema](schemas/vlir-2.0.schema.json) · [Registry](registry/datasets.json) · [Giải trình](research/REVIEW-RESPONSE-v2.md) · [Báo cáo Chính phủ](research/GOVERNMENT-BRIEF-v2.md).

```sh
node conformance/test.mjs
node core/cli.mjs pap sentence.txt metadata.json
```

CLI requires provenance.sha256 of the input UTF-8 bytes and metadata record_id/document_id/source. See spec for scope. CLC/VGT ingestion, L7/L8, B2/B3 and formal conformance are open.

## Vcorplus-20M v1

**20 triệu từ tiếng Việt đã tách từ**, do **Dai-Long Ngo-Hoàng (Long Ngo)** phát triển. Bản 1.0.0 gồm 380.202 đoạn từ 98.125 tài liệu nguồn, tổng cộng 980.211 câu do VnCoreNLP xác định. Toàn bộ dữ liệu nằm trong kho, ở định dạng JSONL UTF-8 nén gzip. Đọc hoặc kiểm tra số liệu chỉ cần Python 3.11 trở lên.

[Ngữ liệu 1.0.0](data/v1/) · [Thẻ dữ liệu và giấy phép](corpus20/DATASET.md) · [Manifest và SHA-256](data/v1/manifest.json) · [Kiểm định sâu](data/v1/audit.json) · [Kiểm tra đầu vào Hugging Face](data/v1/huggingface.json) · [Đối chiếu ranh giới từ](data/v1/word-boundaries.json)

| Tập | Đoạn | Từ đã tách | Đơn vị cách trắng |
| --- | ---: | ---: | ---: |
| `train` | 365.222 | 19.196.879 | 25.788.072 |
| `validation` | 7.683 | 399.152 | 537.032 |
| `test` | 7.297 | 403.969 | 543.323 |
| **Tổng** | **380.202** | **20.000.000** | **26.868.427** |

Đơn vị công bố là token VnCoreNLP chứa ít nhất một chữ cái Unicode. Chẳng hạn, `Việt_Nam` tính là một từ. So với ranh giới từ của UD Vietnamese VTB, micro-F1 đạt 94,17% trên 800 câu test và 85,28% trên 1.123 câu dev. Mỗi bản ghi có nguyên văn đã chuẩn hóa, dạng tách từ, số từ, URL, tác giả/nguồn ghi công và giấy phép.

## Vcorplus Open-9 — hợp đồng 9 tầng

[Dashboard Open-9](https://xulytiengviet.github.io/Vcorplus/) · [Báo cáo tự đánh giá 20M](corpus20/OPEN9-REPORT.md) · [Hợp đồng máy đọc](corpus20/open9.json) · [Kiểm tra metadata](corpus20/open9_check.py).

Open-9 là profile nội bộ tham chiếu Unicode, MAF, UD và SemAF, không phải ISO 9 hoặc chứng nhận ISO. Dữ liệu 1.0.0 không thay đổi. L4–L8 chưa phát hành chú giải gold; benchmark hiện tại chỉ đo ranh giới từ. Chạy `python corpus20/open9_check.py` để kiểm tra nhất quán metadata trước khi dùng verifier toàn bộ shard.

## Đối sánh PAP_NER — NLP hành chính công

[Dashboard đối sánh](https://xulytiengviet.github.io/Vcorplus/#comparison) · [PAP_NER trên Zenodo](https://zenodo.org/records/18044019) · [Registry SHA-256](pap_ner/registry.json) · [Bộ benchmark MIT](pap_ner/pap_benchmark.py) · [Báo cáo](pap_ner/README.md).

Phát triển tích hợp: Dai-Long Ngo-Hoàng (Long Ngo). PAP_NER do La và cộng sự công bố theo CC BY 4.0; mã Vcorplus MIT, giữ ghi công Gạo. 162.801 câu chuyên miền độc lập với 20M từ v1. Baseline chạy trên tệp người dùng cung cấp đạt strict Micro-F1 91,78% test; chưa đạt PhoBERT-CRF 97,95% công bố. Tải dữ liệu gốc từ Zenodo và đối chiếu hash; không tuyên bố byte-identical trước khi kiểm chứng.

## Đọc và kiểm tra

```shell
git clone --depth 1 https://github.com/xulytiengviet/Vcorplus.git
cd Vcorplus
python corpus20/verify.py data/v1
python corpus20/read.py --split train --source kubernetes --limit 3
python corpus20/read.py --split validation --field segmented --limit 3
```

Kiểm tra đọc lại tất cả 81 shard, đối chiếu số từ từng dòng, mã băm, nguồn gốc và phân tách tài liệu. Bộ dựng và phép kiểm định sâu chạy tự động từ các nguồn, công cụ và mô hình đã khóa phiên bản. [Hướng dẫn tái lập](corpus20/REBUILD.md).

## Dùng với Hugging Face Datasets

```python
from datasets import load_dataset

paths = {s: f"data/v1/{s}/*.jsonl.gz" for s in ("train", "validation", "test")}
corpus = load_dataset("json", data_files=paths)
train = corpus["train"].shuffle(seed=27)
sample = train[0]
print(sample["text"])
print(sample["segmented"])
```

Dùng `text` để huấn luyện tokenizer, mô hình ngôn ngữ hoặc tạo biểu diễn CVNSS4.0. Trường `segmented` giữ từng câu trên một dòng, phù hợp với thống kê từ, trigram và 5-gram. Các đoạn thuộc cùng tài liệu nằm trong cùng tập. Khi huấn luyện theo lượt, có thể xáo trộn train theo seed như ví dụ trên.

## Thành phần của 20 triệu từ

| Nguồn | Thể loại | Từ đã tách |
| --- | --- | ---: |
| Underthesea UVW-2026 / Wikipedia tiếng Việt | Bách khoa | 19.002.643 |
| Tatoeba | Câu ví dụ có tác giả | 236.445 |
| Kubernetes tiếng Việt | Tài liệu kỹ thuật | 33.998 |
| eBible / BibleNLP vie1934 | Văn bản tôn giáo lịch sử | 726.914 |

Bản phát hành thiên về văn phong bách khoa. Tập `test` đo kết quả trên phân bố của Vcorplus. Đánh giá hội thoại, giọng nói, phương ngữ hoặc năng lực làm theo chỉ dẫn cần bộ đánh giá tương ứng. [Phạm vi và phương pháp](corpus20/DATASET.md).

## Tác giả và dự án kế thừa

Long Ngo phát triển bộ dựng, bản phối dữ liệu, định dạng phân phối và hệ thống kiểm định Vcorplus. Phần mềm dùng giấy phép MIT, giữ bản quyền của Tam Nguyen cho Gạo. Gạo cung cấp bộ nhận diện tiếng Việt, bộ lọc thông tin định danh và MinHash. VnCoreNLP cung cấp bộ tách từ bên ngoài. Dữ liệu giữ giấy phép ở từng bản ghi. [Giấy phép mã nguồn](LICENSE) · [Tài liệu gốc Gạo](README.gao.md) · [Ghi công bộ dữ liệu](CITATION.cff).

## Unified CVNSS4.0 ecosystem — contract v1

CVNSS4.0 là DNA ngôn ngữ; Base27 và Trit là nền tảng toán học; TinyKk là lõi trí tuệ cấu trúc; ViNano là nhà máy huấn luyện và chưng cất mô hình sinh; KiFa là cơ chế suy luận; Vcorplus là nền tảng dữ liệu; KokaKola là hướng phát triển compiler và native execution.

**Vai trò của kho này:** Nền tảng dữ liệu / data foundation. Giữ nguyên corpus v1 và phân tách tài liệu train/validation/test; công bố provenance, giấy phép, manifest và SHA-256; không gắn nhãn GOLD khi chưa thẩm định.

[Hợp đồng máy đọc v1.0.0 (immutable revision)](https://github.com/xulytiengviet/TinyKk/blob/322d3dea0b97df5a0da448cdecf4a9a5ebca7b6c/specs/unified-ecosystem.v1.json) · [Registry hiện hành](https://github.com/xulytiengviet/TinyKk/blob/main/specs/unified-ecosystem.v1.json) · [Verifier](https://github.com/xulytiengviet/TinyKk/blob/main/scripts/verify_unified_ecosystem.py).

Trao đổi nguyên văn CQN/UTF-8 và feature IDs có fingerprint; token IDs, trọng số, model ABI, wire formats và native ABI vẫn độc lập. Các pin và giấy phép hiện hữu giữ nguyên. Hợp đồng kiến trúc không phải bằng chứng CI, huấn luyện, hiệu năng hay tương thích runtime hoàn chỉnh.
