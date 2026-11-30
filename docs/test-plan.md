# Kế hoạch kiểm thử và nghiệm thu

Đây là bảng nghiệm thu sản phẩm của nhóm. Đề giảng viên yêu cầu ít nhất một lỗi/ngoại lệ được kiểm thử; các ca bổ sung dưới đây giúp chứng minh thiết kế đã chọn. Kết quả tự động đã chạy xem verification.md; thao tác trình duyệt và minh chứng nộp cần thực hiện riêng.

## Kiểm thử tự động hiện có

- Chuẩn hóa mã/tên/email, ngày không tồn tại, timezone.
- Xung đột nguồn, số tiền không hợp lệ, cấu trúc CSV.
- Baseline từ đáp án độc lập; chạy hai lần không reset và so sánh toàn bộ snapshot.
- Phiên bản mới cập nhật đúng; phiên bản cũ không ghi đè.
- Lỗi sau Load nhưng trước commit: rollback toàn bộ dữ liệu nghiệp vụ, audit Transform còn lại.
- Khóa lượt chạy và phục hồi trạng thái interrupted.
- Web/static, upload, start, lịch sử, nhật ký, tải artifacts, tra cứu và giới hạn upload.

Các bài tích hợp mặc định dùng SQLite tạm. `compose.test.yaml` chạy lại các bài có fixture tích hợp trên MySQL riêng và thêm ca cạnh tranh SELECT FOR UPDATE. Các bài bổ sung kiểm tra migration, schema readiness và restart trong khi xuất minh chứng. Không có số liệu mock thay thế MySQL trong giao diện sản phẩm.

## Nghiệm thu bắt buộc trên MySQL thật

| Tình huống | Kỳ vọng | Minh chứng | Chủ trì |
|---|---|---|---|
| Baseline trên đích rỗng | 49 sinh viên, 54 giao dịch, 16.310.000 VND, 17 dòng loại | Run, snapshot, summary | Người 1, D1-02/03 |
| Chạy lại giữ nguyên nguồn và đích | Không thêm/cập nhật nghiệp vụ; snapshot/tổng tiền không đổi | scripts.verify_rerun, 2 run_id | Người 1, D1-03; Người 3 hỗ trợ |
| Cập nhật nguồn có updated_at mới | Đúng một thay đổi, không tăng số thực thể tương ứng | Snapshot trước/sau | Người 1, D1-04 |
| MySQL nguồn mất kết nối | failed tại Extract, không sửa dữ liệu đích | Lịch sử và summary lỗi | Người 1/2, D1-05/D2-03 |
| Lỗi giữa Load | Rollback nghiệp vụ, trạng thái failed còn lưu | Đối chiếu DB trước/sau | Người 1/2, D1-05/D2-03 |
| Hai yêu cầu bắt đầu cùng lúc | Một 202, một 409, không chạy cạnh tranh | Request/response và etl_locks | Người 2/3, D2-03/D3-03 |
| Restart giữa tác vụ | queued/running cũ thành interrupted, có thể tạo lượt mới | Lịch sử trước/sau | Người 2, D2-03 |
| Dừng sau commit, trước xuất đủ tệp | Giữ completed, cảnh báo thiếu minh chứng; không báo rollback | Lịch sử, artifacts_ready, log | Người 2/3, D2-03/D3-03 |
| Refresh trình duyệt | Dữ liệu/lịch sử còn nguyên | Thao tác web | Người 3, D3-03 |
| Cài trên máy khác | Chạy lại đúng README | Nhật ký cài đặt | Cả nhóm, Người 1 tập hợp |

Không báo các tình huống trong bảng là đã đạt trước khi thực hiện trên môi trường MySQL. Chưa có bằng chứng MySQL chỉ vì Docker Compose hợp lệ hoặc test SQLite xanh.

Ca cạnh tranh tự động hiện gọi create_run bằng hai luồng thật; nhóm vẫn thu request/response 202/409 khi thử hai tab/HTTP. Test phục hồi giả lập trạng thái dở dang; thao tác dừng/khởi động thực tế cần ghi riêng khi demo.

## Mẫu ghi nhận một tình huống

```text
Mã việc / tình huống:
Người thực hiện và môi trường:
Nguồn, phiên bản mã và điều kiện ban đầu:
Các bước thao tác / lệnh:
Kết quả mong đợi:
Kết quả thực tế:
run_id, đường dẫn log/ảnh/báo cáo:
Đạt/chưa đạt, nhận xét và giới hạn:
```

Không thay đáp án baseline để khớp đầu ra đang sai. Nếu thay dataset/quy tắc đã thống nhất thì cập nhật cả đáp án, tests và tài liệu kèm giải thích.
