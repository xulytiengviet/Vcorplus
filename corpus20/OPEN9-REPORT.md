# Báo cáo tự đánh giá Vcorplus-20M / Open-9
Ngày 2026-12-07 · dữ liệu 1.0.0 · hợp đồng dự thảo 1.1.0.
## Kết luận
Đạt mục tiêu 20.000.000 từ theo định nghĩa token VnCoreNLP chứa ít nhất một chữ cái Unicode; không phải 20M từ duy nhất, token LLM hay gold thủ công. 380.202 đoạn, 980.211 câu, 98.125 tài liệu, 81 shard; 26.868.427 đơn vị cách trắng. Báo cáo đọc từ [manifest](../data/v1/manifest.json), [audit](../data/v1/audit.json) và [word boundaries](../data/v1/word-boundaries.json), không phải chạy lại toàn bộ shard.
| Nguồn | Từ | Tỷ lệ | Tài liệu |
|---|---:|---:|---:|
| kubernetes | 33.998 | 0.170% | 164 |
| tatoeba | 236.445 | 1.182% | 31.676 |
| uvw | 19.002.643 | 95.013% | 66.219 |
| vie1934 | 726.914 | 3.635% | 66 |
Wikipedia 95,013%: thiếu cân bằng thể loại, hội thoại, phương ngữ, chuyên ngành. VTB chỉ dùng dev/test để đánh giá và loại trừ trùng theo khóa câu; không tính là nguồn đóng góp 20M. VCor khác chưa có chứng cứ nhập liệu: không cộng số liệu giữa các kho.
## Hợp đồng 9 tầng
ISO 9:1995 là chuyển tự Cyrillic–Latin, không dùng làm chứng nhận NLP. Open-9 là profile nội bộ, lấy cảm hứng từ phương pháp phân tầng của Trung Quốc, không tuyên bố đạt ISO hoặc GB/T. ISO 24611:2012 đã được thay thế bởi ISO 24611-1:2025 cho mô hình lõi. GB/T 20532-2025 là chuẩn POS tiếng Trung; GB/T 44217.6-2024 là nguyên tắc chú giải ngữ nghĩa. Không sao chép tagset. Unicode NFC không cần bảng NFC riêng cho mỗi ngôn ngữ. 54 dân tộc không đồng nghĩa 54 hệ chữ. Chữ Nôm và các ngôn ngữ khác là phạm vi mở rộng, không phải thành quả v1.
| Tầng | Tên | Tham chiếu | Trạng thái | Bằng chứng | Điều kiện nghiệm thu |
|---|---|---|---|---|---|
| 1 | Encoding & Unicode | ISO/IEC 10646; UAX #15 | verified-by-published-audit | NFC; SHA-256 trên text; giữ provenance; không tuyên bố bảo toàn byte nguyên bản. | Kiểm tra lại NFC, hash, đối chiếu bản nguồn; không NFKC mặc định. |
| 2 | Script & language identification | ISO 15924; BCP 47 | partial | Gạo LID/lọc tiếng Việt; chưa có nhãn script từng span. | Đánh giá LID/script theo span, cho phép unknown và mixed; không suy Hán/Nôm chỉ từ Han. |
| 3 | Tokenization & segmentation | ISO 24611-1:2025 (MAF), tham chiếu | measured | 20M token từ tự động; RDRsegmenter; F1 VTB dev/test. | Span trên Unicode code point NFC, gold độc lập, tách token và word-form. |
| 4 | Morphosyntactic tagging | ISO 24611-1:2025; UD UPOS | planned | Chưa phát hành POS cho 20M. | Định nghĩa ánh xạ VLSP/UPOS; macro-F1, per-tag F1; kiểm định nhãn hiếm. |
| 5 | Syntactic structure | Universal Dependencies; CoNLL-U | planned | VTB dev/test chỉ dùng làm benchmark ranh giới từ. | UAS/LAS trên gold độc lập; kiểm tra cây, root và chu trình. |
| 6 | Named entities & linking | ISO 24617-9 (tham chiếu); Wikidata QID | planned | Không có NER/EL gold cho 20M. | Entity span/type F1; linking accuracy, NIL, phiên bản gazetteer. |
| 7 | Semantic annotation | ISO 24617-6 (SemAF); GB/T 44217.6-2024 (tham chiếu) | planned | Không có nhãn ngữ nghĩa. | Namespace/schema version; provenance từng annotation; inter-annotator agreement. |
| 8 | Alignment & transfer | ISO/TC 37/SC 4 (khung tham chiếu); TMX | planned | Không có cặp dịch/alignment đã kiểm định. | ID hai chiều, span, confidence, đánh giá alignment; Hán/Nôm opt-in ngoài v1. |
| 9 | Training signal packaging | JSONL; dataset card; split contract nội bộ | partial | JSONL train/dev/test (tên thực tế validation); chưa có SFT/RLHF gold. | Giữ group split, license, task schema, model/tokenizer version; kiểm tra leakage. |
## Benchmark kỹ thuật
| Phép đo | Dev | Test |
|---|---:|---:|
| Câu | 1123 | 800 |
| Precision | 85,1068% | 94,2557% |
| Recall | 85,4503% | 94,0844% |
| Micro-F1 | 85,2782% | 94,1700% |
| Câu lệch chuỗi ký tự | 105 | 25 |
F1 = 2TP/(số từ dự đoán + số từ tham chiếu). Mọi câu được tính; chuỗi ký tự lệch nhận 0 khớp. Khoảng cách 8,8918 điểm phần trăm; chưa xác định độ trùng với tập huấn luyện gốc của segmenter. Không so trực tiếp với F1 từ paper khác nếu khác split, chuẩn hóa, đơn vị, hoặc loại dấu câu. Đề xuất baseline whitespace, Underthesea và VnCoreNLP cùng commit VTB, cùng scorer, khóa model/version và đo CPU/RAM. Chưa chạy các baseline này. Không xếp hạng SOTA.
Audit lưu PASS, 0 ID trùng, 0 tài liệu qua nhiều split, 0 câu >=10 từ chung giữa các split theo quy tắc hiện có, 0 overlap UD held-out theo khóa câu. Không suy ra 0 near-duplicate tuyệt đối, 0 PII, 100% đúng ngữ nghĩa hoặc sạch bản quyền. Giấy phép từng bản ghi phải được giữ nguyên. 
## Ma trận công trình trước
| Nguồn | Vai trò/đóng góp và giới hạn so sánh |
|---|---|
| [Universal Dependencies contributors. (n.d.). UD Vietnamese-VTB [Data set]. GitHub.](https://github.com/UniversalDependencies/UD_Vietnamese-VTB) | Treebank cú pháp có chú giải; cung cấp benchmark; không phải nguồn 20M. |
| [Vu, T., Nguyen, D. Q., Nguyen, D. Q., Dras, M., & Johnson, M. (2018). VnCoreNLP: A Vietnamese natural language processing toolkit [Computer software]. GitHub.](https://github.com/vncorenlp/VnCoreNLP) | Tách từ, POS, NER, dependency; Vcorplus v1 dùng tách từ, không phải thuật toán mới. |
| [Underthesea NLP. (n.d.). Underthesea [Computer software]. GitHub.](https://github.com/undertheseanlp/underthesea) | NLP tiếng Việt; UVW là nguồn Wikipedia chủ đạo, không đánh đồng toolkit với dataset. |
| [Nguyen, T. (n.d.). Gạo [Computer software]. GitHub.](https://github.com/tamnd/gao) | LID, PII, MinHash; mã được kế thừa, không nhận là đóng góp nguyên bản. |
| [minhqnd. (n.d.). Vietnamese-data [Data collection]. GitHub.](https://github.com/minhqnd/vietnamese-data) | Nguồn tham khảo; không nhập vào v1 vì provenance/giấy phép chưa đủ. |
| [Ngo-Hoàng, D.-L. (2026). Vcorplus-20M (Version 1.0.0) [Data set]. GitHub.](https://github.com/xulytiengviet/Vcorplus) | Bản phối 20M, khóa nguồn, kiểm định, phân phối; chưa có gold L4–L8. |
## Đóng góp có thể bảo vệ
Bản phối dữ liệu cố định theo ngân sách từ, provenance cấp bản ghi, phân phối JSONL gzip, tách theo tài liệu, khóa nguồn SHA-256 và benchmark ranh giới từ trên UD VTB. Không nhận tác quyền thuật toán Gạo, RDRsegmenter, dữ liệu Wikipedia hay UD. 20M có thể dùng huấn luyện tokenizer, n-gram KIFA, tiếp tục pretraining và chuyển đổi CVNSS4.0; hiệu quả từng mục tiêu cần đo riêng. Mức đóng góp tăng trưởng so với VTB/VCor cần cùng định nghĩa đơn vị, cùng snapshot, phép đo giao nhau; hiện chưa xác định.
## Tái lập
`python corpus20/verify.py data/v1` (toàn shard); `python corpus20/verify.py --help` (deep). Xem [REBUILD](REBUILD.md). Kiểm tra riêng metadata: `python corpus20/open9_check.py`.
## Chuẩn tham chiếu
- ISO. (1995). [ISO 9:1995](https://www.iso.org/standard/3589.html).
- ISO. (2025). [ISO 24611-1:2025](https://www.iso.org/standard/85152.html).
- Unicode Consortium. (n.d.). [UAX #15](https://unicode.org/reports/tr15/).
- SAMR & SAC. (2025). [GB/T 20532-2025](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=21B6A178F8C6CAD63D72C9EF8796A5D4).
- SAMR & SAC. (2024). [GB/T 44217.6-2024](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=C0992B06072A53255213C6625D851975).
