# Quy tắc dữ liệu mặc định của khung

Các quy tắc này là lựa chọn khởi đầu của dự án, không phải quy định nguyên văn của giảng viên hoặc trường.

| Nội dung | Mặc định |
|---|---|
| CSV | UTF-8/UTF-8 BOM, dấu phẩy, đủ 5 cột bắt buộc; cho phép cột thêm |
| Mã sinh viên | Trim, chữ hoa, mẫu `SV` + 3–8 chữ số; giữ số 0 đầu |
| Họ tên | Bắt buộc, gộp khoảng trắng, giữ dấu, tối đa 200 ký tự |
| Email | Bắt buộc, trim, chữ thường; kiểm tra cấu trúc cơ bản, tối đa 254 ký tự |
| Ngày | Chấp nhận ngày tồn tại theo `DD/MM/YYYY` hoặc `YYYY-MM-DD`. Ví dụ `03/04/2026` → `2026-04-03` (ngày 3 tháng 4). |
| Phiên bản nguồn | `updated_at` phải là ISO 8601 có múi giờ và được chuyển về UTC trước khi so sánh. Ví dụ `2026-04-01T07:00:00+07:00` và `2026-04-01T00:00:00Z` là cùng phiên bản. Giá trị thiếu hoặc sai bị loại. |
| Mã giao dịch | Giữ định danh gồm 1–40 ký tự chữ hoa, số, `_`, `-`; trim |
| Tiền | Decimal/DECIMAL(15,2), dương, tối đa 2 chữ số lẻ; demo dùng VND |
| Quan hệ | Thanh toán phải liên kết được với sinh viên hợp lệ trong đích sau nạp sinh viên |
| Xóa | Không xóa đích khi nguồn vắng bản ghi |

## Trùng và cập nhật

Transform chuẩn hóa và kiểm tra từng dòng trước khi nhóm theo khóa đã chuẩn hóa. Dòng không hợp lệ bị loại riêng với mã lỗi tương ứng. Trong mỗi nhóm bản hợp lệ, Transform xét phiên bản mới nhất theo `source_updated_at`.

- Nếu các bản mới nhất có cùng nội dung sau chuẩn hóa, giữ bản gặp trước trong thứ tự đầu vào Transform. Các bản trùng còn lại ở cùng phiên bản nhận `DUPLICATE`. Các bản hợp lệ cũ hơn nhận `SUPERSEDED`. Xem [ví dụ truy vết](data-mapping.md#truy-vết-dòng-nguồn).
- Nếu các bản mới nhất khác nội dung sau chuẩn hóa, cả nhóm bản hợp lệ nhận `SOURCE_CONFLICT`, kể cả bản hợp lệ cũ hơn. Khi đảo thứ tự đầu vào, nhóm vẫn bị cách ly, không sinh bản clean và tập `source_row` nhận `SOURCE_CONFLICT` giữ nguyên.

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
