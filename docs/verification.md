# Kiểm tra nền dùng chung

Rà soát bàn giao gần nhất: **01/12/2026**. Kiểm tra cục bộ và cấu hình được chạy lại trong đợt này; kết quả MySQL dưới đây thuộc lượt **30/11/2026**.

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
