# Quy tắc dữ liệu mặc định của khung

Các quy tắc này là lựa chọn khởi đầu của dự án, không phải quy định nguyên văn của giảng viên hoặc trường.

| Nội dung | Mặc định |
|---|---|
| CSV | UTF-8/UTF-8 BOM, dấu phẩy, đủ 5 cột bắt buộc; cho phép cột thêm |
| Mã sinh viên | Trim, chữ hoa, mẫu `SV` + 3–8 chữ số; giữ số 0 đầu |
| Họ tên | Bắt buộc, gộp khoảng trắng, giữ dấu, tối đa 200 ký tự |
| Email | Bắt buộc, trim, chữ thường; kiểm tra cấu trúc cơ bản, tối đa 254 ký tự |
| Ngày | `DD/MM/YYYY` hoặc `YYYY-MM-DD`; phải là ngày tồn tại |
| Phiên bản nguồn | `updated_at` ISO 8601 có múi giờ; chuyển về UTC; thiếu/sai thì loại |
| Mã giao dịch | Giữ định danh gồm 1–40 ký tự chữ hoa, số, `_`, `-`; trim |
| Tiền | Decimal/DECIMAL(15,2), dương, tối đa 2 chữ số lẻ; demo dùng VND |
| Quan hệ | Thanh toán phải liên kết được với sinh viên hợp lệ trong đích sau nạp sinh viên |
| Xóa | Không xóa đích khi nguồn vắng bản ghi |

## Trùng và cập nhật

Chuẩn hóa và kiểm tra trước khi nhóm theo khóa. Bản không hợp lệ được loại riêng; trong các bản hợp lệ cùng khóa, chọn phiên bản mới nhất. Trùng chuẩn hóa ở phiên bản mới nhất giữ một bản. Nếu các bản mới nhất cùng phiên bản mà khác nội dung, cách ly cả nhóm khóa; không tùy ý chọn một bản.

| So với đích | Hành động |
|---|---|
| Chưa có khóa | inserted |
| Nguồn cũ hơn | stale; giữ nguyên đích |
| Cùng phiên bản, cùng nội dung | unchanged |
| Cùng phiên bản, khác nội dung | conflict; ghi nhật ký, giữ nguyên đích |
| Nguồn mới hơn, khác nội dung | updated |
| Nguồn mới hơn, cùng nội dung | version_only; cập nhật mốc phiên bản |
| Không liên kết được sinh viên | rejected; ghi UNKNOWN_STUDENT |

Thời gian chạy không được dùng làm phiên bản nguồn. Hai khoản thanh toán có cùng sinh viên nhưng khác payment_id vẫn là hai thực thể.

## Cách đọc số liệu

`input_*` đếm dòng nguồn; `clean_*` đếm ứng viên sau Transform. `actions` đếm ứng viên tới Load theo kết quả xử lý; `rejected` tổng hợp các dòng loại ở Transform và Load. Không cộng tất cả nhóm này lại vì chúng mô tả các giai đoạn khác nhau.

Trên bộ mẫu: `120 đầu vào = 15 loại Transform + 105 ứng viên Load`; `105 = 103 thêm/giữ + 2 loại Load`.
Không đưa audit log vào so sánh số thực thể nghiệp vụ khi chạy lại.
