# Kế hoạch phối hợp 3 thành viên

Bắt đầu tại [mục lục tài liệu](README.md). Khung đã có nhiều chức năng; đọc [trạng thái](project-status.md) trước khi nhận việc để tránh viết lại. Tệp chung và chủ trì nằm ở [shared-files.md](shared-files.md).

## Gán người và mốc thật

| Vai trò | Tên thành viên | Phụ trách chính | Phiếu công việc |
|---|---|---|---|
| Người 1 | Chưa gán | Dữ liệu, DB, Extract/Load, môi trường | [D1-01 đến D1-06](tasks/member-1.md) |
| Người 2 | Chưa gán | Transform, runner, API điều phối, tổng hợp | [D2-01 đến D2-06](tasks/member-2.md) |
| Người 3 | Chưa gán | Web, API kết quả, trải nghiệm và demo | [D3-01 đến D3-06](tasks/member-3.md) |

Hạn nộp: **chưa có**. Mốc ghép lần đầu: **chưa có**. Mốc chốt mã và diễn tập: **chưa có**. Cả nhóm điền trước khi triển khai phần tiếp theo; không tự coi lịch 14 ngày trong bối cảnh cũ là hạn thật.

## Thứ tự triển khai và phụ thuộc

| Mốc | Người 1 | Người 2 | Người 3 | Điều kiện qua mốc |
|---|---|---|---|---|
| A — Hiểu nền | D1-01/02 | D2-01 | D3-01 | Cả ba chạy được, chốt quy tắc và hiểu dataset |
| B — Kiểm chứng/hoàn thiện | D1-03/04 | D2-02/04 | D3-02/04 | Luồng dữ liệu/contract khớp, lỗi tìm thấy có bản sửa và test |
| C — Ngoại lệ và minh chứng | D1-05 | D2-03 | D3-03/05 | Chạy lặp, lỗi và trạng thái có bằng chứng đúng tình huống |
| D — Bàn giao | D1-06 | D2-05/06 | D3-06 | Báo cáo/gói nộp, máy khác chạy được và cả ba bảo vệ được |

Bài kiểm thử MySQL tự động đã được chuẩn bị; mỗi người vẫn phải hiểu và thực hiện phần nghiệm thu của mình. Migration đã có, không còn là công việc phải tạo từ đầu.

## Ranh giới API và kiểm tra chéo

- Người 1 chủ trì `api/sources.py`; Người 3 phối hợp upload/preview.
- Người 2 chủ trì `api/runs.py`, `health.py`, `schemas.py`, `common.py`, `routes.py` và tích hợp chung.
- Người 3 chủ trì `api/results.py` và giao diện; đổi response phối hợp Người 2.
- Người 1 kiểm tra tính đúng dữ liệu của UI; Người 2 kiểm tra tác động API/transaction; Người 3 kiểm tra thông báo và cách người dùng quan sát kết quả.

Mỗi nhiệm vụ bàn giao: mã việc, tệp thay đổi, đầu ra, lệnh kiểm tra/kết quả, run_id/minh chứng và phần còn chờ. Xem [CONTRIBUTING](../CONTRIBUTING.md).

## Công việc chung không được bỏ sót

- [ ] Gán tên, lịch, người tổng hợp và quy cách nộp thật.
- [ ] Mỗi người viết phần báo cáo mình phụ trách; Người 2 hợp nhất.
- [ ] Phần lý thuyết và so sánh có nguồn chính thức, nhận xét phù hợp dự án.
- [ ] Chọn minh chứng có nguồn/run_id và phân biệt kỳ vọng với kết quả đo.
- [ ] Cài lại trên máy khác, rà README và tập toàn bộ demo.
- [ ] Đối chiếu [checklist đề bài](requirements-checklist.md) trước khi nộp.
