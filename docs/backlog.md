# F2 accepted21/10 — tiếp theo F3

[F2 report](testing/f2-context-20261021.md), `output/final/f2/20261021-context/verification.json`: primary/replay37payloadhashes exact, train-only3seedcontexts,11F2/98fulltests/preservation PASS. Bước tiếp **F3 freeze experiment/searchbudget/pin context trướctrain/validationlock/devtest**; chưa newqualitymetrics/activation, chưa toànM5/M6. Các mục F2 NOTRUN bên dưới giữ lịch sử.

---

F2 chuẩn bị05/10, **CHƯA CHẠY/CHƯA NGHIỆM THU**: [report](testing/f2-report.md), `output/final/f2/20261004-context/preparation-check.json`. Plan/code/11 test cases đã soạn, chỉ AST/hash checks PASS. Hai launch RAM0,82–0,91<2GiB chặn trước worker; người dùng chọn giữ apps/bàn giao chưa chạy. Chưa context/dataset/CSR/splits/candidates/replay/figures/tests/regression F2. Không train/activate hoặc đi F3;54 tests vẫn là evidence F1 cũ.

Tiếp theo khi được cho chạy lại: fresh gate → unit/leakage tests → build namespace mới → replay/independent audit/candidate counts/retention/data card/figures → regression/runtime → F2 acceptance. Dự kiến CLI chưavalidated ở report; không bypass gate hoặc overwrite failed runs. DB stopped/HTTP500 đã phục hồi volume cũ, models/accounts giữ;1.059 frozen S/scale files nguyên. F1 dưới vẫn có hiệu lực, F3–F7/M5/M6/final reports còn mở.

F1 local S/M/L đã đạt04/10: [report scale](testing/f1-scale-report.md), `output/final/f1-scale/20261004T145500Z/verification.json`. M20k/L25.485 exact parity8/8, Parquet/readback/plans/events99 stages, time/RSS/cgroup/task I/O, L fresh-JVM restart và conversion reuse;54 tests/runtime/protected hashes PASS. M1/M4/semantic/serving/DB/parent/giữa kì giữ nguyên.

Ưu tiên kế tiếp **F2**: dataset L lineage/card, train-only common catalog, splits/candidates/config/protocol/compact reader, leakage tests và reproducibility; đo retention/bias sau catalog filtering. Sau đó F3 rerun tất cả model family trên cùng context, validation-only tuning, support-only fixed-item BPR fold-in, giữ kết quả âm. Chưa có model metrics hoặc activation mới. V2 thiếu recommend vẫn blocked. L chỉ toàn V1 hiện có59.305 reviews; controlled speedup/cache/API load/cluster/fresh-machine chưa đo. F4–F7/M5/M6/final reports còn mở; F7 bổ sung allowlist Docker/scale config/evidence và kiểm package giải nén. Các mục dưới là lịch sử; ưu tiên STATUS/report scale.

F1pilotS đạt04/10 (lịch sử): [report](testing/f1-report.md), `output/final/f1/20261004T133500Z/verification.json`; realSparkLinux/lock/Parquet/8groupparity/plan/events/RSS/taskIO/resume/restart đãchạy. TiếpM20k/L25.485 saufreshRAMgate≥4GiB với namespace/config riêng, rồiF2freezedataset/card/train-onlycatalog/splits/candidates/protocol trướcF3rerunmodels. ChưađoM/L/controlledcache/cluster; SnhỏhơnM1sample20k. V2thiếurecommend vẫnblocked. M1/M4/semantic/servinggiữnguyên; F2–F7/M5/M6/finalreports cònmở. PackagingF7cầnallowlistDocker/evidence mới. Ma trậnF0vàphầnbêndưới làlịch sử, đọcSTATUS/reportF1trước.

Semantic extension đã hoàn thành30/09; xem STATUS/model card. F0 đã đọc nguồn/đo runtime/resource thật; không làm lại semantic chỉ vì đổi folder.

# Backlog theo phụ thuộc

Cập nhật29/09: M4 đã đạt; xem STATUS và docs/research/m4-model-card.md. Ưu tiên mới: semantic embeddings → preflight/mởrộngdata/PySpark. Ma trậnM3bêndưới là mốc lịch sử; M5/M6 chưa đạt.

- M0: survey thật → data gate → protocol + thiết kế + bàn giao.
- M1: verify checksums → sample/split manifests → thống kê cohorts sau split → TF-IDF + popularity + sparse ItemCF → metric/split tests → một CLI đánh giá → bảng thật và EDA.
- M2: PostgreSQL + migrations → auth/catalog → artifacts adapter → onboarding/recommendations → feedback/wishlist → React UX → dashboard metrics thật → E2E toàn luồng.
- M3: EDA/bias, benchmark máy mục tiêu, fresh-start, báo cáo/demo, tag giữa kì nếu đã có Git.
- M4: BPR fold-in → hybrid cố định/thích ứng → validation freeze → reranking/ablation, multi-seed.
- M5: audit ma trận mục 11; UX/keyboard, auth negative tests, profiling/index, CI/E2E, backup/restore và rollback.
- M6: test cuối locked config, mean/std/failure cases, fresh install/demo, báo cáo/slide outline.

Ưu tiên tính đúng protocol trước quy mô; không bắt buộc mô hình thắng baseline. Chưa có rubric cụ thể: dùng kế hoạch 12 tuần, nhóm 3–4 người như giả định; điều chỉnh khi nhận rubric.

## Ma trận bàn giao M3 → cuối kì

M0–M3 đã có bằng chứng giữa kì; các mục dưới đây là công việc tiếp theo, không đánh dấu đã đạt chỉ vì có file/code.

| Khía cạnh | Bằng chứng hiện tại | Khoảng trống / thứ tự thực hiện |
|---|---|---|
| Dữ liệu | M0 survey/hash; M1 sample20k/quality audit | M4 preflight quy mô/cohort trước xem score; nếu đổi dữ liệu chạy lại mọi baseline |
| EDA | 6 panels có nguồn; báo cáo retention/bias | M4 phân tích cohort/negative cases theo seed |
| Thuật toán | Popular/content/ItemCF và artifact reload | M4 BPR item factors train-only → support-only fold-in → hybrid → MMR |
| Nghiên cứu | v1, validation freeze, kết quả không cải thiện | M4 seeds42/43/44, ablation/failure cases; M6 khóa final evaluation trước chạy |
| Onboarding | 0/1/3/5 và declared tags | M5 usability/keyboard và chỉnh sửa hidden dễ hiểu |
| Giao diện | Responsive, loading/error, modal Escape | M5 focus restoration, accessibility audit và nhiều browser |
| Cá nhân hóa | Feedback/prefs version, hidden, wishlist | M5 E2E tự động thay đổi profile, stale state và retry |
| Giải thích | TF-IDF contribution, popularity reason | M4/M5 giải thích hybrid/MMR đúng thành phần, không gọi score là probability |
| Backend | Validation/auth/role + API tests | M5 profiling endpoint/SQL, module hóa khi cần; cache chỉ sau đo và có invalidation |
| Database | Constraints/migration/seed idempotent | M5 query plan/index theo workload, backup/restore vào DB thử riêng |
| Bảo mật | Argon2/CSRF/Origin/cross-user tests | M5 login rate limit, HTTPS cookie/CORS theo deployment, secrets scan |
| Kiểm thử | 27 tests + guided browser CLI | M5 automated E2E trong CI, dependency/retry regression |
| Hiệu năng | M3 inference p50/p95, raw times, RAM scope rõ | M5 API load p50/p95/throughput/error rate; isolated fit RAM nếu cần |
| Vận hành | start_local, fresh venv/npm ci, snapshot | M5 CI/container app, rollback drill; M6 fresh install máy khác |
| Quan sát | request ID/error/model version | M5 structured latency/fallback logs không chứa token/password |
| Tài liệu | README/report/demo/data-model cards | M6 báo cáo/slide/final evidence, người khác thực hiện demo độc lập |

Ưu tiên tiếp theo **M4**: kiểm lại hash/protocol → BPR/fold-in tests (query không tham gia) → validation selection → hybrid/reranking/ablation cùng candidate → công bố cả cải thiện và suy giảm. Không dùng benchmark tốc độ làm bằng chứng chất lượng; không thêm Redis/microservices nếu chưa có nhu cầu đo được. Final test cần quyết định rõ vì development-test M1 đã được xem; không gọi lại cùng test là chưa từng dùng.
