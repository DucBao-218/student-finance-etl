# Phiếu Người 1 — Dữ liệu, database, Extract và Load

Người nhận: **chưa gán tên**. Đọc [hướng dẫn chung](../getting-started.md) và [trạng thái dự án](../project-status.md) trước.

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
| D1-02 | Rà soát 120 dòng mẫu và đáp án; đối chiếu mã bị loại/giữ | Bảng tình huống, giải thích số lượng/tổng tiền | Giải thích độc lập 49 sinh viên, 54 giao dịch, 17 dòng loại; không lấy đầu ra ETL làm đáp án |
| D1-03 | Chạy hai lượt qua web/HTTP trên MySQL, không reset; dùng verify_rerun | Báo cáo JSON, hai run_id và snapshot/ảnh cần dùng | Nguồn không đổi, khóa duy nhất, snapshot và tổng tiền không đổi; lần 2 không có inserted/updated/version_only |
| D1-04 | Đối chiếu Load khi nguồn mới hơn, cũ hơn, cùng phiên bản xung đột và version_only | Bảng từng ca cùng test/bằng chứng | Mỗi ca chỉ thay đúng thực thể dự kiến; lịch sử chỉ rõ hành động, không tăng thực thể ngoài ý muốn |
| D1-05 | Kiểm chứng lỗi đọc nguồn, rollback và khóa đồng thời trong môi trường biệt lập, phối hợp Người 2 | Log/kết quả test và giải thích ranh giới transaction | Lỗi Load không để lại thay đổi nghiệp vụ; audit còn truy vết; hai yêu cầu không cùng chạy |
| D1-06 | Viết phần dữ liệu/DB/Extract/Load, hướng dẫn cài và giải thích migration | Phần báo cáo, hình ERD và kiểm tra hướng dẫn trên máy khác | Người khác đọc hướng dẫn và dựng lại được; dùng đúng tên/cấu trúc thực tế |

D1-01, D1-02 làm trước D1-03. D1-04/D1-05 phối hợp D2-02/D2-03. D1-06 có thể viết dần, hoàn tất sau khi đã có minh chứng.

## Cách kiểm tra

Chạy `python -m scripts.check` theo README; bộ MySQL riêng dùng `compose.test.yaml`. D1-03 chạy `python -m scripts.verify_rerun` khi ứng dụng thật đã mở. Kết quả ở database hiện tại không nhất thiết là baseline nếu đã có dữ liệu khác.

Không sửa trực tiếp migration 0001 đã sử dụng. Nếu phát hiện cần đổi schema, tạo revision mới, cập nhật models/mapping và trao đổi Người 2 trước khi ghép. Không chạy seed SQL INSERT lần nữa lên nguồn đang có cùng PK.

## Cần phối hợp

- Người 2: dạng dữ liệu giữa các bước, commit/rollback, mã lỗi, bổ sung trường.
- Người 3: preview nguồn và dữ liệu hiển thị; API nguồn ở `app/api/sources.py` do bạn chủ trì.
- Tệp chung: xem shared-files.md; không tự đổi business key hoặc đáp án để làm test đạt.

## Checklist bàn giao và bảo vệ

- [ ] D1-01 đến D1-06 có đầu ra hoặc ghi rõ người/phần còn chờ.
- [ ] Tests liên quan đạt; minh chứng đặt đúng run_id, không chứa mật khẩu thật.
- [ ] Giải thích được vì sao thanh toán dùng payment_id, không dùng student_code làm khóa duy nhất.
- [ ] Giải thích được vì sao không truncate đích trước mỗi lượt, vì sao Load sinh viên trước.
- [ ] Giải thích được audit nào còn sau rollback và migration khác gì việc chạy ETL.

Thêm chỉ mục/tối ưu hiệu năng khi có nhu cầu đo được là cải tiến. Không bắt buộc mở rộng thêm nguồn hay công nghệ khác để hoàn thành vai trò.
