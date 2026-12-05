# Trạng thái dự án và phần còn lại

Mốc bàn giao nền chung: 30/11/2026. Đây là trạng thái của mã trong repository, không phải xác nhận cả nhóm đã hoàn thành bài tập lớn.

Ngày 01/12/2026: đợt kết hợp kế hoạch nhóm trưởng thêm KT1–KT4, xác minh độc lập, sổ minh chứng và nhật ký đổi phân công; đợt đó chỉ sửa tài liệu. Sau đó đã rà soát bàn giao và chạy lại kiểm tra cục bộ: 21 bài đạt, 1 bỏ qua. Mã nghiệp vụ/dataset/schema giữ nguyên. Bộ MySQL 31 bài đạt là kết quả 30/11; chưa chạy lại 01/12 vì Docker Engine không hoạt động. Chi tiết và giới hạn ở verification.md.

Repository hiện có nhánh main và remote origin; chưa kiểm tra quyền clone của từng thành viên. [Ghi chú bàn giao](handoff.md) nêu việc chốt bản giao và bước khởi động của nhóm.

Ngày **04/12/2026**: đã gán đủ ba thành viên: **Lâm Đức Bảo — B24DCCC033 (Người 1); Nguyễn Hoài Nam — B24DCCC211 (Người 2, nhóm trưởng); Dương Văn Nguyên — B24DCCC219 (Người 3)**. Nhóm trưởng phụ trách Transform, điều phối/backend, tổng hợp và chốt bản bàn giao. Lần này chỉ cập nhật phân công/tài liệu, không thay mã hoặc ghi thêm kết quả kiểm thử/nghiệm thu.

Sau phân công, ngày **04/12/2026** đã triển khai phần kỹ thuật Member 1: sandbox riêng, manifest 120 dòng, đối soát toàn bộ dữ liệu/từng sinh viên, script thu minh chứng HTTP và báo cáo/ERD. Kết quả mới: **30 bài cục bộ đạt, 43 bài trong bộ gồm MySQL đạt**, mỗi bộ 1 skipped. KT1–KT4 và lỗi có run_id thật; Nam/Nguyên chưa xác minh, trình duyệt và cài máy khác còn chờ. Xem [báo cáo Member 1](reports/member-1.md), không hiểu rằng kết quả 30/11/01/12 ở trên là kết quả mới nhất.

Ngày **05/12/2026**: rà soát phần Member 3 và các điểm nối UI–API–ETL. Đã sửa cách ghép bằng chứng để tra cứu theo khóa tuyến tính thay vì quét lặp, giữ chính xác hai số lẻ của tổng tiền dashboard, và giới hạn chiều cao nhật ký. Results API chỉ cho liệt kê/tải artifacts khi run completed và đủ tệp; có test API cho HTTP 409 trước khi sẵn sàng. Đã cập nhật script nghiệm thu MySQL của Member 1 để xử lý 409 artifacts trong ca thất bại. Sau đó bộ Compose MySQL 8.4.13 đạt **47 passed, 1 skipped**; test concurrency MySQL chạy riêng đạt **1 passed, 0 skipped**. Stack cô lập đã được dọn. Walkthrough trình duyệt, acceptance sandbox Member 1 và xác minh độc lập vẫn còn chờ. Báo cáo [Member 3](reports/member-3.md) và [verification](verification.md) ghi chi tiết.

**Chuẩn bị bàn giao Người 2 ngày 05/12/2026:** mã Member 3 ở `c28f80f` đã gộp vào nhánh riêng `B24DCCC033-Bao`; tại thời điểm rà soát, `main` vẫn ở `a066472`. Sau đó người dùng yêu cầu nâng cấp trải nghiệm web: đã có ba khu vực, kéo thả CSV, bộ lọc lịch sử và thẻ đối chiếu/nhật ký/tệp, dùng Lucide SVG cục bộ. Kiểm tra cục bộ đạt **32 passed, 1 skipped**; khi Docker Engine hoạt động trở lại đã chạy bộ gồm MySQL trên máy Bảo, đạt **47 passed, 1 skipped**. Edge tự động kiểm tra desktop/mobile và chạy hai lượt trên sandbox MySQL hiện có, giữ nguyên toàn bộ dữ liệu nghiệp vụ 49/54, tổng 16.312.345 VND. Xem [verification](verification.md) và [minh chứng UI](reports/ui-refresh-evidence.json). Đây chưa phải nghiệm thu độc lập; bản nâng cấp/tài liệu cần commit/push trước khi Nam nhận theo [bàn giao](handoff.md).

| Người tiếp tục | Trọng tâm tiếp theo | Điều kiện chốt |
|---|---|---|
| Nam — Người 2 | D2-01…D2-06, xác nhận contract artifacts/collector, tích hợp và báo cáo chung | Kết quả kiểm tra, nhận xét độc lập và gói nộp khớp phiên bản mã |
| Nguyên — Người 3 | Walkthrough, kiểm tra ngoại lệ trên web, minh chứng KT và hoàn thiện báo cáo D3 | Các việc D3 còn chờ trong báo cáo có kết quả/ảnh đúng run_id, được kiểm tra chéo |
| Bảo — Người 1 | Hỗ trợ MySQL/full acceptance sau đổi API và kiểm tra chéo giao diện | Đối chiếu dữ liệu/ảnh/snapshot, ghi nhận lỗi hoặc kết quả thực tế |

Phần triển khai D3 đã có, chưa đồng nghĩa toàn bộ D3 đã nghiệm thu. Đợt bàn giao không chuyển các việc giao diện/ảnh của Nguyên sang Nam và không xác nhận thay thành viên.

Người dùng đã chốt phần màu, hover và highlight nền của bản UX ngày 05/12. Hồ sơ bàn giao hiện chỉ rõ thứ tự Nam nhận bản tích hợp, dựng trên máy riêng, tiếp tục D2 và phối hợp các ca còn thiếu; xem checklist trong [handoff](handoff.md). Phần đã chốt là trải nghiệm hiển thị, các mục nghiệm thu độc lập bên dưới vẫn giữ đúng trạng thái.

## Đã có, không cần viết lại từ đầu

| Phần | Vị trí | Việc tiếp theo |
|---|---|---|
| Môi trường Python/Docker theo lockfile | pyproject, uv.lock, Dockerfile, Compose | Mỗi máy tự dựng và ghi nhận kết quả |
| Cấu hình chung và kết nối | config.py, db/session.py | Kiểm tra biến/cổng phù hợp máy |
| Schema đích và migration 0001 | db/models.py, migrations/ | Chỉ thêm migration khi có thay đổi đã thống nhất |
| Contract ETL và response API | contracts.py, api/schemas.py | Giữ tương thích, bổ sung khi có nhu cầu cụ thể |
| Extract–Transform–Load cơ bản | app/etl/ | Đọc hiểu, bổ sung ca kiểm thử, sửa lỗi tìm thấy |
| Lịch sử, dòng loại, artifacts và khóa | runner.py, models.py, artifacts.py | Kiểm chứng thao tác ngoài bộ test và thu minh chứng |
| Web upload/chạy/xem dữ liệu và đối chiếu bản ghi | templates/, static/, api/ | Kiểm chứng đối chiếu đúng run_id trên trình duyệt, kiểm tra ngoại lệ và sửa lỗi phát hiện |
| Dataset/đáp án độc lập | data/, sql/ | Giải thích và kiểm tra được kết quả |
| Kiểm tra cục bộ/MySQL/CI | scripts/check.py, compose.test.yaml, .github/ | Chạy cùng quy trình trên máy thành viên và khi ghép mã |

## Đã kiểm chứng tới đâu

Xem [verification.md](verification.md) để biết số bài và môi trường đã chạy. Bộ MySQL dùng service riêng, database tên ngẫu nhiên, không dùng volume/cổng demo. TestClient gọi API thật nhưng chưa thay thế thao tác trực quan trên trình duyệt và cài đặt trên máy thành viên khác.

Đã có artifacts trong thư mục làm việc không đồng nghĩa toàn bộ nghiệm thu hoàn tất. Chỉ ghi đạt trong checklist khi có bằng chứng đúng tình huống.

## Công việc cần làm trước khi nộp

- [x] Gán nhóm trưởng vào Người 2, chủ trì tích hợp và tổng hợp/chốt bản bàn giao.
- [x] Xác nhận họ tên, mã sinh viên và vai trò của cả ba thành viên.
- [ ] Thống nhất hạn nộp và mốc ghép mã.
- [ ] Cả ba tự chạy demo và giải thích ít nhất một dòng sai/trùng.
- [ ] Xác nhận các mặc định trong data-rules.md phù hợp phạm vi nhóm chọn.
- [ ] Lưu minh chứng hai lượt qua HTTP/web thật, không reset giữa hai lượt.
- [ ] Thực hiện/xác minh KT1–KT4 theo [acceptance-cases.md](acceptance-cases.md), điền [sổ minh chứng](evidence-register.md); không tự coi kết quả test nền là bộ ca mới đã đạt.
- [ ] Thử lỗi/ngoại lệ có chủ đích và ghi nhận hành vi trên MySQL.
- [ ] Kiểm chứng phần đối chiếu trước/sau, thông báo và thao tác web đã triển khai; sửa lỗi nếu có và lưu ảnh.
- [ ] Soạn báo cáo, phần so sánh script/tại chỗ/cloud, nhận xét và tài liệu tham khảo.
- [ ] Cài trên máy khác, diễn tập bảo vệ và kiểm tra gói nộp.

Phần HTTP tự động của mục hai lượt đã có; phần thao tác web và xác minh độc lập vẫn giữ ô chưa hoàn tất. D1-06 đã có báo cáo/ERD/hướng dẫn, còn chờ người khác dựng trên máy riêng.

## Phát triển thêm khi có thời gian

Phân trang đầy đủ, lọc nâng cao, lịch tự động, đăng nhập, nhiều worker và triển khai cloud là cải tiến; không phải tất cả đều là yêu cầu của Chủ đề 02. Ưu tiên phần bắt buộc và minh chứng trước.
