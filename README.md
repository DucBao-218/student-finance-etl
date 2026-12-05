# Student Finance ETL

Nền dùng chung của dự án nhóm 3 người cho **Chủ đề 02 – Xây dựng quy trình ETL để đồng bộ và chuẩn hóa dữ liệu**.

Luồng dữ liệu: **CSV sinh viên + MySQL thanh toán → Python ETL → MySQL tổng hợp → giao diện web**.
Toàn bộ dữ liệu mẫu là giả lập; các thao tác trên web gọi API và pipeline thật.

**Thành viên mới bắt đầu tại [docs/README.md](docs/README.md)** để biết thứ tự đọc, trạng thái đã có và phiếu công việc riêng. Quy trình phối hợp: [CONTRIBUTING.md](CONTRIBUTING.md).
Nhóm trưởng nhận mã xem [ghi chú bàn giao](docs/handoff.md) để biết phạm vi bản giao, kết quả kiểm tra và việc cần làm trong buổi đầu.

## Tiến độ hiện tại

Cập nhật: **05/12/2026**, sau khi gộp phần Member 3 và nâng cấp trải nghiệm web trên nhánh riêng `B24DCCC033-Bao` để chuẩn bị bàn giao Người 2. Bản nâng cấp giao diện và tài liệu chưa commit/push tại thời điểm ghi nhận. Cách nhận đúng bản tích hợp ở [ghi chú bàn giao](docs/handoff.md); không mặc định `main` đã có các thay đổi này. Trạng thái triển khai, kiểm thử và xác minh độc lập được ghi riêng.

| Phần việc | Trạng thái ghi nhận |
|---|---|
| Nền dùng chung và luồng web → API → ETL → MySQL | Đã có mã thực thi, dữ liệu mẫu, migration và lưu kết quả từng bước |
| Kiểm tra cục bộ ngày 05/12/2026 | Bản tích hợp Member 1 + 3: 32 bài đạt, 1 bỏ qua; Python và cú pháp JavaScript đạt |
| Kiểm tra MySQL ngày 05/12/2026 | Đã chạy lại sau nâng cấp UI trên máy Bảo: bộ gồm SQLite + MySQL biệt lập đạt 47 bài, 1 bỏ qua. Edge tự động chạy hai lượt ETL trên sandbox MySQL hiện có; toàn bộ dữ liệu nghiệp vụ giữ nguyên. Chi tiết trong [verification](docs/verification.md) |
| Kế hoạch kết hợp với nhóm trưởng | Đã cập nhật phân công, kiểm tra chéo, bàn giao và KT1–KT4 ngày 01/12/2026 |
| Phần kỹ thuật Member 1 | Có sandbox, đối soát từng sinh viên, đáp án từng dòng, ERD/báo cáo và [minh chứng HTTP/MySQL](docs/reports/member-1.md) |
| Phần triển khai Member 3 và nâng cấp UI | Ba khu vực làm việc, kéo thả CSV, lọc lịch sử, đối chiếu trường dữ liệu và các thẻ nhật ký/tệp; biểu tượng Lucide cục bộ. Có kiểm tra Edge tự động desktop/mobile; [báo cáo D3](docs/reports/member-3.md) vẫn chờ nghiệm thu và xác minh độc lập |
| Người 2 nhận tích hợp | Nam tiếp tục D2-01…D2-06, rà contract artifacts/collector, tổ chức kiểm tra chéo và tổng hợp báo cáo; Người 1/3 vẫn phụ trách sửa lỗi và minh chứng phần mình |
| Hồ sơ nghiệm thu KT1–KT4 của nhóm | Đã có kết quả tự động qua HTTP/MySQL trong phần Member 1; [sổ minh chứng](docs/evidence-register.md) còn chờ Nam/Nguyên xác minh và thao tác trình duyệt |
| Trình duyệt, cài trên máy khác, báo cáo và bảo vệ | Còn cần hoàn thiện/thu minh chứng theo [trạng thái dự án](docs/project-status.md) |
| Người nhận việc, hạn nộp và mốc ghép mã | Đã gán đủ ba thành viên: Lâm Đức Bảo (Người 1), Nguyễn Hoài Nam — nhóm trưởng (Người 2), Dương Văn Nguyên (Người 3); hạn nộp và mốc ghép mã còn chờ trong [kế hoạch nhóm](docs/team-plan.md) |

Hai số 32 và 47 thuộc hai bộ chạy, không cộng thành số ca độc lập. Các kết quả 30/43 ngày 04/12 được giữ làm lịch sử trong verification và báo cáo Member 1. Bài bị bỏ qua là biến thể SQLite của ca khóa đồng thời. Các ca HTTP/MySQL của Member 1 không cộng vào số bài pytest; kết quả cũ chưa chứng minh full acceptance đã chạy lại với Results API mới.

## Chức năng đã có

- FastAPI, giao diện tiếng Việt, CSS/JavaScript cục bộ không cần CDN.
- Upload/kiểm tra cấu trúc CSV, xem trước MySQL nguồn, chạy ETL và xem dữ liệu đích.
- Chuẩn hóa, kiểm tra dữ liệu, chọn phiên bản, cách ly xung đột và chính sách cập nhật.
- Transaction cho Load, lịch sử DB và artifacts theo `run_id`, nhật ký dòng loại.
- Đối chiếu một bản ghi từ raw qua clean tới snapshot đích, kèm hành động nạp/lý do loại; dữ liệu lấy theo đúng lượt đang xem.
- Điều hướng ba khu vực, tìm/lọc các lượt đã tải, kéo thả CSV, thông báo bước lỗi và bảng đối chiếu theo trường. SVG Lucide 0.468.0 và giấy phép được lưu cục bộ; không cần CDN hoặc cài thêm thư viện Python để dùng giao diện.
- Khóa lượt chạy tại database; nhận diện lượt bị gián đoạn khi khởi động lại.
- 60 dòng sinh viên + 60 giao dịch, đáp án độc lập và kiểm thử tự động.
- Docker Compose, `uv.lock`, tài liệu thiết kế và phân công.
- Migration Alembic, contract ETL/API, tách router theo trách nhiệm và cấu hình kiểm thử/CI dùng chung.

Đây là nền chạy thật để nhóm tiếp tục rà soát và hoàn thiện. Thao tác ETL đọc CSV/MySQL, ghi MySQL đích và lưu lịch sử; phần giả lập là dữ liệu thử. Báo cáo học phần, minh chứng demo, kiểm tra trình duyệt và cài trên máy khác vẫn cần đầu ra riêng theo kế hoạch.

## Việc tiếp theo của nhóm

1. Cả ba đối chiếu tên/vai trò đã chốt và thống nhất lịch trong [team-plan](docs/team-plan.md). Mỗi người đọc [phiếu công việc](docs/README.md#phiếu-công-việc), tự chạy demo và rà quy tắc dữ liệu.
2. Thực hiện/xác minh [KT1–KT4](docs/acceptance-cases.md): liên kết/trùng, dòng lỗi, chạy lại và cập nhật/xung đột. Hoàn tất hai lượt KT3 trước khi đổi nguồn cho KT4.
3. Ghi đúng người thực hiện, người xác minh, run_id, kết quả và nhận xét vào [sổ minh chứng](docs/evidence-register.md); không chỉ lưu ảnh thành công.
4. Nam nhận các báo cáo Member 1/3, rà D2 và contract tích hợp; Nguyên tiếp tục kiểm tra trình duyệt/đối chiếu, Bảo hỗ trợ MySQL và collector. Cả nhóm thử máy khác, hoàn thiện báo cáo/so sánh giải pháp và diễn tập theo [checklist đề](docs/requirements-checklist.md).

Kế hoạch vẫn theo **web + MySQL đích, dataset 60 + 60 dòng và chính sách updated_at**. Các điểm khác trong bản nhóm trưởng đã được ghi rõ ở team-plan, không tự chuyển thành thay đổi schema/quy tắc.

## Chạy bằng Docker (khuyến nghị)

Cài Docker Desktop và bật Linux containers/Engine. Chạy ở thư mục gốc:

```powershell
docker compose up --build -d
docker compose logs -f web
```

Mở **http://localhost:8000**. API: **http://localhost:8000/docs**.
Nếu web đã chạy bằng image cũ, cần build/khởi động lại web để dùng mã mới; mã không được bind mount vào container. Thực hiện khi không có ETL đang hoạt động. MySQL volume và kết quả đã lưu được giữ lại.

Nếu chỉ cập nhật mã web và các service đã có:

```powershell
docker compose up --build -d web
```

Các thay đổi chỉ trong tài liệu Markdown không cần build lại để đọc. Lệnh Docker ở đây là hướng dẫn, không phải xác nhận container trên máy đang dùng image mới nhất.

1. Vào **Đồng bộ dữ liệu**, chọn hoặc kéo thả `data/samples/students.csv`, bấm **Tải lên & kiểm tra**.
2. Xem nguồn MySQL rồi bấm **Chạy ETL**.
3. Vào **Lịch sử & đối soát**, chọn **Xem**; dùng các thẻ **Đối chiếu bản ghi**, **Bản ghi bị loại**, **Hành động nạp**, **Tệp kết quả**. JSON đầy đủ vẫn xem/tải được ở thẻ tệp; thống kê JSON nằm trong mục thu gọn.
4. Chạy lại cùng CSV, giữ nguyên database đích, đối chiếu hai lượt.

Theo cổng mặc định, MySQL được công bố ở `127.0.0.1:3307`; hai database là `finance_source` và `integration_target`. Có thể đổi MYSQL_PORT/WEB_PORT như ví dụ cuối tài liệu.
Thông tin đăng nhập trong Compose/.env.example chỉ dành cho môi trường demo cục bộ.
Tài khoản đọc nguồn chỉ có quyền SELECT; tài khoản đích có quyền trên database đích.
Các tệp `sql/001...003` chỉ chạy khi volume MySQL được khởi tạo lần đầu.

## Chạy Python cục bộ trên Windows

Cần Python 3.13, uv và một MySQL 8.4 có hai database đã khởi tạo. Có thể chỉ chạy MySQL bằng Compose:

Nếu trước đó chạy cả web bằng Docker, dừng service web khi không có ETL hoạt động trước khi mở web Python trên cùng cổng: `docker compose stop web`. Sau khi khởi động MySQL, đợi service healthy trước lệnh init_db.

```powershell
docker compose up -d mysql
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
uv sync --extra dev --locked
.venv\Scripts\python.exe -m scripts.init_db
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

`--reload` dùng khi phát triển; không sửa code giữa lúc ETL đang chạy.
Đoạn lệnh chỉ tạo `.env` khi chưa có. Các lần sau đối chiếu `.env.example` và thêm biến thiếu, không chép đè cấu hình đang dùng.
Nếu dùng MySQL tự cài, quản trị viên chạy lần lượt `sql/001_databases.sql`, `sql/002_source.sql`, `sql/003_seed.sql`, rồi chỉnh URL trong `.env` trước khi khởi tạo đích.

Web vẫn mở được khi database chưa sẵn sàng và sẽ hiển thị lỗi kết nối. Không có dữ liệu demo giả trong API để thay thế MySQL.

## Kiểm thử và minh chứng

```powershell
uv sync --extra dev --locked
.venv\Scripts\python.exe -m scripts.check --junitxml=test-results/local.xml
docker compose config --quiet
```

`scripts.check` tạo thư mục tạm và cache riêng cho từng lượt tại `test-results/check-*`, đã được Git ignore. Cách này tránh lỗi quyền Windows với thư mục Temp hoặc `.pytest_cache` cũ; không cần xóa/sửa quyền các thư mục đó. Thư mục của lượt chạy được giữ lại để tra lỗi khi cần.

Kiểm thử cục bộ mặc định dùng SQLite tạm; bài khóa đồng thời được bỏ qua trên SQLite. Để chạy bộ kiểm thử gồm MySQL thật, dùng môi trường riêng không công bố cổng và không dùng volume demo:

```powershell
docker compose -p etl-check -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests
docker compose -p etl-check -f compose.test.yaml down --volumes
```

JUnit được ghi ở `test-results/pytest.xml`. Chỉ dọn đúng project kiểm thử `etl-check`; không dùng lệnh xóa volume cho project demo. Workflow tương tự đã chuẩn bị ở `.github/workflows/checks.yml`; kết quả chạy CI GitHub chưa được ghi nhận trong hồ sơ hiện tại.

Script kiểm chứng dùng Python trên máy và thư viện dev (`httpx`), kể cả khi web/MySQL chạy bằng Docker. Chuẩn bị Python 3.13 + uv, rồi chạy ở thư mục gốc khi web + MySQL thật đang sẵn sàng:

```powershell
uv sync --extra dev --locked
.venv\Scripts\python.exe -m scripts.verify_rerun
```

Lệnh này upload bộ mẫu, chạy ETL hai lần, so sánh bản chụp nguồn, dữ liệu đích, khóa duy nhất và tổng tiền; lưu báo cáo tại `evidence/`. Lệnh không reset database.
Nó kiểm chứng tính ổn định trên đích hiện tại. Muốn đối chiếu số đếm baseline bên dưới, cần dùng đích mới, chưa có dữ liệu khác.

Khi thực hiện KT3, ghi đúng hai run_id do script tạo. Báo cáo đã có comparison và tổng/số giao dịch từng sinh viên (kể cả 0 giao dịch), kiểm tra khóa/FK và toàn bộ nội dung theo khóa. Ảnh web/xác minh độc lập vẫn bổ sung theo [hướng dẫn KT3](docs/acceptance-cases.md#kt3--chạy-lại-trên-cùng-nguồn-và-đích). Script chưa tự tạo hồ sơ đầy đủ cho KT1/KT2/KT4. Mẫu ghi nhận và trạng thái ở [evidence-register](docs/evidence-register.md).

### Sandbox và bàn giao của Member 1

Member 1 có môi trường riêng, không dùng database/volume demo: `compose.member1.yaml`, web `http://localhost:18033`, MySQL `127.0.0.1:33033`. Bộ thu minh chứng có lỗi MySQL chủ đích nên chỉ chấp nhận sandbox được đánh marker và đích nghiệp vụ ban đầu rỗng.

```powershell
docker compose -p etl-member1-bao -f compose.member1.yaml up --build -d
.venv\Scripts\python.exe -m scripts.member1_acceptance
```

Đã chạy thành công trong phiên Member 1; lần hoàn tất để lại trạng thái sau KT4, nên không chạy lại toàn bộ collector trên đích đã có dữ liệu. Cách tạo phiên mới và trạng thái phần còn chờ ở [báo cáo Member 1](docs/reports/member-1.md). JSON tuyển chọn trong docs/reports được gửi cùng mã; raw artifacts trong evidence vẫn là tệp sinh ra.

Trên bộ mẫu và đích ban đầu rỗng, đáp án thiết kế là:

| Chỉ số | Kỳ vọng |
|---|---:|
| Sinh viên đích | 49 |
| Giao dịch đích | 54 |
| Tổng thanh toán | 16.310.000 VND |
| Dòng loại trong một lượt | 17 |
| Lần 1 | 103 thực thể được thêm; 2 ứng viên Load bị loại |
| Lần 2 | 103 thực thể giữ nguyên; 2 ứng viên Load bị loại |

Chi tiết tính đáp án: [data/expected/README.md](data/expected/README.md).
Các số này là **đáp án baseline**, đã được đối chiếu trong bộ kiểm thử tự động gồm MySQL. Khi demo thủ công, vẫn cần lưu kết quả thực tế đúng môi trường/run_id để nghiệm thu; không mặc định mọi database đang chạy đều có số đếm này.

## Cấu trúc và nơi nhận việc

```text
app/
  api/             API giữa web và backend
  db/              Kết nối, schema đích, mô hình lịch sử
  etl/             extract / transform / load / runner / artifacts
  templates/       Giao diện HTML
  static/          CSS và JavaScript cục bộ
scripts/           Khởi tạo schema, tạo dữ liệu, kiểm chứng chạy lặp
migrations/        Revision Alembic cho schema đích
sql/               Khởi tạo MySQL nguồn/đích và seed thanh toán
data/samples/      CSV sinh viên giả lập
data/expected/     Đáp án độc lập
tests/             Kiểm thử quy tắc, pipeline, API và nền dùng chung
docs/              Đề bài, thiết kế, phân công, KT1–KT4 và sổ minh chứng
.github/           Cấu hình CI và mẫu pull request
storage/uploads/   CSV đã upload, tên UUID bất biến
artifacts/run_id/  Extract, Transform, Load, summary
evidence/          Báo cáo kiểm chứng chạy lặp
```

- Người 1 — **Lâm Đức Bảo (B24DCCC033)**: `app/db`, `extract.py`, `load.py`, SQL, dataset.
- Người 2 — **Nguyễn Hoài Nam (B24DCCC211), nhóm trưởng**: `transform.py`, `runner.py`, API điều phối/nhật ký; tổng hợp tích hợp, báo cáo và chốt bản bàn giao.
- Người 3 — **Dương Văn Nguyên (B24DCCC219)**: `templates`, `static`, API xem/xuất kết quả, UX và kiểm thử thao tác.

Đọc [docs/team-plan.md](docs/team-plan.md) trước khi chia nhánh. API nguồn nằm ở `app/api/sources.py` (Người 1), API chạy/lịch sử ở `runs.py` (Người 2), API kết quả ở `results.py` (Người 3). Contract và router gốc được phối hợp qua Người 2.

Phiếu riêng: [Người 1](docs/tasks/member-1.md), [Người 2](docs/tasks/member-2.md), [Người 3](docs/tasks/member-3.md). Vòng kiểm tra chính: Người 1 giao Người 2, Người 2 giao Người 3, Người 3 giao Người 1; người xác minh các ca tích hợp được gán riêng trong team-plan.

## Vòng đời và giới hạn hiện tại

- Chạy **một instance web, một worker**. Khởi động lại nhận diện lượt queued/running cũ là interrupted; chưa tự tiếp tục tác vụ đang dở.
- Lưu lịch sử trong DB; nguồn upload và artifacts được mount ra thư mục máy chủ.
- Lỗi từng dòng được ghi nhận và xử lý tiếp; lỗi đọc nguồn/cấu trúc hay lỗi kỹ thuật dừng lượt.
- Chỉ đánh dấu completed khi transaction nghiệp vụ đã commit. Lỗi xuất artifact sau commit được báo riêng trong trường error; không tuyên bố đã rollback dữ liệu đó.
- Nếu database mất kết nối lúc lưu trạng thái, summary cục bộ được cố gắng ghi; sau phục hồi có thể cần khởi động lại ứng dụng để giải phóng khóa cũ.
- Chưa có đăng nhập, lịch tự động, xóa đồng bộ, hoàn tiền hoặc nghiệp vụ tính nợ học phí.
- Schema đích được nâng bằng Alembic qua `scripts.init_db`. Database cũ chưa có phiên bản được đối chiếu với schema 0001 trước khi nhận diện; nếu khác thì dừng để giữ dữ liệu. Thay đổi schema tiếp theo cần revision mới, không sửa migration đã dùng.
- `/api/health` kiểm tra kết nối, bảng/cột nguồn và khởi tạo schema đích; `artifacts_ready` trong lịch sử cho biết kết quả tệp đã xuất đủ. Nó không thay thế nghiệm thu nghiệp vụ.
- API chỉ cho liệt kê/tải artifacts khi `artifacts_ready=true`; lượt failed/interrupted hoặc xuất tệp chưa đủ nhận HTTP 409. Với lượt lỗi, web vẫn xem được trạng thái, bước và nhật ký database; tệp từng bước đã ghi trên đĩa và log máy chủ dùng để chẩn đoán. Không chờ lượt failed tự có đủ artifacts.

## Dừng và tạo lại dữ liệu

```powershell
docker compose down
.venv\Scripts\python.exe -m scripts.generate_samples
```

`down` giữ volume database. `generate_samples` chỉ tạo lại CSV và SQL giả lập trong repository, không thay đổi database đang chạy.
Không xóa volume hoặc reset đích giữa hai lần kiểm chứng chạy lặp. Nếu cần môi trường mới chạy song song, đặt cổng riêng và project riêng, ví dụ trong PowerShell:

```powershell
$env:MYSQL_PORT = '3310'
$env:WEB_PORT = '8010'
docker compose -p etl-fresh up --build -d
Remove-Item Env:MYSQL_PORT, Env:WEB_PORT
```

Ví dụ trên mở web mới tại http://localhost:8010. Python cục bộ muốn kết nối MySQL này cần URL có cổng 3310. Không dùng MYSQL_TEST_ADMIN_URL cho database demo; biến đó chỉ phục vụ stack kiểm thử biệt lập.
