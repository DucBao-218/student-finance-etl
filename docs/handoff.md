# Ghi chú bàn giao nền dự án cho nhóm trưởng

Ngày rà soát: **01/12/2026**. Bản giao dùng để cả nhóm tiếp tục phát triển và nghiệm thu bài tập; không phải xác nhận sản phẩm nộp cuối đã hoàn tất.

Cập nhật phân công **04/12/2026**: **Nguyễn Hoài Nam — B24DCCC211**, nhóm trưởng, nhận **Người 2**; **Lâm Đức Bảo — B24DCCC033** nhận **Người 1**; **Dương Văn Nguyên — B24DCCC219** nhận **Người 3**. Nhóm trưởng phụ trách Transform, điều phối/backend, tích hợp và tổng hợp/chốt bản bàn giao. Kết quả kiểm tra bên dưới vẫn giữ đúng mốc chạy cũ.

**Bổ sung bàn giao Member 1 ngày 04/12/2026:** đã có [báo cáo/ERD](reports/member-1.md), [minh chứng HTTP/MySQL](reports/member-1-evidence.json), manifest 120 dòng và kiểm thử bổ sung trên nhánh Bảo. Các kết quả cũ trong bảng dưới được giữ làm lịch sử; kết quả mới nhất là 30 bài cục bộ và 43 bài trong bộ MySQL đạt (mỗi bộ 1 skipped), xem verification.md. Nam/Nguyên kiểm tra chéo trước khi chốt nhận.

## Phạm vi bản giao

- Luồng thật: CSV sinh viên + MySQL nguồn → Python ETL → MySQL đích, thao tác qua web/API.
- Có cấu hình môi trường/lockfile, Docker, migration, contract, lịch sử, kết quả từng bước và nhật ký loại.
- Có 60 dòng CSV + 60 giao dịch giả lập, đáp án độc lập và bộ kiểm thử.
- Kế hoạch đã kết hợp kiểm tra chéo/bàn giao của nhóm trưởng, có ba phiếu vai trò và bốn ca KT1–KT4 theo chính sách hiện tại.

Không chuyển đích sang SQLite hoặc áp quy tắc ngày/cập nhật khác từ bản đề xuất cũ. Muốn đổi thiết kế thì ghi quyết định và cập nhật các phần bị ảnh hưởng.

## Kết quả và giới hạn kiểm tra

| Kiểm tra | Kết quả đã ghi nhận |
|---|---|
| Cục bộ Windows/Python 3.13 ngày 01/12 | 21 bài đạt, 1 bỏ qua; compile Python và cú pháp JavaScript đạt |
| Cấu hình Compose demo/test | Hợp lệ |
| MySQL biệt lập gần nhất ngày 30/11 | Bộ gồm SQLite + MySQL: 31 bài đạt, 1 bỏ qua |
| Chạy lại MySQL ngày 01/12 | Không chạy được vì Docker Engine không hoạt động; cần chạy lại trên máy nhận |
| Trình duyệt, máy khác, hồ sơ KT1–KT4 | Còn cần nhóm thực hiện/thu và xác minh minh chứng |

Chi tiết và lệnh tái tạo trong [verification.md](verification.md) và [README gốc](../README.md). Một cảnh báo deprecation của thư viện TestClient còn tồn tại nhưng không làm các bài kiểm thử cục bộ thất bại.

## Chốt nội dung gửi

Repository đã có nhánh `main` và remote `origin`; người giao/nhóm trưởng xác nhận URL và quyền truy cập. Đợt rà soát chỉ đọc trạng thái Git, không commit/push.

1. Xem `git status` và diff để bảo đảm các cập nhật cuối của README/tài liệu có trong bản muốn giao.
2. Nếu giao qua Git, người giao commit và cập nhật remote theo quy trình nhóm trước khi gửi link. Người nhận clone/pull không nhận các tệp chỉ được sửa cục bộ.
3. Nếu giao thư mục nén, giữ đầy đủ tệp nguồn và tệp ẩn cấu hình cần thiết; không sao chép nguyên các dữ liệu sinh ra.
4. Ghi commit/bản giao và ngày nhận trong biên bản nhóm sau khi chốt; không tự ghi trước mã commit chưa tồn tại.

| Cần có | Ví dụ |
|---|---|
| Mã nguồn và migration | app/, scripts/, migrations/, alembic.ini |
| Môi trường và cấu hình | pyproject.toml, uv.lock, .python-version, Dockerfile, compose*.yaml, .env.example |
| Quy ước/kiểm tra | .gitignore, .gitattributes, .editorconfig, .dockerignore, .github/, tests/ |
| Dữ liệu tái tạo | sql/, data/samples/, data/expected/ |
| Tài liệu | README.md, CONTRIBUTING.md, toàn bộ docs/ gồm assignment.pdf |
| Thư mục sinh kết quả rỗng | storage/, artifacts/, evidence/ với .gitkeep nếu có |

Không gửi `.env` có cấu hình riêng, `.venv`, cache Python, egg-info, database/volume, upload và kết quả chạy không được chọn làm minh chứng. Tệp test-results/evidence cần chia sẻ được chọn riêng, gắn đúng mốc chạy; Git hiện bỏ qua các tệp sinh ra này mặc định.

## Buổi làm việc đầu tiên sau nhận mã

1. Nguyễn Hoài Nam đọc [phiếu Người 2](tasks/member-2.md), [mục lục](README.md), [trạng thái](project-status.md) và [phân công](team-plan.md); cùng Bảo/Nguyên đối chiếu danh sách đã chốt, thống nhất hạn nộp, mốc ghép mã và cách xác minh.
2. Mỗi người dựng demo theo README, hiểu dataset/quy tắc và chạy kiểm tra nền. Bật Docker trước khi kiểm thử MySQL.
3. Rà các việc đã có trước khi sửa; mỗi người nhận mã việc trong [phiếu vai trò](README.md#phiếu-công-việc), giữ contract chung và kiểm tra chéo.
4. Thực hiện KT1/KT2 rồi xác minh KT3 giữ nguyên nguồn/đích; chỉ sau đó tạo biến thể KT4. Ghi [sổ minh chứng](evidence-register.md), không coi việc nhận mã là nghiệm thu xong.
5. Hoàn thiện giao diện trước/sau, báo cáo/so sánh giải pháp, thử máy khác và diễn tập theo checklist đề.

Các mục chưa điền lịch và chưa có minh chứng là công việc nhóm cần bắt đầu; không phải yêu cầu tạo lại toàn bộ nền đã có. Tên, mã sinh viên và ba vai trò đã được xác nhận.
