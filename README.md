# Student Finance ETL

Nền dùng chung của dự án nhóm 3 người cho **Chủ đề 02 – Xây dựng quy trình ETL để đồng bộ và chuẩn hóa dữ liệu**.

Luồng dữ liệu: **CSV sinh viên + MySQL thanh toán → Python ETL → MySQL tổng hợp → giao diện web**.
Toàn bộ dữ liệu mẫu là giả lập; các thao tác trên web gọi API và pipeline thật.

**Thành viên mới bắt đầu tại [docs/README.md](docs/README.md)** để biết thứ tự đọc, trạng thái đã có và phiếu công việc riêng. Quy trình phối hợp: [CONTRIBUTING.md](CONTRIBUTING.md).

## Phần đã có trong khung

- FastAPI, giao diện tiếng Việt, CSS/JavaScript cục bộ không cần CDN.
- Upload/kiểm tra cấu trúc CSV, xem trước MySQL nguồn, chạy ETL và xem dữ liệu đích.
- Chuẩn hóa, kiểm tra dữ liệu, chọn phiên bản, cách ly xung đột và chính sách cập nhật.
- Transaction cho Load, lịch sử DB và artifacts theo `run_id`, nhật ký dòng loại.
- Khóa lượt chạy tại database; nhận diện lượt bị gián đoạn khi khởi động lại.
- 60 dòng sinh viên + 60 giao dịch, đáp án độc lập và kiểm thử tự động.
- Docker Compose, `uv.lock`, tài liệu thiết kế và phân công.
- Migration Alembic, contract ETL/API, tách router theo trách nhiệm và cấu hình kiểm thử/CI dùng chung.

Đây là nền chung để nhóm phát triển. Đã kiểm thử tự động trên MySQL biệt lập; chưa thay thế báo cáo học phần, minh chứng demo của nhóm, kiểm tra trình duyệt và cài trên máy thành viên khác. Chi tiết: [docs/verification.md](docs/verification.md).

## Chạy bằng Docker (khuyến nghị)

Cài Docker Desktop và bật Linux containers/Engine. Chạy ở thư mục gốc:

```powershell
docker compose up --build -d
docker compose logs -f web
```

Mở **http://localhost:8000**. API: **http://localhost:8000/docs**.
Nếu web đã chạy bằng image cũ, cần build/khởi động lại web để dùng mã mới; mã không được bind mount vào container. Thực hiện khi không có ETL đang hoạt động. MySQL volume và kết quả đã lưu được giữ lại.

1. Chọn `data/samples/students.csv`, bấm **Tải lên & kiểm tra**.
2. Xem nguồn MySQL rồi bấm **Chạy ETL**.
3. Xem lịch sử, các tệp kết quả từng bước và bản ghi loại.
4. Chạy lại cùng CSV, giữ nguyên database đích, đối chiếu hai lượt.

MySQL được công bố ở `127.0.0.1:3307`; hai database là `finance_source` và `integration_target`.
Thông tin đăng nhập trong Compose/.env.example chỉ dành cho môi trường demo cục bộ.
Tài khoản đọc nguồn chỉ có quyền SELECT; tài khoản đích có quyền trên database đích.
Các tệp `sql/001...003` chỉ chạy khi volume MySQL được khởi tạo lần đầu.

## Chạy Python cục bộ trên Windows

Cần Python 3.13, uv và một MySQL 8.4 có hai database đã khởi tạo. Có thể chỉ chạy MySQL bằng Compose:

```powershell
docker compose up -d mysql
Copy-Item .env.example .env
uv sync --extra dev --locked
.venv\Scripts\python.exe -m scripts.init_db
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

`--reload` dùng khi phát triển; không sửa code giữa lúc ETL đang chạy.
Lệnh sao chép `.env` chỉ dùng lần đầu khi chưa có tệp riêng. Các lần sau đối chiếu `.env.example` và thêm biến thiếu, không chép đè cấu hình đang dùng.
Nếu dùng MySQL tự cài, quản trị viên chạy lần lượt `sql/001_databases.sql`, `sql/002_source.sql`, `sql/003_seed.sql`, rồi chỉnh URL trong `.env` trước khi khởi tạo đích.

Web vẫn mở được khi database chưa sẵn sàng và sẽ hiển thị lỗi kết nối. Không có dữ liệu demo giả trong API để thay thế MySQL.

## Kiểm thử và minh chứng

```powershell
uv sync --extra dev --locked
.venv\Scripts\python.exe -m scripts.check --junitxml=test-results/local.xml
docker compose config --quiet
```

Kiểm thử cục bộ mặc định dùng SQLite tạm; bài khóa đồng thời được bỏ qua trên SQLite. Để chạy bộ kiểm thử gồm MySQL thật, dùng môi trường riêng không công bố cổng và không dùng volume demo:

```powershell
docker compose -p etl-check -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests
docker compose -p etl-check -f compose.test.yaml down --volumes
```

JUnit được ghi ở `test-results/pytest.xml`. Chỉ dọn đúng project kiểm thử `etl-check`; không dùng lệnh xóa volume cho project demo. Workflow tương tự đã chuẩn bị ở `.github/workflows/checks.yml`; chưa được chạy trên GitHub trong phiên làm việc này.

Khi web + MySQL thật đang chạy, tạo minh chứng hai lần chạy:

```powershell
.venv\Scripts\python.exe -m scripts.verify_rerun
```

Lệnh này upload bộ mẫu, chạy ETL hai lần, so sánh bản chụp nguồn, dữ liệu đích, khóa duy nhất và tổng tiền; lưu báo cáo tại `evidence/`. Lệnh không reset database.
Nó kiểm chứng tính ổn định trên đích hiện tại. Muốn đối chiếu số đếm baseline bên dưới, cần dùng đích mới, chưa có dữ liệu khác.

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
Các số này là **kỳ vọng**, không phải tuyên bố đã nghiệm thu MySQL.

## Cấu trúc và nơi nhận việc

```text
app/
  api/             API giữa web và backend
  db/              Kết nối, schema đích, mô hình lịch sử
  etl/             extract / transform / load / runner / artifacts
  templates/       Giao diện HTML
  static/          CSS và JavaScript cục bộ
scripts/           Khởi tạo schema, tạo dữ liệu, kiểm chứng chạy lặp
sql/               Khởi tạo MySQL nguồn/đích và seed thanh toán
data/samples/      CSV sinh viên giả lập
data/expected/     Đáp án độc lập
tests/             Kiểm thử quy tắc, pipeline, API
docs/              Đề bài, bối cảnh, thiết kế và phân công
storage/uploads/   CSV đã upload, tên UUID bất biến
artifacts/run_id/  Extract, Transform, Load, summary
evidence/          Báo cáo kiểm chứng chạy lặp
```

- Người 1: `app/db`, `extract.py`, `load.py`, SQL, dataset.
- Người 2: `transform.py`, `runner.py`, API điều phối và nhật ký.
- Người 3: `templates`, `static`, API xem/xuất kết quả, UX và kiểm thử thao tác.

Đọc [docs/team-plan.md](docs/team-plan.md) trước khi chia nhánh. API nguồn nằm ở `app/api/sources.py` (Người 1), API chạy/lịch sử ở `runs.py` (Người 2), API kết quả ở `results.py` (Người 3). Contract và router gốc được phối hợp qua Người 2.

## Vòng đời và giới hạn hiện tại

- Chạy **một instance web, một worker**. Khởi động lại nhận diện lượt queued/running cũ là interrupted; chưa tự tiếp tục tác vụ đang dở.
- Lưu lịch sử trong DB; nguồn upload và artifacts được mount ra thư mục máy chủ.
- Lỗi từng dòng được ghi nhận và xử lý tiếp; lỗi đọc nguồn/cấu trúc hay lỗi kỹ thuật dừng lượt.
- Chỉ đánh dấu completed khi transaction nghiệp vụ đã commit. Lỗi xuất artifact sau commit được báo riêng trong trường error; không tuyên bố đã rollback dữ liệu đó.
- Nếu database mất kết nối lúc lưu trạng thái, summary cục bộ được cố gắng ghi; sau phục hồi có thể cần khởi động lại ứng dụng để giải phóng khóa cũ.
- Chưa có đăng nhập, lịch tự động, xóa đồng bộ, hoàn tiền hoặc nghiệp vụ tính nợ học phí.
- Schema đích được nâng bằng Alembic qua `scripts.init_db`. Database cũ chưa có phiên bản được đối chiếu với schema 0001 trước khi nhận diện; nếu khác thì dừng để giữ dữ liệu. Thay đổi schema tiếp theo cần revision mới, không sửa migration đã dùng.
- `/api/health` kiểm tra kết nối, bảng/cột nguồn và khởi tạo schema đích; `artifacts_ready` trong lịch sử cho biết kết quả tệp đã xuất đủ. Nó không thay thế nghiệm thu nghiệp vụ.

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
