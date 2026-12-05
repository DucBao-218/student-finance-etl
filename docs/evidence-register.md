# Sổ theo dõi minh chứng và bàn giao

Cập nhật **05/12/2026** sau tích hợp Member 2. Người dùng ủy quyền **Codex thực thi và kiểm tra theo cả ba vai trò**; nhận xét ở đây là xác minh kỹ thuật, không phải chữ ký cá nhân. Chủ trì theo kế hoạch vẫn là Bảo (D1), Nam (D2/nhóm trưởng), Nguyên (D3).

## Trạng thái và bằng chứng

- **Chưa đạt:** chưa thực hiện hoặc còn sai.
- **Đã làm nhưng thiếu minh chứng:** thiếu đầu vào/kết quả/tệp/cách kiểm lại.
- **Đã có minh chứng kỹ thuật:** có kỳ vọng, kết quả, nguồn gốc và lượt đối chiếu. Người thực thi ghi đúng là Codex nếu theo ủy quyền; không dùng để xác nhận ba người đã tự diễn tập.

[Index/hash](evidence/integration-20261205/index.json), [ZIP gốc](evidence/integration-20261205/collector.zip), [đối chiếu riêng](evidence/integration-20261205/independent-review.json). Có thể kiểm ZIP không cần MySQL bằng scripts.review_evidence; lệnh ở [nghiệm thu kỹ thuật](technical-acceptance.md).

## Sổ ca mới nhất

Môi trường: project etl-review-20261205-01, MySQL 8.4.13, HTTP 18035/DB 33035, volume riêng, đích ban đầu rỗng. KT3 hoàn tất trước KT4. Bộ mới thay trạng thái chờ kỹ thuật của các cặp lịch sử, không sửa UUID/số đo của các báo cáo cũ.

| Ca | Chủ trì / góc nhìn xác minh | Run ID mới | Kết quả và nhận xét Codex |
|---|---|---|---|
| KT1 | D1+D2 / D3 | 750a6ade-906b-4752-8c5b-243273682142 | Đã có minh chứng kỹ thuật: SV001 một hồ sơ, PAY001/PAY051 riêng, tổng 520.000; UI đúng snapshot |
| KT2 | D2+D3 / D1 | Cùng baseline trên | Đã có minh chứng kỹ thuật: 60+60 raw, 49+56 clean, loại 11+4 Transform và 2 FK; 17 lỗi khớp raw/manifest, đủ 120 dòng |
| KT3 | D1+D3 / D2 | 750a6ade-906b-4752-8c5b-243273682142 → f075ba64-43d4-4272-a9b5-a6baff7f2066 | Đã có minh chứng kỹ thuật: sáu raw/snapshot trong ZIP; hash từng cặp khớp; full records/FK/phiên bản/49 nhóm không đổi; 103 unchanged + 2 rejected |
| KT4a | D1+D2 / D3 | 645f4480-ac48-4a3b-9940-46789f913180 | Đã có minh chứng kỹ thuật: 2 updated; PAY001 12.345; tổng 16.312.345 |
| KT4b | D1+D2 / D3 | d1c50a49-b1c6-4226-a6d1-5e6e6effdc23 | Đã có minh chứng kỹ thuật: cùng phiên bản gửi 99.999 → conflict, đích giữ 12.345; UI và 18 dòng loại đúng |
| KT4c | D1+D2 / D3 | 90745877-8886-45be-b1eb-9d58d1278189 | Đã có minh chứng kỹ thuật: stale, giữ nội dung/phiên bản đích |
| KT4d | D1+D2 / D3 | affd3088-9781-4796-ba2a-392851b33d45 | Đã có minh chứng kỹ thuật: version_only, chỉ tiến phiên bản |
| Rollback Load | D1+D2 / D1+D3 | 749516b1-c087-4932-9746-da0cbdf1f318 | Đã có minh chứng kỹ thuật: failed/load, 0 actions, nghiệp vụ giữ nguyên; UI đúng bước, artifacts 409 |
| Lỗi nguồn | D1+D2 / D3 | cc124377-ab27-4d7f-acc8-026e70c2ae2c | Đã có minh chứng kỹ thuật: failed/extract, 0 actions; nguồn khôi phục trong finally; UI đúng bước |
| Tranh chấp HTTP | D1+D2 / D3 | 77ef9637-2bd6-41a4-a785-ed5286d9aae3 | Đã có minh chứng kỹ thuật: POST thứ hai 409, chỉ một lượt hoạt động, snapshot không đổi |

D1-01 nguồn chỉ đọc/health/đích rỗng và D1-01-migration-repeat đạt trong report/cases của ZIP. Tổng collector 11/11.

## Browser và nhận xét theo vai trò

- [Browser MySQL](evidence/integration-20261205/browser-mysql.json): 9 nhóm, UI KT1–KT4 và hai ca lỗi đúng run; hai lượt bằng nút UI giữ 103 unchanged + 2 rejected. UUID mới ở JSON, không dùng thay cặp KT3 baseline.
- [Browser fixture](evidence/integration-20261205/browser-fixture.json): 8 nhóm trên SQLite tạm nhưng app/API/ETL thật; hai tab, disk fault sau commit, lỗi nguồn/recovery. Không gán các UUID này thành lượt MySQL.
- [JUnit cục bộ](evidence/integration-20261205/local.xml): 42 passed/1 skipped; [JUnit SQLite/MySQL](evidence/integration-20261205/mysql.xml): 60 passed/1 skipped, có restart và lỗi disk trên MySQL.
- **D2→D1:** đọc lại raw/đáp án bằng cách tính riêng, không gọi reconcile/ETL; đối đếm, raw loại, uniqueness/FK, tiền từng nhóm và hash KT3 đúng.
- **D1→D3:** UI lấy đúng lượt; conflict thể hiện nguồn 99.999 khác snapshot 12.345; đổi run không giữ preview cũ, tải JSON khớp.
- **D3→D2:** OpenAPI/HTTP thống nhất; restart/khóa/lỗi có test; completed cảnh báo không giả rollback, audit còn đọc và thẻ tệp giải thích rõ.

Tất cả các nhận xét mới trên do **Codex** thực hiện theo ủy quyền, với ba góc nhìn/cách đối chiếu; không phải ba người xác minh độc lập.

Ảnh: [baseline](evidence/integration-20261205/mysql-baseline.png), [conflict](evidence/integration-20261205/mysql-conflict.png), [mobile](evidence/integration-20261205/mysql-mobile.png), [warning sau commit](evidence/integration-20261205/export-warning.png), [lỗi nguồn](evidence/integration-20261205/source-error.png).

## Hồ sơ cũ và phần còn lại

Giữ reports/member-1*, member-2*, member-3* và ui-refresh* làm lịch sử. Nam đã ghi xác nhận KT3 cặp trên máy Nam trong member-2-kt3.md. Ghi chú thiếu raw của cặp Bảo trong báo cáo cũ không phủ nhận bộ mới có raw trong ZIP này.

Build sạch Linux container đã có trên cùng host, chưa xác nhận máy vật lý khác. Nhóm còn chốt phiên bản, viết báo cáo sau khi chốt và tự diễn tập; không đánh dấu các phần này bằng kết quả tự động.

## Mẫu bổ sung ca sau này

Ghi mã việc/ca, executor thực tế và vai trò rà soát, ngày/commit/hash/môi trường, nguồn và điều kiện đích, kỳ vọng trước chạy, kết quả/run_id, tệp raw/clean/rejected/actions/snapshot/ảnh, sai lệch và việc còn lại. Không thay kỳ vọng để làm ca đạt hoặc chép tên người được phân công thành người đã thực hiện.
