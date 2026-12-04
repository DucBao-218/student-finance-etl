# Đáp án độc lập cho bộ dữ liệu ban đầu

Đây là đáp án thiết kế trước khi chạy ETL, không được tạo từ đầu ra của pipeline.
Các dòng dưới tính theo **số bản ghi CSV, có header là dòng 1** (dataset không có ô xuống dòng).

[record-outcomes.csv](record-outcomes.csv) kê độc lập đủ **120 dòng nguồn**: source_row, khóa nghiệp vụ, bước/kết quả dự kiến, mã lỗi và dòng liên quan. Danh sách được lập từ đặc tả fixture, không sinh bằng hàm Transform/Load. Các dòng accepted chỉ thực thể đủ điều kiện nạp; hành động inserted/unchanged còn phụ thuộc trạng thái đích của từng lượt. Script Member 1 và test đối chiếu cả vị trí/mã lỗi, không chỉ số đếm.

| Dòng CSV | Tình huống | Kết quả |
|---|---|---|
| 2–51 | 50 sinh viên ban đầu | Giữ, trừ SV004 được thay bằng phiên bản mới và SV049 có xung đột |
| 52 | Trùng SV001 | DUPLICATE |
| 53 | SV002 trùng sau chuẩn hóa | DUPLICATE |
| 54 | Ngày không tồn tại | INVALID_DATE |
| 55 | Thiếu mã sinh viên | INVALID_STUDENT_CODE |
| 56 | Email sai | INVALID_EMAIL |
| 57 | Phiên bản SV003 cũ | SUPERSEDED |
| 58 | SV004 mới hơn | Giữ email new004@example.test; bản cũ ở dòng 5 là SUPERSEDED |
| 59 | Cùng phiên bản SV049 nhưng khác tên | SOURCE_CONFLICT cho cả dòng 50 và 59 |
| 60 | Phiên bản thiếu múi giờ | INVALID_VERSION |
| 61 | Thiếu họ tên | INVALID_NAME |

Kết quả sinh viên: 60 dòng - 11 dòng loại = **49 sinh viên**.

| Giao dịch | Tình huống | Kết quả |
|---|---|---|
| PAY010, PAY020, PAY050 | Tiền âm, bằng 0, không phải số | INVALID_AMOUNT |
| PAY030 | Ngày sai | INVALID_DATE |
| PAY040 | SV999 không tồn tại | UNKNOWN_STUDENT tại Load |
| PAY049 | SV049 bị cách ly vì xung đột nguồn | UNKNOWN_STUDENT tại Load |

Kết quả thanh toán: 60 - 4 lỗi Transform - 2 lỗi liên kết = **54 giao dịch**.
Tổng tiền: `(1 + ... + 60 - 10 - 20 - 30 - 40 - 49 - 50) × 10.000 = 16.310.000 VND`.
Tổng số dòng loại: **17**. Lần 1 thêm 49 + 54 = **103** thực thể.
Lần 2 giữ nguyên 103 thực thể, vẫn ghi nhận 17 dòng loại theo run_id mới.
