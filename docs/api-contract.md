# Hợp đồng API dùng chung

Tài liệu OpenAPI tương tác tại `/docs`. Tiền trong kết quả API là chuỗi thập phân. Mốc thời gian lịch sử có hậu tố Z (UTC). Ngày nghiệp vụ có dạng YYYY-MM-DD.
Request/response models ở `app/api/schemas.py`; trạng thái/hành động ở `app/contracts.py`. Khi đổi contract phải cập nhật mã, tài liệu này và bên gọi cùng lần bàn giao.

| Method | Đường dẫn | Nội dung |
|---|---|---|
| GET | / | Giao diện web |
| GET | /api/health | databases: kết nối; schema: bảng/cột nguồn và khởi tạo đích; ready=true khi cả hai sẵn sàng |
| GET | /api/overview | Số thực thể, tổng tiền, lần chạy mới nhất |
| POST | /api/uploads/students | Multipart field `file`; trả upload_id, số dòng, 10 dòng preview |
| GET | /api/sources/payments | Số dòng nguồn và 20 dòng preview |
| POST | /api/runs | JSON `{"upload_id":"UUID"}`; trả 202 và run_id |
| GET | /api/runs | Danh sách mới nhất, limit 1–100, mặc định 30 |
| GET | /api/runs/{run_id} | Trạng thái, bước, thời gian, thống kê, lỗi, artifacts_ready |
| GET | /api/runs/{run_id}/rejections | Dòng bị loại và dữ liệu gốc |
| GET | /api/runs/{run_id}/actions | Hành động Load từng khóa đã commit |
| GET | /api/runs/{run_id}/artifacts | Danh sách tệp theo run |
| GET | /api/runs/{run_id}/artifacts/{name} | Tải JSON kết quả |
| GET | /api/students | Lọc mã bằng `q`, limit 1–500 (mặc định 100) |
| GET | /api/payments | Lọc chính xác `student_code`, cùng giới hạn |

Lỗi: 404 không thấy tài nguyên; 409 pipeline bận hoặc artifacts chưa sẵn sàng; 413 upload quá dung lượng; 422 cấu trúc/đầu vào sai; 503 lỗi database. Lỗi từng dòng trong ETL được trả trong lịch sử/rejections, không phải HTTP lỗi cho toàn bộ lượt.

Ngày 05/12/2026 đã đồng bộ các response lỗi vào OpenAPI: POST runs 404/409, upload 413/422, GET run/actions/rejections 404, artifacts 404/409 và 503 dùng chung cho API database. `ErrorResponse.detail` nhận chuỗi lỗi hoặc danh sách lỗi validation; upload CSV lỗi có thể trả chuỗi trong khi thiếu multipart trả danh sách. Các mã/thân response thực tế giữ nguyên. Test đối chiếu response thật với OpenAPI chạy trên cả SQLite/MySQL; `python -m scripts.member2_contract_probe` cũng kiểm tra mã đo được phải có trong schema.

Frontend lấy trạng thái khoảng 1,5 giây khi có lượt hoạt động. Response 202 chỉ xác nhận đã nhận yêu cầu; completed chỉ xuất hiện khi Load commit. Nếu completed nhưng error có nội dung, hiển thị cảnh báo xuất minh chứng sau commit.

`artifacts_ready=true` khi lượt completed không có lỗi và đủ các tệp Extract/Transform/Load/summary. Có khoảng ngắn sau commit mà completed nhưng artifacts_ready=false: tiếp tục chờ xuất tệp, chưa tải snapshot. Trạng thái nghiệp vụ vẫn đã commit.

Hai endpoint liệt kê/tải artifacts cũng kiểm tra cờ này ở backend. Khi tệp chưa đủ hoặc lượt không có kết quả xuất hoàn chỉnh, API trả `409` với thông báo chờ; không thể đọc một phần artifacts qua giao diện hay gọi trực tiếp endpoint.

Ví dụ response run (các số chỉ minh họa cấu trúc):

```json
{
  "run_id": "00000000-0000-0000-0000-000000000001",
  "upload_id": "00000000-0000-0000-0000-000000000002",
  "status": "completed",
  "current_step": "completed",
  "started_at": "2026-11-30T08:00:00Z",
  "finished_at": "2026-11-30T08:00:01Z",
  "stats": {"target_students": 49, "target_payments": 54, "rejected": 17},
  "error": null,
  "artifacts_ready": true
}
```

Nguồn/upload chủ trì Người 1; runs/health/schemas chủ trì Người 2; overview/rejections/actions/artifacts/tra cứu chủ trì Người 3. Không thay URL/field mà chỉ sửa một phía giao diện hoặc backend.
