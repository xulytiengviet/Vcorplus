# Vcorplus: Bridging Two Decades of Vietnamese NLP Research through a Unified Nine-Layer Linguistic Data Infrastructure

Dai-Long Ngo-Hoàng (Long Ngo) · MIT code · 2026-12-07 · Research draft (not peer-reviewed)

## Abstract
Vcorplus đề xuất hạ tầng dữ liệu ngôn ngữ chín tầng (Open-9) cho tiếng Việt viết, kết nối các tài nguyên lịch sử, dữ liệu tổng quát và benchmark chuyên miền qua registry, provenance và hợp đồng có phiên bản. Bản 1.0.0 chứa 20.000.000 từ tách tự động, 980.211 câu, 98.125 tài liệu. Word-span micro-F1 trên UD Vietnamese-VTB test đạt 94,17%; baseline gazetteer hành chính trên PAP_NER test đạt 91,78%. Các artifact minh chứng khả năng đóng gói và đánh giá, chưa chứng minh ưu thế mô hình hay tích hợp toàn bộ chín tầng. Đây là bản thảo nghiên cứu, chưa phản biện.

## 1. Introduction
Research questions: source interoperability, evidence for Open-9, controlled comparison of integrated vs independent pipelines (not yet performed).

## 2. Related work
Selected narrative review, not systematic. CLC VTB and VCor are external historical sources; VietTreebank and UD VTB are distinct resources. VGT-20M is an unverified gold proposal; Vcorplus v1 is independent. See LANDSCAPE.md.

## 3. Research gaps
| Gap | Challenge | Prior work | Current artifact | Limit |
|---|---|---|---|---|
| G1 | Phân tán nguồn | VTB/VCor và các kho độc lập | Registry và khóa nguồn v1; PAP_NER registry | Có artifact; chưa nhập CLC |
| G2 | Không tương thích nhãn | CLC, VLSP, UD, schema miền | Open-9 contract; giữ nhãn PAP_NER | Đặc tả; chưa có mapping thực thi chung |
| G3 | Chuyên ngành | NER chung và PAP_NER khác schema | Baseline 5 nhãn hành chính | Đã đo 91,78%; chưa đạt paper |
| G4 | Tái lập | Khác split, phiên bản và scorer | Manifest, audit, word-span, NER code | Có artifact; chưa tái chạy độc lập lượt này |
| G5 | Training readiness | Raw text ≠ instruction | 81 shard JSONL.GZ, split, metadata | Đóng gói văn bản; chưa có SFT/DPO gold |

## 4. Methods
Open-9 profile. Strict F1 = 2TP/(predicted + reference). Word-span and entity-span are distinct. Gazetteer trains only on train, longest exact span and majority label.

- L1: Unicode & mã hóa. NFC + hash + provenance trong v1; audit đã lưu. Gate: 100% NFC; test idempotence; lưu offset nguồn và bản gốc; kiểm thử TCVN3/VNI.
- L2: Hệ chữ & ngôn ngữ. Lọc tiếng Việt; chưa có span script/LID gold. Gate: Macro-F1 LID/script trên tập nhiễu độc lập; nhãn mixed/unknown; không suy Nôm từ Han.
- L3: Tách âm tiết, token & từ. 20M từ tự động; UD VTB word-span F1 85,28% dev / 94,17% test. Gate: Cùng scorer, cùng split, đo OOV và miền; tách rõ âm tiết/từ/subword; thêm test độc lập.
- L4: Từ loại & hình thái. 20M chưa có POS; PAP_NER có cột POS nguồn, chưa đánh giá. Gate: Mapping có phiên bản, giữ nhãn nguồn; macro-F1/per-tag, kappa và gold độc lập.
- L5: Cú pháp. UD VTB tham chiếu; chưa có parser benchmark v1; chunk PAP không phải dependency. Gate: UAS/LAS theo UD; kiểm tra cây, root, cycle; đối sánh cùng test.
- L6: NER & liên kết thực thể. PAP_NER registry + gazetteer train-only F1 91,78%; PhoBERT-CRF paper 97,95%; chưa đạt. Gate: Xác minh Zenodo/scorer; split độc lập; đo strict micro/macro F1, linking NIL, VBPL; đối sánh neural.
- L7: Ngữ nghĩa. Chưa có semantic gold trong 20M. Gate: Schema semantic versioned; IAA; NLI accuracy/macro-F1; QA EM/F1; SRL F1.
- L8: Căn chỉnh & chuyển ngữ. Chưa có alignment gold; adapter CVNSS4.0 là định hướng. Gate: Round-trip trên phạm vi khả nghịch; span alignment F1; chrF/COMET cho dịch; ghi lỗi không ánh xạ.
- L9: Đóng gói huấn luyện & đánh giá. JSONL.GZ 81 shard, split và audit; PAP_NER registry; chưa có SFT/DPO gold. Gate: Rebuild hash, schema validation, contamination check; tokenizer fertility; task-specific eval.

## 5. Data
20M words automatically segmented; 980211 sentences; 98125 documents. 81 JSONL.GZ shards. PAP_NER is separate, CC BY 4.0.

## 6. Results
| KPI | Observed | Target | Status |
|---|---|---|---|
| Quy mô | 20.000.000 | 20M từ | Đạt theo manifest |
| Shard | 81 | Đủ manifest | 81 shard |
| ID nội dung trùng | 0 | 0 | Audit lưu |
| Tài liệu nhiều split | 0 | 0 | Audit lưu |
| Câu ≥10 từ trùng giữa split | 0 | 0 | Audit lưu |
| UD VTB held-out overlap | 0 | 0 theo hash câu | Audit lưu |
| Word-span F1 test | 94,17% | ≥95% (đề xuất) | Chưa đạt |
| NER strict F1 test | 91,78% | 97,95% (tham chiếu paper) | Chưa đạt |
| NER VBPL F1 | 60,27% | ≥95% (đề xuất) | Chưa đạt |

## 7. PAP_NER benchmark
| Model | Strict Micro-F1 (%) | Source |
|---|---:|---|
| PhoBERT-CRF | 97.95 | La et al. (2026) |
| PhoBERT Softmax | 97.51 | La et al. (2026) |
| BiLSTM+CRF | 95.94 | La et al. (2026) |
| Electra | 95.63 | La et al. (2026) |
| XLM-RoBERTa | 95.43 | La et al. (2026) |
| Vcorplus Gazetteer | 91.78 | Stored local benchmark |

Macro-F1 84.49%; VBPL 60.27%. Paper uses 3 seeds, local deterministic; byte identity and scorer equivalence not verified.

## 8. Discussion
95.01% Wikipedia; 3303 unique exact dev/test overlaps in PAP_NER; 2 orphan I-tags, fifth column not interpreted. No unified nine-layer experiment, no gold claim, no SOTA claim.

## 9. Validation protocol
Same data, scorer, hardware; adapter round-trip, conversion error rate, engineer effort, task F1, confidence intervals; three or more seeds for neural models. Not yet measured.

## 10. Conclusion
Evidence supports initial corpus packaging and task-specific evaluation, not comprehensive superiority. MIT code, preserve upstream data licenses.

## References
1. CLC. Thống kê và khai thác kho ngữ liệu tiếng Việt https://www.clc.hcmus.edu.vn/?page_id=1507
2. Nguyen et al. (2009). Building a Large Syntactically-Annotated Corpus of Vietnamese. LAW III. https://aclanthology.org/W09-3035/
3. Nguyen et al. (2016). Challenges and Solutions for Consistent Annotation of Vietnamese Treebank. LREC. https://aclanthology.org/L16-1243/
4. Vu, T., Nguyen, D. Q., Nguyen, D. Q., Dras, M., & Johnson, M. (2018). VnCoreNLP: A Vietnamese Natural Language Processing Toolkit. NAACL. https://aclanthology.org/N18-5012/
5. Nguyen & Nguyen (2020). PhoBERT: Pre-trained language models for Vietnamese. Findings of EMNLP. https://aclanthology.org/2020.findings-emnlp.92/
6. Nguyen & Nguyen (2021). PhoNLP: A joint multi-task learning model for Vietnamese part-of-speech tagging, named entity recognition and dependency parsing. NAACL. https://aclanthology.org/2021.naacl-demos.1/
7. Doan et al. (2021). PhoMT: A High-Quality and Large-Scale Benchmark Dataset for Vietnamese-English Machine Translation. EMNLP. https://aclanthology.org/2021.emnlp-main.369/
8. Universal Dependencies contributors. UD Vietnamese-VTB [Data set]. https://universaldependencies.org/treebanks/vi_vtb/
9. La, D.-D., Tran, T.-B., Du, N.-H., Dang, N.-H., Phung, T.-N., & Tran, V.-K. (2026). PAP_NER: A large-scale vietnamese administrative named entity recognition corpus and hybrid deep learning architecture. PLOS ONE, 21(7), e0353166. https://doi.org/10.1371/journal.pone.0353166
10. La et al. (2026). PAP_NER [Data set]. Zenodo. https://doi.org/10.5281/zenodo.18044019
11. Ngo-Hoàng, D.-L. (2026). Vcorplus-20M (v1.0.0) [Data set and software]. GitHub. https://github.com/xulytiengviet/Vcorplus

## v2.0 — Reference implementation and standardization working draft (2026-12-07)

The research claim is narrowed to a sentence-level interoperable core. VLRIF is a proposed framework name; Open-9 is a working draft; VLIR v2.0 has a JSON schema, source-specific PAP/UD-basic adapters, and runtime checks. 20 requirement IDs are defined; 20/20 fixture tests passed in the JavaScript isolate using the same function definitions published in core/vlir.mjs. This does not establish full conformance, Node matrix CI success, global uniqueness, source byte integrity beyond CLI checks, or a second independent implementation. L7/L8 annotations are explicitly unsupported. The prior v1 corpus and prior B1 results are unchanged; no fresh B2/B3 experiment or neural training was performed. See [review response](REVIEW-RESPONSE-v2.md), [working draft](../spec/VLRIF-WD.md), [test evidence](../conformance/reference-fixtures.json), and [government brief](GOVERNMENT-BRIEF-v2.md).
