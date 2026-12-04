# Kiểm tra nền dùng chung

## Rà soát Member 3 ngày 05/12/2026

Đã rà soát giao diện và contract xuyên suốt `app/static/`, `app/templates/`, `app/api/`, `app/etl/` và mô hình DB. Đã chỉnh ghép bằng chứng trong UI để tránh quét lặp theo từng bản ghi, hiển thị tổng tiền với độ chính xác thập phân của API, và giới hạn chiều cao cả bảng actions/rejections. Results API từ chối liệt kê/tải artifacts bằng HTTP 409 khi run chưa completed hoặc chưa đủ tập tệp bắt buộc; test API kiểm tra cả endpoint và collector Member 1 được bổ sung. Rà soát phát hiện script nghiệm thu MySQL của Member 1 chưa tương thích 409 ở các ca lỗi; script đã được cập nhật để lưu trạng thái artifact bị chặn và tiếp tục thu nhật ký DB.

Kiểm tra cục bộ bằng `.venv\Scripts\python.exe -m scripts.check` đạt **32 passed, 1 skipped** trên Python 3.13.12; skip là ca concurrency chạy trên SQLite. Bộ Compose biệt lập với MySQL 8.4.13 đạt **47 passed, 1 skipped**; biến thể concurrency MySQL đã chạy và pass. Chạy riêng `test_mysql_simultaneous_requests_only_create_one_run` với biến thể SQLite bị loại cho kết quả **1 passed, 47 deselected, 0 skipped**. Có một cảnh báo Starlette/httpx deprecation. `node --check app/static/app.js`, parse HTML template và `git diff --check` đạt. Interpreter hệ thống là Python 3.14 và không có dependency dự án; kiểm tra cục bộ dùng virtualenv theo phiên bản dự án. Stack MySQL test đã được dọn. Walkthrough trình duyệt đầy đủ, nghiệm thu acceptance Member 1 trên sandbox đánh dấu riêng và xác minh độc lập của thành viên vẫn còn chờ.

Lệnh MySQL đã chạy:

```powershell
docker compose -p etl-codex-mysql-verify -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests
docker compose -p etl-codex-mysql-verify -f compose.test.yaml run --rm tests python -m pytest -q -k "mysql_simultaneous_requests_only_create_one_run and not sqlite"
docker compose -p etl-codex-mysql-verify -f compose.test.yaml down --volumes
```

Thực hiện gần nhất: **04/12/2026**, phần kỹ thuật Member 1 trên nhánh `B24DCCC033-Bao`. Các lượt 30/11 và 01/12 được giữ trong mục lịch sử bên dưới.

## Kết quả Member 1 ngày 04/12/2026

| Kiểm tra | Kết quả |
|---|---|
| scripts.check cục bộ | 30 passed, 1 skipped; compile Python và cú pháp JavaScript đạt |
| Bộ gồm SQLite + MySQL biệt lập | 43 passed, 1 skipped; JUnit ở test-results/pytest.xml |
| HTTP thật + MySQL 8.4.13 | D1-01, KT1/KT2, KT3, KT4a/b/c/d, rollback, lỗi đọc bảng nguồn và 409 cạnh tranh đều đạt kiểm tra máy |
| Rerun CLI độc lập | Đạt; có per_student trước/sau, FK và so toàn bộ bản ghi theo khóa; tổng hai lượt 16.312.345 ở trạng thái sau KT4 |
| Nguồn chỉ đọc | UPDATE WHERE 1=0 bằng etl_reader bị MySQL từ chối; ETL không sửa nguồn |
| Lỗi mất kết nối nguồn | Test MySQL kết nối cổng không có server: failed ở Extract, dữ liệu đích cũ không đổi |
| Kiểm tra chéo Nam/Nguyên | Chờ xác minh; không điền xác nhận thay thành viên |
| Trình duyệt và cài máy khác | Chưa thực hiện trong phần Member 1 |

[Báo cáo](reports/member-1.md), [JSON minh chứng](reports/member-1-evidence.json), [schema/môi trường](reports/member-1-environment.json), [rerun](reports/member-1-rerun.json). Thực thi là tự động qua HTTP/MySQL thật; không ghi là ba thành viên đã cùng thao tác. Các con số 30/43 là hai bộ khác nhau, không cộng lại; ca cạnh tranh chỉ skipped ở SQLite.

Stack `etl-member1-bao` dùng compose.member1.yaml, cổng 18033/33033, volume riêng; demo nhóm được giữ nguyên. Lỗi đọc bảng nguồn qua HTTP được tạo bằng tạm đổi tên bảng, khác với ca cổng mất kết nối ở pytest. Lỗi rollback được tạo bằng trigger MySQL, không thêm endpoint lỗi vào sản phẩm.

Lệnh mới đã chạy:

```text
python -m scripts.check --junitxml=test-results/member1-local.xml
docker compose -p etl-member1-bao -f compose.member1.yaml up --build -d
python -m scripts.member1_acceptance
python -m scripts.verify_rerun --base-url http://127.0.0.1:18033
docker compose -p etl-member1-tests -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests
```

Raw và kết quả từng lượt ở evidence/member-1/20261204T025427Z-e5eaf8fa; JSON tuyển chọn trong docs/reports đủ để bắt đầu rà soát qua Git. Cảnh báo deprecation TestClient/httpx còn tồn tại, tests vẫn đạt. Nhận xét người kiểm tra và trình duyệt vẫn ghi riêng trong evidence-register.md.

## Sửa lỗi quyền thư mục pytest ngày 04/12/2026

Log người dùng gửi có 17 tests đạt và 14 lỗi thiết lập fixture do Windows từ chối truy cập `pytest-of-baoan` trong Temp; pytest cũng không ghi được cache cũ. Các lỗi thiết lập này xảy ra trước phần kiểm tra ETL của những bài bị ảnh hưởng.

`scripts.check` hiện tạo temp/cache riêng tại `test-results/check-*` cho từng lượt, không sửa quyền hoặc xóa thư mục cũ. Thư mục này được Git/Docker ignore; CI chỉ tải lên báo cáo XML.

- Chạy lại `python -m scripts.check --junitxml=test-results/check-permissions.xml`: 30 passed, 1 skipped.
- Chạy cùng lệnh với `PYTEST_DEBUG_TEMPROOT` trỏ đến đường dẫn không tồn tại: 30 passed, 1 skipped; xác nhận không phụ thuộc temp mặc định. Báo cáo ở `test-results/check-temp-isolation.xml`.
- Kiểm tra compile Python và cú pháp JavaScript đạt. Cảnh báo TestClient/httpx vẫn còn; ca SQLite kiểm tra khóa MySQL vẫn được bỏ qua theo thiết kế.

Đợt sửa này không chạy lại bộ Docker/MySQL hoặc thay đổi dữ liệu demo; các minh chứng MySQL phía trên thuộc lượt Member 1 đã ghi nhận.

## Lịch sử rà soát nền ngày 01/12/2026

Kiểm tra cục bộ và cấu hình được chạy lại ngày 01/12; kết quả MySQL của bảng lịch sử này thuộc 30/11. Không dùng các số dưới đây thay cho kết quả mới ở đầu tài liệu.

| Kiểm tra | Kết quả |
|---|---|
| scripts.check trên Windows/Python 3.13 | 01/12: 21 tests đạt, 1 skipped; SQLite cho tích hợp cục bộ |
| Bộ Docker test với SQLite + MySQL 8.4 biệt lập | 30/11: 31 tests đạt, 1 skipped; có bài đồng thời trên MySQL |
| Python compileall cho app/scripts | Đạt |
| node --check app/static/app.js | Đạt |
| docker compose config --quiet | Đạt |
| Migration trên MySQL | Đạt ngày 30/11: khởi tạo, chạy lại, nhận diện schema cũ khớp và giữ dữ liệu |
| ETL/API trên MySQL | Đạt ngày 30/11: baseline, chạy lặp, cập nhật/cũ hơn, rollback, lịch sử và artifacts qua TestClient |
| Khóa đồng thời trên MySQL | Đạt ngày 30/11: hai luồng gọi create_run, chỉ một tạo được lượt |
| Thử chạy lại bộ MySQL ngày 01/12 | Chưa chạy được: Docker Engine không hoạt động; lỗi kết nối pipe dockerDesktopLinuxEngine trước khi dựng stack |
| Demo HTTP trực tiếp/trình duyệt trong đợt rà soát bàn giao | Chưa thực hiện; không khởi động lại hay thay image demo |
| Kiểm tra trực quan bằng trình duyệt | Chưa thực hiện; template/static đã kiểm tra qua HTTP TestClient |

Các con số 21 và 31 là hai bộ chạy khác nhau, không cộng lại thành số ca độc lập. Một bài bị bỏ qua là biến thể SQLite của kiểm tra SELECT FOR UPDATE; biến thể MySQL của bài đó đã đạt.

Có một cảnh báo deprecation từ Starlette TestClient về httpx; hiện không làm test thất bại. Workflow GitHub đã tạo nhưng chưa được thực thi trên GitHub.

Lệnh kiểm tra đã dùng:

```text
python -m scripts.check --junitxml=test-results/local.xml
docker compose config --quiet
docker compose -p etl-shared-check -f compose.test.yaml config --quiet
docker compose -p etl-shared-check -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests
```

JUnit nằm ở `test-results/local.xml` và `test-results/pytest.xml` (tệp sinh ra, không commit mặc định). Stack kiểm thử không công bố cổng và không dùng volume/upload/artifacts demo. Dữ liệu demo đang tồn tại được giữ nguyên.

Lượt thử MySQL 01/12 dùng project `etl-handoff-check`, dừng ngay ở lỗi kết nối Docker Engine, không tạo được container hoặc báo cáo mới. Không thay kết quả JUnit MySQL cũ bằng một kết quả thành công giả định. Cần bật Docker Desktop/Engine rồi chạy lại theo README trên máy nhận.

## Đối chiếu tài liệu và gói bàn giao

- Đã đọc/đối chiếu README, CONTRIBUTING, tài liệu thiết kế/quy tắc/API, phân công, ba phiếu công việc, KT1–KT4 và sổ minh chứng với mã hiện tại.
- Đã rà liên kết Markdown/anchor, số liệu mẫu, tệp bắt buộc và danh sách tệp Git theo dõi. Chưa có .env thật, .venv, upload, artifacts hay test-results trong danh sách Git theo dõi.
- Git đã có main và origin; quyền truy cập của thành viên chưa được thử. Các sửa đổi cuối cần được người giao commit/đưa vào bản gửi; đợt rà soát không tự commit/push.
- Đã sửa thứ tự mốc B/C trong team-plan để hoàn tất KT3 trước thay đổi nguồn cho KT4. Phân công Người 1/2/3 và các mặc định nghiệp vụ giữ nguyên.
- Sổ KT1–KT4 vẫn chờ người thực hiện/xác minh; kết quả test nền không được ghi thay cho hồ sơ nhóm. Chưa có báo cáo nghiệm thu KT trong thư mục evidence (ngoài .gitkeep).

Kết quả xác nhận nền Python/API/MySQL, chưa phải nghiệm thu toàn bộ bài tập. Cả nhóm thực hiện test-plan.md, thử trình duyệt/máy khác và chọn evidence cần nộp.
