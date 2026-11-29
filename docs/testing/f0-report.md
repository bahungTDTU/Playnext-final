# F0 audit, runtime và data/resource preflight — 04/10/2026

F0 đạt phạm vi audit/preflight/sample/pilot specification. Evidence mới ở `output/final/f0/20261004T123500Z/`; machine gate `verification.json`. F1–F7 chưa nghiệm thu. Không train/tune lại M4/semantic, không đổi protocol, dataset phục vụ hoặc default model. Bản cha/giữa kì giữ nguyên; cuối kì chưa có Git/remote.

## Runtime và sửa lỗi trong F0

DB cuối kì healthy `game-recommender-db-1`, PostgreSQL17.5, port15432, volume `game-recommender_game_db`; giữa kì vẫn15433/API8001. API8000 ban đầu không có listener. Khởi động bằng `.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000` từ root hiện tại, không chạy setup/seed hoặc reset volume. PID/cwd/parent venv launcher và static HTML/JS/CSS được đối chiếu trực tiếp; public health/catalog200. Registry7run/version, catalog2.235. M1/M4/semantic đều nạp và kiểm hash/audit/registry tại startup. Một QA user mới được tạo qua form; users3→4, catalog/registry/runs không đổi. Password ngẫu nhiên không ghi evidence; không thay tài khoản cũ.

`check_m2` và `verify_m1` mặc định ghi evidence lịch sử. Thêm `--output` để lưu F0 ngoài runs cũ, giữ CLI cũ tương thích. `resource_preflight` sửa nhãn semantic chưa làm, kiểm riêng main/semantic/bigdata environments, thêm samples/API status/Node/npm/Docker và output riêng. Main venv không có ONNX là đúng kiến trúc: API dùng saved vectors, offline encoder nằm `.venv-semantic`.

Frontend còn pin Vite6.3.5; audit trước có1dependency high/7advisories. Vá riêng lên6.4.3, cập nhật lock, npm ci và audit0. [Vite upstream advisory](https://github.com/vitejs/vite/security/advisories/GHSA-fx2h-pf6j-xcff) xác nhận6.4.3 là patched trong nhánh6; dev server chỉ bind loopback theo cấu hình hiện tại. Không nâng hàng loạt React/FastAPI/ML packages. Một Starlette/AnyIO deprecation warning trong tests giữ lại, không là fail.

| Lệnh đã chạy từ project root | Kết quả/evidence mới |
|---|---|
| `.venv\Scripts\python.exe -m scripts.check_m2 --output output/final/f0/20261004T123500Z/runtime.json` | Trước patch:43tests, pip/Alembic/build/M1audit PASS; runtime.json |
| `npm.cmd --prefix frontend install --save-dev --save-exact vite@6.4.3 --no-audit --no-fund`, `npm.cmd --prefix frontend ci --no-audit --no-fund`, npm audit | Patch/cài lock đạt; before exit1/after exit0; npm-audit-before/after.json |
| `.venv\Scripts\python.exe -m scripts.check_m2 --output output/final/f0/20261004T123500Z/runtime-after-patch.json` | 46tests PASS, pip check, Alembic no pending operations, TypeScript/Vite6.4.3 build, M1 audit3.138cases/9.414predictions/36rows |
| `node scripts/check_i18n.cjs` | PASS197calls; i18n.json |
| `.venv-semantic\Scripts\python.exe -m pip check` + pinned ONNX smoke | PASS;2texts×384, finite/unit norm, file hashes khớp; semantic-smoke.json |
| `.venv\Scripts\python.exe -m scripts.probe_final_runtime --output output/final/f0/20261004T123500Z/runtime-probe-after.json` | HTTP/source/static/3family/registry PASS |
| `.venv\Scripts\python.exe -m scripts.resource_preflight --samples 5 --output output/final/f0/20261004T123500Z/resources-after.json` | Inventory DB/web/browser active; Python/Java/CPU/RAM/disk/modules thực |
| `.venv\Scripts\python.exe -m scripts.audit_final_data --output output/final/f0/20261004T123500Z --v2-prefix data/raw/final-f0/20261004T123500Z/steam_reviews.gz.prefix` | Full V1/hash/CRC and new5k sample PASS; V2 label gate FAIL được lưu, không thay nhãn |
| Guided cached Playwright CLI0.1.19, real Chromium | signup→0/1/3/5→6models→draftVI/EN→wishlist/hidden/reload; screenshots/keyboard/mobile PASS; browser-smoke.json |

Python bị sandbox chặn launcher ở lần đầu; Docker named pipe/CIM/curl Schannel cũng access denied. Đã chạy lại các lệnh cần quyền đọc runtime/network trong chế độ được auto-review cho phép; không tắt TLS, không sửa Windows/Docker runtime. Git rev-parse xác nhận không phải Git repository. Đây là lỗi quyền thực thi công cụ, không là lỗi data/ứng dụng.

## Tài nguyên đo khi runtime hoạt động

Windows build26200; i7-11800H,8physical/16logical cores, RAM15,79GiB; Node22.14.0/npm11.1.0; Python3.11.5; Java21.0.3; GPU RTX3060Laptop6GiB, không dùng training. D:free≈63,42GiB. Trong gates CPU có mẫu66,5%, RAMmin3,08GiB. Sau gates/browser,5samples RAMmin≈3,38GiB. Đây là snapshot, không RAM được cấp riêng. ONNX/tokenizers có trongsemantic venv; PySpark/PyArrow và `.venv-bigdata` chưa có.

Chốt gate F1 RAMavailable≥4GiB trước JVM, cap process tree2GiB, abort nếu available<1,25GiB, driver1g/local[2], temp/output≤2GiB và free disk≥8GiB. **Hiện FAIL gate khởi chạy Spark** vì3,38<4GiB; F0 đạt vì đã đo/chốt điều kiện này. Không tự kill ứng dụng hay dừng volume để vượt gate. Giảm tải ứng dụng khác rồi chạy preflight mới trước F1. Các budget là quyết định bảo thủ, chưa là peak Spark đã đo.

## Đọc nguồn thật và quality gate

Nguồn [UCSD Steam](https://cseweb.ucsd.edu/~jmcauley/datasets.html#steam_data) kiểm lại ngày04/10. Trang nguồn yêu cầu citation; chưa xác lập license redistribution, raw/review text/identities chỉ local. Không dùng số V2 trên landing page như số V1.

| Scope đọc thật | Nén bytes | Giải nén bytes | Rows/counts |
|---|---:|---:|---|
| V1 reviews, tới EOF/CRC | 6.935.922 | 26.318.774 | 25.799 user rows/25.485unique raw users,59.305reviews/3.682items |
| V2 metadata local, tới EOF/CRC | 2.740.516 | 21.244.748 | 32.135rows/32.132valid unique IDs |
| V2 reviews, HTTP206 bytes0–1.048.575 | 1.048.576 đã nhận | 3.139.181prefix | 4.703complete records;61trailing bytes loại; gzip EOF=false |

V1 input hashes khớp pins cũ. True52.473/False6.832; duplicate user rows314, duplicate pair surplus874, conflicts0quan sát; metadata missingID2/duplicateID1. Sau conflict-aware dedup và source-ID join:47.492unique positive pairs/2.869items. Review không join5.317/59.305≈8,97%; positive unique không join4.200/51.692. Full review `recommend` là boolean59.305/59.305; posted đủnăm49.186/thiếu10.119; không suy năm hoặc chronological forecast. Metadata description0; giữ tags/genres, không lấy review text làm features. Full pre-split eligibility k1/k3/k5:10.023/3.584/1.365; không là test cohort.

Mẫu F0 uniform trên sorted unique raw users, seed104,5.000users/1.390items/9.296clean positive pairs; eligibility1.959/700/263 trước split. Đọc toàn raw để gộp duplicate user rows và giữ mọi positive đã làm sạch của users được chọn; không cắt dòng rồi gọi là sparse history. Output riêng `data/processed/final/f0/20261004T123500Z`; nguồn/script/config/output hashes trong manifest, sourceIDs/pseudonyms local không publish. Audit tổng9,07s/peak working set≈233,57MiB **của process Python audit**, không là ETL Spark hoặc RAM từngmodel. Run V1/M1/M4/semantic cũ không thay.

V2 HEAD/Range xác nhận toàn file nén1.338.063.248bytes. Prefix product_id/date có4.703rows, join metadata4.703/4.703, ISO review dates4.703. Username distinct4.576 là usernames quan sát, không khẳng định stable unique users; `user_id` chỉ1.978rows. **Không có `recommend` ở cả4.703rows**, early_access không thay nhãn; không suy polarity từ text/hours/products. V2 FAIL compatibility gate cho policyV1. Full V2 decompressed bytes/rows/users/cohorts và complete histories **chưa đo**; prefix không làm training sample. Vì thế không tải1,34GB hoặc tự đổi protocol/label. Muốn dùngV2 cần source/label/identity decision mới, ablation/version và rerun tất cả models.

## Pilot F1 đã chốt, chưa triển khai

Config `[configs/final/f1-pilot.json]`: nguồn V1 pin + metadata hiện có; seed104; S5.000 first, M20.000/L25.485 chỉ sau S parity/resource gate. L mở rộng hơn20k về số user nhưng vẫn cùng nguồn V1 nhỏ, không là millions-scale hoặc dataset độc lập. PySpark4.0.4 candidate được chọn từ [stable maintenance release](https://spark.apache.org/releases/spark-release-4-0-4.html); [docs đúng phiên bản](https://spark.apache.org/docs/4.0.4/api/python/getting_started/install.html) nêu Python3.9+, Java17+, phù hợp máy hiện tại về version. Lock riêng/install/Windows smoke cần làm F1; không coi version compatibility là job đã chạy. Không càilatest hoặcSparkConnect/GPU.

F1 cần streaming safe literal→typed JSONL chunks có row index/pseudonymous user key, không reviewtext; Spark thực hiện type/null/ID join/conflict grouping/deterministic metadata choice/aggregations/Parquet. So reference trên cùng chosen users và fixtures; giữ zero-positiveusers, mọi reasons, counts/keys/features/cohorts; ghi physical plans/throughput/Python+JVM RAM. Chunk hashes/resume/failed manifests/temporary publish theo config. Không `.collect()` toàn raw. Raw data ceiling32MiB (nguồn đã có9,68MB), dependency ceiling1GiB, stage timeout600s. Không switch serving context; F2 mới freeze dataset/splits/candidates, F3 mới rerun models.

## Browser và các giới hạn

Tài khoản QA qua signup cóconfirmation thật;0historyPopular,1/3/5known support và10results đúngcounts. BPR/fixed/adaptive/MMR/semantic/semantic+BPR đúngmethod/run khi lựa chọn. Draft6game qua VI↔EN và discard về saved5, wishlist/hide vàlocale/profile giữ saureload. Model selector trở lại default khi reload; không claim model choice persistence. Desktop1440/mobile390 khôngoverflow; reduced motion2scene animation none; keyboard Enter mởmodal, Tab giữ trongdialog, Escape trảfocus. Đã xem cả screenshots và viewport390.

Harness ban đầu dùng refs trước khi user counter thay đổi, fetch modeldefault khi UI đangsemantic, selectẩn trongdetails và nútBỏchọn trùngchip/card. Đã sửa locator/current model và chạy đủ lần cuối; failures được giữ riêng, không sửa product để vượt harness. Console sau authenticated reload0errors/0warnings; requests401anonymousauth/me lúc đầu là expected. Không thu response auth/session/cookie hoặc passwords. Browser này là guided local smoke, không E2E CI/WCAG2.2AA/user study/API load.

Khoảng trống còn lại có P0/P1/owner/evidence trong [ma trận16hàng](../final/upgrade-matrix.md): Spark/dataset mới, final evaluation freeze, serving context/catalog, race/slow-failure E2E, login throttling, HTTP/browser performance, CI, isolated backup/restore/model rollback/fresh machine và báo cáo cuối kì. M4/semantic kết quả âm giữ nguyên; M5/M6 chưa đạt.

## Bàn giao và bước tiếp theo

STATUS/README/BAN_GIAO/acceptance/DECISIONS/backlog đã cập nhật F0. Dùng `python -m scripts.verify_f0 --run-dir output/final/f0/20261004T123500Z` để kiểm evidence/hashes/matrix/protected state mà không train hoặc ghi vào runs cũ. Chỉ triển khai F1 sau preflight mới đạt RAMgate; bắt đầu S5k và environment/lock smoke rồi ETL/parity/resume. Dừng ở F0 trong lượt này theo yêu cầu người dùng.
