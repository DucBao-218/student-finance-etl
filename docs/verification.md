# Kiểm tra nền dùng chung

## Kết quả mới nhất — hoàn thiện tích hợp 05/12/2026

Sau nhận Member 2 tới 209fc69 và hoàn thiện working tree: **42 passed/1 skipped** cục bộ, **60 passed/1 skipped** bộ SQLite/MySQL, exit 0. Full acceptance mới **11/11**; Edge **8 nhóm fixture + 9 nhóm MySQL** đạt, gồm hai tab/409, lỗi disk sau commit, source failure/recovery, chuyển lượt/download và 390/768/1440 px. Đã đọc lại raw/manifest/snapshot bằng stdlib không gọi ETL/reconcile. OpenAPI đã sửa để khai báo lỗi thực tế.

Nguồn hiện hành: [nghiệm thu kỹ thuật](technical-acceptance.md), [sổ ca](evidence-register.md), [index/JUnit/ZIP/ảnh](evidence/integration-20261205/index.json). Codex thực thi ba góc nhìn theo ủy quyền, không ghi thành ba chữ ký. Build sạch container trên cùng host không phải máy vật lý thứ hai. Còn cảnh báo Starlette/httpx và JUnit record_property/xunit2, tests vẫn đạt. Báo cáo cuối hoãn đến khi chốt.

**Các mục tiếp theo là lịch sử**, gồm các số 30/43, 32/47 và các câu chờ full acceptance/browser/Member 2; không phải trạng thái bản hiện tại.

Mốc cập nhật hồ sơ: **05/12/2026**. Kết quả của từng đợt và máy thực hiện được giữ riêng; không dùng các mục lịch sử bên dưới làm kết quả mới nhất.

## Nâng cấp trải nghiệm web ngày 05/12/2026

Theo yêu cầu người dùng, đã nâng cấp HTML/CSS/JavaScript trên nhánh Bảo: ba khu vực điều hướng, kéo thả CSV, khóa lượt chạy khi chọn tệp mới chưa được kiểm tra, lọc lịch sử đã tải, trạng thái dạng nhãn, lỗi kèm bước dừng, các thẻ kết quả và đối chiếu theo trường. JSON/artifacts vẫn được giữ. Lucide 0.468.0 gồm 28 biểu tượng SVG và giấy phép được lưu cục bộ; package-data đã thêm SVG/giấy phép, không thêm dependency Python hoặc đổi lockfile. Backend ETL, schema và contract API giữ nguyên.

Kết quả mới của đợt này:

- `scripts.check --junitxml=test-results/ui-redesign-local.xml`: **32 passed, 1 skipped**; compile Python/cú pháp JavaScript đạt.
- `docker compose -p etl-ui-check -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests`: **47 passed, 1 skipped**, exit code 0. Đợt này Docker Engine đã hoạt động; kết quả MySQL trên máy Bảo không còn chỉ dựa vào hồ sơ Nguyên. JUnit được chọn lưu tại `test-results/ui-redesign-mysql.xml`.
- Edge headless/Playwright: 22 mục kiểm tra trên app/API/ETL thật với SQLite cô lập; gồm trạng thái rỗng, CSV sai/đúng, chuẩn hóa và hai lượt chạy, 17 rejections, 105 actions, 8 artifacts, tải snapshot, đổi lượt/refresh, bàn phím ở thẻ kết quả và lỗi bảng nguồn thật trong database tạm. Không có page error JavaScript hoặc request mạng bên ngoài. Kiểm tra không tràn toàn trang ở 390/768 px và desktop; ảnh đã được xem để chỉnh bố cục.
- Build lại sandbox MySQL `etl-member1-bao-20261204-103130`, web 18033. Edge thực hiện upload CSV, đọc 60 thanh toán và chạy hai lượt `e9465ea6-eef7-44e8-9b0a-a45206bc8c68` → `885ac0d4-b0e5-4714-b8a4-d26ec7e48637`. Không inserted/updated/version_only; tất cả trường sinh viên/thanh toán khớp snapshot trước deploy, giữ 49/54 và tổng **16.312.345 VND**. Đây là trạng thái sau KT4, không phải baseline mới.
- Trong browser MySQL, đã mở lại ca lỗi Load cũ và kiểm tra bước lỗi/artifacts bị chặn. Không tạo lỗi mới vào nguồn MySQL. Static SVG/giấy phép được phục vụ thành công từ image cài bằng wheel.

[Minh chứng tuyển chọn](reports/ui-refresh-evidence.json) lưu kết quả và hash mã. Báo cáo/ảnh gốc nằm ở `test-results/ui-browser-report.json`, `test-results/ui-mysql-browser-report.json`, `test-results/ui-mysql-*.png` (Git ignore). Đây là kiểm tra tự động bằng trình duyệt thật, chưa phải thao tác tay hoặc xác nhận độc lập của Nam/Nguyên/Bảo. Chưa chạy lại full collector Member 1 trên đích mới, chưa kiểm chứng đầy đủ hai tab chạy chồng nhau hoặc cảnh báo lỗi xuất tệp sau commit qua browser; các mục này còn chờ.

Tinh chỉnh tiếp theo theo phản hồi người dùng: màu chủ đạo xanh dương, chữ chính/phụ đậm hơn và tăng cỡ chữ bảng/tra cứu/đối chiếu. Edge kiểm tra chỉ đọc trên MySQL ở 1440/390 px cho ba khu vực: không tràn toàn trang, không có page error, các mẫu chữ thông thường đo được đạt mục tiêu 4,5:1 (nhỏ nhất quan sát 4,55:1; không tính disabled, không phải kiểm định accessibility đầy đủ). CSS đang phục vụ khớp SHA-256 nguồn; dữ liệu sinh viên/thanh toán khớp snapshot trước cập nhật. JSON minh chứng và ba ảnh tuyển chọn đã đổi sang bản màu mới. Các bộ nghiệp vụ 32/47 ở trên thuộc lần kiểm tra trước tinh chỉnh CSS, không được ghi thành một lần chạy tests hoặc ETL mới.

Kiểm tra hiển thị cuối còn xác nhận icon CSV/MySQL cùng màu/nền, hover CSV xanh nhạt và highlight giá trị chuẩn hóa bằng nền/vạch trái với chữ trung tính. Các thay đổi cuối gồm CSS và câu chú thích trong JavaScript; không đổi quy tắc chuẩn hóa hoặc ghi thêm ETL. Người dùng đã chốt phần hiển thị, chưa ký nhận thay Nam/Nguyên các ca tích hợp.

Các mục sau đây là lịch sử trước đợt nâng cấp UI; thông tin Docker chưa hoạt động thuộc các lần thử trước, không thay kết quả mới phía trên.

## Rà soát sau gộp vào nhánh Bảo ngày 05/12/2026

Phần mã Member 3 tại `c28f80f` đã được gộp fast-forward vào `B24DCCC033-Bao`; `main` vẫn ở `a066472` tại thời điểm rà soát. Kiểm tra cục bộ sau gộp bằng `python -m scripts.check --junitxml=test-results/bao-member3-local.xml` đạt **32 passed, 1 skipped**, Python compile và cú pháp JavaScript đạt.

Đã thực thi riêng logic JavaScript ghép bằng chứng với artifacts baseline thực tế của lượt `685f80b2-5067-4224-9f5d-3c35814aa602`: đủ 120 dòng, đúng PAY001/PAY051 của SV001 và 17 dòng loại. Kiểm tra nhánh xử lý failed xác nhận hiển thị lỗi/bước và không gọi artifacts bị chặn. Các kiểm tra logic dùng DOM tối giản, không thay thế walkthrough trình duyệt, kiểm tra responsive hoặc xác minh độc lập của thành viên.

Chưa chạy lại bộ MySQL trên máy Bảo sau gộp: Docker Engine không hoạt động, không tìm thấy pipe `dockerDesktopLinuxEngine`. Kết quả **47 passed, 1 skipped** ở mục Member 3 dưới đây là kết quả đã được ghi trong nhánh Nguyên, không phải một lần chạy MySQL mới trên máy Bảo. Full acceptance với API artifacts mới, ảnh trình duyệt và xác minh KT vẫn còn chờ. Đợt đồng bộ tài liệu bàn giao không sửa mã hoặc tạo thêm kết quả kiểm thử nghiệp vụ.

## Rà soát Member 3 ngày 05/12/2026

Đã rà soát giao diện và contract xuyên suốt `app/static/`, `app/templates/`, `app/api/`, `app/etl/` và mô hình DB. Đã chỉnh ghép bằng chứng trong UI để tránh quét lặp theo từng bản ghi, hiển thị tổng tiền với độ chính xác thập phân của API, và giới hạn chiều cao cả bảng actions/rejections. Results API từ chối liệt kê/tải artifacts bằng HTTP 409 khi run chưa completed hoặc chưa đủ tập tệp bắt buộc; test API kiểm tra cả endpoint và collector Member 1 được bổ sung. Rà soát phát hiện script nghiệm thu MySQL của Member 1 chưa tương thích 409 ở các ca lỗi; script đã được cập nhật để lưu trạng thái artifact bị chặn và tiếp tục thu nhật ký DB.

Kiểm tra cục bộ bằng `.venv\Scripts\python.exe -m scripts.check` đạt **32 passed, 1 skipped** trên Python 3.13.12; skip là ca concurrency chạy trên SQLite. Bộ Compose biệt lập với MySQL 8.4.13 đạt **47 passed, 1 skipped**; biến thể concurrency MySQL đã chạy và pass. Chạy riêng `test_mysql_simultaneous_requests_only_create_one_run` với biến thể SQLite bị loại cho kết quả **1 passed, 47 deselected, 0 skipped**. Có một cảnh báo Starlette/httpx deprecation. `node --check app/static/app.js`, parse HTML template và `git diff --check` đạt. Interpreter hệ thống là Python 3.14 và không có dependency dự án; kiểm tra cục bộ dùng virtualenv theo phiên bản dự án. Stack MySQL test đã được dọn. Walkthrough trình duyệt đầy đủ, nghiệm thu acceptance Member 1 trên sandbox đánh dấu riêng và xác minh độc lập của thành viên vẫn còn chờ.

Lệnh MySQL đã chạy:

```powershell
docker compose -p etl-codex-mysql-verify -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests
docker compose -p etl-codex-mysql-verify -f compose.test.yaml run --rm tests python -m pytest -q -k "mysql_simultaneous_requests_only_create_one_run and not sqlite"
docker compose -p etl-codex-mysql-verify -f compose.test.yaml down --volumes
```

Mốc lịch sử **04/12/2026**: phần kỹ thuật Member 1 trên nhánh `B24DCCC033-Bao`, trước thay đổi Results API của Member 3. Các lượt 30/11 và 01/12 cũng được giữ trong mục lịch sử bên dưới.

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
