# Tái lập Vcorplus

Đọc hoặc kiểm tra bản đã đóng gói cần Python 3.11 trở lên và chỉ dùng thư viện chuẩn. Dựng lại từ nguồn dùng Python 3.12, Java 21, Go theo `go.mod`, mạng để tải đầu vào lần đầu và vài GB đĩa trống. Chạy các lệnh từ thư mục gốc của kho.

## Kiểm tra bản tải về

```shell
python corpus20/verify.py data/v1
python corpus20/read.py --split validation --limit 3
python corpus20/read.py --split train --source kubernetes --field segmented --limit 3
```

Mỗi shard là JSONL UTF-8 nén gzip. Để tránh rò rỉ tập đánh giá, chọn rõ thư mục `train/`, `validation/` hoặc `test/` khi nạp.

## Dựng từ đầu

Tạo môi trường Python, kích hoạt nó, rồi cài gói và biên dịch bộ lọc. Trên Windows dùng `.venv\Scripts\activate`, trên Linux/macOS dùng `. .venv/bin/activate`.

```shell
python -m venv .venv
python -m pip install -r corpus20/requirements.txt
go build -o vcor-filter.exe ./cmd/vcor-filter
python corpus20/build.py --filter ./vcor-filter.exe --cache .vcor-cache --out dist/v1
python corpus20/verify.py dist/v1 --deep --filter ./vcor-filter.exe --cache .vcor-cache --report dist/audit.json
```

Đuôi `.exe` trong ví dụ cho phép dùng cùng tên trên cả ba hệ điều hành. Thư mục đích của bản dựng phải mới để bảo toàn các snapshot đã có. Pipeline làm việc trong thư mục tạm bên cạnh đích rồi đổi tên sau khi kiểm tra số từ, hash, schema và ranh giới tập. Nếu gián đoạn, chạy lại cùng lệnh. Tệp đầu vào hoàn tất và đúng hash được dùng lại.

`corpus20/sources.lock.json` khóa phiên bản, SHA-256, kích thước và URL. Tatoeba có bản đầu vào gốc đi kèm để tái lập sau khi bản xuất hằng tuần thay đổi. `go.mod` và `go.sum` khóa phần Go. `requirements.txt` khóa thư viện Python. Với các hệ thống có phiên bản zlib khác, đối chiếu `jsonl_sha256` để kiểm tra từng byte của nội dung giải nén.

## Thử trên mẫu nhỏ

```shell
python corpus20/build.py --filter ./vcor-filter.exe --cache .vcor-cache --out dist/smoke --words 10000
python corpus20/verify.py dist/smoke --words 10000
```

Bản thử ưu tiên các nguồn đầu theo thứ tự dựng. Phân bố đủ bốn nguồn và ba tập là điều kiện nghiệm thu của bản 20 triệu từ. Khi thay nguồn hoặc quy tắc, đặt phiên bản mới và chạy lại phép kiểm định sâu.

## Kiểm tra đầu vào LLM và n-gram

```shell
python -m pip install datasets==4.3.0 pyarrow==21.0.0 tokenizers==0.22.1
python corpus20/check_hf.py data/v1
```

Bài kiểm tra nạp toàn bộ ba tập bằng Hugging Face Datasets, cộng lại cột số từ trong Arrow, huấn luyện thử một tokenizer BPE trên tối đa 2.048 đoạn train rồi mã hóa 64 đoạn test. Phép đếm cửa sổ trigram và 5-gram chạy trên từng câu đã tách từ. Đây là phép thử đường nạp dữ liệu cho mô hình. [Kết quả chạy](../data/v1/huggingface.json).

## Đối chiếu bộ tách từ với UD Vietnamese VTB

```shell
python corpus20/check_boundaries.py --cache .vcor-cache --report dist/word-boundaries.json
```

Lệnh này chỉ cần tệp mô hình VnCoreNLP và hai tệp UD. Điểm micro-F1 được tính trên các từ chứa chữ cái, theo vị trí ký tự trong câu, tính cả những câu có khác biệt bề mặt. [Bản đo đi kèm](../data/v1/word-boundaries.json).
