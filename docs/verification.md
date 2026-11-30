# Kiểm tra nền dùng chung

Ngày kiểm tra: 30/11/2026.

| Kiểm tra | Kết quả |
|---|---|
| scripts.check trên Windows/Python 3.13 | 21 tests đạt, 1 skipped; SQLite cho tích hợp cục bộ |
| Bộ Docker test với SQLite + MySQL 8.4 biệt lập | 31 tests đạt, 1 skipped; có bài đồng thời trên MySQL |
| Python compileall cho app/scripts | Đạt |
| node --check app/static/app.js | Đạt |
| docker compose config --quiet | Đạt |
| Migration trên MySQL | Đạt: khởi tạo, chạy lại, nhận diện schema cũ khớp và giữ dữ liệu |
| ETL/API trên MySQL | Đạt: baseline, chạy lặp, cập nhật/cũ hơn, rollback, lịch sử và artifacts qua TestClient |
| Khóa đồng thời trên MySQL | Đạt: hai luồng gọi create_run, chỉ một tạo được lượt |
| Demo HTTP trực tiếp/trình duyệt sau bản cập nhật này | Chưa thực hiện; container demo hiện có chưa được thay image trong phiên này |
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

Kết quả xác nhận nền Python/API/MySQL, chưa phải nghiệm thu toàn bộ bài tập. Cả nhóm thực hiện test-plan.md, thử trình duyệt/máy khác và chọn evidence cần nộp.
