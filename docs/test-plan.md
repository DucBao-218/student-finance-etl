# Kế hoạch kiểm thử và nghiệm thu

Đây là bảng nghiệm thu sản phẩm của nhóm. Đề giảng viên yêu cầu ít nhất một lỗi/ngoại lệ được kiểm thử; các ca bổ sung dưới đây giúp chứng minh thiết kế đã chọn. Kết quả tự động đã chạy xem verification.md; thao tác trình duyệt và minh chứng nộp cần thực hiện riêng.

**Cập nhật 05/12/2026:** các ca kỹ thuật bên dưới đã được Codex thực hiện/đối chiếu theo ủy quyền cho ba vai trò. Kết quả 42/60 bài pytest, 11 ca HTTP/MySQL và 8 + 9 nhóm Edge ở [nghiệm thu kỹ thuật](technical-acceptance.md). Bộ gốc, ảnh và nhận xét kỹ thuật ở [sổ minh chứng](evidence-register.md); không coi đây là chữ ký cá nhân hoặc bằng chứng diễn tập của ba thành viên.

## Bốn ca nghiệm thu chính và kiểm tra chéo

Tiếp thu cách đánh mã ca và xác minh độc lập từ kế hoạch nhóm trưởng; kỳ vọng đã điều chỉnh theo mã/dataset và chính sách hiện tại. Xem [hướng dẫn KT1–KT4](acceptance-cases.md) và ghi kết quả tại [sổ minh chứng](evidence-register.md).

| Ca | Trọng tâm | Thực hiện | Xác minh |
|---|---|---|---|
| KT1 | Hai khoản cùng sinh viên, chuẩn hóa và bỏ bản sao CSV | Người 1 + 2 | Người 3 |
| KT2 | Dòng lỗi, truy về nguồn, đối đếm từng bước | Người 2 + 3 | Người 1 |
| KT3 | Hai lượt không reset, so khóa/nội dung/tổng tiền toàn cục và từng sinh viên | Người 1 + 3 | Người 2 |
| KT4 | Nguồn mới cập nhật, cùng phiên bản xung đột, nguồn cũ bị bỏ qua | Người 1 + 2 | Người 3 |

KT1/KT2 dùng baseline; hoàn tất KT3 trước khi tạo biến thể KT4. Không thay ví dụ/ngày/số tiền theo tài liệu khác mà không cập nhật kỳ vọng.

## Kiểm thử tự động hiện có

- Chuẩn hóa mã/tên/email, ngày không tồn tại, timezone.
- Xung đột nguồn, số tiền không hợp lệ, cấu trúc CSV.
- Baseline từ đáp án độc lập; chạy hai lần không reset và so sánh toàn bộ snapshot.
- Phiên bản mới cập nhật đúng; phiên bản cũ không ghi đè.
- Lỗi sau Load nhưng trước commit: rollback toàn bộ dữ liệu nghiệp vụ, audit Transform còn lại.
- Khóa lượt chạy và phục hồi trạng thái interrupted.
- Web/static, upload, start, lịch sử, nhật ký, tải artifacts, tra cứu và giới hạn upload.
- Results API trả 409 cho cả liệt kê/tải artifacts khi lượt chưa completed hoặc chưa đủ tệp; collector Member 1 ghi nhận artifacts bị chặn ở ca failed và vẫn thu actions/rejections từ DB.

Các bài tích hợp mặc định dùng SQLite tạm. `compose.test.yaml` chạy lại các bài có fixture tích hợp trên MySQL riêng và thêm ca cạnh tranh SELECT FOR UPDATE. Các bài bổ sung kiểm tra migration, schema readiness và restart trong khi xuất minh chứng. Không có số liệu mock thay thế MySQL trong giao diện sản phẩm.

Bổ sung Member 1 ngày 04/12: giữ nguyên raw sau ETL, đối chiếu 120 dòng/17 lỗi với manifest độc lập, conflict/version_only, lỗi kết nối nguồn giữ đích, đối soát từng sinh viên có cả trường hợp 0 giao dịch, phát hiện thay khóa dù số dòng/tổng tiền bằng nhau. Kết quả mới: 30 bài cục bộ và 43 bài trong bộ gồm MySQL đạt, mỗi bộ 1 skipped. Ca HTTP với trigger/khóa bảng được lưu riêng trong reports/member-1-evidence.json, không cộng vào số test pytest.

Bổ sung Member 3 và UX ngày 05/12: cục bộ đạt 32 passed, 1 skipped; sau nâng cấp UI, bộ gồm MySQL đã chạy lại trên máy Bảo khi Docker Engine hoạt động, đạt 47 passed, 1 skipped. Edge tự động có 22 mục kiểm tra trên SQLite cô lập và hai lượt ETL trên sandbox MySQL giữ nguyên dữ liệu sau KT4. Các ca đã thử và giới hạn nằm ở [verification](verification.md). Vẫn cần full acceptance trên sandbox mới sau thay đổi contract artifacts, thao tác tay, hai tab/refresh khi đang chạy, lỗi xuất tệp sau commit và xác minh độc lập; không dùng ảnh/test phiên bản cũ làm xác nhận cho UI mới.

## Nghiệm thu bắt buộc trên MySQL thật

| Tình huống | Kỳ vọng | Minh chứng | Chủ trì |
|---|---|---|---|
| Baseline trên đích rỗng | 49 sinh viên, 54 giao dịch, 16.310.000 VND, 17 dòng loại | Run, snapshot, summary | Người 1, D1-02/03 |
| Chạy lại giữ nguyên nguồn và đích | Không thêm/cập nhật nghiệp vụ; snapshot/tổng tiền không đổi | scripts.verify_rerun, 2 run_id | Người 1, D1-03; Người 3 hỗ trợ |
| Cập nhật nguồn có updated_at mới | Đúng thực thể dự kiến; KT4a đổi 1 sinh viên + 1 giao dịch, các ca đơn kiểm tra riêng | Snapshot trước/sau | Người 1, D1-04 |
| MySQL nguồn mất kết nối | failed tại Extract, không sửa dữ liệu đích | Lịch sử và summary lỗi | Người 1/2, D1-05/D2-03 |
| Lỗi giữa Load | Rollback nghiệp vụ, trạng thái failed còn lưu | Đối chiếu DB trước/sau | Người 1/2, D1-05/D2-03 |
| Hai yêu cầu bắt đầu cùng lúc | Một 202, một 409, không chạy cạnh tranh | Request/response và etl_locks | Người 2/3, D2-03/D3-03 |
| Restart giữa tác vụ | queued/running cũ thành interrupted, có thể tạo lượt mới | Lịch sử trước/sau | Người 2, D2-03 |
| Dừng sau commit, trước xuất đủ tệp | Giữ completed, cảnh báo thiếu minh chứng; không báo rollback | Lịch sử, artifacts_ready, log | Người 2/3, D2-03/D3-03 |
| Xem/tải artifacts khi chưa sẵn sàng hoặc lượt failed | GET artifacts trả 409; UI không mở tệp một phần, vẫn xem được nhật ký DB. Completed chưa đủ tệp có thể chờ; failed không chờ tự hoàn tất | Mã HTTP, trạng thái/cảnh báo UI, DB/log và tệp đã ghi trên đĩa nếu có | Người 2/3; Người 1 rà collector |
| Refresh trình duyệt | Dữ liệu/lịch sử còn nguyên | Thao tác web | Người 3, D3-03 |
| Cài trên máy khác | Chạy lại đúng README | Nhật ký cài đặt | Cả nhóm, Người 1 tập hợp |

Không báo các tình huống trong bảng là đã đạt trước khi thực hiện trên môi trường MySQL. Chưa có bằng chứng MySQL chỉ vì Docker Compose hợp lệ hoặc test SQLite xanh.

Ca cạnh tranh tự động hiện gọi create_run bằng hai luồng thật; nhóm vẫn thu request/response 202/409 khi thử hai tab/HTTP. Test phục hồi giả lập trạng thái dở dang; thao tác dừng/khởi động thực tế cần ghi riêng khi demo.

## Mẫu ghi nhận một tình huống

Dùng phiếu ở [evidence-register.md](evidence-register.md): ca/ca con, mã việc, người thực hiện/xác minh, môi trường/phiên bản, nguồn/đích ban đầu, bước/lệnh, kỳ vọng, kết quả, run_id, đường dẫn và nhận xét. Có thể ghi cùng cấu trúc cho các ca ngoại lệ bổ sung ngoài KT1–KT4.

Đối đếm từng nguồn trước khi bàn giao: raw = clean + loại Transform; ứng viên Load = tổng hành động cuối. Lần chạy đầu đích rỗng và các lần chạy lại cần kỳ vọng khác nhau; không cộng audit mới vào số thực thể nghiệp vụ. Ảnh dashboard không thay thế đối chiếu đầy đủ các khóa/nội dung theo run_id.

Không thay đáp án baseline để khớp đầu ra đang sai. Nếu thay dataset/quy tắc đã thống nhất thì cập nhật cả đáp án, tests và tài liệu kèm giải thích.
