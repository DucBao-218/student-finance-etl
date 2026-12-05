# Những tệp dùng chung và cách thay đổi

Dùng chung nghĩa là mọi phần dựa vào cùng cấu hình/hợp đồng. Tệp chung vẫn được sửa khi cần, nhưng phải có người chịu trách nhiệm và người kiểm tra tác động.

Ngày 05/12/2026, theo ủy quyền người dùng, Codex đã hoàn thiện và kiểm tra theo cả ba vai trò; kết quả ở [nghiệm thu kỹ thuật](technical-acceptance.md). `docs/evidence/integration-20261205/` là bộ tuyển chọn gửi qua Git, khác các thư mục sinh ra `evidence/`, `test-results/`, `storage/`, `artifacts/`. `review_evidence.py` kiểm ZIP offline; `browser_fixture.py`, `browser_acceptance.cjs`, `browser_mysql.cjs`, `check_browser.ps1` phục vụ tái chạy kiểm thử, không thêm endpoint lỗi vào API sản phẩm. Playwright cài riêng trong test-results, không đổi dependency runtime.

Danh sách đã chốt ngày 04/12/2026: **Người 1 là Lâm Đức Bảo, Người 2 là Nguyễn Hoài Nam (nhóm trưởng), Người 3 là Dương Văn Nguyên**. Mã sinh viên ghi trong [team-plan](team-plan.md). Nhóm trưởng chủ trì tích hợp/chốt bản chung; quyền chỉnh sửa không bị giới hạn bởi bảng này và kiểm tra chéo vẫn thực hiện theo kế hoạch.

## Bản đồ trách nhiệm

| Tệp/nhóm tệp | Mục đích | Chủ trì | Cần phối hợp |
|---|---|---|---|
| `pyproject.toml`, `uv.lock`, `.python-version` | Python và thư viện thống nhất | Người 1 | Người 2, 3 khi thêm thư viện |
| `.env.example`, `compose*.yaml`, `Dockerfile` | Cách cấu hình, chạy và kiểm thử | Người 1 | Người 2 |
| `.editorconfig`, `.gitattributes`, `.gitignore` | Encoding, xuống dòng và tệp không commit | Người 2 | Cả nhóm |
| `app/config.py` | Đọc/kiểm tra cấu hình, đường dẫn | Người 2 | Người 1 |
| `app/contracts.py` | Dạng raw/clean/rejected, cột, trạng thái, hành động | Người 2 | Người 1 và 3 |
| `app/db/models.py`, `session.py`, `migrate.py`, `migrations/` | Schema, kết nối và phiên bản DB | Người 1 | Người 2 |
| `app/main.py`, `app/api/routes.py` | Khởi động và ghép router | Người 2 | Người 3 |
| `app/api/schemas.py`, `common.py` | Hợp đồng HTTP và dữ liệu lịch sử | Người 2 | Người 3 |
| `app/etl/runner.py`, `artifacts.py` | Ghép ETL, transaction, lưu kết quả | Người 2 | Người 1, 3 |
| `data/samples/`, `data/expected/`, `sql/003_seed.sql` | Dataset và đáp án | Người 1 | Cả nhóm khi thay số liệu |
| `scripts/check.py`, `.github/workflows/`, `tests/conftest.py` | Cách kiểm tra trên máy/CI/MySQL | Người 2 | Người 1 |
| `scripts/verify_rerun.py` | Minh chứng hai lượt qua HTTP thật | Người 1 | Người 2, 3 |
| `README.md`, tài liệu thiết kế và test | Hướng dẫn và quy ước chung | Người 2 tổng hợp | Mỗi người cập nhật phần liên quan |

API đã tách: `sources.py` Người 1 chủ trì (Người 3 phối hợp upload); `runs.py`, `health.py` Người 2; `results.py` Người 3. Đổi response công khai vẫn phải phối hợp Người 2 qua schemas/API docs.

## Hợp đồng nối các bước

`app/contracts.py` là nơi tra cứu dạng dữ liệu trong mã:

```text
Extract → list[RawRecord]
  source_row: dòng/ID nguồn dạng chuỗi
  data: dữ liệu gốc

Transform → (list[CleanRecord], list[RejectedRecord])
  CleanRecord: source_row, raw_data, data với tên/kiểu trường đích
  RejectedRecord: source, source_row, raw_data, error_code, reason

Load(session, run_id, students, payments) → (list[LoadAction], list[RejectedRecord])
  LoadAction: entity, business_key, action
```

`date`, `datetime` UTC và `Decimal` vẫn giữ kiểu Python giữa Transform và Load. Chỉ chuyển thành chuỗi khi xuất JSON. `load()` không tự commit, không xóa sạch đích; runner chịu trách nhiệm transaction và lịch sử.

## Quy trình thay đổi tệp chung

1. Ghi việc cần đổi và ảnh hưởng đến bên đọc dữ liệu: ví dụ thêm cột CSV có thể ảnh hưởng Extract, Transform, UI và dataset.
2. Trao đổi với người chủ trì; giữ một nhiệm vụ/nhánh có phạm vi rõ.
3. Sửa mã cùng tài liệu và kiểm thử liên quan. Thêm thư viện phải cập nhật cả pyproject và lockfile bằng uv.
4. Sửa schema phải tạo revision mới; không sửa `0001` khi đã được dùng. Không để ứng dụng chỉ biết model mới mà DB vẫn schema cũ.
5. Chạy `python -m scripts.check`; thay DB/runner/contract thì chạy thêm bộ MySQL biệt lập.
6. Người phối hợp xem thay đổi và kiểm tra phần mình trước khi ghép vào nhánh chung.

## Migration đang có

- `scripts.init_db` nâng schema tới head và tạo dòng khóa; không xóa dữ liệu nghiệp vụ.
- Database cũ chưa có Alembic được so với schema revision 0001. Nếu khớp, nhận diện là 0001 và nâng tiếp; nếu khác thì dừng để nhóm kiểm tra.
- Tạo revision mới trong môi trường phát triển: `.venv\Scripts\python.exe -m alembic revision --autogenerate -m "mo ta thay doi"`, đọc kỹ migration trước khi chạy `scripts.init_db`.
- Cùng một thời điểm chỉ một người khởi tạo/nâng schema trên một database; không chạy migration khi có ETL đang hoạt động.
- Docker đặt `ETL_PROJECT_ROOT=/workspace` để mã đã cài tìm đúng migration/dữ liệu; cục bộ mặc định là gốc repository.

Tham khảo chính thức: [Alembic](https://alembic.sqlalchemy.org/en/latest/tutorial.html), [uv với Docker](https://docs.astral.sh/uv/guides/integration/docker/).

## Tệp cục bộ không tự chia sẻ

Không commit `.env`, `.venv`, upload, artifacts, database và kết quả kiểm thử sinh ra. Muốn nộp minh chứng, chọn báo cáo/tệp cần thiết sau khi rà soát rồi thêm có chủ đích, thay vì bỏ toàn bộ quy tắc ignore. Bằng chứng phải kèm run_id và cách tái tạo.
