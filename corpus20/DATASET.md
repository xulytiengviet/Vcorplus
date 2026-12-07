# Thẻ dữ liệu Vcorplus-20M 1.0.0

Dai-Long Ngo-Hoàng (Long Ngo) phát triển Vcorplus. Phiên bản này tập hợp văn bản tiếng Việt có thật, lưu cả đoạn đọc được và ranh giới từ tự động. Có thể truy lại từng đoạn qua URL gốc và phiên bản đầu vào. [Manifest](../data/v1/manifest.json) · [Báo cáo kiểm định](../data/v1/audit.json) · [Bản khóa nguồn](sources.lock.json).

## Nguồn và quyền sử dụng

| Mã | Ngữ liệu | Ghi công và điều kiện của nguồn |
| --- | --- | --- |
| `uvw` | Bài bách khoa từ tập train của Underthesea UVW-2026, dựa trên Wikipedia tiếng Việt | Cộng đồng Wikipedia tiếng Việt và Underthesea NLP. Mỗi đoạn giữ URL bài có lịch sử tác giả. Các đoạn đã lọc, chuẩn hóa và tách từ được phân phối với [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Thẻ UVW-2026](https://huggingface.co/datasets/undertheseanlp/UVW-2026). |
| `tatoeba` | Câu tiếng Việt do cộng đồng đóng góp, có tên tác giả trong bản xuất định kỳ | Ghi công Tatoeba, tài khoản ở trường `attribution` và URL từng câu theo [CC BY 2.0 France](https://creativecommons.org/licenses/by/2.0/fr/). [Nguồn](https://tatoeba.org/en/downloads). |
| `kubernetes` | Đoạn văn trong tài liệu và bài kỹ thuật tiếng Việt của Kubernetes | The Kubernetes Authors, liên kết tệp tại commit nguồn, trích văn xuôi khỏi Markdown, chuẩn hóa và tách từ theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Giấy phép nguồn](https://github.com/kubernetes/website/blob/ee8a16e892f40c5da58832f70c85c5cc31f852ca/LICENSE). |
| `vie1934` | Văn bản tôn giáo lịch sử tiếng Việt, ID nguồn vie1934, Tân Ước 1923 và Cựu Ước 1925 | eBible ghi bản dịch thuộc phạm vi công cộng. Ghi công William Cadman, Christian and Missionary Alliance, eBible.org và BibleNLP. Mỗi dòng dẫn tới đúng câu trong bản khóa. [Thông tin xuất bản](https://ebible.org/find/details.php?id=vie1934). |

Đoạn trích và biểu diễn tách từ giữ điều kiện theo từng nguồn. Khi tái phân phối, giữ trường ghi công, URL, giấy phép, thông tin thay đổi và các thông báo liên quan đến bản trích. Mã do Long Ngo viết và các thành phần Gạo kế thừa dùng MIT. Bản phát hành gọi công cụ VnCoreNLP bên ngoài theo GPL-3.0-or-later. [MIT](../LICENSE) · [VnCoreNLP](https://github.com/vncorenlp/VnCoreNLP/blob/62bbc58fe5d113c898eae112656be97dcf50b3a0/LICENSE.md).

## Mỗi dòng JSONL

| Trường | Ý nghĩa |
| --- | --- |
| `id` | SHA-256 của chuỗi UTF-8 trong `text`. |
| `source`, `doc_id`, `part` | Nguồn, khóa tài liệu dùng để chia tập, vị trí đoạn trong đầu vào đã khóa. Với vie1934, khóa là quyển và vị trí là số dòng của câu. |
| `text` | Văn xuôi chữ Quốc ngữ, Unicode NFC, khoảng trắng đã chuẩn hóa. |
| `segmented` | Chuỗi RDRsegmenter, dấu gạch dưới nối các âm tiết trong cùng từ, dấu xuống dòng đánh dấu ranh giới câu. |
| `words`, `space_units` | Số token sau tách từ chứa ít nhất một chữ cái Unicode và số cụm phân cách bởi khoảng trắng trong `text`. Từ vay mượn và tên riêng có thể được tính. Dấu câu đứng riêng và token thuần số không tính vào `words`. |
| `split` | `train`, `validation` hoặc `test`, xác định bằng SHA-256 của `doc_id`. |
| `url`, `title`, `attribution`, `license` | Trang gốc, nhan đề hoặc số câu nếu có, người/cộng đồng được ghi công và điều kiện sử dụng của đoạn. |

Ví dụ, VnCoreNLP biểu diễn “Việt Nam đang phát triển trí tuệ nhân tạo.” thành `Việt_Nam đang phát_triển trí_tuệ_nhân_tạo .`. Đoạn này có bốn từ theo quy ước Vcorplus và chín đơn vị cách trắng. Mỗi bộ mã hóa LLM như BPE, SentencePiece hay Base27 có số token riêng.

## Chọn mẫu và kiểm định

1. Xác minh SHA-256 của từng đầu vào, kể cả mô hình tách từ và bộ loại trừ đánh giá.
2. Giữ văn xuôi kỹ thuật, các câu có ghi công và bản dịch lịch sử. Với Wikipedia, chỉ lấy bài có điểm cấu trúc từ 6/10, sắp ưu tiên bằng băm ID toàn tập, đọc tối đa 12 đoạn đủ điều kiện mỗi bài. Loại tiêu đề mục, phần tham khảo, mẫu wiki chưa khai triển và dòng có URL thô. Điểm của UVW dựa trên cấu trúc văn bản.
3. Chuẩn hóa NFC và dấu trắng. Gạo `sift` nhận diện tiếng Việt, `cover` phát hiện mẫu thông tin định danh. Pipeline bỏ đoạn khi bộ dò mức L2 tìm được dấu hiệu. Với câu ví dụ và câu lịch sử ngắn, áp dụng thêm ngưỡng tỉ lệ âm tiết Việt 0,80 và hai âm tiết có dấu.
4. Loại đoạn trùng bằng khóa chuẩn hóa và lọc gần trùng trên cả bốn nguồn qua 128 giá trị MinHash của Gạo, 16 dải × 8 hàng, ngưỡng tương đồng chữ ký 0,85. Kết quả phụ thuộc ngưỡng và cách tìm ứng viên.
5. Dùng VnCoreNLP 1.2 tách câu và từ. Bỏ đoạn có câu khớp nguyên văn sau chuẩn hóa với `dev` hoặc `test` của UD Vietnamese VTB. Giữ cùng tài liệu trong một tập bằng 100 ô băm, gồm 96 ô train, 2 ô validation và 2 ô test. Loại đoạn nếu có câu từ 10 từ trở lên trùng sau chuẩn hóa với một tập khác. Tỷ lệ từ thực tế theo từng tập nằm trong manifest.
6. Chọn các đoạn còn nguyên đến đúng ngân sách. Không nhân bản hay sinh câu đệm. Mỗi shard có mã băm riêng cho cả tệp nén và dòng JSONL giải nén. Chế độ kiểm định sâu chạy lại các bộ lọc Gạo, RDRsegmenter và phép so khớp UD trên dữ liệu xuất bản.

## Đối chiếu ranh giới từ tiếng Việt

Trên bản UD Vietnamese VTB đã khóa, độ khớp từ theo vị trí ký tự (micro-F1) đạt **94,17% trên 800 câu test** và **85,28% trên 1.123 câu dev**. Phép đo đưa toàn bộ câu vào mẫu số, chỉ tính khớp khi hai hệ thống có cùng khoảng ký tự cho một từ chứa chữ cái. Các câu có chuỗi ký tự khác nhau sau chuẩn hóa và bỏ khoảng trắng nhận 0 lần khớp, gồm 25 câu test và 105 câu dev. Chênh lệch có thể phản ánh quy ước chú giải, chuẩn hóa ký tự hoặc tách từ. Mức độ giao nhau giữa dữ liệu huấn luyện trước đây của VnCoreNLP và ngữ liệu UD chưa xác định. [Kết quả chi tiết](../data/v1/word-boundaries.json).

## Dùng cho mô hình

Dùng `train.text` để huấn luyện tokenizer, tiền huấn luyện tiếp hoặc xây chỉ mục tìm kiếm. Với KIFA, có thể đếm trigram và 5-gram trên từng câu trong `segmented`. Với CVNSS4.0, `text` là đầu vào Unicode và `id` là khóa nối cho biểu diễn chuyển đổi. Dùng `validation` để chỉnh siêu tham số và dành `test` cho đánh giá cuối.

Wikipedia chiếm phần lớn số từ. Câu Tatoeba là ví dụ viết, dữ liệu vie1934 mang đặc điểm ngôn ngữ lịch sử, và tập kỹ thuật tập trung vào Kubernetes. Đánh giá lời nói, phương ngữ, hội thoại tự nhiên, POS/NER và làm theo chỉ dẫn cần ngữ liệu hoặc nhãn riêng. Kiểm định tự động đo cấu trúc, nguồn gốc, trùng lặp và nhất quán tách từ. Độ đúng của mọi phát biểu, độ chính xác ngữ nghĩa và khả năng phát hiện mọi thông tin cá nhân chưa được đo.

## Các nguồn đã cân nhắc

| Nguồn | Quyết định cho bản 1.0.0 |
| --- | --- |
| `tamnd/gao` | Tái dùng mã nhận diện tiếng Việt, PII và MinHash có sẵn trong fork. Số từ công bố chỉ tính trên các tệp trong manifest Vcorplus. [Gạo](../README.gao.md). |
| `minhqnd/vietnamese-data` | README mô tả bình luận Facebook và nhiều nguồn trộn, trong đó nguồn gốc của một số tập chưa xác định. Chưa đưa các bản sao này vào bộ tái phân phối. [README nguồn](https://github.com/minhqnd/vietnamese-data). |
| `VinNLP/VietJobs` | Kho mã ghi MIT. Tại bản dữ liệu Hugging Face đã kiểm tra, không có thẻ ghi giấy phép cho toàn bộ nội dung tin tuyển dụng. [Kho mã](https://github.com/VinNLP/VietJobs) · [Kho dữ liệu](https://huggingface.co/datasets/dinhieufam/VietJobs/tree/ea140511b77935704e93d21c2973b72f46d48902). |
| Awesome lists, bộ crawl web/truyện | Dùng để tìm nguồn. Mỗi nguồn bổ sung cần định danh phiên bản, quy tắc trích xuất, ghi công và điều kiện tái phân phối để đưa vào bản khóa. |
