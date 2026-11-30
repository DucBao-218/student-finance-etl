# PROJECT CONTEXT — student-finance-etl

> Tài liệu này lưu bối cảnh phân tích ban đầu. Nền chung đã được triển khai sau cuộc trao đổi; đọc [mục lục hiện tại](README.md), [trạng thái](project-status.md) và [phiếu công việc](team-plan.md) để biết phần đã có và việc còn lại. Các đề xuất/chưa chốt bên dưới là lịch sử, không phải trạng thái triển khai mới nhất.

Ngày tổng hợp: 30/11/2026.

Tài liệu bàn giao ngữ cảnh cho Codex Agent trong VS Code, tổng hợp cuộc trao đổi lập kế hoạch. Đây không phải bản chép nguyên văn cuộc trò chuyện, không phải mã nguồn và không phải xác nhận dự án đã được triển khai.

## 1. Bối cảnh và thứ tự ưu tiên

- Học phần: Nhập môn tích hợp hệ thống.
- Chủ đề 02: Xây dựng quy trình ETL để đồng bộ và chuẩn hóa dữ liệu.
- Nhóm có **3 thành viên**; chưa cung cấp tên thành viên hoặc hạn nộp.
- Người dùng muốn sản phẩm hoàn thiện, **có giao diện web**, thao tác được và demo dễ hiểu.
- Tên thư mục/repository đã được đề xuất: `student-finance-etl`.
- Tên sản phẩm đã được đề xuất: **Hệ thống tích hợp và chuẩn hóa dữ liệu sinh viên – học phí bằng ETL**.
- Ưu tiên đề bài giảng viên, sau đó yêu cầu mới nhất của người dùng. Các thiết kế trong tài liệu này là đề xuất, chưa phải mọi chi tiết đều đã được người dùng chốt.
- Nếu có PDF đề bài trong `docs/`, đọc để đối chiếu. Tên gợi ý khi người dùng tự đặt vào dự án: `docs/assignment.pdf`; chưa xác nhận file này có sẵn trong repository.
- Giải thích bằng tiếng Việt dễ hiểu, phù hợp sinh viên; nhóm phải hiểu và tự giải thích được sản phẩm.

## 2. Yêu cầu bắt buộc của chủ đề 02

Nội dung dưới đây được tổng hợp từ tài liệu giảng viên và phần đề người dùng đã cung cấp.

### 2.1. Kiến thức cần trình bày

- Quy trình ETL: Extract – Transform – Load.
- Làm sạch dữ liệu.
- Data Mapping: ánh xạ trường nguồn sang trường đích.
- Phát hiện dữ liệu trùng lặp.
- Kiểm tra chất lượng dữ liệu.
- So sánh ETL viết bằng script với công cụ ETL triển khai tại chỗ và trên đám mây.

### 2.2. Bài toán thực hành

- Chuẩn bị hai nguồn dữ liệu khác định dạng; ví dụ CSV sinh viên và MySQL thanh toán.
- Viết chương trình ETL **bằng Python**.
- Trích xuất từ cả hai nguồn thực tế.
- Chuẩn hóa mã sinh viên và ngày tháng.
- Xử lý bản ghi sai và trùng.
- Nạp vào một cơ sở dữ liệu tổng hợp.
- Quy định khóa định danh, chính sách cập nhật và nhật ký bản ghi bị loại.

### 2.3. Kết quả bắt buộc

- Ít nhất **50 bản ghi**, có dữ liệu hợp lệ, sai định dạng và trùng lặp.
- **Lưu kết quả từng bước ETL**, không chỉ hiển thị thông báo thành công.
- Chạy ít nhất **hai lần**, chứng minh không tạo thêm bản ghi trùng không mong muốn.

### 2.4. Yêu cầu chung của bài tập lớn

- Demo phải trao đổi dữ liệu thực tế giữa các thành phần.
- Có ít nhất một tình huống lỗi hoặc ngoại lệ được kiểm thử.
- Chỉ dùng dữ liệu giả lập, không dùng dữ liệu cá nhân thực tế chưa được phép.
- Nộp báo cáo có bài toán, kiến thức, kiến trúc và luồng dữ liệu.
- Nộp mã nguồn/tệp cấu hình và dữ liệu giả lập.
- Có hướng dẫn cài đặt, chạy lại demo.
- Có bằng chứng kiểm thử và nhận xét kết quả.
- Mỗi thành viên hiểu kiến trúc, luồng dữ liệu và cơ chế tích hợp toàn bộ demo.
- Được dùng AI hỗ trợ nhưng nhóm phải kiểm tra, giải thích và điều chỉnh được giải pháp; khuyến khích ghi công cụ hỗ trợ.

### 2.5. Trọng số đánh giá

| Tiêu chí | Trọng số |
|---|---:|
| Lý thuyết, nguyên lý, so sánh giải pháp | 20% |
| Phân tích, kiến trúc, luồng dữ liệu | 15% |
| Demo hoạt động đúng cơ chế tích hợp | 35% |
| Kiểm thử, minh chứng, khả năng chạy lại | 15% |
| Thuyết trình, vấn đáp, mức độ hiểu từng thành viên | 15% |

Giảng viên ưu tiên mô hình thử nghiệm nhỏ, chạy lại được; không yêu cầu hệ thống thương mại hoàn chỉnh. Tài liệu chưa quy định số trang báo cáo hoặc thời lượng demo.

## 3. Phạm vi sản phẩm đề xuất

Tình huống: phòng đào tạo có danh sách sinh viên CSV; tài chính có giao dịch thanh toán MySQL. Dữ liệu thiếu thống nhất, có dòng sai/trùng. Hệ thống ETL chuẩn hóa và tổng hợp để tra cứu sinh viên cùng các khoản thanh toán.

- Nguồn 1: CSV sinh viên.
- Nguồn 2: MySQL thanh toán.
- Đích: MySQL tổng hợp.
- Python thực hiện ETL; backend cung cấp API cho giao diện.
- Giao diện phục vụ quản lý nguồn, chạy ETL, quan sát kết quả và kiểm tra lịch sử.

Không mở rộng mặc định sang quản lý đào tạo/học phí đầy đủ. Đăng nhập, phân quyền, lịch chạy tự động, nhiều loại nguồn và deploy cloud là tùy chọn sau khi yêu cầu cốt lõi hoàn thành. Không suy ra sinh viên đã đóng đủ học phí nếu chỉ có dữ liệu thanh toán mà không có nghĩa vụ học phí.

## 4. Kiến trúc đề xuất và phần chưa chốt

Luồng: CSV sinh viên + MySQL nguồn → Extract → Transform → Load → MySQL đích. Giao diện gọi backend Python; backend trả trạng thái và kết quả thực tế.

- Một backend Python đủ cho API và ETL.
- Có thể dùng Docker Compose để khởi tạo môi trường.
- Có thể dùng chung một MySQL với hai database `finance_source` và `integration_target` để gọn; cần giải thích đây là hai vai trò dữ liệu riêng, không phải hai máy độc lập.
- Framework Python, framework giao diện, thư viện truy cập dữ liệu và cách chạy tác vụ nền **chưa chốt**. Agent cần đề xuất phương án phù hợp trước khi triển khai.
- Chưa có quyết định bắt buộc dùng React, FastAPI, Flask, Streamlit hoặc thư viện cụ thể nào.
- Mỗi lần chạy có `run_id` riêng; lịch sử và kết quả tồn tại sau khi tải lại trang.
- Chặn yêu cầu chạy đồng thời không mong muốn ở backend, không chỉ khóa nút giao diện.

## 5. Dữ liệu và mô hình đích đề xuất

### 5.1. Các trường

| Thành phần | Các trường chính |
|---|---|
| CSV sinh viên | `student_code`, `full_name`, `birth_date`, `email`, `updated_at` |
| MySQL thanh toán | `payment_id`, `student_code`, `amount`, `payment_date`, `updated_at` |
| Đích `students` | Mã đã chuẩn hóa, họ tên, ngày sinh, email, thời điểm cập nhật nguồn |
| Đích `payments` | Mã thanh toán, mã sinh viên, số tiền, ngày thanh toán, thời điểm cập nhật nguồn |

Một sinh viên có nhiều khoản thanh toán. Hai khoản cùng mã sinh viên không mặc nhiên là trùng.

### 5.2. Mapping minh họa cần hoàn thiện

| Nguồn | Đích | Quy tắc |
|---|---|---|
| CSV `student_code` | `students.student_code` | Trim, chuyển chữ hoa, kiểm tra mẫu mã |
| CSV `full_name` | `students.full_name` | Bỏ khoảng trắng thừa, giữ dấu tiếng Việt |
| CSV `birth_date` | `students.birth_date` | Parse theo danh sách định dạng được hỗ trợ, lưu DATE |
| CSV `email` | `students.email` | Quy định cách xử lý khoảng trắng và kiểm tra hợp lệ |
| CSV `updated_at` | Thời điểm cập nhật nguồn của sinh viên | Parse rõ định dạng và quy ước thời gian |
| MySQL `payment_id` | `payments.payment_id` | Kiểm tra bắt buộc, dùng định danh giao dịch |
| MySQL `student_code` | `payments.student_code` | Chuẩn hóa và kiểm tra liên kết sinh viên |
| MySQL `amount` | `payments.amount` | Kiểm tra số tiền, dùng Decimal/DECIMAL |
| MySQL `payment_date` | `payments.payment_date` | Chuẩn hóa ngày |
| MySQL `updated_at` | Thời điểm cập nhật nguồn của thanh toán | Dùng để quyết định cập nhật |

### 5.3. Quy tắc xử lý đề xuất

- Mã sinh viên: bỏ khoảng trắng đầu/cuối, chuyển chữ hoa; mẫu hợp lệ phải được định nghĩa và ghi rõ, không tự khẳng định một mẫu là quy định chung của trường.
- Ngày: hỗ trợ rõ `DD/MM/YYYY` và `YYYY-MM-DD`, kết quả thống nhất `YYYY-MM-DD`/kiểu DATE; không tự đoán định dạng ngoài danh sách.
- Ngày không tồn tại, ví dụ `31/02/2026`: loại, không tự sửa.
- Thiếu mã sinh viên/mã thanh toán bắt buộc: loại.
- Trong phạm vi demo, khoản thanh toán phải lớn hơn 0; hoàn tiền chưa thuộc phạm vi.
- Giao dịch không có sinh viên tương ứng: loại khỏi dữ liệu chính, ghi lý do; khi chạy lại sau khi nguồn được sửa có thể xét lại.
- Ghi nhận mọi dòng bị loại, bao gồm dòng trùng bị bỏ và xung đột.

### 5.4. Khóa và dữ liệu trùng

- Khóa `students`: `student_code` đã chuẩn hóa.
- Khóa `payments`: `payment_id`.
- Trùng hoàn toàn: giữ một bản, ghi các bản bị bỏ.
- Cùng khóa, khác nội dung: đề xuất giữ bản có `updated_at` mới hơn.
- Cùng khóa, cùng thời điểm nhưng khác nội dung: ghi xung đột và không tùy ý chọn một bản; cần xác định rõ chính sách cuối cùng trước khi code.
- Phải xác định cách xử lý `updated_at` thiếu/sai trước khi so sánh; chưa chốt trong cuộc trò chuyện.
- Bảng MySQL nguồn có khóa chính `payment_id` sẽ ngăn hai dòng cùng khóa ngay ở nguồn. Có thể minh họa trùng đầu vào ở CSV, còn nạp lặp thanh toán bằng việc chạy lại ETL. Không cố tạo dữ liệu vi phạm ràng buộc nguồn để minh họa.

### 5.5. Chính sách cập nhật đích

| Trạng thái | Hành vi đề xuất |
|---|---|
| Khóa chưa tồn tại | Thêm mới |
| Khóa có, nội dung không đổi | Giữ nguyên |
| Khóa có, nguồn mới hơn | Cập nhật |
| Nguồn cũ hơn đích | Bỏ qua và ghi nhận |
| Cùng phiên bản, nội dung xung đột | Ghi xung đột theo chính sách đã thống nhất |
| Bản ghi biến mất khỏi nguồn | Chưa tự động xóa ở đích |

Dùng ràng buộc PRIMARY KEY/UNIQUE ở database kết hợp logic cập nhật. Không xóa sạch bảng đích trước mỗi lần chạy để chứng minh chống trùng. Tách thời điểm cập nhật nghiệp vụ từ nguồn khỏi thời điểm xử lý ETL; không lấy thời gian chạy hiện tại làm phiên bản nguồn.

Load sinh viên trước thanh toán. Quy định transaction/rollback khi Load thất bại; với phạm vi nhỏ có thể đề xuất một transaction cho các thay đổi nghiệp vụ của một lần chạy. Dù rollback, vẫn phải lưu trạng thái thất bại của lần chạy.

## 6. Bộ dữ liệu mẫu

- Đề xuất: 60 dòng CSV sinh viên + 60 dòng thanh toán = 120 dòng đầu vào; đây là đề xuất vượt mức tối thiểu, không phải số lượng giảng viên bắt buộc.
- Có dòng hợp lệ, cần chuẩn hóa, ngày sai, trường bắt buộc thiếu, trùng hoàn toàn, trùng sau chuẩn hóa, xung đột và giao dịch không có sinh viên.
- Lập danh sách kết quả mong đợi trước khi chạy: dòng nào được giữ, loại vì sao, số bản ghi đích và tổng tiền mong đợi.
- Không dùng chính đầu ra của chương trình làm đáp án kiểm thử.
- Có cách tạo lại dữ liệu mẫu ổn định. Tách thao tác reset demo khỏi thao tác chạy ETL thông thường.

## 7. Lưu kết quả và nhật ký

Mỗi `run_id` cần lưu:

1. Extract: bản chụp dữ liệu đọc được từ cả CSV và MySQL, giữ thông tin nguồn và số dòng/ID.
2. Transform: dữ liệu sạch và dữ liệu bị loại/xung đột, có lý do.
3. Load: thống kê thêm mới, cập nhật, giữ nguyên/bỏ qua, lỗi nạp; kết quả đối chiếu đích.
4. Tổng kết: thời điểm bắt đầu/kết thúc, trạng thái, số đọc/hợp lệ/bị loại, thông tin lỗi.

Ví dụ bố trí đề xuất:

```text
artifacts/<run_id>/
  extract/students_raw.csv
  extract/payments_raw.json
  transform/students_clean.csv
  transform/payments_clean.csv
  transform/rejected.csv
  load/load_result.json
  summary.json
```

Định dạng và nơi lưu có thể thay đổi, nhưng phải xem lại được từng bước sau khi chạy. Nhật ký loại có ít nhất `run_id`, nguồn, dòng/ID nguồn, dữ liệu gốc, mã lỗi và lý do dễ hiểu. Thống kê cần phân biệt số dòng đầu vào với số thực thể nghiệp vụ; mỗi dòng có trạng thái xử lý rõ để đối chiếu được.

Lần chạy lại có thể tạo thêm nhật ký/lịch sử. Yêu cầu không trùng áp dụng cho dữ liệu nghiệp vụ, không phải cấm phát sinh lịch sử mới.

## 8. Giao diện web mong muốn

Có thể gộp thành bốn mục: **Tổng quan – Nguồn dữ liệu – Chạy ETL – Kết quả & lịch sử**.

| Chức năng | Nội dung |
|---|---|
| Tổng quan | Số sinh viên, giao dịch, kết quả lần gần nhất, lỗi |
| Nguồn dữ liệu | Upload CSV, kiểm tra cột, xem trước CSV và dữ liệu MySQL nguồn |
| Chạy ETL | Nút chạy, trạng thái các bước, kết quả thực tế |
| Trước/sau xử lý | Đối chiếu dữ liệu gốc với dữ liệu chuẩn hóa |
| Bản ghi bị loại | Lọc theo nguyên nhân, xem dữ liệu gốc, tải danh sách lỗi |
| Dữ liệu tổng hợp | Tra cứu sinh viên và các giao dịch đã nạp |
| Lịch sử | Xem từng run, thống kê thêm/cập nhật/giữ nguyên/loại và chi tiết lỗi |

Luồng thao tác: tải CSV → xem nguồn → chạy ETL → xem kết quả/lỗi → tra đích → chạy lại → đối chiếu lịch sử.

Yêu cầu chất lượng:

- Nút chạy gọi ETL Python thật; không dùng số liệu hardcode hoặc thanh tiến độ giả.
- Nếu không đo được phần trăm, hiển thị trạng thái từng bước.
- Khóa nút khi đang chạy; backend ngăn chạy trùng theo phạm vi đã thiết kế.
- Báo rõ CSV thiếu cột, dữ liệu sai và lỗi kết nối.
- Phân biệt lỗi cấu trúc tệp làm dừng lần chạy với lỗi từng bản ghi có thể loại và tiếp tục.
- Chỉ ghi thành công khi Load đã hoàn tất/commit.
- Dữ liệu và lịch sử không mất khi refresh.
- Các thông báo, trạng thái rỗng/đang tải/thất bại cần dễ hiểu.

## 9. Phân công đề xuất cho ba người

Đây là phân công cập nhật sau khi bổ sung giao diện, thay thế cách chia ba người theo Extract/Transform/Load ban đầu.

| Thành viên | Trách nhiệm chính | Bàn giao |
|---|---|---|
| Người 1 | Dữ liệu, database, Extract và Load | Dataset, SQL nguồn/đích, đọc nguồn, nạp/cập nhật/chống trùng, kiểm thử phần mình |
| Người 2 | Transform, backend Python và điều phối ETL | Làm sạch, mapping, kiểm tra chất lượng, API, run_id, log, thống kê và kiểm thử |
| Người 3 | Giao diện, tích hợp frontend–backend | Upload, các màn hình, trạng thái, kết quả/lịch sử, kiểm thử thao tác |

- Người 1 và 2 thống nhất interface giữa các bước trước khi code; người 2 và 3 thống nhất API sớm.
- Mỗi người viết phần báo cáo của mình, cùng kiểm thử chéo và bảo vệ.
- Cả ba phải chạy được demo và hiểu luồng đầy đủ.
- Chưa gán tên cụ thể cho từng vai trò. Người dùng chưa chọn vai trò.

## 10. Kế hoạch 14 ngày đề xuất

Chưa có hạn nộp thật; đây chỉ là mốc tham khảo.

| Thời gian | Công việc | Điều kiện hoàn thành |
|---|---|---|
| Ngày 1–2 | Chốt phạm vi, schema, mapping, quy tắc, API, phân công | Có thiết kế chung |
| Ngày 3–4 | Tạo dữ liệu, DB; đọc hai nguồn; dựng frontend theo hợp đồng API | Đọc được nguồn, có giao diện khung |
| Ngày 5–7 | Ghép Extract–Transform–Load, API và giao diện cơ bản | Có luồng chạy xuyên suốt |
| Ngày 8–9 | Hoàn thiện lỗi/trùng, cập nhật, log, lịch sử | Đối chiếu đúng kết quả mong đợi |
| Ngày 10 | Chạy lặp, cập nhật nguồn, kiểm thử lỗi | Có minh chứng |
| Ngày 11–12 | Hoàn thiện UX, README, báo cáo, slide | Người khác có thể làm theo để chạy |
| Ngày 13 | Cài từ đầu trên máy khác | Không phụ thuộc máy người viết |
| Ngày 14 | Diễn tập bảo vệ và sửa lỗi cuối | Cả ba hiểu demo |

Ưu tiên ETL đúng → API/giao diện chạy thật → kiểm thử và lưu bằng chứng → hoàn thiện trình bày. Hết ngày 7 cần có một luồng chạy được, dù dữ liệu còn nhỏ.

## 11. Kiểm thử và tiêu chí nghiệm thu

| Tình huống | Kết quả mong đợi |
|---|---|
| Dữ liệu hợp lệ từ hai nguồn | Nạp đúng và liên kết đúng |
| Mã có khoảng trắng/chữ thường | Chuẩn hóa trước kiểm tra trùng và liên kết |
| Ngày hợp lệ ở các định dạng cho phép | Cùng định dạng đích |
| Ngày không tồn tại hoặc thiếu khóa | Loại có lý do, không làm hỏng bản hợp lệ |
| Trùng hoàn toàn/trùng sau chuẩn hóa | Một thực thể đích, dòng bỏ có nhật ký |
| Cùng khóa, phiên bản khác | Chọn/cập nhật theo chính sách |
| Cùng khóa, cùng phiên bản, khác nội dung | Xử lý xung đột rõ ràng |
| Nguồn cũ hơn đích | Không ghi đè bản mới |
| Thanh toán không có sinh viên | Không tạo quan hệ sai, có nhật ký |
| Chạy lần 2, nguồn không đổi | Số lượng, nội dung nghiệp vụ và tổng tiền không đổi; không có khóa trùng |
| Sửa email, tăng updated_at rồi chạy | Cập nhật đúng một sinh viên, không tăng số sinh viên |
| Thêm giao dịch mới rồi chạy | Chỉ thêm giao dịch mới theo dữ liệu kiểm thử |
| CSV thiếu cột bắt buộc | Báo lỗi cấu trúc rõ ràng |
| MySQL nguồn mất kết nối | Run thất bại rõ, không báo thành công hoặc làm hỏng đích |
| Lỗi giữa Load | Theo chính sách rollback đã công bố; ghi run thất bại |
| Bấm chạy lặp khi đang xử lý | Không tạo các lần chạy cạnh tranh ngoài ý muốn |
| Cài mới trên máy khác | Chạy lại được theo README |

Chứng minh chạy lại: giữ nguyên nguồn và database đích sau lần 1, chạy lần 2; đối chiếu số bản ghi, khóa trùng, nội dung và tổng tiền. Không reset đích giữa hai lần. Có thể chạy lần 3 để minh họa cập nhật; đây là phần tăng chất lượng, không thay thế lần 2 nguồn giữ nguyên.

## 12. Báo cáo, so sánh và sản phẩm nộp

Bố cục đề xuất:

1. Bài toán, mục tiêu và phạm vi.
2. Cơ sở lý thuyết ETL, làm sạch, mapping, trùng và chất lượng dữ liệu.
3. Kiến trúc và luồng dữ liệu.
4. Thiết kế nguồn/đích, khóa, bảng mapping và quy tắc.
5. Cài đặt ETL và giao diện.
6. Kiểm thử, kết quả từng bước và bằng chứng chạy lặp.
7. So sánh giải pháp, hạn chế và hướng phát triển.
8. Phân công, đóng góp, tài liệu tham khảo và công cụ AI đã dùng.

Phần so sánh phải có script Python, công cụ tại chỗ và công cụ cloud. Ví dụ đã đề xuất: Python / Apache Hop / Azure Data Factory. So sánh cách phát triển, triển khai, biến đổi tùy chỉnh, log/giám sát, bảo trì, chi phí và mức phù hợp. Không cần triển khai cả ba; cần trích nguồn chính thức khi viết báo cáo, không tự bịa chi phí hoặc tính năng.

Nguồn tham khảo được nhắc trong trao đổi:

- MySQL upsert: https://dev.mysql.com/doc/refman/8.4/en/insert-on-duplicate.html
- Apache Hop: https://hop.apache.org/manual/latest/
- Azure Data Factory: https://learn.microsoft.com/en-us/azure/data-factory/

Sản phẩm nộp: báo cáo, mã nguồn/cấu hình, dữ liệu giả lập, README, bộ kiểm thử và bằng chứng, slide nếu cần bảo vệ. Video là tùy chọn hữu ích, chưa thấy yêu cầu bắt buộc trong tài liệu.

Demo đề xuất 7–10 phút, không phải thời lượng giảng viên ấn định: giới thiệu nguồn sai/trùng → chạy lần 1 → xem từng bước và lỗi → kiểm tra đích → chạy lần 2 không trùng → thay đổi nguồn và chạy tiếp → trình bày một lỗi.

## 13. Checklist tổng hợp

- [ ] Có hai nguồn khác định dạng, đọc thực tế.
- [ ] ETL bằng Python, đủ Extract–Transform–Load.
- [ ] Ít nhất 50 bản ghi, có hợp lệ/sai/trùng.
- [ ] Chuẩn hóa mã sinh viên và ngày tháng.
- [ ] Có bảng Data Mapping đầy đủ.
- [ ] Có quy tắc chất lượng, khóa và xử lý trùng/xung đột.
- [ ] Có chính sách cập nhật và thử nghiệm chứng minh.
- [ ] Nạp vào database tổng hợp, có ràng buộc cần thiết.
- [ ] Lưu dữ liệu/kết quả từng bước theo run_id.
- [ ] Lưu nhật ký bản ghi bị loại với lý do.
- [ ] Chạy hai lần trên đích giữ nguyên, chứng minh không trùng.
- [ ] Có kiểm thử lỗi/ngoại lệ và bằng chứng.
- [ ] Giao diện gọi xử lý thật, có lịch sử và trạng thái rõ.
- [ ] Có phần so sánh script/tại chỗ/cloud.
- [ ] Có hướng dẫn cài mới và chạy lại.
- [ ] Cả ba thành viên hiểu kiến trúc, dữ liệu và quy tắc.

## 14. Cách Codex nên tiếp nhận tài liệu

Nếu người dùng chỉ yêu cầu đọc/lập kế hoạch, chưa tự triển khai toàn bộ. Đầu tiên kiểm tra mã nguồn và hướng dẫn repository hiện có, đọc tài liệu đề bài nếu có, rồi:

1. Tóm tắt phạm vi và phân biệt yêu cầu bắt buộc với đề xuất.
2. Đối chiếu checklist với tình trạng repository; không giả định đã có code hoặc đã kiểm thử.
3. Đề xuất stack, kiến trúc, cấu trúc thư mục và API phù hợp nhóm ba người.
4. Chỉ rõ các quyết định chưa chốt: framework, mẫu mã sinh viên, updated_at, xung đột, transaction, lịch thực tế và tên người nhận việc.
5. Lập kế hoạch triển khai từng bước, có luồng nhỏ chạy được sớm.
6. Khi được giao triển khai, làm cả ETL và giao diện thật, kiểm thử kết quả dữ liệu, cập nhật README và lưu minh chứng.

Không hiểu các đề xuất trong bản tổng hợp là yêu cầu nguyên văn của giảng viên. Không trình bày các kết quả mong đợi như kết quả đã đo được.

### Prompt khởi đầu gợi ý để người dùng gửi Codex

```text
Hãy đọc docs/project-context.md và PDF đề bài trong docs nếu có.
Nhóm tôi có 3 người, làm chủ đề 02 về ETL bằng Python và muốn có
giao diện web hoàn thiện, chạy dữ liệu thực tế.

Trước tiên chưa viết code. Hãy kiểm tra repository hiện có, tóm tắt
yêu cầu, lập checklist đối chiếu với đề, đề xuất kiến trúc/stack,
cấu trúc thư mục, API và phân công 3 người. Phân biệt yêu cầu bắt buộc
với các thiết kế đề xuất; nêu những quyết định còn cần thống nhất.
```
