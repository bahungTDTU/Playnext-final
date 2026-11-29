# Playnext — final-term development workspace

Đây là thư mục làm việc cho mọi nâng cấp cuối kì từ04/10/2026. Đọc `BAN_GIAO.md` → `STATUS.md` → `DECISIONS.md` → `KE_HOACH_GOI_Y_GAME.md` và quy tắc trong `AGENTS.md`.

## Bản sao gồm những gì

- Source frontend/backend/ML, tests, scripts, lockfiles, configs và tài liệu hiện tại.
- Dữ liệu local, artifact M1/M4/semantic và encoder đã pin; runs, metrics, biểu đồ, báo cáo/evidence hiện có.
- `.env` local được giữ để dùng tiếp DB; không ghi nội dung secret vào evidence.

513files/214.665.168bytes đã đối chiếu SHA-256 trước khi cập nhật tài liệu chỉ đường. `output/workspace-setup/copy-verification.json` lưu manifest sao chép. Venv, node_modules, dist, caches và tmp không sao chép; tạo lại từ lockfiles. `submissions/` và ZIP cũ ở thư mục cha không lồng vào bản cuối kì. Source cha giữ làm mốc đối chiếu; không sửa đồng thời hai bản.

## Chạy trên máy hiện tại

Chạy mọi lệnh từ project root của thư mục này. Python3.11, backend lockfile và semantic lockfile dùng môi trường riêng; frontend cài từ package-lock. Nếu cần tạo lại dependencies:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend/requirements.lock
py -3.11 -m venv .venv-semantic
.venv-semantic\Scripts\python.exe -m pip install -r requirements-semantic.lock
Push-Location frontend
npm.cmd ci --no-audit --no-fund
Pop-Location
powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1
```

API/web dùng8000, PostgreSQL15432 và Compose `game-recommender`. Cổng15432 lấy từ .env local đang dùng; .env.example có mặc định55432 cho máy mới. Database/accounts hiện tại vẫn ở volume Docker có sẵn; volume không được copy. Chạy một API cuối kì tại một thời điểm. Không dùng `docker compose down -v`; không đổi secret hoặc seed lại chỉ để chuyển folder. Bản giữa kì dùng Compose/DB/API riêng như tài liệu cũ.

```powershell
.venv\Scripts\python.exe -m scripts.check_m2
node scripts/check_i18n.cjs
.venv-semantic\Scripts\python.exe -m pip check
```

Kiểm chứng môi trường mới ở `output/workspace-setup/verification.json`:43tests, Alembic/pip/build/M1 audit/i18n197 đạt; API nạp đủ M1/M4/semantic và ONNX smoke đạt. 224file source/data/model/config/run đối chiếu nguyên vẹn. DB đã dừng nên khởi động lại container cũ để kiểm, giữ volume/accounts. Kết quả này tách với các run nghiên cứu cũ, không phải train/evaluate lại hoặc browser QA mới. Server đang chạy chưa chuyển sang folder này. Báo cáo hiện có vẫn là báo cáo giữa kì, chưa tự chuyển thành báo cáo cuối kì.

## Bước nâng cấp kế tiếp

M0–M4 và semantic đã có evidence trước khi tách; M5/M6 chưa hoàn thành. Làm resource/data preflight mới trước pilot dữ liệu/PySpark. Dataset mới cần version riêng, cùng candidate/protocol khi so sánh và chạy lại baseline phù hợp. Không dùng query/test để tune, không ghi đè run trước hoặc tự tạo metrics.

Giữa kì ở `../submissions/`, ZIP nộp ở `../releases/` và GitHub `bahungTDTU/Data-mining-mid`. Từ 29/11/2026, thư mục cuối kì theo dõi nhánh `main` của [bahungTDTU/Playnext-final](https://github.com/bahungTDTU/Playnext-final). Phạm vi Git gồm mã nguồn, cấu hình mẫu, tài liệu và bộ báo cáo ngày 28/11. Dữ liệu Steam, artifact mô hình và lịch sử chạy đầy đủ được lưu trong workspace local.
