# KT3 · Đối chiếu lần chạy lặp trên máy Nam

05/12/2026. Codex thực hiện đối chiếu theo ủy quyền của Nam. Phiên bản nam/211 @ 4c27b7c94b948ec595328adffe1e5f6c68290521. Diff HEAD của docs/data-rules.md, docs/data-mapping.md, tests/test_api.py và tests/test_transform.py khớp từng byte với patch trong ZIP MySQL. Phiên chạy dùng HTTP thật, MySQL 8.4.13, Python 3.13.18 và project etl-nam-c2-20261205-145540. Lượt đối chiếu này đọc tệp đã lưu trên Windows.

- **Lượt 1:** `1be82d72-7269-48ee-b049-a039bb0fb8e4`
- **Lượt 2:** `efabe3e7-e1fa-4f4e-a36d-67a50dbbbe47`

| Tiêu chí | Kỳ vọng | Kết quả và căn cứ |
|---|---|---|
| Đầu vào và môi trường | Cùng CSV, nguồn thanh toán và đích liên tục | Hai api.json có upload_id 374d2e49-f49d-4f2b-bd76-b8e8a8322d7d. Raw hai nguồn giống cả byte và nội dung JSON. Theo hồ sơ thực thi, đích ban đầu 0/0, server UUID cd5d8c1a-f081-11f1-bf19-6e9f3e1587ed. Acceptance.baseline gọi start hai lần trong cùng sandbox; lần hai có 103 unchanged. Tính liên tục của DB dựa trên trình tự và hồ sơ chạy. |
| Khóa, nội dung, phiên bản | Duy nhất, 0 thêm/mất/thay đổi | Tính từ hai snapshot theo student_code/payment_id. Cả hai có 49/54 khóa duy nhất, mọi dòng có source_updated_at, toàn bộ trường khớp. |
| FK và tiền | Mọi FK hợp lệ, số khoản và tổng từng SV bằng nhau | per_student kiểm từng FK và khóa, 49 nhóm khớp. SV001 có PAY001 10.000 và PAY051 510.000, tổng 520.000 VND ở cả hai lượt. |
| Đích và Load | 49 SV, 54 giao dịch, 16.310.000 VND mỗi lượt; 103 unchanged + 2 rejected ở lượt hai | Cộng Decimal từ từng snapshot và đếm action trong api.json lượt hai đều đúng. Kết quả comparison khớp report.json của collector. |

Tệp nguồn nằm dưới `evidence/member-1/20261205T080123Z-4ab8f57a/runs/<UUID>/`. Ba SHA-256 dưới đây được tính lại độc lập cho từng lượt, đồng thời kiểm từng tệp với bản trong ZIP và nội dung artifacts trong api.json.

| Đường dẫn dưới mỗi UUID | SHA-256 chung cho hai lượt |
|---|---|
| extract/students_raw.json | be7848586fda4ec7fd71458f1c5fe952041cfe010cf8c20c719b52201e8c95a3 |
| extract/payments_raw.json | 131824bc2ececd7a93bb256225ee34d848689566f559d50d536d53b755174b40 |
| load/target_snapshot.json | b8792f0269cf2db00e080c5e9f2c1db653223ac53b70e8102f88404de1da2911 |

Lệnh thực chạy từ gốc repo: PowerShell truyền khối Python qua stdin tới `& $py -B -`, với interpreter CPython 3.13.18 của D2. Nội dung lệnh đầy đủ ở `verify-kt3-command.ps1` trong ZIP bổ sung. [Kết quả từng tệp, từng nhóm và từng khóa](member-2-kt3-evidence.json)

**Cặp Bảo.** Dưới `evidence/member-1/20261204T025427Z-e5eaf8fa/runs/`, mỗi UUID `2dc22561-75ca-43fe-8742-e86dec8cba68` và `7f2e4329-1b12-4293-9a99-a37b2452a931` thiếu cả ba đường dẫn tương đối trong bảng hash. Sáu đường dẫn đầy đủ nằm trong bao_missing của JSON. Hash từ hồ sơ Bảo chỉ là số đã báo cáo cho đến khi nhận tệp gốc.

**Kết luận:** cặp Nam đạt kiểm tra kỹ thuật KT3. Trạng thái sổ nhóm: Đã làm nhưng thiếu minh chứng.

Nhận xét độc lập của Nam: Tôi đã đối chiếu hai lượt 1be82d72… và efabe3e7… trên máy tôi. Khóa, nội dung và phiên bản bản ghi giữ nguyên. Cả hai lượt đều có 49 sinh viên, 54 giao dịch, tổng 16.310.000 VND. Lượt hai không phát sinh bản ghi trùng ngoài ý muốn.
Trạng thái xác nhận của Nam: Đạt KT3 đối với cặp lượt trên máy tôi.