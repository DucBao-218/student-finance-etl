# Trạng thái dự án và phần còn lại

Cập nhật **05/12/2026**: đã nhận Member 2 tới commit 209fc69 trên B24DCCC033-Bao, hoàn thiện working tree và kiểm tra theo cả ba vai trò. **Đạt nghiệm thu kỹ thuật trong phạm vi demo**, chưa tự commit/push/chuyển main, chưa chốt bộ nộp hoặc viết báo cáo học phần cuối.

Theo ủy quyền mới của người dùng, Codex thực thi và đối chiếu lần lượt theo ba vai trò; không ghi thành chữ ký hay bằng chứng tự diễn tập của Nam/Bảo/Nguyên. Các ghi chú chờ kỹ thuật trong reports là lịch sử. Nguồn mới nhất: [nghiệm thu kỹ thuật](technical-acceptance.md), [sổ minh chứng](evidence-register.md), [index/hash mã và bằng chứng](evidence/integration-20261205/index.json).

| Phạm vi | Trạng thái hiện tại |
|---|---|
| Member 1 — dữ liệu/DB/Extract/Load | Đạt kỹ thuật: nguồn chỉ đọc, migration lặp an toàn, đủ 120 dòng, KT3/KT4, rollback và tranh chấp; đã có kiểm tra chéo D2→D1 bằng cách tính riêng |
| Member 2 — Transform/runner/API | D2-01…D2-04 đạt kiểm tra kỹ thuật; OpenAPI đã khai báo lỗi thực tế; restart/disk fault sau commit có test SQLite/MySQL |
| Member 3 — UI/results | D3-01…D3-05 đạt kiểm tra kỹ thuật: raw/clean/snapshot, đổi lượt/download, hai tab, lỗi, desktop/mobile; đã có kiểm tra chéo D1→D3 |
| D2-05 — lý thuyết/so sánh | Có bản thảo Python/Hop/Glue được Nam duyệt; chưa hợp nhất báo cáo cuối |
| D2-06 — tổng hợp/chốt | Đã tập hợp mã, hướng dẫn, ZIP raw và ảnh; chờ nhóm chốt phiên bản, sau đó mới viết báo cáo/bộ nộp |

## Kết quả đã thực hiện

- Cục bộ **42 passed, 1 skipped**; bộ SQLite/MySQL **60 passed, 1 skipped**, exit 0. Hai bộ không cộng thành số ca độc lập; skipped là biến thể concurrency SQLite, MySQL đã đạt.
- Sandbox HTTP/MySQL mới **11/11 ca đạt**: nguồn chỉ đọc, KT1/2, KT3, migration lặp, KT4a/b/c/d, rollback, nguồn lỗi và tranh chấp.
- Edge **8 nhóm fixture + 9 nhóm MySQL** đạt. Có hai tab/409, lỗi disk sau commit, recovery, artifacts thiếu bị chặn và có giải thích tại thẻ tệp.
- Đối chiếu lại ZIP bằng script stdlib không gọi ETL/reconcile: nguyên vẹn raw bị loại, đủ từng dòng, khóa/FK/phiên bản, toàn bộ snapshot và tiền của cả 49 sinh viên.
- Baseline 60+60 raw → 49+56 clean → 49 sinh viên/54 giao dịch, 17 dòng loại, 16.310.000 VND. KT3 không reset: 750a6ade-906b-4752-8c5b-243273682142 → f075ba64-43d4-4272-a9b5-a6baff7f2066, lượt hai 103 unchanged + 2 rejected.
- Sau KT4 tổng 16.312.345 VND; không ghi thành baseline. Hai lượt UI MySQL nữa giữ nguyên toàn bộ snapshot.
- Build wheel/runtime Linux sạch trên cùng host đã đạt; không ghi thành đã cài máy vật lý thứ hai.

Bộ bằng chứng được lưu trong docs/evidence để đi theo Git, không phụ thuộc D: trên máy Nam hoặc raw ignored. Các mốc 30/43, 32/47 và báo cáo Member 1/2/3 giữ làm lịch sử trong verification/reports.

## Còn lại sau phần kỹ thuật

- [ ] Nhóm chốt commit/nhánh, hạn nộp và phiên bản cuối. Working tree hiện chưa tự commit/push.
- [ ] Sau khi chốt dự án mới viết/hợp nhất báo cáo học phần và hoàn thiện bộ nộp theo yêu cầu mới.
- [ ] Mỗi thành viên tự chạy và luyện giải thích toàn luồng để bảo vệ; AI không xác minh mức hiểu thay người thật.

Không còn lỗi kỹ thuật cốt lõi được phát hiện chưa xử lý trong phạm vi đã kiểm tra. Đăng nhập, scheduler, phân trang nâng cao, nhiều worker/cloud là mở rộng, không chặn chốt demo.
