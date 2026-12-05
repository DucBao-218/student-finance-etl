# Hướng dẫn thành viên mới

## Mục tiêu buổi đầu

Bạn cần tự chạy được demo, chỉ ra hai nguồn/đích và biết công việc đầu tiên trong phiếu vai trò. Chưa cần sửa code ngay.

## Làm theo thứ tự

1. Đọc đề PDF trang 1, 2, 9, README ở gốc và [ghi chú bàn giao](handoff.md). Nhận toàn bộ repository từ URL nhóm trưởng xác nhận; không chỉ lấy thư mục phụ trách. Người giao phải đưa các sửa đổi cuối vào bản giao trước khi người nhận clone.
2. Cài Git, Docker Desktop; muốn phát triển Python cục bộ thì cài Python 3.13 và uv. Node.js chỉ cần cho kiểm tra cú pháp JavaScript.
3. Chạy theo **một** phương án trong README: toàn bộ bằng Docker, hoặc MySQL Docker + Python cục bộ. Không mở đồng thời hai web trên cổng 8000.
4. Vào **Đồng bộ dữ liệu**, chọn hoặc kéo thả `data/samples/students.csv`, tải lên và kiểm tra, xem nguồn MySQL rồi chạy ETL. Khi chọn tệp mới, nút chạy bị khóa cho tới khi tệp mới được API chấp nhận, để tránh chạy nhầm CSV cũ.
5. Vào **Lịch sử & đối soát**, có thể tìm mã lượt/lọc trạng thái trong các lượt đã tải. Chọn lượt completed có `artifacts_ready=true`: thẻ **Đối chiếu bản ghi** trình bày raw, clean và snapshot theo trường; các thẻ còn lại chứa dòng loại, actions và tệp JSON. Tìm một dòng trùng và một ngày sai. Lượt failed/interrupted chỉ xem nhật ký database trên web; artifacts một phần không được mở qua API. Khu vực **Dữ liệu tổng hợp** dùng để tra cứu đích hiện tại, khác snapshot lịch sử.
6. Chạy lại cùng CSV, giữ nguyên nguồn/đích. Chạy `scripts.verify_rerun` theo README và đọc báo cáo trong `evidence/`.
7. Đọc project-status.md, shared-files.md và phiếu vai trò. Đối chiếu danh sách đã chốt ở team-plan.md: Bảo — Người 1, Nam — Người 2/nhóm trưởng, Nguyên — Người 3; thống nhất lịch trước khi tách việc.
8. Chạy kiểm tra nền, sau đó mới tạo nhánh cho nhiệm vụ cụ thể theo CONTRIBUTING.md.

Nếu đích đã có dữ liệu khác thì không mặc định số đếm phải khớp baseline. Không reset database của người khác để làm số liệu khớp. Bộ kiểm thử biệt lập ở `compose.test.yaml` tạo đích mới cho kiểm chứng tự động.

## Các khái niệm cần phân biệt

| Khái niệm | Ý nghĩa |
|---|---|
| Mã nguồn chung | Tệp được lưu trong Git, mọi người nhận qua clone/pull |
| `.env.example` | Danh sách biến mẫu được chia sẻ |
| `.env` | Cấu hình riêng trên máy bạn, không commit |
| MySQL trên mỗi máy | Dữ liệu chạy riêng; Git không đồng bộ database |
| `artifacts/<run_id>` | Kết quả xử lý của một lượt, không phải mã nguồn |
| Test xanh | Những trường hợp đã được kiểm tra đạt, không chứng minh mọi trường hợp đều đúng |
| Khung đã có | Có nền để phát triển; không phải yêu cầu viết lại toàn bộ phần được giao |

## Khi gặp lỗi

- Web không mở: xem `docker compose ps`, `docker compose logs web`; kiểm tra cổng có bị dùng không.
- Database chưa sẵn sàng: xem `/api/health`, `docker compose logs mysql`; schema đích được khởi tạo bằng `scripts.init_db`.
- Vừa nhận code có thư viện mới: chạy `uv sync --extra dev --locked`, hoặc build lại web Docker.
- Vừa nhận giao diện mới: build lại đúng service web đang dùng, khi không có ETL hoạt động, rồi Ctrl+F5. Chỉ `start` container cũ không đưa mã HTML/CSS/JS mới vào image. Lucide SVG đã có trong repository và gói cài đặt, không cần tải CDN hay thêm Node.js để chạy web.
- Vừa nhận migration mới: dừng lượt ETL đang chạy, chạy `scripts.init_db` trước khi mở web mới. Không sửa database bằng tay để né lỗi migration.
- `POST /api/runs` báo 409: pipeline đang bận hoặc có khóa cũ; kiểm tra lịch sử và log. Không tự xóa khóa khi tác vụ thật còn chạy.
- API liệt kê/tải artifacts báo 409: xem `status`, `artifacts_ready` và `error` của đúng run_id. Lượt completed chưa đủ tệp và chưa có error có thể chờ; lượt failed/interrupted hoặc lỗi xuất tệp sau commit cần xem nhật ký DB/log máy chủ, không chờ vô hạn. Lỗi này không đồng nghĩa pipeline bị khóa. Xem [contract API](api-contract.md).
- Test báo WinError 5 ở `pytest-of-...` hoặc `.pytest_cache`: dùng bản mới của `.venv\Scripts\python.exe -m scripts.check`. Lệnh tạo temp/cache riêng ở `test-results/check-*`; không dùng lại thư mục hệ thống bị lỗi và không cần chạy toàn bộ dự án bằng quyền Administrator.

Khi hỏi hỗ trợ, gửi mã việc, lệnh đã chạy, lỗi, run_id và việc bạn mong đợi. Không gửi nội dung `.env` có mật khẩu thật.

## Điều kiện hoàn thành buổi đầu

- [ ] Tự chạy được web và xem được nguồn/đích.
- [ ] Tìm được kết quả từng bước theo run_id.
- [ ] Giải thích được vì sao cùng mã sinh viên có nhiều thanh toán hợp lệ.
- [ ] Chỉ ra được tệp chính mình phụ trách và tệp chung cần phối hợp.
- [ ] Chọn được nhiệm vụ đầu tiên cùng đầu ra và tiêu chí nghiệm thu.
