# Vcorplus — Vietnamese NLP research landscape 2006–2026

Dai-Long Ngo-Hoàng (Long Ngo) · MIT code · 2026-12-07

**Research question:** How can heterogeneous Vietnamese corpora and task benchmarks be connected through traceable contracts without conflating their provenance or claims?

This is a selected narrative review of written Vietnamese NLP, not a systematic review, national standard or proof that all gaps are solved. The formula VTB + VCor + VGT-20M is a target knowledge integration architecture. CLC VTB and VCor are external references, VGT-20M is an unverified gold proposal, Vcorplus v1 is a separate open-source-derived 20M corpus, and PAP_NER is an independent domain dataset. No addition of reported word counts or license conversion.

## Timeline
- **2006–2010 — Tài nguyên nền:** VLSP, VietTreebank, word/POS/syntax. [Nguyen et al. (2009)](https://aclanthology.org/W09-3035/)
- **2011–2016 — Ngữ liệu & thống kê:** CLC VTB/VCor: dữ liệu và tần suất; nghiên cứu ngữ liệu quy mô lớn. [CLC (2016)](https://www.clc.hcmus.edu.vn/?page_id=1507)
- **2017–2019 — Pipeline:** VnCoreNLP, UD; các bộ công cụ tái sử dụng. [Universal Dependencies](https://universaldependencies.org/treebanks/vi_vtb/), [Vu et al. (2018)](https://aclanthology.org/N18-5012/)
- **2020–2022 — Transformer & benchmark:** PhoBERT, PhoNLP, PhoMT, ViT5, ViNLI, UIT-ViQuAD, PhoNER_COVID19. [Nguyen & Nguyen (2020)](https://aclanthology.org/2020.findings-emnlp.92/), [Nguyen & Nguyen (2021)](https://aclanthology.org/2021.naacl-demos.1/), [Doan et al. (2021)](https://aclanthology.org/2021.emnlp-main.369/), [ViT5 (2022)](https://aclanthology.org/2022.naacl-srw.18/), [Huynh et al. (2022)](https://aclanthology.org/2022.coling-1.339/), [UIT-ViQuAD (2020)](https://aclanthology.org/2020.coling-main.233/), [PhoNER_COVID19 (2021)](https://aclanthology.org/2021.naacl-main.173/)
- **2023–2025 — AI tạo sinh:** PhoGPT; nghiên cứu LLM tiếng Việt. [PhoGPT](https://arxiv.org/abs/2311.02945)
- **2026 — Hạ tầng chuyên miền:** PAP_NER; khảo sát tổng quan NLP 68 bộ dữ liệu / 14 nhóm tác vụ (theo abstract). [La et al. (2026)](https://doi.org/10.1371/journal.pone.0353166), [Tran et al. (2026)](https://doi.org/10.1016/j.eswa.2026.132696)
- **2026+ — Vcorplus:** Đề xuất registry, Open-9 và benchmark tái lập; không tuyên bố tiên phong tuyệt đối. 

## Gap and evidence matrix
| Layer | Prior work | Gap | Evidence | Status | Acceptance gate |
|---|---|---|---|---|---|
| L1 Unicode & mã hóa | UTF-8 XML của CLC; Unicode NFC; Gạo | Mã cũ, dấu tổ hợp, khả năng truy nguyên sau chuẩn hóa | NFC + hash + provenance trong v1; audit đã lưu ([artifact](../corpus20/DATASET.md)) | Có bằng chứng | 100% NFC; test idempotence; lưu offset nguồn và bản gốc; kiểm thử TCVN3/VNI |
| L2 Hệ chữ & ngôn ngữ | Gạo; nhận diện tiếng Việt; Unicode script | Văn bản pha tiếng, Hán/Nôm, ngoại ngữ, chính tả nhiễu | Lọc tiếng Việt; chưa có span script/LID gold ([artifact](../corpus20/open9.json)) | Một phần | Macro-F1 LID/script trên tập nhiễu độc lập; nhãn mixed/unknown; không suy Nôm từ Han |
| L3 Tách âm tiết, token & từ | CLC VCor; VietTreebank; UD VTB; VnCoreNLP | Không đồng nhất định nghĩa từ/tiếng; lệch miền, tokenizer LLM | 20M từ tự động; UD VTB word-span F1 85,28% dev / 94,17% test ([artifact](../data/v1/word-boundaries.json)) | Đã đo | Cùng scorer, cùng split, đo OOV và miền; tách rõ âm tiết/từ/subword; thêm test độc lập |
| L4 Từ loại & hình thái | CLC VTB; UD UPOS; PhoNLP | Tagset CLC/VLSP/UD không tương đương; thiếu gold đa miền | 20M chưa có POS; PAP_NER có cột POS nguồn, chưa đánh giá ([artifact](../pap_ner/registry.json)) | Một phần | Mapping có phiên bản, giữ nhãn nguồn; macro-F1/per-tag, kappa và gold độc lập |
| L5 Cú pháp | VietTreebank, UD VTB, VnCoreNLP, PhoNLP | Lệch miền tin tức; thiếu annotation cú pháp trên 20M | UD VTB tham chiếu; chưa có parser benchmark v1; chunk PAP không phải dependency ([artifact](../corpus20/open9.json)) | Chưa nghiệm thu | UAS/LAS theo UD; kiểm tra cây, root, cycle; đối sánh cùng test |
| L6 NER & liên kết thực thể | CLC VTB; PhoNLP; PhoNER_COVID19; PAP_NER | Schema chung không đủ cho pháp lý; khó nhận diện VBPL dài; linking thiếu | PAP_NER registry + gazetteer train-only F1 91,78%; PhoBERT-CRF paper 97,95%; chưa đạt ([artifact](../pap_ner/registry.json)) | Đã đo một miền | Xác minh Zenodo/scorer; split độc lập; đo strict micro/macro F1, linking NIL, VBPL; đối sánh neural |
| L7 Ngữ nghĩa | ViNLI; UIT-ViQuAD; ViT5 | Thiếu lớp nghĩa gắn span, vai nghĩa, phủ định và quan hệ diễn ngôn thống nhất | Chưa có semantic gold trong 20M ([artifact](../corpus20/open9.json)) | Chưa nghiệm thu | Schema semantic versioned; IAA; NLI accuracy/macro-F1; QA EM/F1; SRL F1 |
| L8 Căn chỉnh & chuyển ngữ | PhoMT; nghiên cứu song ngữ CLC | Thiếu alignment thống nhất, phiên bản và mapping Quốc ngữ/CVNSS4.0/Nôm | Chưa có alignment gold; adapter CVNSS4.0 là định hướng ([artifact](../corpus20/open9.json)) | Chưa nghiệm thu | Round-trip trên phạm vi khả nghịch; span alignment F1; chrF/COMET cho dịch; ghi lỗi không ánh xạ |
| L9 Đóng gói huấn luyện & đánh giá | PhoBERT, ViT5, PhoGPT; các kho task-specific | Dữ liệu raw khác instruction; leakage và license; thiếu task formatter chung | JSONL.GZ 81 shard, split và audit; PAP_NER registry; chưa có SFT/DPO gold ([artifact](../data/v1/manifest.json)) | Một phần | Rebuild hash, schema validation, contamination check; tokenizer fertility; task-specific eval |

## Research protocol
1. Register source ID, access, license, citation, exact version and annotation schema before import; preserve raw offsets and original labels.
2. Pre-register held-out tests, common scorers, baseline versions, and acceptance thresholds. Compare like-for-like; word F1 is not NER F1.
3. Test each adapter and measure coverage, loss, error propagation and annotation agreement. Report confidence intervals and error categories; publish reproducible artifacts.
4. Benchmark integrated vs isolated pipelines using identical data and hardware. Demonstrate reduced conversion failures or integration effort; do not claim improved model accuracy without controlled evidence.
5. Review gaps with independent annotators and expand gold by domain. Keep PAP_NER official splits; report duplicate sensitivity and verify bytes before paper-level comparisons.

## Selected references
- CLC (2016). *Thống kê và khai thác kho ngữ liệu tiếng Việt*. https://www.clc.hcmus.edu.vn/?page_id=1507
- Nguyen et al. (2009). *Building a Large Syntactically-Annotated Corpus of Vietnamese*. https://aclanthology.org/W09-3035/
- Universal Dependencies. *UD Vietnamese-VTB*. https://universaldependencies.org/treebanks/vi_vtb/
- Vu et al. (2018). *VnCoreNLP*. https://aclanthology.org/N18-5012/
- Nguyen & Nguyen (2020). *PhoBERT*. https://aclanthology.org/2020.findings-emnlp.92/
- Nguyen & Nguyen (2021). *PhoNLP*. https://aclanthology.org/2021.naacl-demos.1/
- Doan et al. (2021). *PhoMT*. https://aclanthology.org/2021.emnlp-main.369/
- ViT5 (2022). *Pretrained Text-to-Text Transformer for Vietnamese Language Generation*. https://aclanthology.org/2022.naacl-srw.18/
- Huynh et al. (2022). *ViNLI*. https://aclanthology.org/2022.coling-1.339/
- UIT-ViQuAD (2020). *A Vietnamese Dataset for Evaluating Machine Reading Comprehension*. https://aclanthology.org/2020.coling-main.233/
- PhoNER_COVID19 (2021). *COVID-19 Named Entity Recognition for Vietnamese*. https://aclanthology.org/2021.naacl-main.173/
- PhoGPT. *Generative Pre-training for Vietnamese*. https://arxiv.org/abs/2311.02945
- La et al. (2026). *PAP_NER*. https://doi.org/10.1371/journal.pone.0353166
- Tran et al. (2026). *Natural language processing and computational linguistics for Vietnamese: A comprehensive review*. https://doi.org/10.1016/j.eswa.2026.132696
- Underthesea. *NLP Vietnamese progress*. https://github.com/undertheseanlp/NLP-Vietnamese-progress
- Unicode. *UAX #15*. https://unicode.org/reports/tr15/
- Gạo. *Vietnamese data processing*. https://github.com/tamnd/gao
