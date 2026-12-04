# Cách cả nhóm làm việc trên cùng dự án

## Nhận dự án

Đợt rà soát bàn giao 01/12/2026 xác nhận thư mục đã là Git repository, đang ở nhánh `main` và có remote tên `origin`. Nhóm trưởng kiểm tra URL/quyền truy cập của remote và gửi đúng URL cho các thành viên; không tạo repository mới chỉ vì hướng dẫn cũ từng mô tả tình huống chưa có Git.

Trước khi gửi link clone, người giao cần lưu/commit các thay đổi muốn bàn giao và cập nhật remote theo quy trình nhóm. Clone chỉ nhận nội dung đã được đưa lên remote, không nhận sửa đổi còn ở working tree. Đợt rà soát này không tự commit/push. Xem [ghi chú bàn giao](docs/handoff.md).

Clone toàn bộ repository, đọc [docs/README.md](docs/README.md), chạy demo và kiểm tra trước khi sửa. `.env` riêng được tạo từ `.env.example`; không ghi đè `.env` đang dùng bằng mẫu mới mà không xem các biến thay đổi.

## Nhánh và phạm vi

- Nhánh chung: `main`; mỗi việc dùng nhánh riêng, ví dụ `member-1/d1-03-rerun-evidence`.
- Một thay đổi nên gắn với một mã việc trong phiếu vai trò.
- Người 2 — Nguyễn Hoài Nam (B24DCCC211), nhóm trưởng, chủ trì tích hợp, tổng hợp và chốt bản chung; người có phần bị ảnh hưởng đọc và kiểm tra trước khi ghép.
- Người 1 là Lâm Đức Bảo (B24DCCC033); Người 3 là Dương Văn Nguyên (B24DCCC219). Dùng mã việc/vai trò cùng tên đã chốt trong bàn giao; tên nhánh ví dụ không phải tên tài khoản Git bắt buộc.

Ví dụ khi repository đã có Git:

```powershell
git switch main
git pull --ff-only
git switch -c member-1/d1-03-rerun-evidence
```

Kiểm tra `git status` trước khi pull/chuyển nhánh. Nếu có thay đổi chưa lưu, xử lý trước; không dùng reset/clean để làm mất công việc.

## Trước khi gửi thay đổi

```powershell
uv sync --extra dev --locked
.venv\Scripts\python.exe -m scripts.check
docker compose config --quiet
```

Khi thay database, runner, transaction hoặc hợp đồng ETL:

```powershell
docker compose -p etl-check -f compose.test.yaml up --build --abort-on-container-exit --exit-code-from tests
docker compose -p etl-check -f compose.test.yaml down --volumes
```

Chỉ lệnh `down` với đúng project kiểm thử `etl-check` và đúng `compose.test.yaml`; không thay bằng project demo đang chứa dữ liệu cần giữ.

Thêm thư viện: sửa khai báo rồi chạy `uv sync --extra dev` để cập nhật lockfile và commit cả hai. Nhận thư viện mới: dùng `--locked`, không tự nâng phiên bản riêng.

## Nội dung bàn giao

Mô tả vấn đề và hành vi sau thay đổi, mã việc, tệp chung bị ảnh hưởng, lệnh kiểm tra/kết quả và giới hạn còn lại. Dùng mẫu PR trong `.github/pull_request_template.md` nếu nhóm dùng GitHub.

Ghi thêm mã KT liên quan và người kiểm tra chéo theo [team-plan](docs/team-plan.md); dùng [phiếu bàn giao](docs/evidence-register.md). Nếu chuyển nhiệm vụ/người nhận hoặc thay chính sách thì thêm nhật ký trong team-plan trước khi nghiệm thu lại.

Không commit tệp sinh ra hoặc mật khẩu thật. Trước khi commit, xem diff của những tệp định đưa vào. Minh chứng cần nộp được chọn riêng, kèm tình huống, run_id và cách tái tạo.

CI đã được chuẩn bị trong `.github/workflows/checks.yml`; nó chỉ chạy khi nhóm đưa repository lên GitHub và sự kiện push/PR xảy ra. Việc có tệp workflow không có nghĩa CI đã chạy trên GitHub.
