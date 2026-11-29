# Kiểm chứng M4 — 29/09/2026

## Lệnh và kết quả thật

| Lệnh | Kết quả |
|---|---|
| `python -m scripts.verify_m1` trước triển khai | PASS 3.138 cases, 9.414 predictions, 36 rows |
| `python -m pytest tests/test_m4.py -q` | PASS 8 tests: gradient, fold-in, frozen factors, roundtrip, exclusions, ablation, query independence, adapter/gate |
| `python -m ml.run_m4` | Hoàn thành seeds 42/43/44; mỗi seed 24 validation trials, 84 metric rows |
| `python -m scripts.verify_m4` | PASS 21.966 + 21.861 + 22.603 = 66.430 predictions; 252 rows |
| `python -m scripts.report_m4` | Tạo bảng mean/std, comparison và MMR tradeoff; đã xem cả hai biểu đồ |
| `python -m backend.seed_m4 --enable-demo` | Import 3 run đã audit vào DB; demo dùng seed42 |
| `python -m scripts.check_m2` | PASS 38 tests, pip check, Alembic không drift, frontend build và M1 audit |
| `node scripts/check_i18n.cjs` | PASS 195 static calls và các kiểm tra persistence/dynamic text |
| `npm --prefix frontend run build` sau sửa navigation | PASS TypeScript/Vite |
| `python -m pytest tests/test_package.py -q` | PASS 2 tests; không đóng gói pointer runtime M4 |
| `python -m scripts.resource_preflight` | Inventory thật tại experiments/preflight/20260929T025427Z/resources.json |

Các lệnh Python dùng `.venv/Scripts/python.exe` từ project root. Có một warning deprecation Starlette/httpx, không có test fail ở lần kiểm cuối. Dependencies ML giữ lock hiện tại; không thêm package.

## Audit nghiên cứu

Verifier kiểm checksum report/model/source, selection ghi trước evaluation, argmax validation, split/cases tái tạo và matrix train-only. Huấn luyện lại BPR từ matrix đã đối chiếu từng train user cho item factors bằng chính xác. Replay mọi ranking từ artifact; tính Recall/NDCG bằng công thức độc lập, coverage/ILD/popularity/fallback và candidate counts. Seed42 runner đối chiếu toàn bộ36rows baseline với M1. Chi tiết trong verification.json từng run.

Tests synthetic chỉ là kiểm toán học và logic; không đưa vào dashboard. Metrics dashboard được import từ run thật. Bộ thí nghiệm giữ toàn bộ grid, không chọn lại sau test. MMR lambda1 là kết quả hợp lệ, không claim thắng baseline hoặc tăng diversity.

## Browser thật — Playwright CLI 0.1.20

- Tạo tài khoản QA riêng qua form email/password/confirmation → onboarding.
- 0support chọn BPR: hiển thị fallback Popular.
- Chọn game; đổi VI→EN giữ draft; lưu profile.
- Chọn fixed/adaptive/MMR/BPR: mỗi response có10items, support_count4, model_version `20260929T024559787679Z-seed42`.
- Desktop1440 và mobile390 không tràn ngang; EN giữ sau reload. Đã xem screenshots `output/playwright/m4-models-desktop.png`, `m4-models-mobile.png`.
- Phát hiện race trước đây: hashchange có thể chạy trước effect cập nhật dirty sau save. Thêm bypass đích một lần chỉ khi save thành công hoặc người dùng xác nhận discard. Kiểm lại: thêm game thứ5 → rời trang vẫn cảnh báo; giữ chỉnh sửa → đổi VI giữ5game; save chuyển recommendations không cảnh báo sai.
- Dashboard admin:4run (M1 +3M4), mỗi bảngM4 có21common-test rows, có BPR; ảnh `m4-research-desktop.png` đã xem. Quyền admin chỉ cấp cho tài khoản QA mới tạo; tài khoản dữ liệu lịch sử không trở thành tài khoản app.
- Auth/me401 trước đăng nhập là dự kiến. Không có dữ liệu benchmark giả trong UI.

## Môi trường và giới hạn

Docker Desktop ban đầu chưa chạy, lần mở đầu gặp stale dockerInference socket như lịch sử máy này. `docker desktop start` sau đó đưa engine về trạng thái sẵn sàng; không xóa/đổi tên runtime, không reset hoặc xóa DB volume. Dừng riêng hai process CLI `desktop stop` bị treo sau khi xác nhận command line; không dừng engine đang phục vụ. PostgreSQL dùng volume có sẵn, Alembic không đổi schema.

Các kiểm tra browser có điều khiển chưa phải E2E CI. Chưa đo API load, isolated model peak RAM, GPU/FPS website, user study, bootstrap CI hoặc cold-item. M4 không nghiệm thu toàn M5/M6. Semantic encoder và Spark chưa cài/chưa chạy; preflight là inventory, không benchmark hoặc tuyên bố Big Data phân tán.
