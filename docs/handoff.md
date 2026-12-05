# Ghi chú bàn giao nền dự án cho nhóm trưởng

## Bản bàn giao hiện tại — 05/12/2026

Đã nhận 6 commit Member 2 tới 209fc69 trên nhánh Bảo; hoàn thiện working tree, chưa tự commit/push/chuyển main. Phần kỹ thuật đã được Codex kiểm tra ba vai trò theo ủy quyền: 42/60 bài pytest (mỗi bộ 1 skipped), 11 ca HTTP/MySQL và 8 + 9 nhóm browser đạt. OpenAPI đầy đủ lỗi thực tế; thẻ tệp giải thích warning sau commit.

Nhận cả mã và docs/evidence/integration-20261205: có ZIP raw kiểm offline bằng scripts.review_evidence, không cần D: trên máy Nam. Sandbox mới project etl-review-20261205-01 ở 18035/33035, khác demo 8000 và sandbox Bảo 18033/33033. Baseline tổng 16.310.000; sau KT4 là 16.312.345. [Lệnh/giới hạn](technical-acceptance.md), [tiến độ](project-status.md), [sổ ca](evidence-register.md).

D2-06 chờ nhóm chốt phiên bản rồi mới viết báo cáo/bộ nộp. Nhóm vẫn tự diễn tập; không coi kiểm tra Codex là ký nhận cá nhân. Các phần dưới giữ hướng dẫn/mốc nhận việc cũ; các ô chờ kỹ thuật của mốc cũ phải đọc cùng trạng thái mới nhất ở đầu tài liệu.

Cập nhật bàn giao: **05/12/2026**; đợt rà soát nền ban đầu là 01/12/2026. Bản giao để Nguyễn Hoài Nam tiếp tục phần Người 2 và tích hợp/nghiệm thu; chưa phải xác nhận sản phẩm nộp cuối đã hoàn tất.

Cập nhật phân công **04/12/2026**: **Nguyễn Hoài Nam — B24DCCC211**, nhóm trưởng, nhận **Người 2**; **Lâm Đức Bảo — B24DCCC033** nhận **Người 1**; **Dương Văn Nguyên — B24DCCC219** nhận **Người 3**. Nhóm trưởng phụ trách Transform, điều phối/backend, tích hợp và tổng hợp/chốt bản bàn giao. Kết quả kiểm tra bên dưới vẫn giữ đúng mốc chạy cũ.

**Bàn giao Member 1 ngày 04/12/2026:** đã có [báo cáo/ERD](reports/member-1.md), [minh chứng HTTP/MySQL](reports/member-1-evidence.json), manifest 120 dòng và kiểm thử bổ sung trên nhánh Bảo. Đợt đó đạt 30 bài cục bộ và 43 bài trong bộ MySQL, mỗi bộ 1 skipped; đây là kết quả trước thay đổi API của Member 3. Nam/Nguyên kiểm tra chéo trước khi chốt nhận.

## Người 2 tiếp nhận bản tích hợp ngày 05/12/2026

Người nhận: **Nguyễn Hoài Nam — B24DCCC211**. Đọc [phiếu D2](tasks/member-2.md), [báo cáo Member 1](reports/member-1.md), [báo cáo Member 3](reports/member-3.md), [contract API](api-contract.md) và [kết quả kiểm tra](verification.md).

**Bản mã cần nhận:** phần Member 3 từ `origin/B24DCCC219-Nguyên` tại `c28f80f` đã được gộp vào nhánh cục bộ `B24DCCC033-Bao`. Tại thời điểm rà soát, `main`/`origin/main` vẫn ở `a066472`, nhánh Bảo chưa push 5 commit Member 3; bản đồng bộ tài liệu bàn giao này cũng cần được commit/push trước khi gửi. Bảo gửi nhánh và mã commit thực tế sau khi đẩy thành công. Nam không chỉ pull `main` rồi mặc định đã nhận giao diện mới.

Sau lần gộp, người dùng yêu cầu nâng cấp trải nghiệm UI trên chính nhánh Bảo. Bản làm việc hiện có ba khu vực điều hướng, kéo thả CSV, lọc lịch sử, đối chiếu theo trường và các thẻ nhật ký/tệp; SVG Lucide/giấy phép cục bộ được đóng gói cùng app. Đã build lại web 18033 và kiểm tra Edge tự động với MySQL thật, giữ nguyên dữ liệu nghiệp vụ. Nam cần nhận cả các sửa HTML/CSS/JS/package-data và tài liệu này sau khi commit/push; xem [minh chứng](reports/ui-refresh-evidence.json). Đây là hỗ trợ theo yêu cầu người dùng, Nguyên vẫn chủ trì D3.

**Bản giao diện được người dùng chốt ngày 05/12:** màu chủ đạo xanh dương, chữ đậm dễ đọc; icon CSV/MySQL và nền hover/kéo thả cùng tông. Trường đã chuẩn hóa dùng nền xanh nhạt/vạch trái, chữ giữ cùng màu và độ đậm. Các ảnh tuyển chọn trong báo cáo D3 và JSON minh chứng phản ánh bản cuối này. Việc chốt trải nghiệm hiển thị không thay xác minh D1/D3 hoặc ký nhận KT1–KT4.

Nếu tiếp tục trên nhánh riêng, Nam tạo nhánh từ bản tích hợp Bảo đã push hoặc gộp bản đó vào nhánh D2 đang làm. Giữ các sửa đổi riêng của Nam và kiểm tra xung đột nếu có; không reset/ghi đè để lấy bản mới. Khi nhóm chốt tích hợp, Nam đưa bản đã kiểm tra vào `main` theo quy trình chung.

| Đầu vào bàn giao | Đã có | Cần xử lý tiếp |
|---|---|---|
| Member 1 | Nguồn/DB, Extract/Load, manifest, đối soát, collector và báo cáo HTTP/MySQL | Nam rà D1/KT3; Nguyên xác minh KT1/KT4; chạy lại full acceptance với contract artifacts mới |
| Member 3 | Đối chiếu raw → clean → snapshot theo run_id, actions/rejections, trạng thái và cổng kiểm tra artifacts | Nguyên hoàn tất walkthrough và ảnh; Bảo kiểm tra chéo giao diện; Nam rà contract/backend |
| Dùng chung | Contract và tests đã sửa cho 409 artifacts, tài liệu tích hợp | Chạy lại trên môi trường nhận, ghi phiên bản và kết quả; sửa lỗi theo người chủ trì |

Thứ tự Nam làm:

1. **D2-01/02:** rà quy tắc/Transform và test ca biên; giữ dataset, khóa và chính sách updated_at trừ khi nhóm có quyết định thay đổi được ghi nhận.
2. **D2-03/04:** xác nhận trạng thái, transaction và API artifacts. `POST /runs` 409 là pipeline bận; GET artifacts 409 là tệp không sẵn sàng. Với failed/interrupted, dùng nhật ký DB và log; không chờ artifacts tự hoàn tất. Collector đã đổi để mong đợi 409 trong ca lỗi, nhưng cần chạy lại full acceptance trên sandbox mới, có marker và đích ban đầu rỗng, cùng Bảo.
3. Chạy bộ cục bộ và MySQL biệt lập theo README; sau đó phối hợp Nguyên kiểm tra trình duyệt, hai tab, refresh/chọn run, upload lỗi, cảnh báo sau commit và xem/tải kết quả. Build lại đúng service web khi dùng mã mới, vào lúc không có ETL chạy; không reset đích giữa hai lượt KT3.
4. Tập hợp KT1–KT4, đủ run_id/biến thể/snapshot/ảnh và người xác minh theo [sổ minh chứng](evidence-register.md). Lỗi thuộc phần nào trả về người phụ trách phần đó; Nguyên vẫn làm D3 và xác minh phần D2 theo phân công.
5. **D2-05/06:** hoàn thiện lý thuyết/so sánh giải pháp, hợp nhất báo cáo Member 1/3, rà [checklist đề](requirements-checklist.md), thử máy khác và chốt bản mã/gói nộp sau kiểm tra chéo.

Đầu ra nhận việc là mã commit/môi trường đã nhận, kết quả kiểm tra, danh sách lỗi hoặc mục còn chờ và người xử lý. Nam chưa được coi là đã xác minh chỉ vì đã nhận mã. Bảo hỗ trợ phần dữ liệu/DB/collector; Nguyên giữ phần giao diện/thao tác và báo cáo D3. Phân trang nâng cao, lịch chạy, đăng nhập, nhiều worker và cloud không được tự thêm thành điều kiện nhận việc.

### Khởi động trên máy Nam

Sau khi Bảo commit/push bản bàn giao, Nam fetch và tạo nhánh D2 từ đúng commit của `origin/B24DCCC033-Bao`. Nếu đã có nhánh D2 với công việc riêng, gộp bản bàn giao vào nhánh đó và xử lý xung đột; không dùng reset để thay thế công việc đang làm. Ghi mã commit nhận được vào phiếu bàn giao.

Chạy tại thư mục gốc, với Python 3.13/uv và Docker Desktop đã sẵn sàng:

```powershell
uv sync --extra dev --locked
.venv\Scripts\python.exe -m scripts.check
docker compose up --build -d
```

Mở `http://localhost:8000`, đợi `/api/health` có ready=true rồi dùng CSV mẫu theo [getting-started](getting-started.md). Lucide đã lưu trong app, không cần npm/CDN để chạy web. Nếu kiểm tra MySQL bằng bộ test, dùng riêng `compose.test.yaml` theo README; nếu thu lại full acceptance D1, dùng sandbox mới có marker và đích rỗng theo báo cáo Member 1.

**Phân biệt môi trường:** cổng 18033/project `etl-member1-bao-20261204-103130` là sandbox hiện có trên máy Bảo, không tự xuất hiện trên máy Nam khi clone. Trạng thái sau KT4 trên máy Bảo là 49 sinh viên/54 giao dịch/16.312.345 VND; baseline trên đích mới của Nam là 49/54/16.310.000 VND sau lượt đầu. Database, upload và artifacts sinh ra không được Git đồng bộ. JSON/PNG tuyển chọn trong `docs/reports/` được gửi cùng mã; raw cần bổ sung thì Bảo gửi riêng, gắn đúng run_id và phiên bản.

### Checklist nhận và chốt của Nam

- [ ] Đã nhận đúng nhánh/commit chứa Member 1, Member 3, UI cuối và tài liệu; ghi môi trường máy nhận.
- [ ] Dựng được ứng dụng, chạy cục bộ/MySQL và ghi kết quả thực tế; không chép kết quả máy Bảo thành kết quả máy Nam.
- [ ] Hoàn tất rà D2-01…D2-04; phản hồi lỗi D1/D3 cho đúng người chủ trì, phối hợp các ca còn thiếu trong verification.
- [ ] Các ca KT có nguồn/biến thể, run_id, ảnh/log/snapshot và nhận xét của đúng người xác minh.
- [ ] D2-05/06: có lý thuyết/so sánh giải pháp, báo cáo hợp nhất, kiểm tra cài máy khác, gói nộp và lịch diễn tập.
- [ ] Chốt mã/báo cáo chung và đưa vào main sau khi kiểm tra chéo; giữ những giới hạn chưa xử lý trong hồ sơ.

## Phạm vi bản giao

- Luồng thật: CSV sinh viên + MySQL nguồn → Python ETL → MySQL đích, thao tác qua web/API.
- Có cấu hình môi trường/lockfile, Docker, migration, contract, lịch sử, kết quả từng bước và nhật ký loại.
- Có phần đối chiếu bản ghi và nhật ký hành động của Member 3; chỉ mở artifacts khi backend báo sẵn sàng. Tệp đã lưu một phần ở lượt lỗi vẫn ở thư mục artifacts nhưng không được cấp qua API.
- Có 60 dòng CSV + 60 giao dịch giả lập, đáp án độc lập và bộ kiểm thử.
- Kế hoạch đã kết hợp kiểm tra chéo/bàn giao của nhóm trưởng, có ba phiếu vai trò và bốn ca KT1–KT4 theo chính sách hiện tại.

Không chuyển đích sang SQLite hoặc áp quy tắc ngày/cập nhật khác từ bản đề xuất cũ. Muốn đổi thiết kế thì ghi quyết định và cập nhật các phần bị ảnh hưởng.

## Kết quả và giới hạn kiểm tra

| Bản tích hợp ngày 05/12 | Kết quả / giới hạn |
|---|---|
| Cục bộ trên nhánh Bảo sau gộp | 32 passed, 1 skipped; Python compile và cú pháp JavaScript đạt |
| MySQL trong hồ sơ Member 3 | Ghi nhận 47 passed, 1 skipped; concurrency MySQL chạy riêng 1 passed. Đây là kết quả từ nhánh Nguyên |
| Chạy lại MySQL trên máy Bảo sau nâng cấp UI | Đã thực hiện khi Docker Engine hoạt động: 47 passed, 1 skipped; JUnit ui-redesign-mysql.xml |
| Full acceptance sau đổi API artifacts | Chưa chạy lại trên sandbox mới; bằng chứng Member 1 cũ được giữ theo phiên bản cũ |
| Trình duyệt / máy khác / xác minh KT | Có Edge tự động desktop/mobile, hai lượt trên MySQL thật giữ 49/54 và 16.312.345; thao tác tay, máy khác và xác minh độc lập vẫn chờ |

Chi tiết các đợt ở [verification](verification.md). Không cộng số bài của các bộ chạy hoặc ca HTTP riêng thành số ca độc lập.

Bảng dưới là **lịch sử nền 30/11–01/12**, không phải kết quả mới nhất:

| Kiểm tra | Kết quả đã ghi nhận |
|---|---|
| Cục bộ Windows/Python 3.13 ngày 01/12 | 21 bài đạt, 1 bỏ qua; compile Python và cú pháp JavaScript đạt |
| Cấu hình Compose demo/test | Hợp lệ |
| MySQL biệt lập gần nhất ngày 30/11 | Bộ gồm SQLite + MySQL: 31 bài đạt, 1 bỏ qua |
| Chạy lại MySQL ngày 01/12 | Không chạy được vì Docker Engine không hoạt động; cần chạy lại trên máy nhận |
| Trình duyệt, máy khác, hồ sơ KT1–KT4 | Còn cần nhóm thực hiện/thu và xác minh minh chứng |

Chi tiết và lệnh tái tạo trong [verification.md](verification.md) và [README gốc](../README.md). Một cảnh báo deprecation của thư viện TestClient còn tồn tại nhưng không làm các bài kiểm thử cục bộ thất bại.

## Chốt nội dung gửi

Repository có `main` và remote `origin`; người giao/nhóm trưởng xác nhận URL, nhánh tích hợp và quyền truy cập. Đợt đồng bộ tài liệu này không commit/push; không suy ra bản trên GitHub đã có các sửa đổi cục bộ.

1. Xem `git status` và diff để bảo đảm các cập nhật cuối của README/tài liệu có trong bản muốn giao.
2. Nếu giao qua Git, người giao commit và cập nhật remote theo quy trình nhóm trước khi gửi link. Người nhận clone/pull không nhận các tệp chỉ được sửa cục bộ.
3. Nếu giao thư mục nén, giữ đầy đủ tệp nguồn và tệp ẩn cấu hình cần thiết; không sao chép nguyên các dữ liệu sinh ra.
4. Ghi commit/bản giao và ngày nhận trong biên bản nhóm sau khi chốt; không tự ghi trước mã commit chưa tồn tại.

| Cần có | Ví dụ |
|---|---|
| Mã nguồn và migration | app/, scripts/, migrations/, alembic.ini |
| Môi trường và cấu hình | pyproject.toml, uv.lock, .python-version, Dockerfile, compose*.yaml, .env.example |
| Quy ước/kiểm tra | .gitignore, .gitattributes, .editorconfig, .dockerignore, .github/, tests/ |
| Dữ liệu tái tạo | sql/, data/samples/, data/expected/ |
| Tài liệu | README.md, CONTRIBUTING.md, toàn bộ docs/ gồm assignment.pdf |
| UI và minh chứng tuyển chọn | app/static/icons.svg, LUCIDE-LICENSE.txt; docs/reports/ui-refresh-evidence.json và ui-refresh-*.png; báo cáo D1/D3 |
| Thư mục sinh kết quả rỗng | storage/, artifacts/, evidence/ với .gitkeep nếu có |

Không gửi `.env` có cấu hình riêng, `.venv`, cache Python, egg-info, database/volume, upload và kết quả chạy không được chọn làm minh chứng. Tệp test-results/evidence cần chia sẻ được chọn riêng, gắn đúng mốc chạy; Git hiện bỏ qua các tệp sinh ra này mặc định.

## Buổi làm việc đầu tiên sau nhận mã

1. Nam nhận đúng nhánh/commit tích hợp được Bảo gửi và theo mục tiếp nhận ngày 05/12 ở trên; đọc [phiếu Người 2](tasks/member-2.md), [trạng thái](project-status.md), báo cáo Member 1/3 và [phân công](team-plan.md). Cả nhóm thống nhất hạn nộp, mốc ghép mã và cách xác minh.
2. Mỗi người dựng demo theo README, hiểu dataset/quy tắc và chạy kiểm tra nền. Bật Docker trước khi kiểm thử MySQL.
3. Rà các việc đã có trước khi sửa; mỗi người nhận mã việc trong [phiếu vai trò](README.md#phiếu-công-việc), giữ contract chung và kiểm tra chéo.
4. Thực hiện KT1/KT2 rồi xác minh KT3 giữ nguyên nguồn/đích; chỉ sau đó tạo biến thể KT4. Ghi [sổ minh chứng](evidence-register.md), không coi việc nhận mã là nghiệm thu xong.
5. Nguyên kiểm chứng và sửa giao diện trước/sau nếu phát hiện lỗi; Nam hoàn thiện báo cáo/so sánh giải pháp và tổng hợp. Cả nhóm thử máy khác và diễn tập theo checklist đề.

Các mục chưa điền lịch và chưa có minh chứng là công việc nhóm cần bắt đầu; không phải yêu cầu tạo lại toàn bộ nền đã có. Tên, mã sinh viên và ba vai trò đã được xác nhận.
