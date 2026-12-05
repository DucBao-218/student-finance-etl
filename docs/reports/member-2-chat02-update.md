# Phiếu cập nhật Chat 02 · 05/12/2026

**Hồ sơ theo mốc thực thi gốc.** Trạng thái kỹ thuật sau tích hợp ở [nghiệm thu 05/12/2026](../technical-acceptance.md). Các ghi chú chờ/B2-C2 dưới đây phải đọc cùng hồ sơ bổ sung và tiến độ mới; không sửa số liệu lịch sử thành số đo lượt mới. Báo cáo học phần cuối vẫn hoãn đến khi nhóm chốt dự án.

Gói nền: D:\tích hợp\Member2-Chat02-MySQL-20261205-145540.zip. SHA-256 đã kiểm: eb85699c77da94eb5920aff2181905510eec6e0ba0d7af99a3e8509e360aea97.

## Đoạn đề nghị đưa vào báo cáo chung

Trên sandbox MySQL của Nam, hai lần chạy liên tiếp cùng nguồn cho 49 sinh viên, 54 giao dịch và 16.310.000 VND mỗi lượt. Đối chiếu raw và snapshot theo từng khóa xác nhận toàn bộ trường nghiệp vụ, phiên bản, FK và tổng tiền của từng sinh viên giữ nguyên. Lượt hai có 103 unchanged và 2 rejected tại Load. Cặp UUID và số liệu từng sinh viên được lưu trong hồ sơ KT3. Codex thực hiện đối chiếu theo ủy quyền của Nam; phần nhận xét độc lập dành cho Nam.

## Bảng AR/KT

Môi trường các dòng KT dưới đây là HTTP/MySQL 8.4.13 trên nam/211 @ 4c27b7c + diff D2. Codex chạy collector trên máy Nam và đối chiếu hồ sơ. Tất cả ở trạng thái **Đã làm nhưng thiếu minh chứng** theo sổ nhóm.

| Mã | Kỳ vọng | Thực tế / tệp | Xác minh và phần chờ |
|---|---|---|---|
| AR-04/05 · KT1 | Giữ hai khoản của SV001 | 520.000 VND, baseline lượt 1 trong member-2-kt3.md | Nguyên walkthrough và xác minh |
| AR-05/07 · KT2 | Đủ 120 đầu vào và 17 dòng loại | 105 ứng viên Load, 103 inserted, 2 rejected, cùng baseline | Bảo rà transaction và xác minh KT2 |
| AR-10 · KT3 | Hai lần chạy đồng nhất theo khóa và tiền | Hai snapshot và bốn raw khớp, member-2-kt3-evidence.json | Nam nhận xét; Bảo gửi sáu tệp cho cặp riêng |
| AR-05 · KT4 | updated, conflict, stale, version_only | Đủ chuỗi sau KT3, tổng 16.312.345 sau KT4a; UUID từng ca trong member-2-mysql-20261205-145540.md | Nguyên kiểm UI và xác minh |
| AR-11 · D2-03 | Rollback và xử lý tranh chấp | B2 MySQL 1 passed; C2 machine_checks_passed=true; exit 1 khi in đường dẫn CP1252 sau lưu report.json | Bảo rà nghiệp vụ, Nguyên rà cảnh báo |

## OpenAPI và D2-05

| Endpoint | Điều kiện | HTTP thực tế | OpenAPI |
|---|---|---|---|
| POST runs | rảnh / thiếu upload / UUID sai / bận | 202/404/422/409 | 202,422 |
| POST uploads/students | hợp lệ / quá cỡ / thiếu cột | 201/413/422 | 201,422 |
| GET sources/payments | thiếu bảng nguồn | 503 | 200 |
| GET listing hoặc download artifacts | tệp chưa sẵn sàng | 409 | 200,422 |

Đề xuất khai báo các response lỗi đã đo. Nam quyết định cùng Bảo cho nguồn/upload và Nguyên cho Results. Lệnh tái lập và môi trường ở báo cáo MySQL trong ZIP nền.

D2-05 dùng [bản thảo Member 2](member-2.md). Khi trình bày ví dụ, phân biệt Transform giữ SV002 dòng 3 và loại dòng 53 sau chuẩn hóa với Load loại PAY040/PAY049 do FK. Các số đo mới trong đoạn cho Chat 02 gắn với hai UUID ở [báo cáo KT3](member-2-kt3.md). Bảng so sánh hiện có đủ nguồn CSV/MySQL, khả năng kiểm thử, triển khai, vận hành và chi phí: Python kiểm quy tắc qua pytest, Apache Hop so với golden dataset tại chỗ, AWS Glue hỗ trợ JDBC/S3 và kiểm mã job trong môi trường local. Chi phí và hiệu năng Hop/Glue là so sánh theo tài liệu chính thức, chưa benchmark.

**D2-05: Nam đã duyệt phần lý thuyết ETL và bảng so sánh Python, Apache Hop, AWS Glue để đưa vào báo cáo chung.**

## D2-06 · Danh mục

| Nhóm | Đầu vào | Đầu ra còn chờ |
|---|---|---|
| Báo cáo | docs/reports/member-{1,2,3}.md, báo cáo KT3, phiếu này | Nam hợp nhất báo cáo |
| Mã/config/dữ liệu | Checkout và patch ZIP nền, app/, migrations/, compose*.yaml, data/, sql/ | Nam chốt phiên bản nộp |
| Cài và chạy lại | README.md, CONTRIBUTING.md, docs/handoff.md | Biên bản dựng trên máy khác |
| Kiểm thử và nhận xét | ZIP nền, JSON KT3, docs/evidence-register.md | Chữ ký/nhận xét đúng người, walkthrough và diễn tập nhóm |
