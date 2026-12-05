# Phiếu Người 1 — Dữ liệu, database, Extract và Load

## Tiến độ hiện tại — 05/12/2026

D1-01…D1-05 đạt kiểm tra kỹ thuật trên MySQL mới; D2→D1 đọc lại raw/manifest/snapshot và hash KT3 bằng cách tính riêng. D1-06 có tài liệu/bằng chứng; báo cáo học phần và diễn tập còn chờ.

Codex thực thi và rà soát theo ba vai trò **theo ủy quyền mới của người dùng**, với [bằng chứng kỹ thuật](../technical-acceptance.md); không ký tên hoặc xác nhận mức hiểu thay người thật. Mục nhận việc bên dưới là kế hoạch gốc. [Sổ mới](../evidence-register.md) và [tiến độ](../project-status.md) thay các ghi chú chờ kỹ thuật cũ; các ô diễn tập/chốt bản/báo cáo chưa được xác nhận.

Người nhận: **Lâm Đức Bảo — B24DCCC033**, được xác nhận ngày **04/12/2026**. Đọc [hướng dẫn chung](../getting-started.md) và [trạng thái dự án](../project-status.md) trước.

Người kiểm tra chéo chính: **Nguyễn Hoài Nam — Người 2, nhóm trưởng**. Bạn kiểm tra chéo web/kết quả của **Dương Văn Nguyên — Người 3**. Mã việc D1-01…D1-06 giữ nguyên; dùng thêm KT1–KT4 để nối công việc với ca và minh chứng.

## Tiến độ thực hiện ngày 04/12/2026

Đã có phần triển khai và kiểm chứng máy trên nhánh `B24DCCC033-Bao`. Đọc [báo cáo Member 1](../reports/member-1.md) và [minh chứng tuyển chọn](../reports/member-1-evidence.json) trước khi nhận bàn giao. Các ca được script chạy qua HTTP/MySQL thật; không điền xác nhận thay Nam/Nguyên hoặc coi Bảo đã diễn tập bảo vệ.

| Mã việc | Đầu ra đã thực hiện | Phần còn chờ |
|---|---|---|
| D1-01 | Sandbox riêng, schema/PK/FK, quyền nguồn SELECT, health và migration lặp giữ dữ liệu | Nam rà/xác nhận |
| D1-02 | Đáp án độc lập đủ 120 dòng, đúng 17 vị trí/lý do loại, số đếm và tổng tiền | Kiểm tra chéo KT1/KT2 theo phân công |
| D1-03 | Hai lượt HTTP trên cùng nguồn/đích; so snapshot, FK và tổng tiền từng sinh viên; báo cáo rerun | Nam xác minh KT3; Nguyên bổ sung ảnh/thao tác trình duyệt |
| D1-04 | KT4a/b/c/d: updated, conflict, stale, version_only, giá trị trước/sau theo run_id | Nguyên xác minh độc lập |
| D1-05 | Lỗi đọc bảng nguồn qua HTTP, test cổng nguồn không kết nối, rollback bằng lỗi MySQL thật và HTTP 409 khi cạnh tranh | Nam rà log/test; không gọi lỗi bảng là lỗi mạng |
| D1-06 | Báo cáo/ERD, dữ liệu trích, truy vấn SQL, cách tái tạo và hồ sơ bàn giao | Người khác cài trên máy riêng; Bảo tự chạy/giải thích và tập bảo vệ |

Kết quả: 30 bài cục bộ đạt, 1 bỏ qua; bộ gồm SQLite + MySQL có 43 bài đạt, 1 bỏ qua. Tệp raw/clean/actions/snapshot đầy đủ ở evidence; các JSON trong docs/reports được chọn để gửi cùng Git. Việc còn chờ không ngăn bàn giao phần kỹ thuật, nhưng chưa được đánh dấu toàn bộ D1 nghiệm thu xong.

## Mục tiêu và phần đã có

Bạn đảm bảo đọc đúng hai nguồn, nạp đúng MySQL đích và chứng minh chạy lại không tạo trùng. Đã có schema, migration 0001, seed, Extract, Load, transaction và script kiểm chứng; nhiệm vụ là hiểu, kiểm tra, hoàn thiện và thu minh chứng, không viết lại từ đầu.

Đọc mã theo thứ tự:

1. `app/config.py`, `compose.yaml`, `sql/001_databases.sql`, `sql/002_source.sql`.
2. `app/db/models.py`, `session.py`, `migrate.py`, `migrations/versions/0001_initial_schema.py`.
3. `app/contracts.py`, `app/etl/extract.py`, `load.py` và phần transaction trong `runner.py`.
4. `scripts/generate_samples.py`, `data/expected/README.md`, `scripts/verify_rerun.py`.
5. `tests/test_pipeline.py`, `tests/test_shared.py` và `tests/conftest.py`.

## Công việc theo thứ tự

| Mã | Việc cụ thể | Bàn giao | Điều kiện hoàn thành |
|---|---|---|---|
| D1-01 | Tự dựng môi trường; kiểm tra hai database, tài khoản nguồn chỉ đọc và schema đích | Ghi nhận môi trường, kết quả health và sơ đồ bảng | Chỉ ra PK/FK, các bảng audit; chạy lại init_db không mất dữ liệu |
| D1-02 | Rà soát 120 dòng mẫu và đáp án; đối chiếu mã bị loại/giữ trong KT1/KT2 | Bảng tình huống, số đếm từng nguồn và tổng tiền | Giải thích độc lập 60 = 49 + 11 sinh viên, 60 = 56 + 4 thanh toán ở Transform; sau Load còn 49/54, 17 dòng loại |
| D1-03 | Thực hiện KT3 qua web/HTTP trên MySQL, không reset; dùng verify_rerun | Báo cáo JSON, hai run_id, đối chiếu từng sinh viên và snapshot/ảnh | Nguồn, khóa, toàn bộ nội dung và tổng tiền không đổi; lần 2 không inserted/updated/version_only; Người 2 xác minh |
| D1-04 | Thực hiện KT4 sau KT3: nguồn mới, cùng phiên bản xung đột, nguồn cũ; bổ sung version_only khi cần | Biến thể nguồn, trước/sau từng ca con và hành động Load | Đúng cập nhật theo updated_at; không áp chính sách bất biến giao dịch chưa được chọn; Người 3 xác minh |
| D1-05 | Kiểm chứng lỗi đọc nguồn, rollback và khóa đồng thời trong môi trường biệt lập, phối hợp Người 2 | Log/kết quả test và giải thích ranh giới transaction | Lỗi Load không để lại thay đổi nghiệp vụ; audit còn truy vết; hai yêu cầu không cùng chạy |
| D1-06 | Viết phần dữ liệu/DB/Extract/Load, hướng dẫn cài và giải thích migration | Phần báo cáo, hình ERD và kiểm tra hướng dẫn trên máy khác | Người khác đọc hướng dẫn và dựng lại được; dùng đúng tên/cấu trúc thực tế |

D1-01, D1-02 làm trước D1-03. D1-04/D1-05 phối hợp D2-02/D2-03. D1-06 có thể viết dần, hoàn tất sau khi đã có minh chứng.

Chi tiết [KT1–KT4](../acceptance-cases.md); điền [sổ minh chứng](../evidence-register.md). Trong KT1, phối hợp Người 2, bàn giao Người 3 xác minh; trong KT2, bạn xác minh log và số liệu độc lập. Không đưa biến thể KT4 vào giữa hai lượt KT3.

## Cách kiểm tra

Chạy `python -m scripts.check` theo README; bộ MySQL riêng dùng `compose.test.yaml`. D1-03 chạy `python -m scripts.verify_rerun` khi ứng dụng thật đã mở. Kết quả ở database hiện tại không nhất thiết là baseline nếu đã có dữ liệu khác.

Không sửa trực tiếp migration 0001 đã sử dụng. Nếu phát hiện cần đổi schema, tạo revision mới, cập nhật models/mapping và trao đổi Người 2 trước khi ghép. Không chạy seed SQL INSERT lần nữa lên nguồn đang có cùng PK.

## Cần phối hợp

- Người 2: dạng dữ liệu giữa các bước, commit/rollback, mã lỗi, bổ sung trường.
- Người 3: preview nguồn và dữ liệu hiển thị; API nguồn ở `app/api/sources.py` do bạn chủ trì.
- Tệp chung: xem shared-files.md; không tự đổi business key hoặc đáp án để làm test đạt.

## Checklist bàn giao và bảo vệ

- [x] D1-01 đến D1-06 có đầu ra hoặc ghi rõ người/phần còn chờ.
- [x] Tests liên quan đạt; minh chứng đặt đúng run_id, không chứa mật khẩu thật.
- [x] Người nhận kiểm tra đã đối đếm raw, xem các bản sai/trùng còn nguyên và ghi nhận đầu ra nhận được.
- [ ] Có thể trình diễn SV001 với PAY001/PAY051 và giải thích vì sao tổng 520.000 VND vẫn giữ qua chạy lại.
- [ ] Giải thích được vì sao thanh toán dùng payment_id, không dùng student_code làm khóa duy nhất.
- [ ] Giải thích được vì sao không truncate đích trước mỗi lượt, vì sao Load sinh viên trước.
- [ ] Giải thích được audit nào còn sau rollback và migration khác gì việc chạy ETL.

Thêm chỉ mục/tối ưu hiệu năng khi có nhu cầu đo được là cải tiến. Không bắt buộc mở rộng thêm nguồn hay công nghệ khác để hoàn thành vai trò.
