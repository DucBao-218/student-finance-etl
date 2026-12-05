# Báo cáo phần dữ liệu database Extract và Load của Member 1

**Hồ sơ theo mốc thực thi gốc.** Trạng thái kỹ thuật sau tích hợp ở [nghiệm thu 05/12/2026](../technical-acceptance.md). Các ghi chú chờ/B2-C2 dưới đây phải đọc cùng hồ sơ bổ sung và tiến độ mới; không sửa số liệu lịch sử thành số đo lượt mới. Báo cáo học phần cuối vẫn hoãn đến khi nhóm chốt dự án.

Người phụ trách: **Lâm Đức Bảo — B24DCCC033**. Nhánh thực hiện: `B24DCCC033-Bao`. Ngày thực hiện: **04/12/2026**.

Đã hoàn thiện phần triển khai, đối soát và minh chứng tự động của Member 1 trên HTTP/MySQL thật. Hồ sơ này để Nam/Nguyên kiểm tra chéo và ghép vào báo cáo nhóm. Chưa thay cho xác nhận của hai thành viên, thao tác trực quan trên trình duyệt hoặc cài trên máy khác.

## Bài toán và phạm vi

Nguồn CSV chứa hồ sơ sinh viên; nguồn MySQL lưu thanh toán dạng chưa chuẩn hóa. Một sinh viên có nhiều giao dịch. Python đọc nguyên trạng, chuẩn hóa/kiểm tra ở Transform, nạp sinh viên trước thanh toán rồi lưu snapshot và nhật ký theo run_id.

Member 1 chịu trách nhiệm nguồn dữ liệu, schema, Extract/Load, chính sách cập nhật ở đích và đối soát. Quy tắc Transform/runner được sử dụng qua contract chung của Nam; giao diện/API kết quả vẫn thuộc phạm vi Nguyên. Không bổ sung nghiệp vụ thu tiền thật, xác định nợ hay hoàn tiền.

## Mô hình dữ liệu

Hai database nghiệp vụ `finance_source` và `integration_target` cùng nằm trên một MySQL server trong mỗi môi trường demo. Đây là hai vai trò dữ liệu riêng, không mô tả là hai máy chủ độc lập.

```mermaid
erDiagram
    STUDENTS ||--o{ PAYMENTS : has
    ETL_RUNS ||--o{ ETL_REJECTIONS : records
    ETL_RUNS ||--o{ ETL_LOAD_RESULTS : records
    STUDENTS {
        varchar student_code PK
        varchar full_name
        date birth_date
        varchar email
        datetime source_updated_at
    }
    PAYMENTS {
        varchar payment_id PK
        varchar student_code FK
        decimal amount
        date payment_date
        datetime source_updated_at
    }
    ETL_RUNS {
        varchar run_id PK
        varchar upload_id
        varchar status
        varchar current_step
        datetime started_at
        datetime finished_at
        json stats
        text error
    }
    ETL_REJECTIONS {
        int id PK
        varchar run_id FK
        varchar source
        varchar source_row
        json raw_data
        varchar error_code
        text reason
    }
    ETL_LOAD_RESULTS {
        int id PK
        varchar run_id FK
        varchar entity
        varchar business_key
        varchar action
    }
```

`etl_locks` là bảng điều phối riêng, có một dòng `lock_id=1` và active_run_id; không phải quan hệ nghiệp vụ mới. `alembic_version` giữ phiên bản schema. Không xóa bảng nghiệp vụ mỗi lượt ETL.

| Bảng nguồn | Định nghĩa |
|---|---|
| payments_source.payment_id | VARCHAR(40), PK; định danh giao dịch, không cho hai hàng cùng khóa ở nguồn hiện tại |
| student_code, amount, payment_date, updated_at | VARCHAR(80); cố ý giữ số/ngày lỗi để Python kiểm tra |

Đích dùng `students.student_code` PK, `payments.payment_id` PK, `payments.student_code` FK. Tiền lưu DECIMAL(15,2), xử lý bằng Decimal; ngày lưu DATE; phiên bản nguồn DATETIME UTC. Chi tiết cột/độ dài/null/FK được trích thật trong [member-1-environment.json](member-1-environment.json) và mapping chung.

## Dữ liệu và đáp án độc lập

Dataset dùng 60 dòng CSV + 60 hàng MySQL hư cấu. Tên/mã thành viên trong tài liệu phân công không được đưa vào bộ dữ liệu thử.

[record-outcomes.csv](../../data/expected/record-outcomes.csv) liệt kê đủ 120 dòng với kết quả dự kiến từ đặc tả dữ liệu; không lấy đầu ra Transform để sinh đáp án. Ca kiểm tra đối chiếu cả tập (nguồn, vị trí, mã lỗi), không chỉ số lượng.

| Điểm đối soát | Kết quả baseline đo được |
|---|---:|
| Sinh viên Extract | 60 |
| Sinh viên clean / loại Transform | 49 / 11 |
| Thanh toán Extract | 60 |
| Thanh toán clean / loại Transform | 56 / 4 |
| Loại tại Load do không liên kết được sinh viên | 2 |
| Tổng dòng loại | 17 |
| Sinh viên / giao dịch đích | 49 / 54 |
| Tổng tiền | 16.310.000 VND |

SV001 có PAY001=10.000 và PAY051=510.000, tổng 520.000 VND. Bỏ bản sao CSV của sinh viên vẫn giữ cả hai giao dịch. Đáp án và bảng lỗi chi tiết: [data/expected/README.md](../../data/expected/README.md).

## Extract và quyền nguồn

CSV được kiểm tra UTF-8/BOM, header, số ô và cấu trúc. Extract trả source_row cùng raw, giữ cả ngày sai, tiền âm và dòng trùng. ETL không sửa CSV hay bảng nguồn; các biến thể kiểm thử chỉ do công cụ chuẩn bị dữ liệu trong sandbox thay đổi.

Tài khoản `etl_reader` có SELECT trên nguồn. Ca D1-01 thử UPDATE với điều kiện `WHERE 1=0` và MySQL từ chối quyền; không có hàng nào bị thay đổi trong phép thử. Snapshot nguồn 60/60 dòng được lưu trong [member-1-extract.json](member-1-extract.json).

## Load và cập nhật

`load()` dùng session của runner, không tự commit. Sinh viên được flush trước thanh toán. Khi lỗi kỹ thuật ở Load, transaction chung rollback cả thay đổi sinh viên, thanh toán và các LoadResult; audit Transform đã commit trước đó vẫn còn.

| Trường hợp | Hành động |
|---|---|
| Khóa mới | inserted |
| Cùng khóa/phiên bản/nội dung | unchanged |
| Phiên bản nguồn mới hơn, nội dung khác | updated |
| Phiên bản nguồn mới hơn, nội dung giống | version_only |
| Nguồn cũ hơn | stale; giữ bản đích |
| Cùng phiên bản, khác nội dung | conflict; ghi TARGET_CONFLICT |
| Giao dịch không có sinh viên hợp lệ ở đích | rejected; UNKNOWN_STUDENT |

Schema dùng Alembic. Chạy lại migration sau hai lượt baseline giữ nguyên số hàng các bảng nghiệp vụ/audit. Đây là kiểm tra schema, khác với chạy lại ETL; không reset dữ liệu để chứng minh tính lặp.

## Kết quả HTTP và MySQL thật

Sandbox `etl-member1-bao`: web `127.0.0.1:18033`, MySQL `127.0.0.1:33033`, MySQL **8.4.13**. Database, volume và thư mục artifacts riêng với demo nhóm. Công cụ kiểm tra marker sandbox, đích rỗng và server UUID trước khi thử các thay đổi có chủ đích.

Minh chứng chạy tự động qua HTTP và truy vấn MySQL: [member-1-evidence.json](member-1-evidence.json). Các lượt đều có run_id thật; không điền xác nhận thay Nam/Nguyên.

| Ca | Kết quả đo |
|---|---|
| D1-01 | Health ready, nguồn không được UPDATE, schema/truy vấn đọc được; migration chạy lại giữ số hàng |
| KT1/KT2 | 120 dòng được đối chiếu với đáp án; đúng 17 vị trí/lý do loại; SV001 đủ 2 giao dịch |
| KT3 | Hai lượt nguồn/snapshot/khóa/tổng từng sinh viên giữ nguyên; lượt 2 có 103 unchanged, 2 rejected tại Load |
| KT4a | Đổi tên SV005 và tiền PAY001 với updated_at mới: đúng 2 updated, tổng 16.312.345 |
| KT4b | Cùng phiên bản đổi PAY001 thành 99.999: conflict, đích giữ 12.345; tổng 18 dòng loại |
| KT4c | Nguồn PAY001 cũ hơn: stale, giữ tiền/phiên bản mới |
| KT4d | Chỉ tăng phiên bản, nội dung PAY001 giống đích: version_only |
| D1-05 rollback | Trigger MySQL gây lỗi khi cập nhật thanh toán sau xử lý sinh viên: run failed ở Load, tên/tiền đích giữ nguyên, 0 actions commit, 15 audit Transform còn lại |
| D1-05 đọc nguồn | Tạm làm bảng nguồn không sẵn sàng: failed ở Extract, không có actions Load; đã phục hồi bảng trong finally. Đây là lỗi bảng nguồn, không gọi là mất kết nối mạng |
| D1-05 cạnh tranh HTTP | Khóa đọc nguồn để giữ lượt đầu đang chạy, yêu cầu start thứ hai nhận 409; mở khóa thì lượt đầu hoàn tất và snapshot không đổi |

Ngoài ra có test kết nối đến cổng nguồn không có MySQL lắng nghe: lỗi ở Extract, snapshot đích cũ giữ nguyên. Bộ tests chạy ca này trên MySQL đích thật trong stack riêng.

`scripts.verify_rerun` đã được bổ sung đối soát từng sinh viên và kiểm tra FK. Lượt chạy độc lập sau KT4 cũng đạt, tổng hai lần đều 16.312.345, đúng trạng thái sandbox lúc đó; đây không phải một baseline mới 16.310.000. Xem [member-1-rerun.json](member-1-rerun.json).

## Kiểm thử và giới hạn

- Cục bộ: **30 bài đạt, 1 bỏ qua** (ca cạnh tranh MySQL không chạy trên SQLite).
- Bộ gồm SQLite + MySQL biệt lập: **43 bài đạt, 1 bỏ qua**; không cộng hai số thành số ca độc lập.
- Còn cảnh báo deprecation của TestClient/httpx; không làm test thất bại.
- Nam xác minh D1/KT3 và Nguyên xác minh KT1/KT4: **chờ thực hiện**, chưa ký nhận.
- Ảnh/thao tác trình duyệt và thử cài trên máy thành viên khác: **chờ thực hiện**.
- Hiện nhật ký không có cột riêng cho mọi yêu cầu trình bày nâng cao như dòng được giữ/giá trị đích cũ; truy vết bổ sung bằng snapshot đúng run_id. Không ghi nhận tính năng chưa triển khai.

## Chạy lại và bàn giao

Từ môi trường dev đã `uv sync --extra dev --locked`, bật Docker và dùng project mới nếu muốn thu lại toàn bộ baseline:

```powershell
docker compose -p etl-member1-bao -f compose.member1.yaml up --build -d
.venv\Scripts\python.exe -m scripts.member1_acceptance
```

Lệnh acceptance chỉ chạy khi hai bảng nghiệp vụ đích rỗng và có marker sandbox; không reset đích đang có dữ liệu. Sau một lần hoàn tất, dữ liệu sandbox còn trạng thái sau KT4. Muốn chạy toàn bộ lại, dừng sandbox cũ (giữ volume) rồi dùng **project mới**, ví dụ `etl-member1-bao-next`, vẫn cùng compose/cổng khi project cũ đã dừng. Không xóa database giữa hai lượt KT3.

Đối soát thông thường trên đích bất kỳ không cần đích rỗng:

```powershell
.venv\Scripts\python.exe -m scripts.verify_rerun --base-url http://127.0.0.1:18033
```

Truy vấn đọc đích ở [member1_reconciliation.sql](../../sql/member1_reconciliation.sql), bộ kiểm tra chung theo README/CONTRIBUTING. Raw/clean/actions/snapshot đầy đủ được lưu tại đường dẫn evidence trong JSON tổng hợp; tệp ở thư mục sinh ra không tự vào Git. Các JSON tuyển chọn cạnh báo cáo này đủ để bắt đầu rà soát và có hash truy ngược dữ liệu gốc.

Người nhận đối chiếu case/run_id và tạo lại khi cần. Bảo cần tự chạy lại, đọc log và tập giải thích khóa, FK, transaction, phiên bản, hai lượt KT3 trước khi bảo vệ. Công cụ AI hỗ trợ viết mã/kiểm thử/tài liệu; các kết quả máy không thay thế việc thành viên hiểu và xác nhận phần bàn giao.

## Ghi chú tích hợp sau lần chạy 04/12

Ngày 05/12, Results API được siết để trả HTTP 409 khi run chưa hoàn tất hoặc bộ artifacts chưa đủ. Collector trong `scripts/member1_acceptance.py` đã được cập nhật để mong đợi 409 ở các ca ETL thất bại và vẫn lưu nhật ký database; test collector và test concurrency đã pass trong bộ Compose MySQL 8.4.13. Kết quả KT1–KT4 trong báo cáo này được tạo trước thay đổi; cần chạy lại full acceptance sandbox để thu bộ bằng chứng mới.
