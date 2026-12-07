# Vcorplus PAP_NER — đối sánh hành chính công

**Phát triển phần tích hợp:** Dai-Long Ngo-Hoàng (Long Ngo). Mã MIT; dữ liệu PAP_NER CC BY 4.0, tác giả La và cộng sự. Không thay đổi giấy phép gốc hoặc cộng PAP_NER vào 20M từ.

Đã đến lúc NLP tiếng Việt không thể chỉ dựa vào ngữ liệu tổng quát. Chính phủ số cần schema hành chính, gán nhãn có kiểm soát, dữ liệu mở, benchmark strict span+type và đánh giá triển khai. PAP_NER là tài nguyên chuyên biệt; Vcorplus cung cấp registry, adapter kiểm định và baseline tái lập chung.

## Nguồn
- La, D.-D., Tran, T.-B., Du, N.-H., Dang, N.-H., Phung, T.-N., & Tran, V.-K. (2026). PAP_NER: A large-scale vietnamese administrative named entity recognition corpus and hybrid deep learning architecture. *PLOS ONE, 21*(7), e0353166. https://doi.org/10.1371/journal.pone.0353166
- PAP_NER [Data set], https://doi.org/10.5281/zenodo.18044019 · [Zenodo](https://zenodo.org/records/18044019) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Bắt đầu
Tải ba tệp từ Zenodo hoặc sử dụng bản được cung cấp; đặt trong một thư mục ngoài kho mã, giữ nguyên train/dev/test. Đối chiếu SHA-256 với registry trước khi diễn giải kết quả. Chưa kiểm chứng byte từ Zenodo trực tiếp.

```sh
python pap_ner/pap_benchmark.py /path/to/pap_ner --output results.json
```

## Đối sánh strict NER
| Model | Micro-F1 (%) | Nguồn |
|---|---:|---|
| BiLSTM+CRF | 95.94 | Bảng 7 bài báo |
| XLM-RoBERTa | 95.43 | Bảng 7 bài báo |
| PhoBERT Softmax | 97.51 | Bảng 7 bài báo |
| PhoBERT-CRF | 97.95 | Bảng 7 bài báo |
| Electra | 95.63 | Bảng 7 bài báo |
| Vcorplus Gazetteer | 91.78 | Chạy trên 3 tệp đính kèm, chỉ học train |

Baseline local: precision 90.54%, recall 93.06%, macro-F1 84.49%, dev F1 91.35%. Chưa đạt 97.95% PhoBERT-CRF. Không đo κ mới, không huấn luyện lại PhoBERT, không so latency khác phần cứng. Cần chạy cùng scorer, kiểm tra dữ liệu và lặp 3 seed để đối sánh neural chính thức.

## Kiểm định dữ liệu
162.801 câu, 3.711.201 token (mọi dòng token, gồm dấu câu), 205.807 B-tags theo paper, 205.809 span theo quy tắc phục hồi hai orphan I-SL. Cột 4 NER chính; cột 5 có 644 nhãn khác O, không gán nghĩa hoặc dùng trong benchmark. Trùng nội bộ train/dev/test (số bản ghi vượt số câu unique): 118271/3479/3334; 3303 câu unique trùng dev/test, không thấy train-dev/train-test trùng exact token. Không suy ra sạch near-duplicate hoặc độc lập theo tài liệu. Giữ nguyên bản gốc và báo cáo độ lệch, không sửa nhãn ngầm.

## Tích hợp Open-9
L1–L3: đọc nguyên token đã phân đoạn, SHA-256, không tự chuẩn hóa thay đổi ranh giới. L4: POS upstream; L5: chunk không phải dependency tree; L6: schema pap: CQ/VBPL/ĐT/NG/SL; L7–L8: chưa có semantic/alignment gold; L9: split nguyên bản. Core + extension, không ép CQ=ORG hay VBPL=MISC một cách khả nghịch. Registry là điểm nối Gạo, VnCoreNLP, PhoBERT-CRF, CVNSS4.0, KIFA, TriNet, CIRhub; các tích hợp tiếp theo chưa chạy. Không tuyên bố đạt chuẩn bài báo hoặc production-ready.
