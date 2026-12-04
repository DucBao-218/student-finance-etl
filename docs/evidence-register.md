# Sổ theo dõi minh chứng và bàn giao

Mẫu dùng chung từ 01/12/2026. Chưa điền kết quả thay cho các thành viên. Hướng dẫn thực hiện ở [acceptance-cases.md](acceptance-cases.md); kết quả kiểm thử nền đã có ở [verification.md](verification.md).

Phân công cập nhật 04/12/2026: **Người 1 — Lâm Đức Bảo (B24DCCC033); Người 2 — Nguyễn Hoài Nam (B24DCCC211), nhóm trưởng; Người 3 — Dương Văn Nguyên (B24DCCC219)**. Vai trò xác minh độc lập và trạng thái các ca không đổi.

## Trạng thái ghi nhận

- **Chưa đạt:** chưa thực hiện hoặc kết quả còn sai; ghi rõ “chưa kiểm thử” nếu chưa chạy.
- **Đã làm nhưng thiếu minh chứng:** đã triển khai/thử, còn thiếu tệp, điều kiện tái tạo hoặc xác minh độc lập.
- **Đã có minh chứng:** đủ đầu vào, kỳ vọng, kết quả thực tế và nhận xét; người xác minh đã đối chiếu.

Không chuyển sang “đã có minh chứng” chỉ vì có chức năng trong mã, có một ảnh thành công hoặc test khác đã xanh. Ca được định nghĩa sau các lượt test cũ không tự nhận minh chứng từ những lượt đó nếu chưa đối chiếu phạm vi.

## Sổ ca nghiệm thu

| Ca | Người thực hiện | Người xác minh | run_id / tệp minh chứng | Trạng thái | Nhận xét / việc còn thiếu |
|---|---|---|---|---|---|
| KT1 | Lâm Đức Bảo + Nguyễn Hoài Nam | Dương Văn Nguyên | Chưa ghi | Chưa đạt | Chưa thu/xác minh hồ sơ KT1 của nhóm |
| KT2 | Nguyễn Hoài Nam + Dương Văn Nguyên | Lâm Đức Bảo | Chưa ghi | Chưa đạt | Chưa thu/xác minh hồ sơ KT2 của nhóm |
| KT3 | Lâm Đức Bảo + Dương Văn Nguyên | Nguyễn Hoài Nam | Chưa ghi hai run_id | Chưa đạt | Chưa thu/xác minh hồ sơ KT3 của nhóm |
| KT4a/b/c | Lâm Đức Bảo + Nguyễn Hoài Nam | Dương Văn Nguyên | Chưa ghi từng run_id | Chưa đạt | Chưa thực hiện chuỗi biến thể đã mô tả |

Các trạng thái trên dành cho hồ sơ ca cụ thể; không phủ nhận kết quả kiểm thử tự động đã ghi trong verification.md. Danh sách người thực hiện/xác minh đã được gán; điền thời điểm, đường dẫn và nhận xét sau khi thực hiện.

## Phiếu một lần thực hiện

```text
Mã minh chứng: KT?-ngay-thu-tu
Mã ca / ca con và mã việc D1/D2/D3:
Người thực hiện / người xác minh:
Thời điểm, phiên bản mã và môi trường:
Nguồn/dataset hoặc biến thể, vị trí lưu/cách tái tạo:
Điều kiện đích ban đầu và lượt chạy liên quan:
Các bước/lệnh hoặc truy vấn:
Kết quả mong đợi, được xác định trước khi chạy:
Kết quả thực tế:
run_id (ghi đủ cả hai lượt nếu KT3):
Đường dẫn raw / clean / rejected / actions / snapshot / ảnh / báo cáo:
Đối đếm từng nguồn và số liệu theo sinh viên nếu ca yêu cầu:
Sai lệch, giới hạn và việc cần sửa:
Trạng thái / nhận xét độc lập của người xác minh / ngày xác minh:
```

Có thể tập hợp thủ công tại `evidence/KT1/<run_id>/`, `evidence/KT2/<run_id>/`…; đây là quy ước đề xuất, không phải tệp mà ứng dụng đã tự xuất. App giữ artifacts ở `artifacts/<run_id>/`; script verify_rerun giữ báo cáo ở vị trí nó in ra. Sổ có thể trỏ tới các vị trí đó, không cần đổi tên/move bản gốc.

## Phiếu bàn giao một công việc

```text
Mã việc:
Người giao / người nhận kiểm tra:
Tệp mã, cấu hình và tài liệu thay đổi:
Đầu ra được bàn giao và đầu vào cần người khác cung cấp:
Mã ca KT liên quan / lệnh kiểm tra / kết quả:
Minh chứng / run_id:
Phần còn chờ, lỗi còn biết và người hỗ trợ:
Người nhận xác minh / yêu cầu sửa / ngày xác nhận:
```

Ghi đóng góp dựa trên phần đã thực hiện, sửa lỗi, rà soát và xác minh. Khi chuyển người hoặc đổi thiết kế, cập nhật nhật ký trong [team-plan.md](team-plan.md). Trước khi nộp, chọn minh chứng cần thiết và rà dữ liệu/mật khẩu; các thư mục sinh ra hiện bị Git ignore mặc định.
