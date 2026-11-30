# Kiến trúc khung

## Phạm vi

Một ứng dụng FastAPI phục vụ template HTML và REST API. ETL chạy bằng tác vụ nền đồng bộ của FastAPI, được thực thi trong thread pool. Dùng một tiến trình web để startup recovery không đánh dấu nhầm lượt đang chạy ở instance khác.

Contract ETL: `app/contracts.py`. Contract HTTP: `app/api/schemas.py`. Router gốc chỉ ghép health/sources/runs/results để các thành viên làm việc ở tệp riêng. Xem shared-files.md để biết người chủ trì.

```mermaid
flowchart LR
    Web[Trình duyệt] --> API[FastAPI]
    API --> Run[Điều phối run_id]
    CSV[CSV đã upload] --> E[Extract]
    Source[(finance_source)] --> E
    Run --> E --> T[Transform] --> L[Load]
    L --> Target[(integration_target)]
    E --> Files[artifacts/run_id]
    T --> Files
    L --> Files
    Run --> Audit[(Lịch sử và nhật ký)]
    API --> Target
    API --> Audit
```

## Trình tự

1. Upload kiểm tra encoding, header và cấu trúc dòng; lưu bằng UUID, không dùng tên người dùng làm đường dẫn.
2. API khóa dòng singleton `etl_locks` bằng SELECT FOR UPDATE, tạo lượt queued; trả 409 nếu đã có lượt hoạt động.
3. Extract đọc tệp bất biến và truy vấn bảng thanh toán; ghi snapshot trước khi biến đổi.
4. Transform chuẩn hóa, kiểm tra, chọn phiên bản và ghi dữ liệu sạch + dòng loại. Nhật ký Transform được commit độc lập trước Load.
5. Load xử lý sinh viên trước thanh toán, ghi kết quả từng khóa, kiểm tra FK, cập nhật trạng thái completed trong cùng transaction nghiệp vụ.
6. Xuất snapshot đích và báo cáo của dữ liệu đã commit. Giải phóng khóa ở cuối tác vụ; khi lỗi vẫn cố ghi trạng thái và summary.

## Trạng thái

`queued → running (extract → transform → load) → completed | failed`.
Startup chuyển queued/running cũ thành `interrupted`. Mỗi run lưu mốc bắt đầu/kết thúc UTC, bước hiện tại, thống kê và thông tin lỗi. Đây là mô hình từng bước, chưa phải tiến độ phần trăm.
Nếu ứng dụng dừng sau commit nhưng trước khi xuất xong artifacts, giữ trạng thái completed và ghi cảnh báo thiếu minh chứng khi phục hồi lượt đang giữ khóa. API có `artifacts_ready`; giao diện/script đợi cờ này trước khi dùng kết quả tệp hoàn chỉnh.

## Dữ liệu bền vững

- `students`: khóa `student_code`.
- `payments`: khóa `payment_id`, FK tới sinh viên.
- `etl_runs`: lịch sử và số liệu tổng hợp.
- `etl_rejections`: nguồn, dòng/ID, raw JSON, mã lỗi và lý do.
- `etl_load_results`: hành động trên từng khóa (inserted/updated/version_only/unchanged/stale/conflict/rejected).
- `etl_locks`: một lượt hoạt động cho pipeline.

Tệp theo run: `extract/{students,payments}_raw.json`, `transform/{students,payments}_clean.json`, `transform/rejected.json`, `load/actions.json`, `load/target_snapshot.json`, `summary.json`.
Snapshot đích lấy trong transaction Load sau flush, xuất ra tệp sau commit. File system và database không có transaction chung; thông báo lỗi xuất tệp không được diễn giải là rollback DB.

Schema đích có lịch sử Alembic. `scripts.init_db` nâng tới head và khởi tạo khóa; database cũ không có phiên bản chỉ được nhận diện 0001 khi cấu trúc khớp. Không chạy migration đồng thời với ETL hoặc từ nhiều instance.

## Giới hạn cần phát triển tiếp

Đọc toàn bộ nguồn; UI giới hạn 100 dòng đích; preview nguồn nhỏ; chưa phân trang đầy đủ, hủy tác vụ, tự phục hồi tác vụ hay hàng đợi bền vững. Nếu tăng quy mô/nhiều instance cần worker và cơ chế phục hồi riêng.
