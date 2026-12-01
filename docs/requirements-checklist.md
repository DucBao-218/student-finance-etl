# Checklist đối chiếu đề và bàn giao

Nguồn bắt buộc: assignment.pdf trang 1 (yêu cầu chung), trang 2 (Chủ đề 02), trang 9 (đánh giá). Ô trống dưới đây là **nghiệm thu của nhóm**, không có nghĩa mã nguồn chưa có chức năng đó.

Mỗi dòng được theo dõi bằng ba mức: **chưa đạt** (ghi rõ chưa thử hay còn sai), **đã làm nhưng thiếu minh chứng**, **đã có minh chứng**. Chỉ đánh ô khi có đầu ra, cách tái tạo và xác minh; ghi mã ca/run_id ở [sổ minh chứng](evidence-register.md). Các ô không được tự đánh chỉ vì bài test khác đã đạt.

| Đạt | Yêu cầu | Nền hiện có | Người tập hợp minh chứng |
|---|---|---|---|
| ☐ | Trình bày ETL, làm sạch, mapping, trùng và chất lượng | Code và tài liệu thiết kế | Người 2, D2-05 |
| ☐ | So sánh script/tại chỗ/cloud | Chưa có phần báo cáo so sánh hoàn chỉnh | Người 2, D2-05 |
| ☐ | Hai nguồn khác định dạng, đọc thật | CSV + MySQL nguồn | Người 1, D1-01/D1-03 |
| ☐ | ETL bằng Python, chuẩn hóa mã/ngày | extract/transform/load | Người 2, D2-02/D2-04 |
| ☐ | Xử lý sai/trùng, quy định khóa và cập nhật | Rules, PK/FK, chọn phiên bản | Người 1/2, D1-04/D2-02 |
| ☐ | Nạp vào database tổng hợp | MySQL đích, transaction | Người 1, D1-03/D1-05 |
| ☐ | Nhật ký dòng bị loại | DB + rejected.json có dữ liệu gốc và lý do | Người 2/3, D2-04/D3-04 |
| ☐ | Ít nhất 50 bản ghi, gồm hợp lệ/sai/trùng | 60 + 60 dòng giả lập | Người 1, D1-02 |
| ☐ | Lưu kết quả từng bước | Artifacts theo run_id | Người 2/3, D2-04/D3-02 |
| ☐ | Chạy ít nhất hai lần, không thêm trùng ngoài ý muốn | Test chạy lặp, verify_rerun | Người 1/3, D1-03/D3-05 |
| ☐ | Trao đổi dữ liệu thật, không chỉ hình giao diện | Web → API → ETL → DB | Người 3, D3-03/D3-05 |
| ☐ | Ít nhất một lỗi/ngoại lệ được kiểm thử | Có test lỗi/rollback; cần chọn bằng chứng nộp | Người 1/2, D1-05/D2-03 |
| ☐ | Dữ liệu giả lập, không dùng dữ liệu cá nhân trái phép | Dataset example.test | Người 1, D1-02 |
| ☐ | Báo cáo bài toán/kiến thức/kiến trúc/luồng | Có tài liệu nền, chưa có báo cáo hoàn chỉnh | Cả nhóm, Người 2 tổng hợp |
| ☐ | Mã nguồn/cấu hình/dữ liệu | Có trong repository | Cả nhóm |
| ☐ | Hướng dẫn cài đặt, chạy lại | README và onboarding | Người 1; mỗi người thử trên máy mình |
| ☐ | Bằng chứng kiểm thử và nhận xét | Test results và verification; cần bộ minh chứng nộp | Cả nhóm |
| ☐ | Từng thành viên hiểu toàn demo | Có câu hỏi bảo vệ theo vai trò | Cả nhóm diễn tập |

Nhóm yêu cầu thêm giao diện web dùng kết quả thật; bố cục UI, framework, Docker, migration/CI và số 120 dòng là lựa chọn thiết kế của nhóm. Không ghi chúng thành các yêu cầu nguyên văn của giảng viên.

Được dùng AI hỗ trợ nhưng phải kiểm tra, giải thích và điều chỉnh được giải pháp. Việc nêu công cụ hỗ trợ được đề khuyến khích; nhóm thống nhất cách ghi trong báo cáo.

## Nối yêu cầu với các ca chính

| Nhóm yêu cầu | Ca/minh chứng |
|---|---|
| Hai nguồn, chuẩn hóa, liên kết, bản sao | KT1 + raw/clean/đích đúng run_id |
| Dữ liệu sai, log loại, chất lượng và đối đếm | KT2 + nhật ký/nguồn gốc/phương trình số dòng |
| Lưu từng bước và chạy ít nhất hai lần không sinh trùng | KT3 + hai bộ snapshot và báo cáo kiểm chứng |
| Chính sách cập nhật, phiên bản và xung đột | KT4 + biến thể và trước/sau từng ca con |
| Trao đổi thật qua web/API | Thao tác KT1–KT4 của Người 3 + đối chiếu MySQL/ảnh |
| Báo cáo, so sánh, cài lại và hiểu từng thành viên | Hồ sơ riêng theo team-plan; KT1–KT4 không tự thay thế các phần này |

Chi tiết [acceptance-cases.md](acceptance-cases.md) là thiết kế nghiệm thu của nhóm; không phải toàn bộ ca đều do giảng viên quy định.
