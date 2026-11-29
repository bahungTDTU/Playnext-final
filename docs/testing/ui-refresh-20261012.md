# Làm mới toàn bộ UI Playnext — 12/10/2026

**IMPLEMENTED / PASS trong phạm vi UI local.** Thực hiện theo yêu cầu dùng ui-ux-pro-max, chỉ trong `cuoi-ki`. Không đổi thuật toán, dataset, serving pointers, protocol hoặc các bản nộp giữa kì. F2-L context build và F3–F7/M5/M6 vẫn chưa nghiệm thu.

## Giao diện đã triển khai

- Hệ thống màu nền than/xanh mint, typography lớn hơn, khoảng cách và surfaces thống nhất. Dùng font hệ thống và SVG; không thêm dependency/font mạng/WebGL.
- Khám phá: hero và ba game mẫu từ trang catalog đầu tiên không lọc; ảnh Steam thật, tiêu đề/tag nguyên nguồn. Khu vực này là mẫu thư viện, không phải kết quả model mới. Search, lọc nhanh, pagination, loading/empty/error có hành động rõ.
- Sở thích: phân cấp các bước, hồ sơ đang chọn, mốc 1/3/5, chips, thể loại tùy chọn và dock lưu gọn trên mobile. VI/EN giữ draft; điều hướng và browser Back bảo vệ thay đổi chưa lưu.
- Gợi ý: giải thích, save/like/hide phân biệt rõ; bộ chọn các model đã có giữ trong phần so sánh tùy chọn. Like/hide khi thẻ biến mất trả focus sang thẻ kế tiếp.
- Wishlist: count, trạng thái đã lưu và CTA khám phá; khi bỏ thẻ cuối, focus về tiêu đề danh sách trống.
- Đăng nhập/đăng ký: form và lỗi inline đồng bộ, password reveal/confirmation, autocomplete; mobile vẫn tìm được đăng nhập trực tiếp trên header. Title trình duyệt theo đúng trang và locale.
- Chi tiết: ảnh nguyên tỷ lệ 460:215, tags, nguồn dữ liệu và game tương tự có thumbnails. Modal trap cả select/textarea, lọc controls không hiển thị, Escape/inert/return focus. Khi chuyển game tương tự, giữ opener ban đầu và focus vào hộp thoại mới.
- Nghiên cứu: summary tính từ registry thật (7 run/3 seed/9 tên model trong kết quả); bảng có caption, số đọc theo cột và cuộn ngang trong vùng riêng. Vẫn ghi rõ development evaluation.
- Sidebar desktop, bottom navigation mobile và brand/favicon thống nhất. Nền trang trí tĩnh; bỏ hai ảnh nền và animation liên tục để nhẹ hơn.

Thiết kế gốc và các điều chỉnh theo sản phẩm/tài nguyên: [MASTER](../../design-system/playnext/MASTER.md). Source chính: `frontend/src/App.tsx`, `ui.tsx`, ba stylesheet, `GameAtmosphere.tsx`, `en.json`, `frontend/index.html`, `frontend/public/favicon.svg`. `GameArtwork`, ML/backend và lockfiles không đổi.

## Kết quả kiểm chứng

| Gate | Kết quả thật | Evidence |
|---|---|---|
| Build cuối | PASS; Vite 6.4.3, 36 modules, JS gzip 76,13 kB/CSS gzip 7,25 kB | [build-final.log](../../output/final/ui-20261012/build-final.log) |
| Song ngữ | PASS 211 static translation calls; persistence, dynamic/API messages | [i18n.json](../../output/final/ui-20261012/i18n.json) |
| Runtime regression | PASS 65 tests; pip check/Alembic/build/M1 audit | [runtime.json](../../output/final/ui-20261012/runtime.json) |
| UI browser | 70 checks PASS, 0 FAIL; một phép so sánh credential trong read-only DOM bị redaction, không dùng làm kết luận; đăng ký thực tế không nhập lại password đã chứng minh giữ draft | [browser-checks.json](../../output/final/ui-20261012/browser-checks.json) |
| Responsive | Khám phá/gợi ý/sở thích/wishlist/research/login/register/chi tiết không tràn ngang tại 375/768/1024/1440; thêm landscape 812×375 | Cùng browser evidence |
| Tương tác API | Đăng ký/login thật, lỗi input và wrong password, 0/1/3/5-support, save/unsave qua reload, like/hide, BPR/semantic selection, draft/Back/modal focus | Cùng browser evidence; QA API logs |
| Contrast tokens | PASS text 8,137–16,335:1, primary 11,876:1, control border 4,107:1; chỉ các cặp token chính | [contrast.json](../../output/final/ui-20261012/contrast.json) |
| DB được bảo toàn | PASS fingerprint tất cả public tables trước/sau giống nhau; còn 4 users/2.235 games/7 model versions/7 runs; schema QA đã xóa | [database-preservation.json](../../output/final/ui-20261012/database-preservation.json) |
| Lịch sử | Verify F1 scale read-only PASS; 196 historical files, 393 previous + 666 scale evidence giữ hashes | Verify F1 scale và verifier UI |
| Serving cuối | Health/catalog/assets served tại API8000 khớp build; QA8002 đã dừng | [runtime-live.json](../../output/final/ui-20261012/runtime-live.json) |

Browser thực: Codex IAB Chromium, FastAPI/PostgreSQL thật. QA dùng schema mới migrate Alembic, copy catalog/model registry/experiment rows từ public, không seed/train/regenerate các artifact. Quyền admin chỉ trong schema QA để xem dashboard rồi xóa toàn bộ schema. Không đổi tài khoản hay roles trong public. Password/session không ghi trong report/evidence source; email trong ảnh là tài khoản QA.

65 tests gồm 54 regression trước đây và 11 fixture tests F2 đã chạy trong gate regression UI lần này. **Không có worker/context F2-L nào được launch; tests fixture PASS không là F2 dataset/replay/acceptance.** Giữ quyết định người dùng bàn giao F2 chưa chạy.

Lần build trong sandbox ban đầu lỗi EPERM realpath; chạy lại với quyền runtime phù hợp đạt. Docker ban đầu dừng, đã start đúng DB/volume `game-recommender` và API8000; không seed/reset, không start bản giữa kì. Lần check_m2 chạy trước các sửa cuối về focus/title/header; sau các sửa đó đã build/i18n và kiểm browser lại. Backend/model source không thay đổi.

## Hình kiểm thật

![Desktop VI](../../output/final/ui-20261012/preview-desktop.jpg)

![Gợi ý EN](../../output/final/ui-20261012/recommendations-desktop-en.jpg)

![Sở thích mobile VI](../../output/final/ui-20261012/preferences-mobile.jpg)

Các ảnh khác: register/mobile error, login/mobile error, wishlist đầy/trống, research, detail desktop/mobile và catalog empty trong `output/final/ui-20261012`. Ảnh cũ trước 12/10 giữ nguyên; backup source trước sửa nằm trong `before/`, source đã nghiệm thu trong `source-final/`.

## Giới hạn đã ghi nhận

- **NOT RUN:** giả lập runtime `prefers-reduced-motion: reduce` vì browser control chỉ có viewport/visibility. CSS rule đã tải có `animation:none`, `transition:none`, `scroll-behavior:auto`; ambient default thực tế là `none`. Không gọi đó là kiểm emulation thành công.
- **NOT RUN:** ép lỗi network ảnh remote; đã thấy ảnh thật tải và initial fallback khi chờ ảnh. Nhánh error GameArtwork không thay đổi, chưa fault-inject trong lượt này.
- **NOT RUN:** native beforeunload prompt, screen reader audit, đa trình duyệt/thiết bị thật, usability study, automated E2E trong CI. Không tuyên bố đạt toàn bộ WCAG hoặc đo được cải thiện usability/performance.
- Draft chỉ tồn tại trong bộ nhớ, reload không tự lưu draft; locale và wishlist đã kiểm persistence. Ảnh Steam hiện tại có thể khác title snapshot lịch sử.
- Chưa đóng ZIP/publish/deploy hoặc kiểm máy độc lập; UI local PASS không hoàn tất các milestone còn mở.

## Kiểm lại và bàn giao

Từ root `cuoi-ki`:

```powershell
node scripts/check_i18n.cjs
npm --prefix frontend run build
.venv\Scripts\python.exe -m scripts.verify_ui_refresh --run-dir output/final/ui-20261012
# Runtime regression mới phải dùng output mới, không đè run đã freeze:
.venv\Scripts\python.exe -m scripts.check_m2 --output output/final/ui-next/runtime.json
```

Verifier UI chỉ đọc saved evidence/hashes. `current_ui_matches_accepted=false` nghĩa là source đã đổi sau mốc này, cần một QA run mới để xác nhận UI hiện tại. Không gọi `--record` lại trong thư mục đã nghiệm thu. API8000 đang phục vụ build mới; không launch server thứ hai trên cùng cổng. Bước nghiên cứu tiếp vẫn F2 sau yêu cầu cho chạy lại và fresh gate; report này chỉ bàn giao cải thiện UI.
