# Báo cáo nghiệm thu M2

Kiểm chứng chính ngày 17/09/2026 trên Windows, Python 3.11.5, PostgreSQL 17.5 trong Docker Desktop. M2 hoàn thành hành trình full-stack; không phải nghiệm thu M3–M6.

Ngày 18/09 chạy lại toàn bộ `scripts/check_m2`: vẫn 27 tests đạt. Đã chạy `scripts/start_local.ps1` sau khi bật lại Docker Desktop: migration/seed/npm ci/build/API startup thành công, homepage HTTP200, health ok và catalog 2.235. [Bằng chứng startup](../../experiments/m2/startup-verification.json). Trạng thái dịch vụ là quan sát tại thời điểm kiểm chứng, không bảo đảm còn chạy sau khi tắt máy.

## Kiểm chứng có thể chạy lại

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1
# Terminal khác, khi database đã healthy:
.venv\Scripts\python.exe -m scripts.check_m2
```

`experiments/m2/verification.json` lưu command, stdout/stderr và exit code thực tế: pip check đạt; Alembic không phát hiện schema drift; **27 tests đạt**; TypeScript/Vite build đạt; audit M1 đạt. Tests gồm 18 M0/M1 và 9 API/DB tests. Một DeprecationWarning từ Starlette/AnyIO, không phải test failure.

API tests tạo schema PostgreSQL riêng, migrate/seed hai lần, kiểm migration downgrade/upgrade rồi dọn đúng schema thử. Bao phủ auth/session expiry/logout, CSRF/Origin, role, dữ liệu giữa hai user, support 0/1/3/5, feedback idempotency, wishlist persistence, tags độc lập, fallback, checksum/path traversal và refresh profile version sau row lock. Không dùng SQLite thay cho bằng chứng PostgreSQL.

## Trình duyệt thật

Playwright CLI 0.1.20 điều khiển Chromium với frontend build tại `127.0.0.1:8000`. Đây là kiểm thử có điều khiển bằng CLI, **chưa phải một bộ frontend test tự động được commit**. Bằng chứng: [browser-verification.json](../../experiments/m2/browser-verification.json), snapshots và screenshots trong `output/playwright/`.

| Hành trình đã thực hiện | Kết quả |
|---|---|
| Đăng ký → lưu 0 game → gợi ý | Popular, thông báo không có lịch sử |
| Chọn 1 → 3 → 5 game và lưu | UI hiển thị đúng support, API trả gợi ý từ model thật |
| Lưu Counter-Strike: Source, ẩn Left 4 Dead | Wishlist còn sau reload; game ẩn không còn trong gợi ý |
| Logout/login lại | 5 game sở thích còn nguyên; DB xác nhận wishlist và hidden |
| Cấp admin bằng CLI, login lại → dashboard | Đúng run ID; 9 dòng common test từ 36 metric rows thật |
| Chi tiết game, Escape | Modal mở và đóng được |
| Desktop 1280×720, mobile 390×844 | Đã xem screenshots; research document width 390, bảng/nav cuộn ngang trong vùng riêng |

[Gợi ý desktop](../../output/playwright/recommendations-desktop.png), [mobile](../../output/playwright/recommendations-mobile.png), [dashboard](../../output/playwright/research-desktop.png). Anonymous `/api/auth/me` trả 401 là mong đợi; không phát hiện JavaScript error trong hành trình built-app. Không suy ra đã kiểm thử toàn bộ accessibility hoặc mọi browser.

Tài khoản thử local `m2-browser-20260917@example.com` chỉ phục vụ QA, không phải dữ liệu nghiên cứu; không seed tài khoản này cho cài đặt mới. Tài khoản được hạ về user sau kiểm chứng dashboard; session kiểm thử được thu hồi khi bàn giao.

## Giới hạn

- Catalog 2.235 train items, chưa nhập descriptions/covers; UI dùng artwork chữ/CSS. Cold tags online chưa có đánh giá offline riêng.
- Content phục vụ cá nhân hóa trong demo; Popular vẫn tốt hơn trong kết quả M1. Không train/tune lại, không thay protocol hay ghi kết quả ML mới.
- Chưa đo API p50/p95, throughput, per-model peak RAM, multi-seed CI; chưa có production HTTPS/rate limit/CI/backup-restore/rollback nghiệm thu. M3 benchmark và M5 vận hành xử lý tiếp.
- Chưa kiểm cài từ đầu trên máy khác/Linux; Compose hiện chạy DB, API/web chạy local. Raw/artifacts local không được đóng gói phân phối lại.
- Ngày 17/09 Docker Desktop gặp stale socket sau khởi động máy. Đã giữ lại thư mục runtime bằng đổi tên, không factory reset/xóa volume. Đây là xử lý môi trường local, không phải bài kiểm thử disaster recovery; tham chiếu [Docker Desktop issue 460](https://github.com/docker/desktop-feedback/issues/460).
