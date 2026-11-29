# Nâng cấp UI/UX và bàn giao — 20/09/2026

## Đã triển khai

- Nhận diện xanh/kem thống nhất, icon SVG, typography/cards rõ hơn; navigation mobile cố định dưới màn hình, không cần cuộn ngang.
- Catalog có lọc nhanh, xóa/reset search, loading skeleton và empty/error states có hành động tiếp theo.
- Onboarding có mốc1/3/5, chips bỏ chọn, thanh lưu sticky, trạng thái chưa lưu, hoàn tác draft; cảnh báo khi chuyển trang hoặc browser Back, beforeunload khi reload/đóng tab.
- Wishlist có trạng thái Đã lưu theo API kể cả sau reload; lưu/bỏ lưu từ card/modal. Like/ẩn tách với wishlist; message giải thích rõ tác động.
- Modal có focus trap, Escape, background inert, khóa scroll và trả focus về trigger; skip link, aria-current, tên nút cụ thể, reduced motion, table caption/headers.
- Form login/register có hiện/ẩn mật khẩu và autocomplete, lỗi không tiết lộ password.

Files: `frontend/src/App.tsx`, `ui.tsx`, `style.css`, `accessibility.css`. Không sửa thuật toán/protocol/quality metrics; không thêm dependency frontend.

## Bằng chứng đã kiểm

18/09: Playwright CLI kiểm đăng ký, password reveal, search không có kết quả/reset, chọn3game/lưu, cảnh báo draft, wishlist sau reload, ẩn game; modal Escape trả focus; background inert. Độ rộng320/390/768/1440 không tràn ngang. Evidence ở `experiments/ui-ux/browser-checks.txt`, `back-guard.txt`, snapshots/screenshots `output/playwright/ui-*`.

20/09: khởi động lại bằng start_local, rerun M0/M2/M3 và browser handoff. Kết quả lệnh cập nhật tại `experiments/m0/verification.json`, `experiments/m2/verification.json`, `experiments/m3/verification.json`; tests bổ sung package checksum/exclusions. Evidence trình duyệt mới ở `experiments/ui-ux/handoff-browser.txt`.

![Desktop](../../output/playwright/ui-desktop.png)

![Mobile](../../output/playwright/ui-recommendations-mobile.png)

## Phạm vi còn lại

Chưa có nghiên cứu usability với người dùng, screen-reader audit toàn diện, đa trình duyệt/thiết bị thật hoặc automated E2E chạy CI. Các checks CLI có điều khiển không tương đương suite frontend CI. Không coi UI upgrade là M5 hoàn thành. Backend rate-limit, API load, backup/restore/rollback còn backlog. API auth/me401 khi chưa login là mong đợi.

Draft tồn tại trong bộ nhớ, reload có cảnh báo nhưng không tự lưu nháp. Chưa đồng bộ wishlist realtime giữa nhiều tab. Artwork chữ/CSS không phải ảnh bìa Steam chính thức. Không có số đo UX cải thiện nếu chưa chạy user study.

## Ảnh game24/09

GameArtwork hiển thị remote Steam header trên cards và modal, numeric appID, lazy/decode async, no-referrer; lỗi tải dùng chữ dự phòng. Playwright kiểm ảnh thật naturalWidth>0, modal,390px không tràn và chặn request ảnh để xác nhận fallback: experiments/ui-ux/game-images-check.txt. Screenshots output/playwright/game-images-desktop.png và game-images-mobile.png đã tạo; desktop đã xem trực quan. Build/check_m2 chạy lại đạt. Ảnh hiện tại có thể khác snapshot tên game lịch sử. Không có thay đổi ML.

Windows đã reserve dải55421–55520 nên cổngDB55432 bị bind denied. Compose hỗ trợ POSTGRES_PORT; local .env đổi15432 và DATABASE_URL đồng bộ, giữ volume. README có hướng dẫn.

## Song ngữ VI/EN — 25/09

LanguagePicker và localStorage, document.lang/title, static UI/aria, dynamic notices/explanations/API errors. `node scripts/check_i18n.cjs` đạt186static translation calls và regression tên game chứa$&; build25/09 đạt. Browser24/09 evidence: [language-browser](../../experiments/ui-ux/language-browser.txt), [unit](../../experiments/ui-ux/language-unit.json), screenshots english-desktop/mobile. Đã kiểm reload giữEN, đổiVI, explanationEN,390px không tràn. Check_m2 ngày24/09 đạt29tests. Chưa kiểm ngôn ngữ khác/reader audit hay user study; metadata game/tags nguyên nguồn, message mới cần bổ sung dictionary.

## Nền game chuyển động — 27/09/2026

Theo yêu cầu riêng UI: thêm GameAtmosphere.tsx và atmosphere.css, artwork Steam Dota 2/Garry's Mod mờ, gradient xanh/cyan, grid và chuyển động transform chậm 18–32 giây. Lớp nền aria-hidden, pointer-events:none; giữ thẻ trắng và lớp nền sáng dưới tiêu đề. Mobile giảm opacity, bỏ ảnh thứ hai; reduced-motion tắt animation, forced-colors ẩn trang trí. Ảnh lỗi được ẩn, gradient vẫn còn. Không thêm dependency hoặc thay ML/API.

Kiểm chứng thật: node scripts/check_i18n.cjs PASS 186 calls; npm --prefix frontend run build PASS. Playwright CLI cached0.1.20 kiểm desktop1440 và mobile390, hai ảnh naturalWidth>0, animation scene-drift; reduced motion trả none cho cả hai; không tràn ngang; EN giữ sau reload. Search Portal → mở modal → Escape thành công; chặn ảnh570 xác nhận visibility:hidden, lớp nền không bắt pointer. Ảnh: output/playwright/atmosphere-desktop.png, atmosphere-mobile.png (đã xem). npm tải CLI mới lỗi ECONNRESET, dùng bản cached; CUA không khởi tạo được runtime. App đang phục vụ127.0.0.1:8000. Chưa rerun đăng nhập/onboarding draft hoặc nghiên cứu usability/performance trên thiết bị thật.

## Xác nhận mật khẩu — 27/09/2026
- Form đăng ký có Email/Mật khẩu/Xác nhận mật khẩu; bắt buộc nhập, chỉ gửi khi khớp, lỗi inline/aria-invalid và focus vào ô xác nhận. Đăng nhập vẫn hai trường. VI/EN đầy đủ; không gửi/lưu confirmation vào API.
- Build PASS; i18n PASS188calls. Browser390px: không tràn, mismatch chặn request, đổiVI/EN giữ draft và dịch lỗi, sửa khớp bỏ lỗi. Matching đến endpoint đăng ký được kiểm bằng route409 giả lập (không tạo tài khoản thật); chuyển login không còn confirmation. Screenshot output/playwright/register-confirm-mobile.png đã xem.
- Không thay backend hoặc nghiên cứu; chưa rerun full registration integration.

## M4 demo — 29/09/2026

Bổ sung mục So sánh cách gợi ý (BPR/fixed/adaptive/MMR) chỉ hiện khi backend nạp được artifact đã audit và DB registry hợp lệ. Default M1 giữ nguyên; dashboard admin hiển thị các run thật thay nhãn cứng “ba baseline/một seed”. Đã kiểm browser VI/EN, draft persistence, mobile390, 0support và đổi model. Sửa race hashchange sau save/discard; dirtyguard khi chưa lưu vẫn hoạt động. Chi tiết/screenshot: [m4-report](m4-report.md).
