# Sổ theo dõi minh chứng và bàn giao

Mẫu dùng chung từ 01/12/2026. Chưa điền kết quả thay cho các thành viên. Hướng dẫn thực hiện ở [acceptance-cases.md](acceptance-cases.md); kết quả kiểm thử nền đã có ở [verification.md](verification.md).

Phân công cập nhật 04/12/2026: **Người 1 — Lâm Đức Bảo (B24DCCC033); Người 2 — Nguyễn Hoài Nam (B24DCCC211), nhóm trưởng; Người 3 — Dương Văn Nguyên (B24DCCC219)**. Vai trò xác minh độc lập và trạng thái các ca không đổi.

## Trạng thái ghi nhận

- **Chưa đạt:** chưa thực hiện hoặc kết quả còn sai; ghi rõ “chưa kiểm thử” nếu chưa chạy.
- **Đã làm nhưng thiếu minh chứng:** đã triển khai/thử, còn thiếu tệp, điều kiện tái tạo hoặc xác minh độc lập.
- **Đã có minh chứng:** đủ đầu vào, kỳ vọng, kết quả thực tế và nhận xét; người xác minh đã đối chiếu.

Không chuyển sang “đã có minh chứng” chỉ vì có chức năng trong mã, có một ảnh thành công hoặc test khác đã xanh. Ca được định nghĩa sau các lượt test cũ không tự nhận minh chứng từ những lượt đó nếu chưa đối chiếu phạm vi.

## Sổ ca nghiệm thu

Ngày 04/12/2026: đã thu minh chứng tự động qua HTTP/MySQL trong phần Member 1, xem [báo cáo](reports/member-1.md), [JSON tổng hợp](reports/member-1-evidence.json) và [rerun độc lập](reports/member-1-rerun.json). Danh sách người trong bảng là phân công của ca; không xác nhận Nam/Nguyên đã trực tiếp thao tác hoặc kiểm tra. Ảnh trình duyệt, máy khác và ký nhận độc lập còn chờ, nên giữ mức “đã làm nhưng thiếu minh chứng”.

Ngày **05/12/2026**, phần Member 3 được gộp vào nhánh riêng Bảo để bàn giao Nam. Kết quả triển khai/test được ghi ở [báo cáo D3](reports/member-3.md) và [verification](verification.md); không thay các run_id KT trong bảng hoặc tự chuyển trạng thái nghiệm thu. Bản API mới chặn artifacts của lượt failed/chưa đủ tệp; khi chạy lại ca lỗi, ghi mã HTTP 409 cùng nhật ký DB/log và phiên bản mã. Nguyên bổ sung ảnh/thao tác bản UI mới; Nam và Bảo xác minh đúng phần đã phân công. Minh chứng sinh ở evidence không tự đi theo Git, cần chọn và gửi kèm đúng phiên bản.

Cùng ngày, sau nâng cấp UX đã có Edge tự động và ảnh desktop/mobile, bộ cục bộ 32/1 và MySQL 47/1 chạy trên máy Bảo. Cặp browser MySQL `e9465ea6-eef7-44e8-9b0a-a45206bc8c68` → `885ac0d4-b0e5-4714-b8a4-d26ec7e48637` giữ nguyên dữ liệu ở trạng thái sau KT4. [JSON tuyển chọn](reports/ui-refresh-evidence.json) ghi scope/phiên bản làm việc; đây không phải baseline mới, full acceptance hoặc xác nhận độc lập. Giữ nguyên trạng thái các ca bên dưới tới khi người được giao xác minh thực hiện.

| Ca | Phụ trách theo kế hoạch | Người xác minh | run_id / tệp minh chứng | Trạng thái | Nhận xét / việc còn thiếu |
|---|---|---|---|---|---|
| KT1 | Lâm Đức Bảo + Nguyễn Hoài Nam | Dương Văn Nguyên | 2dc22561-75ca-43fe-8742-e86dec8cba68; reports/member-1-evidence.json | Đã làm nhưng thiếu minh chứng | Kết quả máy đạt; chờ Nguyên xác minh và ảnh web |
| KT2 | Nguyễn Hoài Nam + Dương Văn Nguyên | Lâm Đức Bảo | Cùng run KT1; reports/member-1-baseline-rejections.json, data/expected/record-outcomes.csv | Đã làm nhưng thiếu minh chứng | Đúng 17 dòng/lý do; cần các thành viên đọc và xác nhận phần việc theo kế hoạch |
| KT3 | Lâm Đức Bảo + Dương Văn Nguyên | Nguyễn Hoài Nam | 2dc22561-75ca-43fe-8742-e86dec8cba68 → 7f2e4329-1b12-4293-9a99-a37b2452a931 | Đã làm nhưng thiếu minh chứng | Snapshot/tổng theo sinh viên không đổi; chờ Nam xác minh và Nguyên thao tác web |
| KT4a/b/c/d | Lâm Đức Bảo + Nguyễn Hoài Nam | Dương Văn Nguyên | 1622f9df… / 06986b26… / 83ea3408… / 777de053…; UUID đầy đủ trong reports/member-1-evidence.json | Đã làm nhưng thiếu minh chứng | Máy đã đo đủ cập nhật/xung đột/cũ hơn/version_only; chờ Nguyên xác minh |

Các trạng thái trên dành cho hồ sơ ca cụ thể; không phủ nhận kết quả kiểm thử tự động đã ghi trong verification.md. Mốc thực thi UTC nằm trong JSON tổng hợp (04/12/2026 theo Asia/Bangkok); người xác minh bổ sung ngày và nhận xét của mình sau khi thực hiện, không ký nhận dựa trên tên đã gán.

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
