# Phiếu Người 3 — Giao diện, kết quả và trải nghiệm demo

Người nhận: **chưa gán tên**. Bạn dùng cùng ứng dụng Python, không cần tạo dự án frontend riêng.

## Mục tiêu và phần đã có

Người xem phải thao tác được, hiểu dữ liệu đã thay đổi thế nào và truy vết kết quả thật. Đã có trang web, upload, preview, nút chạy, trạng thái, lịch sử, xem/tải JSON, tra cứu đích. Nhiệm vụ tiếp theo là cải thiện trải nghiệm và kiểm chứng trên trình duyệt.

Đọc theo thứ tự:

1. Chạy luồng trong README; đọc api-contract.md và đáp án bộ mẫu.
2. `app/templates/index.html`, `app/static/app.js`, `app/static/app.css`.
3. `app/api/results.py`, `schemas.py`, `common.py`; trao đổi với Người 1 về upload trong sources.py.
4. `tests/test_api.py` và các trạng thái ở runner/contract để hiểu dữ liệu giao diện nhận.

## Công việc theo thứ tự

| Mã | Việc cụ thể | Bàn giao | Điều kiện hoàn thành |
|---|---|---|---|
| D3-01 | Tự chạy toàn luồng trên trình duyệt, rà desktop/mobile, trạng thái rỗng/đang tải/lỗi | Danh sách lỗi/ảnh và bản sửa cần thiết | Không tràn bảng khó dùng, nút/nhãn dễ hiểu, thao tác bàn phím chính thực hiện được |
| D3-02 | Hoàn thiện cách xem dữ liệu trước/sau cho một bản ghi và lý do loại | Giao diện đối chiếu có ví dụ hợp lệ, chuẩn hóa, sai/trùng | Dữ liệu lấy từ artifacts đúng run_id; chuyển lượt không còn giữ preview của lượt cũ; có dòng/ID nguồn |
| D3-03 | Kiểm tra upload lỗi, bấm chạy nhiều lần/hai tab, refresh và xem kết quả khi hoàn tất | Bảng thao tác, trạng thái mong đợi/thực tế và run_id | Không có số liệu/progress giả; không mất lịch sử; hiển thị rõ lỗi và cảnh báo xuất tệp sau commit |
| D3-04 | Hoàn thiện lịch sử, nhật ký loại và tra cứu để phục vụ demo | API kết quả/UI và test liên quan | Có thể tìm lượt, xem/tải dữ liệu gốc và lý do; số liệu khớp MySQL/audit; giới hạn hiển thị được nói rõ |
| D3-05 | Cùng Người 1 chọn minh chứng hai lần chạy, chuẩn bị kịch bản trình diễn | Bộ ảnh/chú thích, thứ tự thao tác và lời giải thích | Chứng minh được cả hai nguồn, ba bước, lỗi và chạy lại; không reset đích giữa hai lượt |
| D3-06 | Viết phần giao diện/tích hợp/kiểm thử thao tác và tổng hợp slide nếu nhóm cần | Phần báo cáo, hướng dẫn thao tác và slide theo quy cách nộp thực tế | Nội dung dựa trên sản phẩm đang chạy, nêu giới hạn và cả ba diễn tập được |

D3-01 làm trước D3-02; thống nhất nhu cầu response với Người 2 trước khi đổi API. D3-03 phối hợp D2-03; D3-05 cần D1-03. D3-06 viết dần nhưng cập nhật ảnh/lời demo theo bản cuối.

D3-02 là hoàn thiện cách trình bày sản phẩm nhóm đã chọn; giảng viên yêu cầu lưu từng bước, không bắt buộc một bố cục so sánh cụ thể. Phân trang/lọc nâng cao là cải tiến sau phần thiết yếu, không cần mở rộng dashboard thành hệ quản lý học phí đầy đủ.

## Ranh giới và cách kiểm tra

- Chủ trì templates/static và `app/api/results.py`; API nguồn Người 1, API chạy/lịch sử và schemas Người 2.
- Dùng textContent/DOM an toàn để hiển thị dữ liệu nguồn. Không chèn raw dữ liệu vào HTML.
- Dùng trạng thái backend; `artifacts_ready` cho biết các tệp đã đủ. Không tạo thanh tiến độ phần trăm giả.
- Dữ liệu tổng tiền là thanh toán đã nạp; không gắn nhãn “đã đóng đủ” khi chưa có nghĩa vụ học phí.
- Chạy `python -m scripts.check`; API tests kiểm tra dữ liệu/response, vẫn cần thao tác trên trình duyệt thật.

## Checklist bàn giao và bảo vệ

- [ ] D3-01 đến D3-06 có kết quả/ảnh hoặc ghi rõ phần còn chờ.
- [ ] Chạy thật trên trình duyệt; kiểm tra ít nhất một màn hình hẹp và thao tác bàn phím.
- [ ] Xem lịch sử sau refresh, đổi run_id và tải artifacts không bị lẫn lượt.
- [ ] Giải thích được mỗi màn hình lấy dữ liệu từ endpoint nào.
- [ ] Giải thích được frontend khóa nút chưa đủ để chống chạy đồng thời và HTTP 202 chưa phải ETL hoàn tất.
