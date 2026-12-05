# Student Finance ETL — Báo cáo kỹ thuật Member 2

**Hồ sơ theo mốc thực thi gốc.** Trạng thái kỹ thuật sau tích hợp ở [nghiệm thu 05/12/2026](../technical-acceptance.md). Các ghi chú chờ/B2-C2 dưới đây phải đọc cùng hồ sơ bổ sung và tiến độ mới; không sửa số liệu lịch sử thành số đo lượt mới. Báo cáo học phần cuối vẫn hoãn đến khi nhóm chốt dự án.

Nguyễn Hoài Nam phụ trách Transform, contract backend và tích hợp. Bản thảo ngày 05/12/2026. Các phép kiểm trên máy Nam do Codex thực thi. Nhận xét cá nhân của người xác minh được dành cho đợt kiểm tra chéo.

## D2-01/02 và D2-05 · Từ dữ liệu nguồn đến dữ liệu có thể đối soát

Extract đọc CSV hồ sơ và bảng MySQL thanh toán của hai hệ thống độc lập. Dòng CSV có vị trí tính từ 2 sau header. Thanh toán có định danh nguồn là payment_id. Giữ giá trị thô ở đầu luồng giúp giải thích được cả những hàng không đi tới đích. Data Mapping quy định quan hệ trường, kiểu và khóa giữa hai phía. Ví dụ, updated_at từ chuỗi nguồn thành source_updated_at biểu diễn UTC, còn amount từ chuỗi thành Decimal trong Python và DECIMAL(15,2) trong MySQL. Ngày 03/04/2026 là ngày 3 tháng 4. Hai mốc 07:00 +07:00 và 00:00Z cùng ngày cho cùng phiên bản. [Mapping](../data-mapping.md) · [Quy tắc](../data-rules.md)

Transform kiểm tính đầy đủ của trường bắt buộc, tính hợp lệ của ngày, tiền và phiên bản trước khi xét tính duy nhất. Với SV002, chuẩn hóa mã, tên và khoảng trắng làm hai biểu diễn nguồn trở thành cùng nội dung. Chọn phiên bản mới nhất trong các bản hợp lệ bảo vệ dữ liệu trước bản sai có timestamp lớn hơn. Khi các bản mới nhất giống nhau, thứ tự input quyết định dòng raw nào đại diện cho clean. Khi nội dung khác nhau ở cùng phiên bản mới nhất, cả nhóm hợp lệ bị cách ly. Đổi thứ tự vẫn cách ly cùng các dòng. Load mới kiểm được quan hệ tham chiếu sau khi sinh viên đã flush. Khóa giao dịch là payment_id nên một sinh viên có thể có nhiều khoản. Tính chất chạy lặp được kiểm bằng toàn bộ nội dung và phiên bản từng khóa, cùng số lượng và tổng tiền theo sinh viên. [Transform](../../app/etl/transform.py) · [Load](../../app/etl/load.py)

### So sánh ba cách triển khai

| Tiêu chí | Script Python hiện tại | Apache Hop tại chỗ | AWS Glue trên cloud |
|---|---|---|---|
| CSV/MySQL | csv và SQLAlchemy đọc hai nguồn, ghi schema đích bằng session | CSV File Input và kết nối MySQL qua JDBC | CSV trên S3, JDBC MySQL. Cần quyền truy cập, đường mạng tới DB |
| Quy tắc và test | Hàm chuẩn hóa, chọn phiên bản, pytest kiểm cả raw/source_row và mã lỗi | Thiết kế pipeline biến đổi trên GUI. Unit test cấp dữ liệu đầu vào và so kết quả từng transform với golden dataset | Mã Spark/Python trong job. Có thể phát triển và kiểm bằng pytest trên image Glue. Phải thiết kế rõ thứ tự khi chọn đại diện |
| Triển khai, vận hành | Một web worker và MySQL. Nhóm quản migration, khóa, log, artifacts và recovery | Nhóm cài runtime Java, quản driver, phiên bản pipeline, máy chạy và lịch. Có thể chạy headless bằng hop-run | AWS quản tài nguyên thực thi job. Nhóm quản mã, IAM, kết nối, quan sát lỗi và dữ liệu trong S3 |
| Mô hình chi phí | Công phát triển, máy chạy, lưu trữ và bảo trì | Mã nguồn mở, tự chịu máy chủ, sao lưu, nhân sự vận hành | Chi phí job theo năng lực tính toán và thời gian dùng. S3 và dịch vụ liên quan tính riêng theo cấu hình |

Nguồn sản phẩm: [Hop CSV](https://hop.apache.org/manual/latest/pipeline/transforms/csvinput.html), [Hop MySQL](https://hop.apache.org/manual/latest/database/databases/mysql.html), [Hop unit testing](https://hop.apache.org/manual/latest/pipeline/pipeline-unit-testing.html), [Hop pipelines](https://hop.apache.org/manual/latest/pipeline/pipelines.html), [Glue CSV](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-format-csv-home.html), [Glue JDBC](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-connect-jdbc-home.html), [Glue local tests](https://docs.aws.amazon.com/glue/latest/dg/develop-local-docker-image.html), [Glue pricing](https://aws.amazon.com/glue/pricing/).

Đề chọn Python và yêu cầu giải thích bản sai, bản trùng cùng kết quả từng bước. Với bộ mẫu 120 dòng, nhóm có thể kiểm trực tiếp các quy tắc và transaction trong một ứng dụng, có ví dụ để trình diễn từng quyết định Load. Đổi sang Hop hoặc Glue sẽ cần tái hiện contract truy vết, chính sách phiên bản và tính nguyên tử của Load. So sánh trên dựa vào tài liệu sản phẩm. Hệ hiện tại đọc toàn nguồn vào bộ nhớ, hỗ trợ một worker, giữ artifacts trên đĩa cục bộ và cần tạo run mới sau gián đoạn. Chưa đo hiệu năng hoặc chi phí của ba giải pháp.

## D2-03 · Trạng thái, transaction và chứng cứ

| Trạng thái / tác nhân / bước | Commit, đích, audit và actions | Khóa và API | Căn cứ |
|---|---|---|---|
| queued · POST /runs · queued | create_run tạo lịch sử và chủ khóa trong cùng transaction. Đích chưa ghi | active_run_id giữ lượt. POST 202, POST khác 409, artifacts 409 | app/api/runs.py:15, app/etl/runner.py:21. Đã quan sát 202 khi thay lượt và 409 trên khóa tạo sẵn |
| running · runner.set_step · extract/transform/load | Mỗi bước commit trạng thái. Raw và clean ra tệp. Rejection Transform commit trước transaction nghiệp vụ. Flush sinh viên trước thanh toán | Khóa giữ đến hết xuất tệp. GET run được, artifacts 409 | app/etl/runner.py:48,84,88. Đọc từ code, B1 quan sát running/transform đã lưu |
| completed · Load · completed | Cùng transaction ghi đích, rejection Load, actions, thống kê và finished_at. Xuất snapshot sau commit | finally nhả khóa. GET run 200. Cần đủ 8 tệp và error rỗng để mở artifacts | app/etl/runner.py:100, app/api/common.py:8. B1 thấy lượt mới completed |
| failed · exception trước commit · giữ bước cuối | Rollback transaction Load nếu đang mở. Audit Transform đã commit vẫn còn, actions của lượt lỗi trong Load bằng 0 | finally cố nhả khóa. GET run trả error, GET artifacts 409 | Test rollback SQLite lượt trước và D1-05 của Bảo. app/etl/runner.py:111 |
| interrupted · startup lifespan · giữ transform trong B1 | Recovery commit status, finished_at và lý do. Không chạy lại Load, chỉ còn đích/audit đã commit trước sự cố | Xóa active_run_id. Cờ artifacts false. Upload 201 và POST 202 tạo lượt khác | Đã quan sát ở B1 qua lifespan thật, xem XML bên dưới |
| completed kèm cảnh báo · lỗi ghi load/actions.json · completed | DB đã commit 49/54, 105 actions, 17 rejections, 16.310.000 VND. Summary ghi cảnh báo, DB giữ thống kê | Khóa rỗng, GET run 200, listing và download summary 409 | Đã quan sát trên máy Nam, SQLite/TestClient, lỗi OSError có chủ đích, run 9faac4d3-b421-492f-b04a-cf7ac1efa7b8 |

Version Nam: nam/211 @ 4c27b7c94b948ec595328adffe1e5f6c68290521 cùng diff chưa stage. Python 3.13.18. Hash bốn tệp làm việc trong [JSON kiểm tra](member-2-evidence.json). D2-02 đã có 17 passed. D2-03 trước đó có 4 passed. Lượt này chỉ thêm một test startup. Fixture SQLite tạm có schema, nguồn thanh toán seed và đích nghiệp vụ rỗng. Tạo lượt cũ và ghi bước transform trước khi vào TestClient. Sau startup lượt cũ interrupted/transform có finished_at, lý do, khóa rỗng. Sau khi lượt mới hoàn thành, GET lại lượt cũ trả nguyên bản thông tin đã phục hồi.

Lệnh thực chạy tại gốc repo:

~~~powershell
$py = Join-Path ([IO.Path]::GetTempPath()) 'student-finance-d202-codex\venv\Scripts\python.exe'
& $py -B -m pytest -q -p no:cacheprovider -o junit_family=legacy --junitxml=docs/reports/member-2-startup.xml 'tests/test_api.py::test_startup_interrupts_running_run_and_accepts_next[sqlite]'
~~~

Kết quả 1 passed, 1 cảnh báo Starlette/TestClient. Run cũ 6eb12555-0b5b-478e-ac1f-a6516cb139c0, run mới ae966e99-44b3-44ac-b0e3-f4ccac1030d7. [JUnit](member-2-startup.xml)

B2/C2 trên Nam chưa chạy. Lệnh docker version trả CommandNotFoundException, đường dẫn chuẩn của Docker CLI không tồn tại. D1-05 trước đây trên Bảo cho một POST thành công và một 409 khi giữ lượt đầu tại Extract, snapshot cuối ổn định, run db72d468-6d91-4f47-ab3a-c3059109755b. Test MySQL test_mysql_simultaneous_requests_only_create_one_run gọi create_run từ hai thread, kiểm đúng một busy, khóa trỏ ID thắng. Chưa đo chủ khóa từ MySQL trên Nam. Để tiếp tục cần Compose với service mysql-test, sau đó sandbox Member 1 mới, marker đúng, đích rỗng và nguồn/volume riêng theo README. [Verification](../verification.md) · [Collector](../../scripts/member1_acceptance.py)

## D2-04 · Contract ETL và API

Extract → RawRecord(source_row, data). Transform → CleanRecord(source_row, raw_data, data) và RejectedRecord(source, source_row, raw_data, error_code, reason). Load nhận clean với date/datetime UTC/Decimal, trả actions theo entity/business_key/action và rejections. Runner sở hữu transaction và chuyển kiểu khi xuất JSON. Log rejection thiếu trường stage, khóa đã chuẩn hóa, vị trí bản thắng và giá trị đích tại thời điểm xung đột. Nối raw/clean theo nguồn, source_row và run_id, nối snapshot và actions theo khóa. [Contracts](../../app/contracts.py) · [Contract HTTP](../api-contract.md)

| Endpoint / điều kiện | Đặc tả và thực tế | Bằng chứng |
|---|---|---|
| POST runs, upload hợp lệ và rảnh | RunRequest dùng UUID, RunAccepted trả 202 với run_id/status | TestClient B1, app/api/runs.py:15 |
| POST runs thiếu tệp đã upload / UUID sai | 404 / 422 | Probe TestClient SQLite trên Nam |
| POST uploads/students quá giới hạn / CSV thiếu cột | 413 / 422; hợp lệ trả 201 | Probe TestClient |
| POST runs với khóa bận | 409; khóa đã tồn tại trước request | TestClient Nam; HTTP thật cạnh tranh trên Bảo |
| GET runs/{id}/artifacts và /artifacts/summary.json khi chưa sẵn sàng | Cả hai 409. GET run, actions, rejections vẫn đọc DB | Probe TestClient; ca lỗi xuất tệp lượt trước |
| GET sources/payments thiếu bảng nguồn | SQLAlchemyError qua handler trả 503. GET health tự bắt lỗi và trả payload ready=false | 503 đo bằng TestClient; health đọc app/api/health.py:13 |
| Results API/UI | GET run có status, current_step, error, artifacts_ready. Web đọc tệp khi sẵn sàng, ghép dòng theo nguồn/source_row, thấy cảnh báo khi completed có error | app/api/common.py:8, app/api/results.py:44, app/static/app.js:347 và :496. Browser chờ Nguyên |

Đã lấy app.openapi() từ checkout và đối chiếu các path/method của router /api. Chênh lệch tại 4c27b7c: OpenAPI chỉ công bố 202/422 cho POST runs, 201/422 cho upload và 200/422 cho GET artifacts. Docs/API runtime có thêm 404/409/413, và 503 từ handler DB. Client sinh từ OpenAPI sẽ thiếu mô tả các nhánh lỗi đó. Nam chốt phần schema/handler cùng Bảo cho upload/nguồn và Nguyên cho Results trước khi thay contract. Mã, tài liệu quy tắc, schema và đáp án không được sửa ở đợt rà này. [Responses thực đo và OpenAPI](member-2-evidence.json) · [API schemas](../../app/api/schemas.py) · [Handler DB](../../app/main.py)

## KT1–KT4 · Đối chiếu hồ sơ HTTP/MySQL của Bảo

Bản Bảo: B24DCCC033-Bao @ b6bc166 + cây làm việc 04/12, MySQL 8.4.13, đích ban đầu rỗng, 60 CSV + 60 MySQL. Baseline **2dc22561-75ca-43fe-8742-e86dec8cba68**. Các số ở hai bảng sau thuộc chuỗi này. [Hồ sơ chạy](member-1-evidence.json)

| KT2, cùng một run | Kỳ vọng | Đo hoặc tái tính | Bằng chứng |
|---|---|---|---|
| Sinh viên | 60 = 49 clean + 11 loại Transform | 60 raw; 11 rejection sinh viên; còn 49 | Extract + nhật ký loại |
| Thanh toán | 60 = 56 clean + 4 loại Transform | 60 raw; 3 INVALID_AMOUNT, 1 INVALID_DATE; còn 56 | Extract + nhật ký loại |
| Load | 105 = 103 inserted + 2 rejected | 49 + 56 ứng viên; 103 thực thể mới; PAY040, PAY049 bị loại | checks.first_run_actions và snapshot |
| Tổng loại | 17 = 11 + 4 + 2 | So đa tập (source, source_row, error_code) với manifest, khớp 17/17 | JSON Member 2 + manifest |
| Đích | 49 SV, 54 GD, 16.310.000 VND | Đếm snapshot 49/54; cộng Decimal được 16.310.000 | Snapshot baseline |

[Raw](member-1-extract.json) · [Rejections](member-1-baseline-rejections.json) · [Snapshot](member-1-baseline-snapshot.json) · [Manifest](../../data/expected/record-outcomes.csv)

- SV002 dòng 3 có mã gốc “SV002”, dòng 53 là “ sv002 ” và tên dư khoảng trắng. Cùng email, ngày sinh và phiên bản. Manifest giữ dòng 3, dòng 53 DUPLICATE. Raw đầy đủ của hai dòng nằm trong member-2-evidence.json.
- PAY040 → SV999, 400.000 VND; PAY049 → “ sv049 ” → SV049, 490.000 VND. Cả hai hợp lệ khi Transform. Load kiểm FK sau flush và loại UNKNOWN_STUDENT. SV999 vắng, SV049 bị SOURCE_CONFLICT ở dòng 50/59. Mỗi payment có một định danh nguồn, cả hai đều vắng trong snapshot. Xem raw_data và reason của từng rejection.
- KT1: dòng 2/52 là SV001, dòng 2 đại diện. Snapshot có một SV001 với PAY001 = 10.000 và PAY051 = 510.000, hai khóa riêng, tổng 520.000 VND. Gộp theo mã sinh viên tại Transform thanh toán sẽ làm mất một khoản hợp lệ.

### KT3 · Hai lượt trên cùng nguồn và đích

Lượt sau **7f2e4329-1b12-4293-9a99-a37b2452a931**. Collector dùng lại upload_id cho hai lần start liên tiếp trong cùng sandbox. Hash raw CSV, raw thanh toán và snapshot trong hồ sơ trùng từng cặp. Checkout có bản trích baseline, báo cáo comparison và hash của lần hai. Thư mục raw gốc hai lượt chưa được bàn giao vào checkout. [Collector, hai lần start](../../scripts/member1_acceptance.py) · [Bản so trên máy Nam](member-2-evidence.json)

| Đại lượng | Lượt đầu | Lượt sau | Chênh lệch |
|---|---:|---:|---|
| Sinh viên, thanh toán | 49 / 54 | 49 / 54 | 0 thêm, 0 mất, 0 đổi trường của cả hai bảng theo comparison |
| Khóa, FK, phiên bản | Snapshot đầy đủ gồm source_updated_at | Cùng SHA-256 snapshot | Kiểm tính duy nhất/FK bằng per_student trên bản trích baseline; báo cáo Bảo so từng bản ghi theo khóa |
| Nhóm sinh viên | 49 nhóm | 49 nhóm | Tính lại số khoản và số tiền từng nhóm từ snapshot baseline, khớp từng dòng per_student_before và per_student_after |
| Tổng | 16.310.000 | 16.310.000 | 0 VND. Lượt đầu 103 inserted, lượt sau 103 unchanged, mỗi lượt 2 rejected tại Load |

Đường dẫn Bảo cần gửi nếu Nam muốn tính lại hash từ hai bản gốc: evidence/member-1/20261204T025427Z-e5eaf8fa/runs/<run_id>/extract/{students_raw,payments_raw}.json và load/target_snapshot.json dưới cùng thư mục run. Cặp Edge/MySQL của tài liệu D3 ngày 05/12 và member-1-rerun.json thuộc trạng thái sau KT4. Còn thiếu walkthrough của Nguyên cho cặp baseline.

**Nhận xét độc lập của Nam:** ____________________

### KT4 · Sau lượt hai KT3

| Ca | Run ID sau thay đổi | Nguồn, action và snapshot trước → sau |
|---|---|---|
| a | 1622f9df-0868-4571-985a-25d5cfc310b3 | Từ snapshot KT3: sửa tên SV005 và nâng PAY001 10.000 → 12.345 tại 01/04 UTC. Hai updated, tổng 16.310.000 → 16.312.345 |
| b | 06986b26-53c1-4274-87b3-1663648e00b2 | Từ a: gửi 99.999 cùng phiên bản. TARGET_CONFLICT, đích vẫn 12.345, tổng 16.312.345 |
| c | 83ea3408-c286-4985-9a6f-632406a41e3a | Từ b: gửi 10.000 với phiên bản 01/03 cũ. stale, tiền và phiên bản đích giữ nguyên |
| d | 777de053-e674-44bf-a396-34412087c972 | Từ c: gửi 12.345 với phiên bản 02/04 mới. version_only, chỉ tiến phiên bản, tổng vẫn 16.312.345 |

Tra cases.KT4*.source_change và comparison trong JSON Bảo. Khi có TARGET_CONFLICT, đọc raw_data của rejection hoặc raw PAY001 và snapshot của lượt ngay trước/sau theo đường dẫn KT3, thay run_id tương ứng. Action chỉ mang khóa và loại hành động.

## D2-06 · Danh mục cho Chat 02

| Nhóm sản phẩm | Nguồn đã có | Cần hoàn thiện |
|---|---|---|
| Báo cáo | Bản này, member-1.md, member-3.md, docs/requirements-checklist.md | Nam hợp nhất, kiểm rubric và phiên bản cuối |
| Code, cấu hình, dữ liệu | Checkout + diff, app/, migrations/, compose*.yaml, data/samples, data/expected, sql/, uv.lock | Nam chốt bản nộp sau kiểm tra chéo |
| Hướng dẫn dựng lại | README.md, CONTRIBUTING.md, docs/handoff.md | Thực hiện cài và chạy trên máy khác, ghi commit và môi trường |
| Minh chứng và nhận xét | JUnit startup, JSON đối chiếu Member 2, JSON KT Bảo, ảnh/JSON D3 trong docs/reports, docs/evidence-register.md | Bổ sung sandbox sau thay contract, raw gốc, walkthrough đúng run và nhận xét theo phân công |

Mức bàn giao: **đã chuẩn bị gói bàn giao**. Đề PDF xác định tiêu chí học phần; code/test/migration của checkout xác định hành vi. Tài liệu pack mốc 04/12 và mô tả “chưa commit” của UI ở handoff ghi lịch sử trước commit 4c27b7c. Kết quả máy gắn với phiên bản riêng của từng người.

| Ca | Thực thi đã ghi | Người xác minh được giao | Trạng thái và đầu vào cần chuyển |
|---|---|---|---|
| KT1 / AR-04/05 | Collector tự động máy Bảo, Codex đối chiếu hồ sơ trên Nam | Nguyên | Đã làm nhưng thiếu minh chứng. Kiểm SV001 qua UI và cho nhận xét |
| KT2 / AR-05/07/09 | Cùng run baseline, 17/17. Codex kiểm manifest | Bảo | Đã làm nhưng thiếu minh chứng. Nguyên thao tác UI, Bảo rà số đếm |
| KT3 / AR-10 | Cặp baseline Bảo; đã đối chiếu hash báo cáo và 49 nhóm | Nam | Đã làm nhưng thiếu minh chứng. Nguyên bổ sung thao tác, Nam nhận raw và ký nhận sau khi tự kiểm |
| KT4 / AR-05 | Chuỗi a–d trên máy Bảo | Nguyên | Đã làm nhưng thiếu minh chứng. Rà giá trị, phiên bản và ảnh từng run |
| D2-03 / AR-11 | Codex chạy TestClient/SQLite trên Nam; D1-05 MySQL là hồ sơ Bảo | Bảo, Nguyên | Đã làm nhưng thiếu minh chứng. Bảo rà transaction, Nguyên kiểm cảnh báo trên browser |
| B2/C2 trên Nam | Chưa chạy | Nam + Bảo | Chưa đạt. Bổ sung Docker Compose và sandbox rỗng có marker |

Chưa nhận nhận xét độc lập cho các dòng trên. Cả nhóm cần minh chứng cài máy khác và diễn tập giải thích luồng trước khi chốt bộ nộp.
