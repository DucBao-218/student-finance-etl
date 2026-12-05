# Phần báo cáo — Giao diện, Results API và trải nghiệm demo

**Hồ sơ theo mốc thực thi gốc.** Trạng thái kỹ thuật sau tích hợp ở [nghiệm thu 05/12/2026](../technical-acceptance.md). Các ghi chú chờ/B2-C2 dưới đây phải đọc cùng hồ sơ bổ sung và tiến độ mới; không sửa số liệu lịch sử thành số đo lượt mới. Báo cáo học phần cuối vẫn hoãn đến khi nhóm chốt dự án.

Cập nhật: **05/12/2026**. Phần này mô tả lựa chọn giao diện của nhóm, cách UI nối với API và kết quả công việc Member 3. Báo cáo tách riêng bằng chứng kiểm tra cục bộ trên SQLite, kiểm tra giao diện đã quan sát và các phần vẫn cần xác minh trên MySQL/trình duyệt bởi nhóm.

**Nam đọc nhanh:** trạng thái D3 hiện tại ở mục 9; bản UI cuối, ảnh, minh chứng và giới hạn ở mục 13; thứ tự nhận việc ở [handoff](../handoff.md). Các mục 8, 11, 12 ghi lịch sử những lần kiểm tra trước, nên các câu “chưa chạy lại MySQL/chưa walkthrough” trong đó không phủ nhận kết quả tự động mới ở mục 13. Ngày 05/12 người dùng đã chốt phần màu/hover/highlight; xác minh độc lập và nghiệm thu nhóm còn theo phân công.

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

## 8. Lịch sử kiểm tra trước nâng cấp UX

- `python -m scripts.check`: kết quả rà soát mới nhất được ghi tại [verification.md](../verification.md); ca concurrency yêu cầu MySQL bị bỏ qua trên SQLite. Có một cảnh báo deprecation Starlette/httpx, không làm suite thất bại.
- Kiểm tra mới sau chỉnh sửa: `.venv\Scripts\python.exe -m scripts.check` đạt **32 passed, 1 skipped**; `node --check app/static/app.js`, parse HTML template và `git diff --check` đạt. Chi tiết phiên bản Python, cảnh báo và giới hạn MySQL ở [verification.md](../verification.md).
- Trên cửa sổ Edge, trang localhost đã hiển thị dashboard ở trạng thái rỗng/healthy và điều hướng đến khu vực nguồn. Sau đó hộp chọn tệp Windows không nhận được input ổn định; không ghi nhận upload bằng tay hoặc ảnh browser walkthrough hoàn chỉnh.
- Kiểm tra API cục bộ trả `/api/health` 200, schema/source/target ready; `/api/sources/payments` trả 60 dòng; overview sau run trả 49/54 và 16.310.000 VND.
- Upload CSV qua API trả 60 dòng; tạo run `b0506471-b3a5-432d-b59f-66ee666efc0c`; `/runs/{id}`, `/rejections`, `/actions`, `/artifacts`, `/students?q=SV001` và `/payments?student_code=SV001` trả 200. Đã đối chiếu raw/clean/rejection/action/snapshot của SV001 và PAY001/PAY051.
- Run trên SQLite chỉ là bằng chứng tích hợp cục bộ. Không chạy vào database MySQL demo, không reset database demo, và không tính run này là KT1/KT2/KT3/KT4 chính thức.

## 9. Tiến độ theo mã D3

| Mã | Trạng thái hiện tại | Bằng chứng và phần còn lại |
|---|---|---|
| D3-01 | Có triển khai/kiểm tra tự động; chưa nghiệm thu | Bản UX mới ở mục 13 đã được kiểm tra Edge ở desktop, 390/768 px và bàn phím ở thẻ kết quả; cần walkthrough tay và xác minh độc lập. |
| D3-02 | Có triển khai/kiểm tra tự động; chưa nghiệm thu | Đối chiếu raw/clean/rejection/action/snapshot, đổi lượt và xóa preview cũ đã được thử bằng Edge; có hai lượt MySQL thật. Cần Bảo xác minh độc lập. |
| D3-03 | Một phần | Edge tự động đã thử CSV lỗi/đúng, chạy hai lượt, refresh sau hoàn tất và lỗi nguồn; hai tab chạy chồng nhau, refresh khi đang chạy và cảnh báo export lỗi vẫn cần bổ sung. |
| D3-04 | Có triển khai/kiểm tra tự động; chưa nghiệm thu | Có tìm/lọc lượt, dữ liệu gốc mở rộng, thẻ nhật ký/tải JSON và tra cứu đích; đã kiểm tra tự động trên SQLite và một phần trên MySQL. Còn kiểm tra tay/xác minh. |
| D3-05 | Chưa nghiệm thu | Giữ nguyên sổ KT1–KT4. Hai lượt browser MySQL mới ở mục 13 là đối soát trên trạng thái sau KT4, không thay baseline hoặc chữ ký KT1/KT4. Cần phối hợp theo phân công. |
| D3-06 | Đang cập nhật | Báo cáo và hướng dẫn demo đã có trong file này. Chưa tạo slide vì quy cách nộp của nhóm chưa nêu yêu cầu slide riêng. |

## 10. Còn lại trước khi đánh dấu D3 đã nghiệm thu

1. Chạy lại trên trình duyệt với môi trường nhóm dùng; kiểm tra desktop, màn hình hẹp, bàn phím, empty/loading/error/success; ghi ảnh hoặc lỗi cụ thể.
2. Thử upload sai, bấm chạy lặp/hai tab, refresh trong khi chạy, chọn run khác và tải artifacts; ghi trạng thái thực tế cùng `run_id`.
3. Phối hợp Người 2 cho KT2 và Người 1 cho KT3; xác minh KT1/KT4 theo đúng biến thể/run ID. Không dùng run SQLite này thay cho bằng chứng MySQL.
4. Thay đổi HTTP 409 trong Results API đã được đối chiếu với response `artifacts_ready` và test API trong lần rà soát này; vẫn cần Người 2 xác nhận độc lập trước khi nhóm chốt tích hợp.

Yêu cầu D3-01…D3-06 trong `docs/tasks/member-3.md` giữ nguyên; mục tiến độ bàn giao bổ sung chỉ dẫn tới báo cáo này, không thay đổi phạm vi phân công. Báo cáo tổng hợp kết quả cho D3-01 đến D3-06; tài liệu review ở nguồn khác chỉ dùng làm tham khảo và không tự thay đổi nhiệm vụ được giao. Member 1 có thêm JSON baseline/rerun/environment để lưu bằng chứng máy; Member 3 vẫn có thể dùng một báo cáo tổng hợp, miễn là báo cáo ghi rõ từng mã việc, kết quả, run ID và phần chưa xác minh.

## 11. Lịch sử rà soát tích hợp trên nhánh Nguyên

Đã đối chiếu URL/field giữa UI, `api-contract.md`, schemas, API kết quả, artifacts và các endpoint chạy/nguồn; sau chỉnh sửa không thấy xung đột còn lại về `run_id`, trạng thái, entity, business key hay cách biểu diễn rejection/action. Một xung đột đã tìm thấy và xử lý: script `scripts/member1_acceptance.py` trước đó luôn tải artifacts kể cả trong ca rollback/lỗi nguồn, trong khi Results API mới trả 409 khi lượt thất bại/chưa đủ tệp. Collector nay ghi trạng thái HTTP của cả listing/download cùng lý do bị chặn và vẫn thu actions/rejections từ DB. Bộ Compose MySQL 8.4.13 sau chỉnh sửa đạt **47 passed, 1 skipped**, và test collector 409 với fixture MySQL cũng pass; full `scripts.member1_acceptance` trên sandbox đánh dấu riêng chưa được chạy nên bằng chứng KT1–KT4 của Member 1 vẫn là lần chạy trước.

Không phát hiện thêm va chạm contract ở các caller artifacts: UI chỉ tải sau `artifacts_ready`; `scripts.verify_rerun` chờ cờ sẵn sàng trước khi tải snapshot. Biến thể MySQL của test concurrency được chạy riêng và đạt **1 passed, 0 skipped**. Walkthrough trình duyệt và xác minh độc lập vẫn chưa thực hiện.

## 12. Lịch sử chuẩn bị bàn giao trước nâng cấp UX

Ngày 05/12/2026, mã Member 3 tại `c28f80f` được gộp vào `B24DCCC033-Bao`; `main` vẫn ở `a066472` tại thời điểm rà soát. Kiểm tra cục bộ sau gộp đạt **32 passed, 1 skipped**. Rà riêng logic JavaScript với artifacts baseline trên máy Bảo đối chiếu đủ 120 dòng, PAY001/PAY051 và 17 dòng loại; nhánh failed hiển thị lỗi/bước mà không tải artifacts bị chặn. Kiểm tra logic này không thay cho thao tác trình duyệt thật hoặc chữ ký xác minh của Bảo/Nam.

Bộ MySQL 47/1 ở mục 11 là kết quả đã ghi trong nhánh Nguyên; chưa chạy lại được trên máy Bảo vì Docker Engine chưa hoạt động. Bản đồng bộ tài liệu không bổ sung một lượt acceptance, walkthrough hoặc xác minh KT mới. Nam nhận mã theo [handoff](../handoff.md), tiếp tục D2 và rà contract/backend; Nguyên tiếp tục các mục 9–10, Bảo kiểm tra chéo giao diện và hỗ trợ DB/collector. Chỉ chốt D3 hoàn thành sau khi các phần còn chờ có kết quả/minh chứng đúng phiên bản.

## 13. Nâng cấp trải nghiệm trên nhánh Bảo theo yêu cầu người dùng

Sau mục 12, ngày 05/12/2026 người dùng yêu cầu cải thiện giao diện để bớt cứng và dễ thao tác. Đã thay phần giới thiệu lớn bằng màn hình làm việc với ba khu vực **Đồng bộ dữ liệu**, **Lịch sử & đối soát**, **Dữ liệu tổng hợp**; dùng Lucide 0.468.0 dạng sprite SVG cục bộ, có giấy phép đi kèm và được đóng gói cùng app. Không thêm framework/build frontend vào cách chạy của nhóm.

Các thay đổi thao tác: kéo thả/chọn CSV; chọn tệp mới làm mất hiệu lực upload cũ cho tới khi kiểm tra thành công; nút có trạng thái chờ và thông báo cập nhật khi lượt kết thúc; lịch sử lọc theo mã/trạng thái trong danh sách đã tải; sao chép run_id; lỗi ghi rõ bước dừng; bốn thẻ đối chiếu, dòng loại, hành động nạp và tệp kết quả. Raw/clean/snapshot được trình bày bằng nhãn trường, giữ giá trị gốc để đối chiếu trực tiếp. Dữ liệu gốc của rejection có thể mở rộng, JSON đầy đủ vẫn ở artifacts/thống kê thu gọn. Các thẻ hỗ trợ phím mũi tên/Home/End; giao diện có bố cục màn hình nhỏ.

Đã kiểm tra Edge headless với app/API/ETL thật trên SQLite cô lập (22 mục kiểm tra), sau đó trên sandbox MySQL hiện có: upload, đọc nguồn, hai lượt ETL, lỗi Load cũ và bố cục mobile. Hai lượt mới `e9465ea6-eef7-44e8-9b0a-a45206bc8c68` → `885ac0d4-b0e5-4714-b8a4-d26ec7e48637` giữ nguyên toàn bộ dữ liệu nghiệp vụ trước cập nhật, 49 sinh viên/54 giao dịch/tổng **16.312.345 VND** sau KT4. Bộ cục bộ đạt 32/1, bộ gồm MySQL chạy lại trên máy Bảo đạt 47/1. [Verification](../verification.md) và [JSON minh chứng](ui-refresh-evidence.json) phân biệt rõ từng môi trường.

Ảnh tuyển chọn trên MySQL thật được lưu cùng Git: [màn hình đồng bộ](ui-refresh-overview.png), [đối chiếu bản ghi](ui-refresh-lineage.png), [màn hình hẹp 390 px](ui-refresh-mobile.png). Ảnh và báo cáo phản ánh bản làm việc chưa commit, không phải xác nhận nghiệm thu của thành viên.

Sau phản hồi chữ mờ và màu chủ đạo chưa nổi bật, đã chuyển màu nhấn sang xanh dương `#1d4ed8`, chữ chính `#172033`, chữ phụ `#475569`; tăng cỡ chữ ở bảng, ô tìm kiếm và phần đối chiếu. Màu thành công/lỗi/cảnh báo vẫn có ý nghĩa riêng. Đã đo màu chữ hiển thị trên nền kết hợp của các phần tử cha ở ba khu vực, hai độ rộng 1440/390 px: không có mẫu chữ thông thường dưới mục tiêu 4,5:1, giá trị nhỏ nhất quan sát là 4,55:1. Phép đo loại trừ điều khiển disabled, không phải kiểm định khả năng tiếp cận đầy đủ. Không tràn toàn trang và không có lỗi JavaScript trong các màn hình đã kiểm tra. Ảnh/JSON phía trên được cập nhật theo bản màu mới; đợt tinh chỉnh màu chỉ sửa CSS, không chạy lại hay ghi thêm ETL.

Tiếp tục đồng bộ theo phản hồi: logo dùng Lucide `combine` (mẫu số 4 người dùng chọn), biểu thị hợp nhất dữ liệu; sprite hiện có 29 biểu tượng. Icon CSV/MySQL dùng cùng màu và nền xanh dương; nền rê chuột/kéo thả CSV cũng dùng xanh dương nhạt. Giá trị đã chuẩn hóa giữ cùng màu chữ/độ đậm với các trường khác; highlight dùng nền xanh nhạt và vạch nhỏ bên trái, có chú thích rõ. Giá trị gốc và giá trị chuẩn hóa vẫn khác định dạng khi cần (ví dụ 02/01/2004 → 2004-01-02); dữ liệu ETL không đổi. Edge đã kiểm tra màu hai icon, nền hover và nền highlight/chữ trong cột clean ở desktop/mobile; ảnh và hash minh chứng được cập nhật.

Đây là bản làm việc chưa commit/push, dựa trên mã D3 c28f80f. Những câu “chưa chạy lại MySQL trên máy Bảo” trong mục 12 thuộc lần thử trước. Các mục tiến độ 9–10 vẫn cần xác minh độc lập: kiểm tra tự động không ký nhận thay thành viên, không thay full acceptance trên đích rỗng, kiểm tra hai tab chạy chồng nhau hoặc cảnh báo sau commit. Nguyên vẫn chủ trì D3; Bảo hỗ trợ nâng cấp theo yêu cầu, Nam nhận tích hợp và tổng hợp.
