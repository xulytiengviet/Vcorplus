# BÁO CÁO TÓM TẮT — VCORPLUS v2.0
## Hạ tầng dữ liệu ngôn ngữ tiếng Việt hướng tới tiêu chuẩn quốc gia

**Người phát triển:** Dai-Long Ngo-Hoàng (Long Ngo)  
**Ngày:** 07/12/2026  
**Tính chất:** Báo cáo kỹ thuật phục vụ xem xét đề xuất; chưa phải hồ sơ TCVN đã thẩm định, chưa phải chứng nhận ISO.  
**Mã nguồn:** https://github.com/xulytiengviet/Vcorplus · MIT (mã nguồn; giữ ghi công Gạo và quyền dữ liệu gốc).

### 1. Vấn đề và đề xuất
Hai thập niên nghiên cứu NLP tiếng Việt đã tạo ra nhiều tài nguyên và công cụ, nhưng khác biệt về biểu diễn, phiên bản, giấy phép và bộ nhãn làm phát sinh chi phí tích hợp. Đề xuất VLRIF (Vietnamese Language Resource Interoperability Framework), Open-9 làm mô hình tham chiếu, VLIR làm cấu trúc trao đổi, Vcorplus làm bản triển khai tham chiếu. Phạm vi v2.0: tiếng Việt viết, core cấp câu, adapter PAP_NER và UD cơ bản; không thay thế các mô hình NLP.

### 2. Kết quả định lượng
| Chỉ tiêu | Bằng chứng | Phạm vi |
|---|---:|---|
| Từ tách tự động | 20.000.000 | Dataset v1.0.0, không phải GOLD toàn bộ |
| Câu | 980.211 | Manifest đã lưu |
| Tài liệu | 98.125 | Manifest đã lưu |
| Shard | 81 | JSONL.GZ, audit đã lưu |
| Word-span F1 | 94,17% test / 85,28% dev | VnCoreNLP trên UD VTB |
| PAP_NER strict Micro-F1 | 91,78% | Gazetteer local đã lưu; 97,95% paper tham chiếu |
| VLIR fixture | 20/20 | Cùng định nghĩa JS thực thi trong isolate; chưa phải kiểm thử Node đa nền tảng |
| Requirement ID | 20 | Dự thảo quy phạm nội bộ, phạm vi core |

### 3. Tiếp thu phản biện
- Đặc tả Open-9 và ma trận điều khoản ISO ở mức tham chiếu; JSON Schema; source payload, offset code point, provenance và namespace.
- Runtime JavaScript, CLI kiểm SHA-256 tệp, adapter PAP_NER/UD-basic; kiểm span, token, POS, dependency, NER. L7–L8 dự trữ; chưa thực hiện.
- PAP_NER CLI mặc định đối chiếu hash registry, chính sách BIO rõ ràng; dữ liệu nguồn giữ nguyên. Chưa chạy lại benchmark toàn bộ.
- Registry phân biệt nguồn thực tế v1, PAP_NER, UD đánh giá và CLC VTB/VCor/VGT chưa nhập. Tách MIT code khỏi license dữ liệu.
- Workflow kiểm thử Node/Python trên ba hệ điều hành đã bổ sung, chưa xác nhận hoàn tất. Giữ v1 immutable.

### 4. Kiến nghị Chính phủ xem xét
1. Xem xét chủ trương khảo sát, xây dựng dự thảo tiêu chuẩn liên thông tài nguyên ngôn ngữ tiếng Việt, phối hợp cơ quan tiêu chuẩn quốc gia, trường đại học, viện nghiên cứu và đơn vị ứng dụng.
2. Thí điểm với ngữ liệu hành chính công công khai, không dùng dữ liệu cá nhân chưa được phép; xác định căn cứ pháp lý và quản trị nguồn.
3. Tổ chức kiểm định ngoài nhóm phát triển, tối thiểu hai triển khai độc lập; công bố kết quả, tập kiểm thử và quy trình tiếp thu.
4. Ưu tiên ngân sách nghiên cứu theo cổng nghiệm thu: quyền dữ liệu → conformance → benchmark đối chứng → thử nghiệm ứng dụng → tham vấn và thẩm định.

### 5. Điều kiện để đề xuất TCVN
Đối chiếu đầy đủ văn bản quy phạm ISO/IEC liên quan (ISO/TC 37/SC 4; ISO/IEC 5259), không dùng danh mục thay cho điều khoản. Hoàn thiện semantic/alignment, adapter đầy đủ, Unicode conformance, schema parity, kiểm thử liên nền tảng, đánh giá an toàn/quyền dữ liệu, thí nghiệm B2/B3. Không đồng nhất điểm F1 với sự phù hợp tiêu chuẩn. Chưa đề nghị triển khai chính thức xử lý quyết định hành chính tự động.

### 6. Hồ sơ tham chiếu
- Đặc tả: spec/VLRIF-WD.md và spec/open9-2.0.json
- Schema: schemas/vlir-2.0.schema.json
- Lõi: core/vlir.mjs; core/cli.mjs
- Kiểm thử: conformance/test.mjs; conformance/reference-fixtures.json
- Registry: registry/datasets.json
- Giải trình: research/REVIEW-RESPONSE-v2.md
- Bài báo: research/PAPER.md
- Tham chiếu: https://www.iso.org/committee/297592.html · https://tcvn.gov.vn/ · https://doi.org/10.1371/journal.pone.0353166 · https://doi.org/10.5281/zenodo.18044019

**Đề xuất kết luận:** Vcorplus v2.0 là bản triển khai tham chiếu bước đầu và dự thảo kỹ thuật để tiếp tục thẩm định, không phải chuẩn quốc gia đã ban hành. Đề nghị xem xét tổ chức nhóm công tác, đánh giá độc lập và thí điểm có kiểm soát.
