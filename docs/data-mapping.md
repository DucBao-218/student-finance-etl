# Data Mapping

| Nguồn | Trường | Trường đích | Kiểu đích | Quy tắc |
|---|---|---|---|---|
| CSV | student_code | students.student_code | VARCHAR(20), PK | Trim, uppercase, kiểm tra mẫu |
| CSV | full_name | students.full_name | VARCHAR(200) | Bắt buộc, gộp khoảng trắng |
| CSV | birth_date | students.birth_date | DATE | Parse theo danh sách cho phép |
| CSV | email | students.email | VARCHAR(254) | Trim, lowercase, kiểm tra cơ bản |
| CSV | updated_at | students.source_updated_at | DATETIME UTC | ISO có múi giờ, phiên bản nguồn |
| MySQL | payment_id | payments.payment_id | VARCHAR(40), PK | Trim, kiểm tra định danh |
| MySQL | student_code | payments.student_code | VARCHAR(20), FK | Cùng chuẩn hóa với sinh viên, kiểm tra liên kết |
| MySQL | amount | payments.amount | DECIMAL(15,2) | Decimal, không dùng float |
| MySQL | payment_date | payments.payment_date | DATE | Parse theo danh sách cho phép |
| MySQL | updated_at | payments.source_updated_at | DATETIME UTC | Phiên bản nguồn |

Nguồn MySQL demo cố ý dùng VARCHAR cho ngày, số tiền và phiên bản để giữ dữ liệu bẩn trước ETL. payment_id có PK, nên minh họa trùng đầu vào nằm ở CSV; nạp lặp thanh toán được kiểm tra bằng chạy lại pipeline.

Các trường kỹ thuật (`run_id`, `source_row`, `raw_data`, mã lỗi/hành động) được lưu trong audit/artifact, không biến thành thuộc tính nghiệp vụ của sinh viên/thanh toán.

## Truy vết dòng nguồn

Extract đưa các bản ghi CSV vào Transform theo thứ tự đọc và đánh `source_row` từ `"2"` sau header. Với MySQL, Extract đọc theo `payment_id` và dùng mã đó làm `source_row`. Bản clean mang `source_row` và `raw_data` của dòng được giữ theo [quy tắc chọn bản](data-rules.md#trùng-và-cập-nhật), còn `data` chứa các giá trị đã chuẩn hóa. Bản bị loại mang `source_row` và `raw_data` của chính dòng bị loại. UI ghép raw, clean và lý do loại theo nguồn và `source_row` trong cùng lượt.

Ví dụ trong bộ mẫu KT1/KT2, dòng `"3"` có mã gốc `"SV002"`, còn dòng `"53"` có mã gốc `" sv002 "` và khoảng trắng khác trong họ tên. Cả hai chuẩn hóa thành cùng nội dung và cùng phiên bản `2026-01-01T00:00:00Z`. Theo [manifest](../data/expected/record-outcomes.csv), thứ tự CSV hiện tại giữ dòng `"3"` trong clean và ghi `DUPLICATE` cho dòng `"53"`.

Khi test D2-02 đảo hai bản ghi đã Extract và giữ nguyên `source_row` của từng bản, clean mang `source_row` `"53"` cùng raw gốc của dòng đó, còn dòng `"3"` nhận `DUPLICATE`. Số bản clean, dữ liệu nghiệp vụ đã chuẩn hóa và phiên bản của `SV002` giữ nguyên. Dòng mang kết quả clean trong màn hình đối chiếu đổi theo `source_row` được giữ.
