# Phiếu Người 2 — Nhóm trưởng phụ trách Transform và tích hợp backend

Người nhận: **Nguyễn Hoài Nam — B24DCCC211, nhóm trưởng**, được chốt ngày **04/12/2026**. Bạn phụ trách kỹ thuật của vai trò Người 2 và tổng hợp/chốt bản bàn giao cuối. Đọc hướng dẫn chung và trạng thái trước.

Người kiểm tra chéo chính: **Dương Văn Nguyên — Người 3**. Bạn kiểm tra chéo dữ liệu/Extract/Load của **Lâm Đức Bảo — Người 1** và tập hợp sổ minh chứng, không tự xác nhận mọi phần mình viết.

## Mục tiêu và phần đã có

Bạn đảm bảo quy tắc dữ liệu rõ ràng, ETL nối đúng các bước, lịch sử chính xác và API có hợp đồng ổn định. Đã có Transform, runner, API, response models, trạng thái, nhật ký và khóa; không cần tạo một backend khác.

Đọc mã theo thứ tự:

1. `app/contracts.py`, `docs/data-rules.md`, `data-mapping.md`.
2. `app/etl/transform.py`, `runner.py`, `artifacts.py`.
3. `app/main.py`, `app/api/routes.py`, `schemas.py`, `common.py`, `runs.py`, `health.py`.
4. Phần caller/session của `load.py`; tests Transform, pipeline và shared.
5. `scripts/check.py`, `.github/workflows/checks.yml` và `.github/pull_request_template.md`.

## Công việc theo thứ tự

| Mã | Việc cụ thể | Bàn giao | Điều kiện hoàn thành |
|---|---|---|---|
| D2-01 | Cùng nhóm rà soát/chốt mẫu mã, trường bắt buộc, ngày, timezone, phiên bản và xung đột | data-rules/mapping được xác nhận, ghi quyết định thay đổi nếu có | Mọi quy tắc có ví dụ, không tự coi mẫu mã demo là quy định của trường |
| D2-02 | Rà từng quy tắc và bổ sung test những ca biên còn thiếu: thiếu/sai updated_at, trùng sau chuẩn hóa, phiên bản mới/cũ, trường rỗng và xung đột | Tests và bảng kỳ vọng; bản sửa lỗi nếu phát hiện | Quyết định không phụ thuộc thứ tự nhập trong trường hợp xung đột; dữ liệu gốc giữ được để truy vết |
| D2-03 | Cùng Người 1/3 nghiệm thu trạng thái queued/running/completed/failed/interrupted và lỗi xuất tệp sau commit | Bảng chuyển trạng thái với run_id/log | Không báo nạp thành công trước commit; không tuyên bố rollback sau commit; restart không khóa pipeline mãi |
| D2-04 | Rà contract ETL/API, đối đếm KT2 và khả năng truy vết; hỗ trợ ghép phần thay đổi | Contract/docs, bảng phân loại từng nguồn, giới hạn nhật ký hoặc việc bổ sung | 60 = 49 + 11 sinh viên; 60 = 56 + 4 thanh toán; 105 ứng viên Load = 103 giữ/nạp + 2 loại; không thất lạc/đếm hai lần dòng |
| D2-05 | Viết phần lý thuyết ETL/làm sạch/mapping/trùng/chất lượng; so sánh script với công cụ tại chỗ và cloud | Bảng so sánh có nguồn chính thức, nhận xét phù hợp bài toán | Đủ ba nhóm giải pháp; không bịa giá/tính năng; không bắt buộc triển khai cả ba |
| D2-06 | Nhận bàn giao, tổng hợp báo cáo/checklist, rà kết quả kiểm tra chéo và chốt bản tích hợp/bộ nộp | Bản mã được chốt, báo cáo hợp nhất, danh mục tệp nộp và việc còn thiếu | Nội dung khớp code/minh chứng; các phần đã được kiểm tra chéo; cả ba có đóng góp và tập giải thích toàn luồng |

D2-01 làm trước khi đổi quy tắc. D2-02 phối hợp D1-02/D1-04; D2-03 phối hợp D1-05/D3-03. D2-05 làm song song sau khi hiểu luồng, D2-06 hoàn tất sau khi cả nhóm bàn giao.

Bạn vẫn tham gia chốt contract/API và làm backend ngay từ đầu; việc chốt bản cuối thực hiện sau khi nhận đủ đầu ra và nhận xét kiểm tra chéo. Người 1/3 tự hoàn thiện mã, minh chứng và phần báo cáo của mình; bạn tổng hợp và quyết định mức sẵn sàng của bản chung, không làm thay mọi nhiệm vụ còn thiếu.

Theo [KT1–KT4](../acceptance-cases.md), bạn cùng Người 1 làm KT1/KT4, cùng Người 3 làm KT2, và xác minh độc lập KT3. Với [sổ minh chứng](../evidence-register.md), chỉ tập hợp kết quả đã thực hiện; người được giao xác minh phải ghi nhận xét riêng.

Khi rà nhật ký, kiểm tra khả năng biết bước lỗi, khóa chuẩn hóa, bản được giữ khi bỏ trùng và giá trị nguồn/đích gây xung đột. Mã hiện tại chưa lưu trực tiếp mọi trường này; ghi rõ dùng snapshot nào để đối chiếu hoặc tạo việc bổ sung và test tương ứng, không ghi thành chức năng đã xong. `source_row_id` riêng của MySQL là cải tiến tùy chọn, không tự đổi schema nguồn trong nhiệm vụ rà log.

## Ranh giới sửa mã

Bạn chủ trì `contracts.py`, `runner.py`, `api/schemas.py`, `api/routes.py`, `api/runs.py`, `api/health.py`. Người 1 chủ trì schema và API nguồn; Người 3 chủ trì API kết quả. Khi sửa response, thông báo Người 3 và cập nhật api-contract.md cùng lần thay đổi.

Thêm trạng thái/hành động phải xem cả enum, lưu DB, response API, JavaScript, script verify và tài liệu. Không dùng thời điểm chạy thay cho updated_at nguồn.

## Cách kiểm tra

Chạy kiểm tra nền và bộ MySQL theo CONTRIBUTING. Đọc raw/clean/rejected/actions của cùng một run; không so lịch sử cũ với nguồn hiện tại. Dùng OpenAPI `/docs` để kiểm tra 202/404/409/413/422/503 và response thật.

## Checklist bàn giao và bảo vệ

- [ ] D2-01 đến D2-06 có đầu ra, phần chưa hoàn tất được ghi rõ.
- [ ] Đã nhận bàn giao Người 1/3, rà nhận xét kiểm tra chéo và ghi rõ bản mã/tài liệu được chốt cùng các giới hạn còn lại.
- [ ] Thống kê, log và trạng thái khớp giao diện và dữ liệu đã commit.
- [ ] Bảng ca ghi kỳ vọng trước khi chạy; người xác minh tra được nguồn gốc từng nhận xét.
- [ ] Khi minh họa ngày, giải thích được 03/04/2026 là hợp lệ theo DD/MM/YYYY hiện tại; không nhập kỳ vọng loại từ kế hoạch cũ.
- [ ] Giải thích được chuẩn hóa trước khử trùng, chọn phiên bản, xử lý cùng phiên bản mâu thuẫn.
- [ ] Giải thích được 202 khác completed, run mới khác dữ liệu nghiệp vụ mới.
- [ ] Giải thích được khóa ở database, giới hạn một instance/worker và lỗi xuất tệp sau commit.

Hàng đợi bền vững/nhiều worker/lịch chạy là hướng mở rộng; chưa cần đưa vào phạm vi cốt lõi.
