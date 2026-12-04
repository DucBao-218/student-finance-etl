# Bốn ca nghiệm thu chính

Cập nhật 01/12/2026. Tiếp thu KT1–KT4 từ kế hoạch nhóm trưởng, điều chỉnh theo web + MySQL đích, dataset và quy tắc đã triển khai. Mã KT là mã ca của nhóm, không phải mã do giảng viên quy định.

Tài liệu này mô tả **kỳ vọng và cách thực hiện**, không xác nhận các ca đã được nhóm chạy trên web. Kết quả tự động đã có xem [verification.md](verification.md); ghi kết quả thực hiện và người xác minh ở [evidence-register.md](evidence-register.md).

Ngày 04/12/2026 đã thực hiện các ca bằng HTTP/MySQL thật trong phần Member 1, gồm cả KT4d. [Báo cáo đo được](reports/member-1.md) và [JSON minh chứng](reports/member-1-evidence.json) được lưu riêng; các kỳ vọng dưới đây vẫn là đặc tả, còn trình duyệt và xác minh của từng thành viên chờ bổ sung.

## Điều kiện chung

- Dùng bản mã/dataset xác định, lưu môi trường, thời điểm, run_id và biến thể nguồn. Tính kỳ vọng trước khi chạy.
- KT1/KT2 có thể dùng chung một lượt baseline. KT3 có thể sử dụng lượt đó làm lần đầu nếu nguồn/đích từ đó không bị thay đổi, hoặc chạy hai lượt mới giữ nguyên nguồn/đích.
- Kỳ vọng số đếm baseline chỉ áp dụng khi đích ban đầu rỗng và không có dữ liệu khác. Dùng môi trường riêng nếu cần; không xóa dữ liệu demo đang cần giữ.
- KT4 bắt đầu **sau khi hoàn thành KT3**. Tạo bản CSV biến thể riêng và ghi thay đổi MySQL trong môi trường thử; không sửa bộ mẫu/đáp án baseline để làm kết quả đạt.
- Chỉ đọc artifacts khi đã xuất đủ (`artifacts_ready`); cùng run_id cho dữ liệu trước/sau, nhật ký và actions. Không dùng audit metadata làm nội dung nghiệp vụ để so chạy lặp.

## KT1 — Liên kết và trùng

**Thực hiện:** Người 1 + Người 2. **Xác minh:** Người 3. **Mã việc:** D1-02, D2-02, D3-02.

1. Trước Extract, đếm CSV sau header và bảng MySQL: 60 + 60 dòng. Chỉ ra dòng 2 và 52 của CSV là hai bản SV001; dòng 53 là SV002 có mã/khoảng trắng cần chuẩn hóa.
2. Chạy baseline trên web. Raw phải giữ nguyên cả các bản sao và dòng sai, còn clean chuẩn hóa mã trước khi chọn phiên bản/khử trùng.
3. Theo SV001 qua raw → clean → đích. PAY001 và PAY051 là hai giao dịch khác nhau cùng SV001; cả hai phải còn.
4. Đối chiếu số giao dịch và tổng tiền riêng của SV001 từ snapshot/SQL đích, không chỉ từ tổng toàn hệ thống.

**Kỳ vọng:** SV001 có một hồ sơ; PAY001 = 10.000 và PAY051 = 510.000 VND, tổng **520.000 VND**. Dòng CSV trùng bị loại có lý do; không loại một thanh toán chỉ vì trùng student_code. Toàn baseline: 49 sinh viên, 54 giao dịch, 16.310.000 VND.

**Minh chứng:** raw của hai nguồn, clean, rejected, snapshot đích, truy vấn/đối chiếu riêng SV001 và ảnh web. Nguồn hiện có payment_id PK nên không tạo bản sao thanh toán cùng PK ở MySQL để thực hiện ca này.

## KT2 — Dòng lỗi và đối đếm

**Thực hiện:** Người 2 + Người 3. **Xác minh:** Người 1. **Mã việc:** D2-02/04, D3-02/04.

1. Từ cùng lượt baseline, tìm CSV dòng 54 có ngày sinh `31/02/2004`, dòng 55 thiếu mã và dòng 56 sai email.
2. Tìm PAY030 có ngày `31/02/2026`; PAY040 liên kết SV999 không tồn tại; PAY049 liên kết SV049 bị cách ly vì xung đột nguồn.
3. Từ nhật ký, truy ngược đúng nguồn/dòng hoặc ID và raw gốc. Phân biệt lỗi Transform với lỗi liên kết chỉ xác định được tại Load sau nạp sinh viên.
4. Đối đếm theo bảng bên dưới; xác nhận các dòng lỗi không vào dữ liệu nghiệp vụ, còn những dòng hợp lệ vẫn được nạp.

| Điểm đối chiếu | Phương trình baseline |
|---|---|
| Sinh viên sau Transform | 60 raw = 49 clean + 11 loại |
| Thanh toán sau Transform | 60 raw = 56 clean + 4 loại |
| Sau Load lần đầu | 105 ứng viên = 103 inserted + 2 rejected |
| Tổng dòng loại | 17 = 11 + 4 + 2 |
| Đích | 49 sinh viên + 54 thanh toán = 103 thực thể |

Đếm mỗi dòng theo một kết quả cuối tại mỗi bước; không cộng raw, clean và rejected như các tập độc lập. Nếu một dòng có nhiều lỗi thì không đếm thành nhiều dòng đầu vào. Phân loại riêng bản sao, bản cũ bị thay và nhóm xung đột.

**Minh chứng:** log/raw/clean/actions cùng run_id và bảng đối đếm hai nguồn. Khi rà nhật ký, kiểm tra khả năng chỉ ra khóa chuẩn hóa, bước lỗi, dòng được giữ khi bỏ bản sao và giá trị đích khi xung đột. Phần nào chưa được lưu trực tiếp phải ghi giới hạn hoặc tạo việc bổ sung, không ghi là đã có.

`03/04/2026` hợp lệ theo quy ước DD/MM/YYYY hiện tại và nghĩa là 03 tháng 04; không lấy kỳ vọng “ngày mơ hồ phải loại” từ bản nhóm trưởng để áp vào mã này. Chuỗi YYYYMMDD chưa nằm trong danh sách định dạng được nhận.

## KT3 — Chạy lại trên cùng nguồn và đích

**Thực hiện:** Người 1 + Người 3. **Xác minh:** Người 2. **Mã việc:** D1-03, D3-03/05.

1. Ghi lại lượt 1, bản chụp nguồn và snapshot đích. Giữ nguyên CSV đã upload, bảng nguồn và dữ liệu đích.
2. Chạy lượt 2. Không truncate, reset, seed lại hay khởi tạo đích rỗng giữa hai lượt.
3. So raw hai nguồn, toàn bộ trường nghiệp vụ và source_updated_at ở hai snapshot được sắp theo khóa. Kiểm tra khóa duy nhất, số giao dịch/tổng tiền theo từng sinh viên và toàn bộ đích; số dòng bằng nhau chưa đủ kết luận đúng.
4. Chạy script hiện có từ môi trường dev khi web thật đã mở:

```powershell
.venv\Scripts\python.exe -m scripts.verify_rerun
```

Script tạo **hai lượt riêng**, kiểm tra nguồn/snapshot/khóa/FK và tổng tiền toàn cục/từng sinh viên, không reset đích. Báo cáo tự sinh ở `evidence/rerun-<run_id_luot_2>.json` có comparison và hai bảng per_student. Bổ sung ảnh/thao tác web và nhận xét độc lập để hoàn thiện hồ sơ KT3; script không tự chụp ảnh hoặc xác nhận thay người kiểm tra.

**Kỳ vọng baseline:** hai lượt đều 49 sinh viên, 54 giao dịch, tổng 16.310.000 VND; lượt 2 có 103 unchanged và 2 rejected tại Load, không inserted/updated/version_only. Mỗi lượt vẫn có 17 dòng loại; audit được phép thêm lịch sử mới. Riêng SV001 vẫn 2 giao dịch/tổng 520.000 VND.

**Minh chứng:** cả hai run_id, báo cáo script, snapshot/raw tương ứng, đối chiếu theo sinh viên và nhận xét độc lập của Người 2. Nếu đích ban đầu có dữ liệu khác, ghi điều kiện thực tế và kiểm tra tính ổn định thay vì ép về số baseline.

## KT4 — Cập nhật và xung đột theo phiên bản

**Thực hiện:** Người 1 + Người 2. **Xác minh:** Người 3. **Mã việc:** D1-04, D2-02/03, D3-05.

Bắt đầu từ baseline đã hoàn tất KT3, trong môi trường thử riêng. Chọn **SV005** vì chỉ có một dòng của khóa đó trong CSV, tránh vô tình tạo xung đột với một bản sao còn giữ phiên bản cũ. Các khóa ngoài ca này giữ nguyên; biến thể tên vẫn phải hợp lệ.

| Ca con | Thay đổi nguồn và thứ tự | Kỳ vọng |
|---|---|---|
| KT4a — Nguồn mới hơn | Đổi full_name của SV005 trong CSV biến thể và đặt updated_at=2026-04-01T00:00:00Z. Đổi PAY001 từ 10.000 thành 12.345 VND, cùng phiên bản mới đó. Upload tệp biến thể rồi chạy | Cập nhật đúng 2 thực thể, không thêm khóa; SV005 đổi tên, PAY001 thành 12.345. Đích vẫn 49/54; tổng thành **16.312.345 VND** |
| KT4b — Cùng phiên bản xung đột | Sau KT4a, giữ CSV biến thể. Đổi PAY001 thành 99.999 nhưng giữ updated_at=2026-04-01T00:00:00Z rồi chạy | PAY001 ở đích vẫn 12.345; có TARGET_CONFLICT, action conflict; số lượng và tổng tiền giữ như sau KT4a |
| KT4c — Phiên bản cũ | Sau KT4b, đặt PAY001 thành 10.000, updated_at=2026-03-01T00:00:00Z rồi chạy | action stale; không ghi đè PAY001 mới; tổng vẫn 16.312.345 VND |

KT4a có 2 updated, 101 unchanged, 2 rejected tại Load; KT4b có 1 conflict, 102 unchanged, 2 rejected và tổng 18 dòng loại; KT4c có 1 stale, 102 unchanged, 2 rejected và tổng 17 dòng loại. Đây là kỳ vọng cho đúng chuỗi ca trên với các nguồn khác không đổi, chưa phải kết quả đo.

Có thể bổ sung ca version_only: sau KT4c, trả nguồn PAY001 về nội dung 12.345 đang ở đích nhưng tăng updated_at hơn 2026-04-01; kỳ vọng chỉ tiến mốc phiên bản, nội dung/tổng tiền không đổi.

**Minh chứng:** snapshot trước/sau từng ca con, CSV biến thể, thay đổi MySQL đã thực hiện, raw nguồn, actions và nhật ký xung đột. Giá trị cũ/mới được đối chiếu từ snapshot đúng lượt nếu nhật ký chưa lưu trực tiếp cả hai phía.

Không áp kỳ vọng “mọi giao dịch đổi tiền đều bị từ chối” của bản nhóm trưởng vào KT4a: chính sách hiện tại cho cập nhật phiên bản mới hơn. Muốn đổi sang chính sách đó cần quyết định riêng và sửa đồng bộ mã/tests/tài liệu.

## Câu hỏi bảo vệ dùng chung

- Vì sao Extract phải giữ cả dòng sai/trùng? Đối đếm đủ nguồn bằng cách nào khi đích có ít dòng hơn?
- Vì sao hai thanh toán cùng sinh viên vẫn được giữ? Số dòng giảm khi nào là đúng, khi nào là mất dữ liệu?
- Vì sao cùng số dòng chưa chứng minh chạy lại đúng? Các trường/khóa/tổng tiền nào phải so?
- Vì sao cần updated_at và tách nó khỏi thời điểm ETL? Nguồn mới/cũ/cùng phiên bản khác nhau thế nào?
- Nếu log/tệp xuất lỗi sau commit, dữ liệu đã nạp có thực sự rollback không?
