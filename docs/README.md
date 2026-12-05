# Bắt đầu đọc tài liệu ở đây

Tài liệu này dành cho cả ba thành viên. Mục tiêu: biết dự án làm gì, phần nào đã có và công việc cụ thể mình cần tiếp tục.

**Trạng thái mới nhất 05/12/2026:** đã tích hợp Member 2 và hoàn tất kiểm tra kỹ thuật theo ba vai trò do Codex thực hiện theo ủy quyền. Bắt đầu từ [nghiệm thu kỹ thuật](technical-acceptance.md), [tiến độ](project-status.md) và [sổ minh chứng](evidence-register.md). Các báo cáo `reports/member-*.md` giữ mốc lịch sử; báo cáo học phần sẽ viết sau khi nhóm chốt dự án.

## Thứ tự đọc chung

| Bước | Tài liệu | Cần hiểu sau khi đọc |
|---|---|---|
| 1 | [Đề giảng viên](assignment.pdf), trang 1, 2, 9 | Yêu cầu bắt buộc, sản phẩm nộp và cách chấm |
| 2 | [README dự án](../README.md) | Cách khởi động và thử một luồng hoàn chỉnh |
| 3 | [Hướng dẫn thành viên mới](getting-started.md) | Việc cần làm trong buổi đầu, cách nhận việc |
| 4 | [Trạng thái dự án](project-status.md) | Đã có gì, đã kiểm tra gì, còn thiếu gì |
| 5 | [Kiến trúc](architecture.md), [quy tắc](data-rules.md), [mapping](data-mapping.md) | Dữ liệu đi qua đâu, giữ/loại/cập nhật vì sao |
| 6 | [Tệp dùng chung](shared-files.md), [quy trình Git](../CONTRIBUTING.md) | Ai chịu trách nhiệm, đổi gì cần phối hợp |
| 7 | [Phân công](team-plan.md) và phiếu đúng vai trò | Việc đầu tiên, đầu ra và điều kiện hoàn thành |

Không cần đọc hết mã nguồn trước khi chạy lần đầu. Mỗi phiếu vai trò có danh sách tệp cần đọc theo thứ tự.

## Phiếu công việc

- [Người 1 — Lâm Đức Bảo (B24DCCC033): Dữ liệu, database, Extract và Load](tasks/member-1.md).
- [Người 2 — Nguyễn Hoài Nam (B24DCCC211), nhóm trưởng: Transform, điều phối, backend và chốt bàn giao](tasks/member-2.md).
- [Người 3 — Dương Văn Nguyên (B24DCCC219): Giao diện, kết quả và trải nghiệm demo](tasks/member-3.md).

## Tài liệu tra cứu

- [Ghi chú bàn giao nhóm trưởng](handoff.md): phạm vi bản giao, kiểm tra mới/lịch sử, tệp cần nhận và thứ tự bắt đầu.
- [API](api-contract.md): đường dẫn, dữ liệu, trạng thái và mã lỗi; định nghĩa mã ở `app/api/schemas.py`.
- [Kế hoạch kiểm thử](test-plan.md): tình huống cần kiểm tra, người phụ trách và bằng chứng.
- [Bốn ca KT1–KT4](acceptance-cases.md): cách thực hiện, kỳ vọng theo dataset hiện tại và người xác minh; hoàn tất KT3 trước biến thể KT4.
- [Sổ minh chứng và bàn giao](evidence-register.md): trạng thái, hai run_id khi chạy lại, mẫu phiếu và xác nhận độc lập.
- [Kết quả kiểm tra nền](verification.md): kết quả đã chạy, giới hạn chưa kiểm chứng.
- [Hồ sơ Member 1](reports/member-1.md): dữ liệu/DB/Extract/Load và số đo theo mốc cũ; kiểm tra chéo mới ở sổ minh chứng.
- [Hồ sơ Member 2](reports/member-2.md), [bổ sung MySQL](reports/member-2-mysql-20261205-145540.md), [KT3 máy Nam](reports/member-2-kt3.md): tư liệu kỹ thuật/lý thuyết theo từng đợt.
- [Hồ sơ Member 3](reports/member-3.md): giao diện/Results API theo mốc cũ; browser/full acceptance mới ở nghiệm thu kỹ thuật.
- [Bộ bằng chứng tích hợp](evidence/integration-20261205/index.json): ZIP raw, JUnit, JSON kiểm riêng và ảnh, gửi cùng Git.
- [Đáp án bộ mẫu](../data/expected/README.md): lý do 49 sinh viên, 54 giao dịch và 17 dòng loại.
- [Checklist yêu cầu](requirements-checklist.md): đối chiếu việc bàn giao với đề gốc.
- [Bối cảnh ban đầu](project-context.md): lịch sử phân tích, không phải danh sách việc hiện tại.

Đề PDF có ưu tiên cao nhất. Thiết kế đã triển khai và trạng thái hiện tại đọc ở các tài liệu mới; ví dụ trong cuộc trao đổi ban đầu không tự trở thành yêu cầu bắt buộc của giảng viên.

## Các mốc lịch sử

Kế hoạch cập nhật 01/12/2026 đã kết hợp cách phân công/bàn giao và nghiệm thu của nhóm trưởng. Các lựa chọn khác với mã hiện tại được ghi trong team-plan, không tự chuyển đích sang SQLite hay thay đổi chính sách dữ liệu. Những đoạn tiếp theo mô tả mốc trước đợt hoàn thiện, không phải danh sách việc kỹ thuật còn thiếu hiện nay.

Ngày 04/12/2026 đã xác nhận họ tên/MSV và gán đủ ba vai trò theo danh sách trên; lịch còn chờ thống nhất trong team-plan. Kết quả kiểm thử và trạng thái nghiệm thu giữ nguyên cho tới khi có lần thực hiện mới.

Sau phân công, phần kỹ thuật Member 1 đã có kết quả thực hiện ngày 04/12/2026: 30/43 bài kiểm thử đạt và hồ sơ HTTP/MySQL ở docs/reports. Kết quả máy chưa thay thế thao tác trình duyệt, máy khác hay xác nhận độc lập của các thành viên.

Ngày **05/12/2026**, phần Member 3 được gộp vào nhánh riêng `B24DCCC033-Bao` để bàn giao Nam; `main` chưa nhận phần này tại thời điểm rà soát. Sau đó UI được nâng cấp theo yêu cầu người dùng. Kiểm tra cục bộ đạt 32 passed, 1 skipped; bộ gồm MySQL đã chạy lại trên máy Bảo và đạt 47 passed, 1 skipped khi Docker Engine hoạt động. Có kiểm tra Edge tự động desktop/mobile và hai lượt ETL trên sandbox MySQL giữ nguyên dữ liệu; [minh chứng UI](reports/ui-refresh-evidence.json) ghi rõ môi trường/giới hạn. Nam bắt đầu tại [bàn giao Người 2](handoff.md#người-2-tiếp-nhận-bản-tích-hợp-ngày-05122026), rồi đọc [phiếu D2](tasks/member-2.md), báo cáo Member 1/3 và [verification](verification.md). Bản nâng cấp/tài liệu cần commit/push trước khi gửi. Phân công và người xác minh vẫn giữ nguyên; kiểm tra tự động chưa thay nghiệm thu toàn nhóm.
