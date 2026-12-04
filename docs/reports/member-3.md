# Phần báo cáo — Giao diện, Results API và trải nghiệm demo

Cập nhật: **05/12/2026**. Phần này mô tả lựa chọn giao diện của nhóm, cách UI nối với API và kết quả công việc Member 3. Báo cáo tách riêng bằng chứng kiểm tra cục bộ trên SQLite, kiểm tra giao diện đã quan sát và các phần vẫn cần xác minh trên MySQL/trình duyệt bởi nhóm.

## 1. Mục tiêu giao diện

Ứng dụng dùng một giao diện web tiếng Việt để người xem đi theo luồng CSV sinh viên và MySQL thanh toán qua ETL tới MySQL đích. Giao diện giúp trả lời ba câu hỏi trong lúc demo:

1. Nguồn nào đã được đọc và lượt nào đang chạy?
2. Một dòng nguồn được giữ, chuẩn hóa, nạp hay loại vì lý do gì?
3. Kết quả cuối thuộc lượt nào và có thể truy lại artifacts nào?

Nhóm chọn FastAPI/Jinja2 với JavaScript và CSS cục bộ, không tạo frontend project thứ hai. Web gọi API thật; không có dữ liệu giả để thay MySQL. Tổng tiền trên màn hình là tổng thanh toán đã nạp, không được hiểu là học phí phải đóng hay trạng thái “đã đóng đủ”.

## 2. Luồng thao tác và điểm dữ liệu

| Bước người dùng | Màn hình/API | Dữ liệu được hiển thị |
|---|---|---|
| Mở trang | `GET /api/health`, `GET /api/overview` | Trạng thái nguồn/đích, số sinh viên, số giao dịch, tổng thanh toán |
| Chọn CSV sinh viên | `POST /api/uploads/students` | `upload_id`, số dòng và tối đa 10 dòng preview |
| Xem nguồn thanh toán | `GET /api/sources/payments` | Số dòng và tối đa 20 dòng preview từ MySQL nguồn |
| Bắt đầu ETL | `POST /api/runs` | HTTP 202 và `run_id`; đây là xác nhận tiếp nhận, chưa phải ETL hoàn tất |
| Theo dõi/làm mới lịch sử | `GET /api/runs`, `GET /api/runs/{run_id}` | Trạng thái, bước hiện tại, thống kê, lỗi và `artifacts_ready` |
| Xem dòng bị loại/hành động nạp | `GET /api/runs/{run_id}/rejections`, `GET /api/runs/{run_id}/actions` | Nguồn, dòng/ID, mã lỗi, lý do; thực thể, khóa và hành động Load |
| Xem hoặc tải kết quả | `GET /api/runs/{run_id}/artifacts`, `GET /api/runs/{run_id}/artifacts/{name}` | Raw, clean, rejected, actions, snapshot đích và summary của đúng lượt |
| Tra cứu đích | `GET /api/students?q=...`, `GET /api/payments?student_code=...` | Sinh viên lọc gần đúng theo mã; thanh toán lọc chính xác theo mã |

API response models và quy tắc dữ liệu hiện có được giữ nguyên. Thay đổi Results API trong phần này chỉ siết quyền đọc artifacts: liệt kê/tải tệp trả HTTP 409 cho tới khi lượt completed và backend xác nhận đủ tập tệp.

## 3. Đối chiếu dữ liệu theo `run_id`

Trong chi tiết một lượt, người xem có thể tìm mã sinh viên, mã giao dịch hoặc vị trí nguồn. Giao diện ghép dữ liệu theo cấu trúc artifacts:

- Raw Extract giữ `source_row` và `data` nguyên gốc.
- Clean Transform giữ `source_row`, `raw_data` và dữ liệu đã chuẩn hóa.
- Rejections giữ `source`, `source_row`, `raw_data`, `error_code` và `reason`.
- Actions ghi `entity`, `business_key` và kết quả Load.
- `target_snapshot.json` cho biết trạng thái các bản ghi đích sau lượt đó.

UI ghép raw với clean theo `source_row`, rồi dùng khóa nghiệp vụ đã chuẩn hóa để tìm action và bản ghi trong snapshot. Dòng bị loại không có clean record nhưng vẫn hiện raw, vị trí nguồn và nguyên nhân. Dòng thanh toán hiển thị mã sinh viên liên quan để người dùng lọc được cả hai giao dịch của một sinh viên. Khi chọn `run_id` khác, phần JSON preview, đối chiếu, actions và rejections của lượt trước được xóa trước khi tải dữ liệu mới. `run_id` đang xem được lưu ở trình duyệt để khôi phục sau refresh.

Mọi trường nguồn và JSON kết quả được dựng bằng DOM và gán qua `textContent`; không chèn raw data vào HTML. Điều này giữ nguyên nội dung để truy vết, đồng thời tránh diễn giải chuỗi nguồn thành markup.

Khi rà lại phần giao diện, bộ đối chiếu được đổi sang tra cứu bằng Map theo dòng nguồn/khóa để tránh quét lặp toàn bộ nhật ký và snapshot cho từng bản ghi. Tổng tiền dashboard cũng giữ nguyên hai chữ số thập phân của API mà không chuyển qua số dấu phẩy động; hai nhật ký hành động và dòng bị loại có vùng cuộn riêng.

## 4. Trạng thái, lỗi và tính đúng của kết quả

| Tình huống | Cách UI xử lý |
|---|---|
| `queued` / `running` | Hiển thị trạng thái backend và bước ETL; khóa nút chạy trong tab hiện tại, tiếp tục hỏi API theo lịch polling |
| Hai tab cùng yêu cầu chạy | Khóa chính thức nằm ở backend/database; tab thứ hai hiển thị lỗi HTTP 409 nếu pipeline đang bận |
| HTTP 202 | Thông báo backend đã nhận yêu cầu, sau đó đọc trạng thái `run_id`; không hiện thành công chỉ từ response 202 |
| `completed`, artifacts chưa sẵn sàng | Chưa liệt kê, xem hay tải artifacts; chờ trạng thái tiếp theo |
| `completed` kèm lỗi xuất artifacts | Nói rõ dữ liệu nghiệp vụ đã commit, nhưng tệp minh chứng chưa đủ; không báo rollback |
| `failed` / `interrupted` | Hiển thị trạng thái và lỗi backend; chỉ trình bày nhật ký database đã có |
| Upload sai cấu trúc/quá dung lượng/DB chưa sẵn sàng | Hiển thị lỗi API dưới dạng text; không thay bằng dòng dữ liệu mẫu |

Nút chạy bị khóa ở frontend chỉ giúp hạn chế bấm lặp trong cùng tab. Khóa pipeline ở backend/database mới xử lý được yêu cầu đồng thời từ tab hoặc client khác. Các số đếm được đọc từ API/ETL thật, không tạo thanh tiến độ phần trăm giả.

## 5. Ví dụ dữ liệu và ca demo

Đối với baseline đã ghi trong snapshot của Member 1, dữ liệu đích có **49 sinh viên**, **54 thanh toán**, tổng **16.310.000 VND**. SV001 có hai giao dịch riêng: PAY001 = 10.000 VND và PAY051 = 510.000 VND; tổng của SV001 là **520.000 VND**. Dòng CSV trùng SV001 tại dòng 52 có lý do `DUPLICATE`; việc loại hồ sơ trùng không loại hai payment có `payment_id` khác nhau.

Kiểm tra cục bộ riêng cho Member 3 dùng SQLite cô lập trong `test-results/member3-browser`, không dùng MySQL demo. Upload `data/samples/students.csv` (60 dòng) và nguồn payment mẫu (60 dòng) tạo run `b0506471-b3a5-432d-b59f-66ee666efc0c`, trạng thái `completed`, `artifacts_ready=true`. API trả 49 sinh viên, 54 thanh toán, tổng **16.310.000 VND**, 17 rejection; 103 action `inserted` và 2 action `rejected`. Có đủ 8 artifact JSON. Tra cứu SV001 trả PAY001 = 10.000 VND và PAY051 = 510.000 VND; hai action đều `inserted`, và snapshot cùng run giữ đúng hai payment. Rejection dòng 52 là `DUPLICATE`. Đây là một luồng thử cục bộ mới, không thay thế run MySQL/KT1–KT4 hay xác nhận độc lập của thành viên.

KT2 có thể lần theo các ví dụ đã định trong bộ mẫu: CSV dòng 54 có ngày không hợp lệ, dòng 55 thiếu mã, dòng 56 sai email; PAY030 sai ngày, PAY040 tham chiếu SV999 không tồn tại, PAY049 liên quan nhóm xung đột nguồn. Giao diện phân biệt lỗi Transform với lỗi liên kết được xác định khi Load. Kỳ vọng baseline là 17 dòng bị loại: 11 sinh viên ở Transform, 4 payment ở Transform và 2 payment ở Load.

Hồ sơ máy Member 1 ghi KT1/KT2 trên `run_id` `2dc22561-75ca-43fe-8742-e86dec8cba68`; KT3 dùng cặp `2dc22561-75ca-43fe-8742-e86dec8cba68` → `7f2e4329-1b12-4293-9a99-a37b2452a931`. Các lượt KT4 được ghi riêng cho cập nhật, xung đột cùng phiên bản, nguồn cũ và `version_only`. Một báo cáo rerun khác sau KT4 không được dùng thay cặp KT3. Những run ID này là kết quả HTTP/MySQL được lưu trước đó; chưa có ảnh thao tác trình duyệt hoặc xác minh độc lập của Member 3 trong checkout này.

## 6. Giới hạn giao diện

- Danh sách đích mặc định hiển thị tối đa 100 sinh viên và 100 thanh toán; API hỗ trợ giới hạn cao hơn nhưng UI chưa có phân trang.
- Tìm sinh viên dùng lọc gần đúng; danh sách thanh toán cần mã chính xác. UI đã ghi rõ khác biệt này.
- Một lượt ETL chạy trong mô hình một web instance/worker, không có hàng đợi bền vững hoặc thao tác hủy.
- Snapshot là trạng thái đích sau commit của lượt, không phải ảnh chụp trạng thái trước và sau trong cùng một run. Muốn chứng minh thay đổi qua KT3/KT4 cần so snapshot của các `run_id` liên quan.
- Hệ thống chưa có nghĩa vụ học phí, nên không thể suy ra số tiền còn nợ hoặc đã đóng đủ.

## 7. Hướng dẫn thao tác demo

1. Khởi động ứng dụng theo `docs/getting-started.md`, rồi mở trang Student Finance ETL.
2. Chọn `data/samples/students.csv`; xem số dòng và preview upload. Mở phần nguồn payment để xác nhận số dòng đọc được.
3. Bấm chạy một lần. HTTP 202 chỉ xác nhận đã nhận yêu cầu; chờ trạng thái của `run_id` thành `completed` và `artifacts_ready=true`.
4. Mở lịch sử, chọn đúng `run_id`; xem summary, rejections, actions và artifacts của cùng lượt. Sau khi đổi lượt, xác nhận dữ liệu chi tiết không còn lẫn preview của lượt cũ.
5. Tra cứu `SV001`: đối chiếu sinh viên, PAY001, PAY051, hai action Load và `load/target_snapshot.json`. Mở rejection dòng 52 để thấy `DUPLICATE` cùng raw data.
6. Khi thuyết trình, nói rõ đây là khoản thanh toán đã nạp; ứng dụng chưa mô hình hóa nghĩa vụ học phí nên không kết luận “đã đóng đủ” hay “còn nợ”.

Các bước trên là hướng dẫn cho luồng sản phẩm. Trong lần kiểm tra hiện tại, upload và run được thực hiện qua API localhost với cùng CSV mẫu; chưa xác nhận bằng thao tác tay rằng toàn bộ chuỗi nút bấm trong trình duyệt hoạt động.

## 8. Kiểm tra đã làm

- `python -m scripts.check`: kết quả rà soát mới nhất được ghi tại [verification.md](../verification.md); ca concurrency yêu cầu MySQL bị bỏ qua trên SQLite. Có một cảnh báo deprecation Starlette/httpx, không làm suite thất bại.
- Kiểm tra mới sau chỉnh sửa: `.venv\Scripts\python.exe -m scripts.check` đạt **32 passed, 1 skipped**; `node --check app/static/app.js`, parse HTML template và `git diff --check` đạt. Chi tiết phiên bản Python, cảnh báo và giới hạn MySQL ở [verification.md](../verification.md).
- Trên cửa sổ Edge, trang localhost đã hiển thị dashboard ở trạng thái rỗng/healthy và điều hướng đến khu vực nguồn. Sau đó hộp chọn tệp Windows không nhận được input ổn định; không ghi nhận upload bằng tay hoặc ảnh browser walkthrough hoàn chỉnh.
- Kiểm tra API cục bộ trả `/api/health` 200, schema/source/target ready; `/api/sources/payments` trả 60 dòng; overview sau run trả 49/54 và 16.310.000 VND.
- Upload CSV qua API trả 60 dòng; tạo run `b0506471-b3a5-432d-b59f-66ee666efc0c`; `/runs/{id}`, `/rejections`, `/actions`, `/artifacts`, `/students?q=SV001` và `/payments?student_code=SV001` trả 200. Đã đối chiếu raw/clean/rejection/action/snapshot của SV001 và PAY001/PAY051.
- Run trên SQLite chỉ là bằng chứng tích hợp cục bộ. Không chạy vào database MySQL demo, không reset database demo, và không tính run này là KT1/KT2/KT3/KT4 chính thức.

## 9. Tiến độ theo mã D3

| Mã | Trạng thái hiện tại | Bằng chứng và phần còn lại |
|---|---|---|
| D3-01 | Một phần | Giao diện tải được và trạng thái đầu được quan sát; cần rà màn hình hẹp, bàn phím và các trạng thái lỗi/loading trên trình duyệt. |
| D3-02 | Một phần | API/artifact của run SQLite đã nối được raw, clean, rejection, action và snapshot theo `source_row`/business key; cần xem trực tiếp thao tác đổi run trong UI. |
| D3-03 | Một phần | Luồng upload và chạy thành công đã xác minh qua API; chưa thử CSV lỗi, chạy hai lần/hai tab, refresh khi đang chạy và cảnh báo export lỗi. |
| D3-04 | Một phần | API lịch sử, artifacts, rejection, action và tra cứu trả dữ liệu đúng; chưa xác minh bằng tay thao tác refresh/chọn run/tải file trong UI và đối chiếu MySQL. |
| D3-05 | Chưa nghiệm thu | Giữ nguyên sổ KT1–KT4 hiện có; raw evidence MySQL của Member 1 không có trong checkout và chưa có xác nhận độc lập. Cần phối hợp KT2/KT3 và ghi nhận KT1/KT4 đúng run/biến thể. |
| D3-06 | Đang cập nhật | Báo cáo và hướng dẫn demo đã có trong file này. Chưa tạo slide vì quy cách nộp của nhóm chưa nêu yêu cầu slide riêng. |

## 10. Còn lại trước khi đánh dấu D3 đã nghiệm thu

1. Chạy lại trên trình duyệt với môi trường nhóm dùng; kiểm tra desktop, màn hình hẹp, bàn phím, empty/loading/error/success; ghi ảnh hoặc lỗi cụ thể.
2. Thử upload sai, bấm chạy lặp/hai tab, refresh trong khi chạy, chọn run khác và tải artifacts; ghi trạng thái thực tế cùng `run_id`.
3. Phối hợp Người 2 cho KT2 và Người 1 cho KT3; xác minh KT1/KT4 theo đúng biến thể/run ID. Không dùng run SQLite này thay cho bằng chứng MySQL.
4. Thay đổi HTTP 409 trong Results API đã được đối chiếu với response `artifacts_ready` và test API trong lần rà soát này; vẫn cần Người 2 xác nhận độc lập trước khi nhóm chốt tích hợp.

Phiếu `docs/tasks/member-3.md` giữ nguyên vì đó là phạm vi phân công theo tài liệu ban đầu/yêu cầu giảng viên. Báo cáo này tổng hợp kết quả cho D3-01 đến D3-06; tài liệu review ở nguồn khác chỉ dùng làm tham khảo và không tự thay đổi nhiệm vụ được giao. Member 1 có thêm JSON baseline/rerun/environment để lưu bằng chứng máy; Member 3 vẫn có thể dùng một báo cáo tổng hợp, miễn là báo cáo ghi rõ từng mã việc, kết quả, run ID và phần chưa xác minh.

## 11. Kết quả rà soát tích hợp toàn dự án

Đã đối chiếu URL/field giữa UI, `api-contract.md`, schemas, API kết quả, artifacts và các endpoint chạy/nguồn; sau chỉnh sửa không thấy xung đột còn lại về `run_id`, trạng thái, entity, business key hay cách biểu diễn rejection/action. Một xung đột đã tìm thấy và xử lý: script `scripts/member1_acceptance.py` trước đó luôn tải artifacts kể cả trong ca rollback/lỗi nguồn, trong khi Results API mới trả 409 khi lượt thất bại/chưa đủ tệp. Collector nay ghi trạng thái HTTP của cả listing/download cùng lý do bị chặn và vẫn thu actions/rejections từ DB. Bộ Compose MySQL 8.4.13 sau chỉnh sửa đạt **47 passed, 1 skipped**, và test collector 409 với fixture MySQL cũng pass; full `scripts.member1_acceptance` trên sandbox đánh dấu riêng chưa được chạy nên bằng chứng KT1–KT4 của Member 1 vẫn là lần chạy trước.

Không phát hiện thêm va chạm contract ở các caller artifacts: UI chỉ tải sau `artifacts_ready`; `scripts.verify_rerun` chờ cờ sẵn sàng trước khi tải snapshot. Biến thể MySQL của test concurrency được chạy riêng và đạt **1 passed, 0 skipped**. Walkthrough trình duyệt và xác minh độc lập vẫn chưa thực hiện.
