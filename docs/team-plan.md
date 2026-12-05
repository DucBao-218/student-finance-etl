# Kế hoạch phối hợp 3 thành viên

## Điều chỉnh thực hiện 05/12/2026

Người dùng ủy quyền Codex hoàn thiện kỹ thuật và kiểm tra theo cả ba vai trò, rồi đồng bộ tiến độ; **báo cáo học phần chỉ viết sau khi nhóm chốt dự án**. Chủ trì Bảo/Nam/Nguyên giữ nguyên. Kiểm tra D2→D1, D1→D3, D3→D2 đã thực hiện với bằng chứng thật, không ghi thành ba thành viên đã tự ký/diễn tập. [Kết quả](technical-acceptance.md), [sổ minh chứng](evidence-register.md).

Phần kỹ thuật D1/D3 và D2-01…D2-04 đạt. D2-05 có bản thảo được Nam duyệt. D2-06 còn chờ chốt phiên bản/báo cáo/bộ nộp. Hạn nộp và lịch diễn tập do nhóm quyết định. Các mốc dưới là kế hoạch gốc/lịch sử; không cần lặp mọi ca đã đạt chỉ để đổi tên người ghi.

Bắt đầu tại [mục lục tài liệu](README.md). Khung đã có nhiều chức năng; đọc [trạng thái](project-status.md) trước khi nhận việc để tránh viết lại. Tệp chung và chủ trì nằm ở [shared-files.md](shared-files.md).

Cập nhật 01/12/2026: kết hợp cách nghiệm thu, kiểm tra chéo và bàn giao từ kế hoạch của nhóm trưởng. Giữ web, MySQL đích, dataset 120 dòng và chính sách phiên bản hiện có. Đây là cập nhật kế hoạch; không đánh dấu các ca demo mới là đã chạy.

Chốt phân công ngày **04/12/2026**: **Nguyễn Hoài Nam — B24DCCC211** là nhóm trưởng, nhận vai trò Người 2; **Lâm Đức Bảo — B24DCCC033** nhận Người 1; **Dương Văn Nguyên — B24DCCC219** nhận Người 3. Nhóm trưởng phụ trách Transform, điều phối/backend và tổng hợp tích hợp, báo cáo, bản bàn giao cuối.

## Nguyên tắc chia việc

- Mỗi người có phần mã, tài liệu, thao tác demo và phần kiểm tra chéo cụ thể. Ghi đóng góp theo đầu ra và minh chứng thực tế, không chỉ theo số đầu việc.
- Người viết bàn giao đầu ra, người nhận đối chiếu độc lập với kỳ vọng đã lập trước. Nếu sai, phản hồi bằng mã việc/ca, run_id, khóa và bước phát sinh.
- Khi một phần chậm, xác định đầu vào đang thiếu và số ca chưa hoàn tất rồi chia người hỗ trợ. Ghi việc chuyển giao trong nhật ký cuối tài liệu.
- Ưu tiên minh chứng yêu cầu bắt buộc; các cải tiến phải được phân biệt với yêu cầu giảng viên.

## Gán người và mốc thật

| Vai trò | Họ tên | Mã sinh viên | Phụ trách chính | Phiếu công việc |
|---|---|---|---|---|
| Người 1 | Lâm Đức Bảo | B24DCCC033 | Dữ liệu, DB, Extract/Load, môi trường | [D1-01 đến D1-06](tasks/member-1.md) |
| Người 2 — Nhóm trưởng | Nguyễn Hoài Nam | B24DCCC211 | Transform, runner, API điều phối, tổng hợp và chốt bản bàn giao | [D2-01 đến D2-06](tasks/member-2.md) |
| Người 3 | Dương Văn Nguyên | B24DCCC219 | Web, API kết quả, trải nghiệm và demo | [D3-01 đến D3-06](tasks/member-3.md) |

Hạn nộp: **chưa có**. Mã Member 1 đã gộp vào main ngày **04/12/2026**; mã Member 3 đã gộp vào nhánh riêng Bảo ngày **05/12/2026** để chuẩn bị bàn giao Nam. Mốc gộp Member 3/D2 vào main, chốt mã và diễn tập: **chưa thống nhất**. Cả nhóm điền trước phần tiếp theo; không tự coi lịch 14 ngày trong bối cảnh cũ là hạn thật.

Ở mốc 05/12, Nam nhận bản tích hợp theo [handoff](handoff.md), tiếp tục D2 và tổ chức nghiệm thu; Nguyên giữ các việc walkthrough/ảnh D3 và xác minh D2 theo phân công, Bảo hỗ trợ DB/collector và kiểm tra chéo giao diện. Các mục nghiệm thu ở bảng mốc dưới đây vẫn là điều kiện cần kiểm chứng, không tự đạt vì mã đã được gộp.

## Thứ tự triển khai và phụ thuộc

| Mốc | Người 1 | Người 2 | Người 3 | Điều kiện qua mốc |
|---|---|---|---|---|
| A — Hiểu nền | D1-01/02 | D2-01 | D3-01 | Cả ba chạy được, chốt quy tắc và hiểu dataset |
| B — Luồng cơ bản và KT1–KT3 | D1-02/03 | D2-02/04 | D3-02/04/05 (KT1–KT3) | Luồng/contract khớp; hai lượt KT3 giữ nguyên nguồn/đích và đã được xác minh trước khi đổi nguồn |
| C — KT4 và ngoại lệ | D1-04/05 | D2-02/03 | D3-03/05 (KT4, ngoại lệ) | Sau KT3 mới đổi nguồn cho KT4; cập nhật/xung đột, lỗi và trạng thái có bằng chứng đúng tình huống |
| D — Bàn giao | D1-06 | D2-05/06 | D3-06 | Báo cáo/gói nộp, máy khác chạy được và cả ba bảo vệ được |

Bài kiểm thử MySQL tự động đã được chuẩn bị; mỗi người vẫn phải hiểu và thực hiện phần nghiệm thu của mình. Migration đã có, không còn là công việc phải tạo từ đầu.

## Ranh giới API và kiểm tra chéo

- Người 1 chủ trì `api/sources.py`; Người 3 phối hợp upload/preview.
- Người 2 chủ trì `api/runs.py`, `health.py`, `schemas.py`, `common.py`, `routes.py` và tích hợp chung.
- Người 3 chủ trì `api/results.py` và giao diện; đổi response phối hợp Người 2.
- Người 1 kiểm tra tính đúng dữ liệu của UI; Người 2 kiểm tra tác động API/transaction; Người 3 kiểm tra thông báo và cách người dùng quan sát kết quả.

Vòng kiểm tra chính: **Người 1 → Người 2 → Người 3 → Người 1** (mũi tên chỉ người giao sang người kiểm tra). Người 2 kiểm tra dữ liệu/Extract/Load của Người 1; Người 3 kiểm tra Transform/backend qua contract và kết quả của Người 2; Người 1 kiểm tra web/API kết quả của Người 3. Các ca tích hợp có người xác minh riêng như bảng dưới.

Mỗi nhiệm vụ bàn giao: mã việc, tệp thay đổi, đầu ra, lệnh kiểm tra/kết quả, run_id/minh chứng và phần còn chờ. Xem [CONTRIBUTING](../CONTRIBUTING.md).

## Người thực hiện và xác minh các ca chính

| Ca | Thực hiện | Xác minh độc lập | Bàn giao |
|---|---|---|---|
| KT1 — Liên kết và trùng | Người 1 chuẩn bị/đối đếm nguồn; Người 2 kiểm tra Transform | Người 3 | Theo SV001, PAY001, PAY051 và bản sao sinh viên; 2 giao dịch, tổng 520.000 VND |
| KT2 — Dòng lỗi và nhật ký | Người 2 xử lý/đối đếm; Người 3 trình bày tra cứu | Người 1 | Lần ngược dòng sai về nguồn, giải thích loại ở Transform hay Load |
| KT3 — Chạy lại | Người 1 chạy verify_rerun; Người 3 thao tác web/lưu bằng chứng | Người 2 | Hai run_id, snapshot nguồn/đích, khóa và tổng tiền giữ nguyên |
| KT4 — Cập nhật và xung đột | Người 1 chuẩn bị biến thể sau KT3; Người 2 kiểm tra phiên bản/hành động | Người 3 | Trước/sau, updated/stale/conflict đúng chính sách hiện tại |

Chi tiết và kỳ vọng: [acceptance-cases.md](acceptance-cases.md). Các con số trên thay ví dụ GD001/GD002, 500.000 đồng của bản nhóm trưởng bằng dữ liệu thật của bộ mẫu hiện tại. Ghi kết quả tại [sổ minh chứng](evidence-register.md).

## Điều kiện bàn giao giữa các phần

| Từ → đến | Bàn giao | Người nhận kiểm tra |
|---|---|---|
| Người 1 → Người 2 | Raw CSV/MySQL, số đếm, vị trí dòng/ID, run_id của lượt | Đọc đủ cả dòng sai/trùng; giá trị gốc không bị sửa |
| Người 2 → Người 1 | Hai tập sạch đúng kiểu, nhật ký Transform, tham chiếu nguồn | Mapping/khóa đúng; số giữ + số loại bằng số raw theo từng nguồn |
| Người 1/2 → Người 3 | API, run_id, trạng thái, actions/rejections và artifacts | Response đúng contract; chỉ dùng tệp của lượt đang xem; không suy ra thành công từ 202 |
| Người 3 → Người 1/2 | Thao tác web, bảng lỗi, ảnh và liên kết minh chứng | Số liệu trên web khớp database/snapshot; refresh không mất lịch sử |

run_id hiện thuộc metadata database và đường dẫn artifacts; raw record có source_row. Không bắt buộc thêm run_id vào từng dòng chỉ để giống tài liệu nhóm trưởng nếu vẫn truy về đúng lượt.

## Phần báo cáo và thao tác bảo vệ

| Thành viên | Phần viết chính | Thao tác phải tự trình diễn |
|---|---|---|
| Người 1 | Bài toán, dữ liệu, schema/ERD, Extract/Load, cài đặt và đối soát | Đối đếm nguồn, chạy lại trên cùng đích, chỉ ra khóa không trùng |
| Người 2 | Lý thuyết, mapping/quy tắc, so sánh script/tại chỗ/cloud, điều phối và tổng hợp kiểm thử | Theo một dòng qua Transform, giải thích xung đột/phiên bản và transaction |
| Người 3 | Luồng web/API, kết quả trước/sau, kiểm thử thao tác và giới hạn giao diện | Upload → chạy → tra lỗi → xem/tải kết quả đúng run_id |

Người 2 hợp nhất báo cáo; Người 1 vẽ phần dữ liệu, Người 2 ghép sơ đồ kiến trúc tổng thể với luồng web/API của Người 3. Cả ba tập giải thích toàn bộ luồng và ít nhất một lỗi; không chỉ học thuộc phần riêng.

Nhóm trưởng chốt bản chung sau khi các phần được bàn giao và kiểm tra chéo: rà kết quả kiểm thử/minh chứng, tổng hợp việc còn thiếu, duyệt README/báo cáo và xác nhận bản mã nộp. Người 3 vẫn kiểm tra chéo phần kỹ thuật của Người 2; vai trò nhóm trưởng không thay thế xác minh độc lập. Các thành viên vẫn chịu trách nhiệm phần mã và nội dung báo cáo của mình.

## Công việc chung không được bỏ sót

- [x] Gán nhóm trưởng vào Người 2, chủ trì tích hợp và tổng hợp/chốt bản bàn giao.
- [x] Xác nhận họ tên, mã sinh viên và vai trò của cả ba thành viên.
- [ ] Thống nhất lịch và quy cách nộp thật.
- [ ] Mỗi người viết phần báo cáo mình phụ trách; Người 2 hợp nhất.
- [ ] Phần lý thuyết và so sánh có nguồn chính thức, nhận xét phù hợp dự án.
- [ ] Chọn minh chứng có nguồn/run_id và phân biệt kỳ vọng với kết quả đo.
- [ ] Cài lại trên máy khác, rà README và tập toàn bộ demo.
- [ ] Đối chiếu [checklist đề bài](requirements-checklist.md) trước khi nộp.

## Những khác biệt được giữ rõ khi kết hợp kế hoạch

| Nội dung | Cơ sở đang dùng | Đề xuất từ nhóm trưởng và cách xử lý |
|---|---|---|
| Đích và giao diện | MySQL đích + web/API | Không chuyển sang SQLite/chạy lệnh đơn thuần trong lần cập nhật này |
| Quy mô và mã mẫu | 60 CSV + 60 thanh toán; SV/PAY trong dataset | Không thay bằng bộ 24 + 36 hoặc lấy đáp án 20/30 cho bộ hiện tại |
| Ngày, tiền và cập nhật | data-rules.md; phiên bản updated_at | Không mặc định loại 03/04/2026 hoặc giữ mọi giao dịch thay đổi; KT4 theo phiên bản |
| Trùng ở MySQL nguồn | payment_id là PK; trùng đầu vào minh họa bằng CSV | source_row_id là cải tiến tùy chọn, chưa đổi schema/Extract |
| Nhật ký chi tiết hơn | Có run_id, nguồn/vị trí, raw, mã lỗi, lý do | Tham chiếu dòng được giữ, bước phát hiện và giá trị hai bên là điểm cần rà/bổ sung có chủ đích, không ghi là đã có |

## Nhật ký thay đổi phân công và thiết kế

| Ngày | Mã việc/ca và thay đổi | Lý do/phần bị ảnh hưởng | Người giao → nhận | Xác nhận |
|---|---|---|---|---|
| 01/12/2026 | Bổ sung KT1–KT4, kiểm tra chéo, bàn giao và sổ minh chứng; giữ D1/D2/D3 và phạm vi hiện tại | Tiếp thu điểm phù hợp từ kế hoạch nhóm trưởng; chỉ cập nhật tài liệu | Vai trò chưa đổi | Cần cả nhóm đọc, gán tên và thống nhất lịch |
| 01/12/2026 | Rà soát trước bàn giao; xếp KT3 hoàn tất ở mốc B, KT4 ở mốc C | Tránh đổi nguồn cho D1-04 trước khi chốt hai lượt KT3; cập nhật kiểm chứng và hướng dẫn Git | Vai trò chưa đổi | Chưa điền tên/hạn nộp; không tự đánh dấu ca nghiệm thu đạt |
| 04/12/2026 | Gán Người 2 và D2-01…D2-06 cho nhóm trưởng; xác định người chốt bản tích hợp/báo cáo/bàn giao | Người dùng xác nhận nhóm trưởng nhận nhiệm vụ 2; giữ nguyên nhiệm vụ Người 1/3 và kiểm tra chéo | Người 2 chưa gán → Nhóm trưởng | Đã xác nhận vai trò; tên thật và lịch còn chờ |
| 04/12/2026 | Điền họ tên/MSV: Người 1 Lâm Đức Bảo — B24DCCC033; Người 2 Nguyễn Hoài Nam — B24DCCC211; Người 3 Dương Văn Nguyên — B24DCCC219 | Người dùng cung cấp danh sách và xác nhận nhận Người 1; giữ nguyên phạm vi công việc, ca kiểm thử và kiểm tra chéo | Các vai trò đã gán cho thành viên cụ thể | Đã xác nhận danh sách; lịch và minh chứng còn chờ |
| 04/12/2026 | Bảo bàn giao phần kỹ thuật D1: đối soát, manifest 120 dòng, sandbox, HTTP KT1–KT4 và lỗi, báo cáo/ERD | 30 bài cục bộ và 43 bài trong bộ MySQL đạt; xem reports/member-1.md | Bảo → Nam rà D1/KT3; Nguyên xác minh KT1/KT4 | Kết quả máy đã có; xác nhận độc lập, trình duyệt và máy khác còn chờ |
| 05/12/2026 | Gộp mã D3 tại c28f80f vào nhánh riêng Bảo, đồng bộ tài liệu để Nam tiếp tục D2 và tích hợp | Có đối chiếu bản ghi, actions và contract 409 artifacts; cục bộ sau gộp 32 passed, 1 skipped. MySQL 47/1 là kết quả trong hồ sơ Nguyên, chưa chạy lại trên máy Bảo | Bảo/Nguyên → Nam nhận tích hợp; Bảo vẫn rà D3, Nguyên tiếp tục walkthrough/ảnh và xác minh theo phân công | Chưa xác nhận Nam đã nhận/duyệt; full acceptance sau đổi API và nghiệm thu độc lập còn chờ; cần commit/push bản bàn giao |
| 05/12/2026 | Người dùng yêu cầu nâng cấp UX trên nhánh Bảo; giữ chủ trì D3 là Nguyên | Ba khu vực, kéo thả CSV, lọc lịch sử, đối chiếu trường, Lucide cục bộ; Edge tự động và MySQL chạy lại 47/1. Hai lượt MySQL giữ nguyên 49/54 và 16.312.345 | Bảo hỗ trợ UI theo yêu cầu → Nguyên tiếp tục D3; Nam nhận tích hợp | Mã/tài liệu chưa commit/push; kiểm tra tự động không thay walkthrough tay, full acceptance hoặc xác minh độc lập |

Các lần sau thêm dòng, không ghi đè lịch sử. Đổi chính sách phải ghi ví dụ bị ảnh hưởng và cập nhật mapping, dataset/đáp án, mã, tests, API/README trước khi nghiệm thu lại.
