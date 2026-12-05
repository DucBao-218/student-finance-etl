# Checklist đối chiếu đề và bàn giao

Nguồn: assignment.pdf trang 1 (chung), trang 2 (Chủ đề 02), trang 9 (đánh giá). Cập nhật 05/12/2026. **Ô đã đánh là có minh chứng kỹ thuật trong phạm vi kiểm tra**, không xác nhận cá nhân đã tự bảo vệ.

Codex kiểm tra theo ba vai trò theo ủy quyền mới. Xem [nghiệm thu kỹ thuật](technical-acceptance.md), [sổ ca](evidence-register.md), [index/gói raw](evidence/integration-20261205/index.json). Báo cáo cuối để sau khi nhóm chốt dự án.

| Đạt | Yêu cầu | Minh chứng / phần còn lại |
|---|---|---|
| ☑ | ETL, làm sạch, mapping, trùng và chất lượng | Rules/mapping + bản thảo Member 2 được Nam duyệt; còn đưa vào báo cáo cuối |
| ☑ | So sánh script/tại chỗ/cloud | Python/Hop/Glue có nguồn chính thức; Nam duyệt D2-05 trong member-2-chat02-update.md |
| ☑ | Hai nguồn khác định dạng, đọc thật | CSV 60 + MySQL 60; nguồn SELECT-only |
| ☑ | ETL Python, chuẩn hóa mã/ngày | Tests Transform, raw/clean và UI đúng từng run |
| ☑ | Sai/trùng, khóa và chính sách cập nhật | Manifest, PK/FK, chọn phiên bản, KT1/KT2/KT4 |
| ☑ | Nạp database tổng hợp | MySQL 49/54 và transaction/rollback thật |
| ☑ | Nhật ký bản ghi bị loại | 17 dòng baseline có raw/reason/source_row, khớp manifest/từng raw |
| ☑ | Lưu kết quả từng bước | 8 artifacts/lượt thành công trong ZIP; lỗi còn audit DB, chặn tệp thiếu |
| ☑ | Hai lượt không thêm trùng ngoài ý muốn | KT3 không reset; full records/phiên bản/FK/tiền từng sinh viên không đổi |
| ☑ | Trao đổi thật, không chỉ ảnh UI | Web/API/ETL/MySQL thật; 9 nhóm Edge MySQL và hai lượt bằng nút UI |
| ☑ | Ít nhất một lỗi/ngoại lệ được thử | Rollback, nguồn lỗi, tranh chấp, interrupted, lỗi disk sau commit |
| ☑ | Ít nhất 50 bản ghi có hợp lệ/sai/trùng | 120 bản ghi giả lập, example.test, không dùng dữ liệu cá nhân thật |
| ☐ | Báo cáo bài toán/kiến thức/kiến trúc/luồng | Có tư liệu/bản thảo; chưa viết/hợp nhất bản cuối theo yêu cầu mới |
| ☑ | Mã nguồn/cấu hình/dữ liệu | Repository, lock/migrations/dataset; commit và gói nộp cuối chờ chốt |
| ☑ | Hướng dẫn cài/chạy lại | README/technical-acceptance; build wheel/runtime Linux sạch trên cùng host đạt |
| ☑ | Bằng chứng kiểm thử và nhận xét | JUnit, ZIP raw, JSON kiểm riêng, ảnh và nhận xét ba góc nhìn bởi Codex |
| ☐ | Từng thành viên hiểu toàn demo | Nhóm tự luyện/vấn đáp; AI không xác nhận mức hiểu của người thật |

Web, Docker, migration/CI, 120 dòng, kiểm tra chéo và máy vật lý thứ hai là thiết kế/kế hoạch nhóm; không gán thành yêu cầu nguyên văn giảng viên. Cài sạch container đã có, chưa có bằng chứng máy vật lý khác. Đề cho phép AI hỗ trợ nhưng nhóm phải tự giải thích/điều chỉnh được.

KT1: liên kết/chuẩn hóa/bản sao. KT2: sai/trùng/đối đếm/raw loại. KT3: raw và toàn bộ đích qua hai lượt. KT4: updated/conflict/stale/version_only. Các ca này không thay báo cáo hoặc mức hiểu của thành viên. Kỳ vọng ở acceptance-cases.md; kết quả ở evidence-register.md.
