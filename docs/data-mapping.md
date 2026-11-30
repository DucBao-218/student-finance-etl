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
