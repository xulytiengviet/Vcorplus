# Đối sánh PAP_NER — Vcorplus v2.0

Dai-Long Ngo-Hoàng (Long Ngo) · MIT code · 07/12/2026. Đánh giá đối sánh kỹ thuật, không phải chứng nhận. Nguồn: La, D.-D., Tran, T.-B., Du, N.-H., Dang, N.-H., Phung, T.-N., & Tran, V.-K. (2026). PAP_NER: A large-scale Vietnamese administrative named entity recognition corpus and hybrid deep learning architecture. *PLOS ONE, 21*(7), e0353166. https://doi.org/10.1371/journal.pone.0353166. Data https://doi.org/10.5281/zenodo.18044019 (CC BY 4.0). Sections cited from supplied full article. Vcorplus results from registry, not fresh training; no equal-protocol claim.

## 1. Requirement traceability

| ID | Nguồn paper | PAP_NER | Vcorplus | Đánh giá | Cần làm |
| --- | --- | --- | --- | --- | --- |
| D01 | §3.1 – Nguồn hành chính | Cổng DVCQG + 4 tỉnh; ~6.800 thủ tục / 12 lĩnh vực | Registry PAP_NER; 20M tổng quát riêng biệt; chưa nhập hồ sơ thủ tục có ID | Một phần | Tích hợp nguồn chính thức có quyền, procedure_id, sector, province, revision |
| D02 | §3.1 – Lọc nhiễu & tách từ | RDRSegmenter, regex, MinHash Jaccard 0,8 | V1 NFC, RDRSegmenter, Gạo MinHash 0,85; khác corpus/ngưỡng | Một phần | Đo cùng corpus, khóa tham số; kiểm tra near-duplicate theo template |
| D03 | §3.1 – Split theo thủ tục | 142.218 / 10.305 / 10.278 câu; Procedure ID | Giữ split gốc; train–dev/test exact overlap 0; dev–test 3.303 câu unique; không có procedure ID | Một phần | Official + Unique + Unseen-template/group; không sửa test gốc |
| D04 | §3.4 – Quy mô chuyên miền | 162.801 câu; 205.807 thực thể công bố | 162.801 câu từ 3 file; 205.807 B-tags theo thống kê lưu, 205.809 span sau repair 2 orphan I | Khớp số câu; có sai khác quy tắc span | Đối chiếu byte Zenodo, xác nhận annotation/scorer với tác giả |
| D05 | §3.2 – Chú giải GOLD | 50% rule; 30% LLM; 20% workload còn lại; 7 chuyên gia, ≥2 người/câu, κ=0,85 | Dùng tài nguyên PAP_NER gốc làm tham chiếu; không có κ đo riêng của Vcorplus | Chưa tự tái lập | HITL, blind review, adjudication, IAA theo loại; không gắn GOLD cho v1 |
| D06 | §3.2 – PII / data sovereignty | Mask PII cục bộ trước cloud API | Gạo lọc PII v1, gazetteer chạy local; chưa đo recall PII hoặc kiểm định luồng triển khai | Một phần | PII audit và DLP, kiểm thử dữ liệu nhạy cảm, chính sách lưu trữ |
| D07 | §3.3–3.4 – Schema & BIO | 5 loại CQ/VBPL/ĐT/NG/SL; paper mô tả 4 cột | VLIR adapter 5 cột, giữ raw payload; 644 nhãn cột 5 chưa giải nghĩa; strict/repair | Một phần | Hỗ trợ profile 4/5 cột minh bạch; kiểm tra tất cả câu, không suy cột 5 |
| D08 | §3.4 – Open data | Zenodo CC BY 4.0 | Link DOI + registry SHA-256 file upload; MIT code, CC BY data; chưa xác minh byte từ Zenodo | Một phần | Tải chính thức, xác minh hash, citation và giấy phép |
| M01 | §4 – Semantic encoder | PhoBERT-base 135M, first-subword mapping | Gazetteer train-only 2.925 cụm; không có PhoBERT fine-tuned | Chưa đạt | Adapter PhoBERT, ánh xạ word/subword, model registry |
| M02 | §4 – Structural decoder | CRF, Viterbi; paper học chuyển tiếp mềm, 0 BIO lỗi trên test | VLIR strict/repair, gazetteer tạo span liền, chưa CRF hoặc thống kê BIO dự đoán tương đương | Một phần | CRF + hard BIO mask như biến thể riêng; so với soft CRF của paper |
| E01 | §5.2 – Strict P/R/F1 | 98,83% / 97,09% / 97,95% (paper) | 90,54% / 93,06% / 91,78% (stored local) | Chưa đạt mức paper | Dùng cùng gold byte, scorer và quy tắc BIO; báo cáo TP/FP/FN |
| E02 | §5.7 – Macro / lớp hiếm | 98,22% Macro-F1 (paper Table 7); VBPL 97,09% | 84,49% Macro-F1; VBPL 60,27% | Chưa đạt | Tái tính macro từ cùng prediction; phân tích citation dài và lớp hiếm |
| E03 | §5.2 – 4 evaluation modes | Strict, Partial, Entity Type, Exact | Chỉ strict span + type | Một phần | Bổ sung evaluator tương đương, unit test và chuẩn match |
| E04 | §5.5–5.8 – Baselines & ablation | 5 neural models, 3 seed, McNemar p<0,05 (VBPL +0,96 pp) | 1 gazetteer deterministic; số paper được trích dẫn; chưa tái huấn luyện | Chưa đạt | Cùng dataset, seed, config; lưu prediction; paired test/CI |
| E05 | §5.9 – Hiệu năng CPU | 44,1 ms/câu; mục tiêu <50 ms, Xeon 6226R, batch 1, 1 thread | Chưa đo end-to-end cùng môi trường | Chưa đo | Đo p50/p95, cold/warm, segmentation + inference, CPU/RAM |
| E06 | §1.4/5.4 – Tài nguyên | 4 GB yêu cầu tổng quát; §5.4 nêu 2 GB inference; PhoBERT-CRF 542 MB file | Chưa đo peak RSS/model size theo điều kiện tương đương | Chưa đo | Báo model bytes và peak RSS riêng, kiểm cả 2 GB và 4 GB |
| E07 | §7.5/8 – Giới hạn và mở rộng | Miền văn bản trang trọng, 4 tỉnh; nested/discontinuous, informal, distillation là future work | Open-9 có vị trí mở rộng; chưa có nested benchmark, informal hay student model | Mở rộng nghiên cứu | Không xem future work là tiêu chí paper đã đạt |

## 2. Strict test F1

| Mô hình | Micro-F1 (%) | Macro-F1 (%) | CPU ms/câu (paper) | Model footprint (paper) |
| --- | --- | --- | --- | --- |
| BiLSTM+CRF | 95.94 | 96.85 | 15.2 | 45 MB |
| XLM-RoBERTa | 95.43 | 96 | 46.8 | 1.12 GB |
| PhoBERT Softmax | 97.51 | 97.41 | 42.5 | 540 MB |
| PhoBERT-CRF | 97.95 | 98.22 | 44.1 | 542 MB |
| Electra | 95.63 | 97.99 | 41.3 | 440 MB |
| Vcorplus Gazetteer | 91,78 | 84,49 | Chưa đo tương đương | Chưa đo tương đương |

| Nhãn | P local (%) | R local (%) | F1 local (%) | PhoBERT-CRF F1 (%) | GAP (pp) |
| --- | --- | --- | --- | --- | --- |
| CQ | 98,06 | 94,80 | 96,40 | 97,75 | 1,35 |
| VBPL | 58,78 | 61,84 | 60,27 | 97,09 | 36,82 |
| ĐT | 95,39 | 96,88 | 96,13 | 97,20 | 1,07 |
| NG | 76,57 | 98,18 | 86,04 | 99,94 | 13,90 |
| SL | 100,00 | 71,83 | 83,61 | 97,64 | 14,03 |

Paper Table 7 vs stored local: micro gap 6.17 pp. Local TP 19524, FP 2040, FN 1455. Paper metrics reported as published; Table 7 macro not necessarily equal to arithmetic mean of displayed class F1, and other sections report slightly different values. No pooling. Local BIO repair is distinct from hard constraints in model inference. The 4GB/2GB constraints refer to paper sections 1.4/5.4; model file size not peak RSS. No claim that PAP_NER is an ISO standard.

## 3. Research gaps / next experiment

1. Freeze Zenodo bytes and evaluation rules, official split unchanged. Report exact duplicate sensitivity and group/template split separately. 
2. Reproduce PhoBERT Softmax and PhoBERT-CRF with same encoder, seeds, label alignment and metrics; train on train, tune on dev. Add hard-BIO-mask and gazetteer + contextual hybrid as distinct experiments. 
3. Evaluate CPU single thread, batch 1 on named hardware, report latency distribution and peak RSS including tokenizer. 
4. Prioritize VBPL long-span error, then NG/SL; audit held-out legal identifiers and agency hierarchy. 
5. Vcorplus adds VLIR interchange and provenance; compare independent vs VLIR integration with same models and data. Do not claim PAP_NER paper reproduced before running.
