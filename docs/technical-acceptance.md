# Nghiệm thu kỹ thuật bản tích hợp · 05/12/2026

Bản tích hợp **đạt kiểm tra kỹ thuật trong phạm vi demo Chủ đề 02**: CSV + MySQL nguồn → Python → MySQL tổng hợp và web dùng kết quả thật. Đã đối chiếu assignment.pdf trang 1, 2, 9 và project-context.md. Đây là hồ sơ kiểm thử/tiến độ, chưa phải báo cáo học phần cuối; báo cáo sẽ viết sau khi nhóm chốt dự án.

Người dùng ủy quyền Codex hoàn thiện và kiểm tra theo ba vai trò. Codex là người thực thi của đợt này; không ghi thành chữ ký hoặc bằng chứng tự diễn tập của Nam/Bảo/Nguyên. Nền Git là `209fc69` cộng working tree; [index và hash](evidence/integration-20261205/index.json) xác định chính xác các tệp mã/bằng chứng. Chưa tự commit/push hoặc đổi main.

## Phần hoàn thiện

- Khai báo ErrorResponse và các lỗi HTTP thực tế trong OpenAPI; test đối chiếu phản hồi thật trên cả SQLite/MySQL. Giữ nguyên URL, response thành công, schema dữ liệu và quy tắc ETL.
- Thẻ tệp giải thích rõ khi backend đang xuất hoặc xuất lỗi sau commit; audit DB còn đọc được, dữ liệu đã nạp vẫn giữ, tệp thiếu vẫn bị chặn.
- Collector in đường dẫn tương đối để tránh lỗi CP1252 khi thư mục cha có tiếng Việt. Sandbox Compose cho đổi cổng/nơi lưu bằng MEMBER1_*; mặc định cũ giữ nguyên.
- Thêm script đối chiếu raw độc lập, quy trình browser tái chạy được và gói bằng chứng đi theo Git. Fixture chỉ dùng database tạm; không thêm điểm điều khiển lỗi vào API sản phẩm.

## Kiểm tra theo ba vai trò

| Góc nhìn | Kết quả kiểm tra chéo do Codex thực hiện |
|---|---|
| Member 2 → Member 1 | Đọc lại raw/manifest/snapshot bằng script không gọi ETL/reconcile: đủ 120 dòng, 17 dòng loại khớp dữ liệu gốc, 49/54 khóa duy nhất, FK/phiên bản và tiền từng sinh viên đúng; KT3/KT4 đúng chính sách |
| Member 1 → Member 3 | UI dùng dữ liệu đúng lượt; PAY001 nguồn 99.999 khác snapshot 12.345 trong conflict; đổi run/refresh không lẫn kết quả, tải JSON khớp, desktop/mobile hoạt động |
| Member 3 → Member 2 | HTTP/OpenAPI thống nhất; queued/running/completed/failed/interrupted và restart có test; hai tab bị chặn/409; warning sau commit giữ DB/audit và giải thích artifacts thiếu |

Đây là ba góc nhìn do cùng một AI thực hiện. Sự độc lập của `scripts.review_evidence` là độc lập cách tính và đọc lại đầu vào, không phải ba người xác minh độc lập. Xác nhận KT3 trước đó của Nam trên máy Nam vẫn được giữ nguyên trong hồ sơ lịch sử.

## Kết quả thực chạy

| Bộ kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| scripts.check | 42 passed, 1 skipped; compile Python/JS đạt | [local.xml](evidence/integration-20261205/local.xml) |
| SQLite + MySQL 8.4.13, Compose riêng | 60 passed, 1 skipped, exit 0 | [mysql.xml](evidence/integration-20261205/mysql.xml) |
| HTTP/MySQL mới, đích ban đầu rỗng | 11/11 ca đạt | [collector.zip](evidence/integration-20261205/collector.zip) |
| Đọc lại ZIP và đáp án bằng stdlib | Raw loại, đối đếm, FK, full snapshot, tiền 49 nhóm, hash KT3 và chuỗi KT4 đúng | [independent-review.json](evidence/integration-20261205/independent-review.json) |
| Edge + fixture app/API/ETL/SQLite thật | 8 nhóm đạt: upload, baseline/rerun, đổi lượt/download/bàn phím, hai tab, lỗi disk sau commit, lỗi nguồn/recovery, responsive | [browser-fixture.json](evidence/integration-20261205/browser-fixture.json) |
| Edge + MySQL/runtime wheel thật | 9 nhóm đạt: KT1–KT4 đúng run, hai ca failed, hai lượt UI nữa giữ nguyên dữ liệu, mobile | [browser-mysql.json](evidence/integration-20261205/browser-mysql.json) |

42/60 là hai bộ, không cộng thành số ca độc lập. Ca skipped là biến thể SQLite của test concurrency; biến thể MySQL đã pass. Còn cảnh báo Starlette/httpx và record_property/xunit2, không có test failure; chưa đổi dependency chỉ để ẩn cảnh báo.

Collector chạy với backend/OpenAPI cuối. Sau đó có thêm câu giải thích UI; browser và bộ MySQL cuối đã chạy lại trên bản có câu mới. Build wheel/runtime Linux sạch đạt trên cùng host; không ghi thành máy vật lý thứ hai. Lỗi disk qua browser dùng SQLite tạm, cùng tình huống API được kiểm cả MySQL.

## Ca và dữ liệu chuẩn

Baseline: sinh viên 60 = 49 clean + 11 loại; thanh toán 60 = 56 clean + 4 loại Transform. Load 105 = 103 giữ/nạp + 2 loại FK. Đích 49/54, 17 dòng loại, tổng 16.310.000 VND; SV001 có PAY001/PAY051 và tổng 520.000 VND.

KT3: `750a6ade-906b-4752-8c5b-243273682142` → `f075ba64-43d4-4272-a9b5-a6baff7f2066`, không reset. Lượt hai 103 unchanged + 2 rejected; raw/snapshot khớp từng byte và từng khóa. KT4 sau đó nâng tổng lên 16.312.345 VND. [Sổ minh chứng](evidence-register.md) ghi đủ UUID từng biến thể, lỗi và nhận xét.

ZIP gồm report/environment, cases, CSV biến thể, raw/clean/rejected/actions/snapshot/API từng run. Không chứa .env hay volume database. Ảnh tuyển chọn: [baseline](evidence/integration-20261205/mysql-baseline.png), [conflict](evidence/integration-20261205/mysql-conflict.png), [mobile](evidence/integration-20261205/mysql-mobile.png), [warning sau commit](evidence/integration-20261205/export-warning.png), [lỗi nguồn](evidence/integration-20261205/source-error.png).

Các trường `independent_review`/`visual_browser_review` còn pending trong report collector gốc là chỗ dành cho ký nhận cá nhân lúc thu dữ liệu; không sửa tệp gốc thành được người thật ký. Kết quả kiểm tra kỹ thuật theo ủy quyền ở JSON browser, independent-review và sổ minh chứng mới.

## Kiểm lại gói bằng chứng, không cần Docker

~~~powershell
.\.venv\Scripts\python.exe -m scripts.review_evidence --archive docs/evidence/integration-20261205/collector.zip --output test-results/evidence-recheck.json
.\.venv\Scripts\python.exe -m scripts.member2_contract_probe
~~~

Không cần đường dẫn D: trên máy Nam. Script kiểm ZIP không kết nối database hoặc nhập mã ETL/reconcile.

## Tái chạy kiểm thử và full acceptance

~~~powershell
.\.venv\Scripts\python.exe -m scripts.check --junitxml=test-results/local.xml
docker compose -p etl-check -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests
docker compose -p etl-check -f compose.test.yaml down --volumes
~~~

Full acceptance cần **project/volume mới**, không reset hoặc seed lại demo:

~~~powershell
$reviewProject = 'etl-review-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
$env:MEMBER1_WEB_PORT = '18035'
$env:MEMBER1_MYSQL_PORT = '33035'
$env:MEMBER1_STORAGE_DIR = './evidence/' + $reviewProject + '/storage'
$env:MEMBER1_ARTIFACTS_DIR = './evidence/' + $reviewProject + '/artifacts'
docker compose -p $reviewProject -f compose.member1.yaml up --build -d
$env:MEMBER1_ADMIN_DATABASE_URL = 'mysql+pymysql://root:member1_demo_only@127.0.0.1:33035'
$env:MEMBER1_SOURCE_DATABASE_URL = 'mysql+pymysql://etl_reader:reader_demo@127.0.0.1:33035/finance_source'
$env:MEMBER1_TARGET_DATABASE_URL = 'mysql+pymysql://etl_writer:writer_demo@127.0.0.1:33035/integration_target'
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe -m scripts.member1_acceptance --base-url http://127.0.0.1:18035
~~~

Ghi thư mục collector vừa in vào `$collectorDir` để dùng cho browser/kiểm lại. Không chạy collector lần hai trên đích đã có dữ liệu. Cổng 18035/33035 đang được sandbox đợt này dùng: stop đúng project `etl-review-20261205-01` trước, hoặc chọn cổng khác và đổi đồng bộ các biến/URL. Tên project mới không tự giải quyết xung đột cổng. Dùng `docker compose -p $reviewProject -f compose.member1.yaml stop` sau khi thu xong để giữ volume; không tác động project demo.

Xóa các biến MEMBER1_* khỏi phiên PowerShell hoặc mở shell mới trước khi dùng lại sandbox mặc định 18033/33033.

## Kiểm thử trình duyệt

Windows cần Edge, Node.js và Playwright chỉ phục vụ kiểm thử, không phải dependency runtime/UI:

~~~powershell
npm.cmd install --prefix test-results/ui-tools --no-save --no-package-lock --ignore-scripts playwright@1.56.1
.\scripts\check_browser.ps1
# Tùy chọn: kiểm thêm MySQL sau full collector
.\scripts\check_browser.ps1 -MySqlEvidence $collectorDir -MySqlUrl http://127.0.0.1:18035
~~~

Script tự tạo/dừng fixture ở 18036. Chạy fixture và Edge cùng quyền Windows để tránh lỗi ACL giữa tài khoản sandbox/desktop. Có thể đổi `-Port`, `-Output`, `-PlaywrightModules`. Fixture không đọc .env; fault flags chỉ ở thư mục tạm. Kết quả mới ở test-results; thất bại trả mã khác 0. JSON browser ghi rõ backend/UUID và không giả làm kết quả MySQL.

## Phần chờ nhóm chốt

Không còn lỗi kỹ thuật cốt lõi được phát hiện chưa xử lý trong phạm vi đã kiểm tra. D2-06 còn chờ nhóm chọn phiên bản và hoàn thành báo cáo/bộ nộp; báo cáo hoãn theo yêu cầu. Mỗi thành viên vẫn tự chạy và luyện giải thích toàn luồng để bảo vệ. Các mục đăng nhập, scheduler, nhiều worker/cloud là mở rộng, không chặn chốt demo.
