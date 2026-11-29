# Update24/10/2026 — F3 offline completed/audited

Run `output/final/f3/f3-20261023-b` now provides10comparators on acceptedF2 contexts,114validationtrials withglobal lock,120980rankingreplays/360metrics/126pairedCI and61regressiontests. [QA](../testing/f3-offline-20261024.md). Dataset/protocol/candidates identical acrossmodels; negative/uncertainresults retained. Aprioricapacity revision was train-only and predatesdevtest. Clustering remains oldcoursecontext, not a newF2 result. No newSpark/API/browser/serving activation; nextF4compatibility, F5performance/F6operations/F7handoff remainopen. F3NOTRUN statements below are historical evidence snapshots.

---

# Ma trận nâng cấp — F2 context accepted, 21/10/2026

[Report F2](../testing/f2-context-20261021.md), `output/final/f2/20261021-context/verification.json`:37payloadhashes exact, train-only3seedcontexts thực,11F2/98fulltests/audit PASS. Toànfinal vẫn partial; chưaF3quality/activation.

| Khía cạnh | Bằng chứng mới | Khoảng trống tiếp theo |
|---|---|---|
| Dữ liệu | Fullinventory/lineage/pins/traincatalog/CSR/splits/cases/candidates;36retentionrows/data card | F3 rerunmodels cùngcontext; nguồn mới cầnscope/version riêng |
| Nghiên cứu | Frozenv1/independentoracle/replay/zero-history/postfiltercounts | FreezeF3grid/validationlocks trướcdevtest, metrics/CI/error mới |
| Kiểm thử | 11leakagefixtures/98regression/sourcehashes/atomicpublish | MLrankingreplay/acceptance; F6load/CI/freshmachine/security |
| Hiệu năng/vận hành | Worker~4,1s/~98–100MiB sampledRSS, gatesđạt/predecessorpreservation | Không APIlatency/modelpeak/cluster/speedup; restore/rollback/freshinstall còn mở |
| Website | Oldmodels/build/publicDB trướcsau giữ; chưa activateF2 | Sau F3audit mới nối model/catalog version vào API/UI |

Tiếp F3, không làm lại F2 theo note cũ bên dưới. [Liên môn](../research/final-interdisciplinary-map.md). Không gán hoạt động agent thành contribution con người.

---

# Ma trận nâng cấp cuối kì — F2 chuẩn bị, 05/10/2026

[F2 report](../testing/f2-report.md): đã soạn plan/compact bridge/train-only sparse context/audit/candidates/replay/11tests/acceptance, chỉ AST/hash checks. Hai run bị RAM gate chặn trước launch; user giữ ứng dụng và nhận bàn giao chưa chạy. **F2 dataset/contexts/leakage/replay/retention/figures/regression chưa nghiệm thu**; chưa có model results, không thay trạng thái nghiên cứu/EDA/performance củaF1 bằng code chuẩn bị. DB khôi phục đúng volume/old counts,1.059 frozen S/scale evidence hashes giữ. Bước tiếp vẫn hoàn thànhF2 khi gate đạt; bảngF1/F0 dưới là lịch sử còn hiệu lực.

# Ma trận nâng cấp cuối kì — cập nhật F1 scale, 04/10/2026

[F1 scale report](../testing/f1-scale-report.md) và `output/final/f1-scale/20261004T145500Z/verification.json` nghiệm thu M20k/L25.485 local ETL, parity8/8, Parquet/readback/plans/events99 stages, time/RSS/cgroup/task I/O, L restart/reuse và54 tests/runtime. L25.485 users/2.869 items/47.492 pairs; source/policy/hash giữ nguyên.196 historical files và393 frozen S/F0/model evidence giữ; không đổi serving/DB/model scores.

| Khía cạnh chịu tác động | Đã kiểm ở F1 scale | Khoảng trống tiếp theo |
|---|---|---|
| Dữ liệu | Full V1 L, all-observation projection, deterministic sampling/join/labels/quality, M/L exact oracle parity | F2 lineage/card/train-only catalog/splits/candidates; V2 thiếu recommend vẫn deferred |
| Kiểm thử | 54 tests, real M/L/L restart, guard abort, source/model/evidence hashes | F2 leakage/reproducibility; F6 E2E/CI/restore/fresh-machine |
| Hiệu năng | ETL local time/bytes/task I/O/RSS/cgroup trên S/M/L, budgets đạt | Chưa controlled speedup/cache/API load/multi-node/million-row |
| Vận hành/tái lập | Namespace/config mới, completed reuse/hash checkpoints, atomic publish, fresh-JVM restart, image/context provenance | JDK portable registry digest/fresh OS, rollback/clean package acceptance F7 |
| Nghiên cứu/EDA | Eligibility/history/quality trước split, không tạo hoặc so scores khác context | F2 retention/bias sau catalog filtering; F3 all-model reruns/uncertainty/error analysis |

Các hàng final vẫn partial: F1 scale không hoàn thành F2–F7/M5/M6. Bước kế tiếp F2 context freeze. Bảng16 hàng dưới giữ baseline F0 để truy vết, ưu tiên STATUS/report scale cho trạng thái hiện tại. Phân công dưới là đề xuất, không tự gán hoạt động agent thành contribution của thành viên.

# Ma trận audit cuối kì — F0, 04/10/2026 (lịch sử)

Cập nhậtF1: [reportF1](../testing/f1-report.md)/verificationF1 đãnghiệmthuS5krealSpark/Parquet/8groupparity/fixtures/resume/restart/98stages/time/Python+JVMRSS/taskIO. Dữliệu/kiểmthử/hiệunăng/vậnhành cóevidenceF1mới trongphạmvipilot; trạngtháifinalcủacáchàngvẫnpartial vìM/L/F2/F4–F7 cònmở. SnhỏhơnM1sample20k, khôngclaimlarge-datascale. Bảngbêndưới giữmốcF0đểtruyvết; ưu tiênSTATUS/reportF1cho tiếnđộmới.

Phạm vi: mục 11 của kế hoạch gốc, đối chiếu source và evidence. `verified` chỉ áp dụng phạm vi ghi rõ trong hàng; không là nghiệm thu toàn M5/M6. `partial` là có phần chạy thật nhưng còn gate cuối kì. Run F0: `output/final/f0/20261004T123500Z/`. Trách nhiệm Hùng/Long bên dưới là đề xuất cho bước tiếp theo, không gán việc agent đã chạy thành contribution của thành viên.

| Khía cạnh | Baseline giữa kì M0–M3 | Hiện trạng đã kiểm | Trạng thái | Thay đổi/gap cuối kì và ưu tiên | Evidence | Owner đề xuất |
|---|---|---|---|---|---|---|
| Dữ liệu | V1 reviews/V2 metadata, sample20k, hash/clean/join | F0 đọc toàn V1 tới EOF/CRC; 25.485 users, 47.492 pairs; sample seed104:5.000 users/9.296 pairs. V2 prefix4.703 rows thiếu recommend | partial | P0 F1 Spark parity; F2 dataset lineage mới. V2 FAIL label gate nên deferred nguồn này, thay bằng V1 đủ lịch sử; chưa có full V2 counts | F0 data-audit.json, v1-survey/manifest.json; configs/final/f1-pilot.json | Hùng |
| EDA | Histories/item/tags, sparsity, cohorts | EDA V1 và M4 findings/chart tồn tại, hashes giữ nguyên; F0 quality counts đối chiếu | partial | P1 F2/F3 retention/bias theo dataset mới; chưa sinh figures V2 hay study mới | experiments/m1/*/eda.png; experiments/m4/summary-*/findings.md; data-audit.json | Hùng |
| Thuật toán | Popular/TF-IDF/ItemCF | BPR fixed-item fold-in, fixed/adaptive hybrid, MMR và semantic V1 audited từ29–30/09; runtime/unit/API/browser6models đạt F0 | verified (V1) | Giữ nguyên V1. P0 F3 rerun cả family nếu tạo dataset/context mới; chưa có metrics mới. MMR lambda1 không chứng minh tăng diversity | docs/research/m4-model-card.md, semantic-model-card.md; runtime-after-patch.json; browser-smoke.json | Hùng + Long |
| Nghiên cứu | v1, validation-only, seed42, development evaluation | Ba split seeds42/43/44 cùng sample; negative results và selection locks lưu từ runs cũ; F0 không tuning | partial | P0 freeze F2/F3 trước mở evaluation mới; P1 paired uncertainty/error analysis. Test cũ đã xem, không untouched final | experiments/m4/latest.json; experiments/semantic/latest.json; model cards; protected-after.json | Cả hai |
| Onboarding | Game/tags,0/1/3/5 | API integration và browser F0 signup/confirmation,0/1/3/5, save,6-game draft VI/EN/discard, profile5 sau reload đạt | partial | P1 F4 usability, long/error/slow network và selected-vs-known-support khi catalog mới. Confirmation hiện chỉ frontend; backend không nhận field | backend/tests/test_api.py; browser-smoke.json; frontend/src/App.tsx, backend/app/schemas.py | Long |
| Giao diện | Responsive, loading/error, modal | F0 desktop1440/mobile390 không overflow, EN reload, reduced motion; Enter/Tab/Escape modal/focus restore đạt; screenshots đã xem | partial | P1 F4 320/768/200% zoom/contrast/screen-reader/full keyboard và browser khác chưa kiểm lại; không claim WCAG AA | browser-keyboard.json; output/playwright/f0-final-*.png; docs/testing/ui-ux-report.md (lịch sử) | Long |
| Cá nhân hóa | Preferences, feedback, wishlist | F0 wishlist/hidden/profile persistence qua HTTP thật; tests like/dislike/idempotency/isolation đạt | partial | P0 F4/F5 stale/slow-response/retry/logout-two-user E2E; model selector hiện về default sau reload, không nhầm với profile persistence | browser-smoke.json; backend/tests/test_api.py; frontend/src/App.tsx | Long |
| Giải thích | Tags/support reference/popularity | Unit/API kiểm numerical components hybrid/semantic, query independence, exclusions; browser thật cả6models; saved artifacts giữ nguyên | verified (V1) | P1 F3/F4 kiểm explanation trên context mới; không gọi score xác suất, không nói lambda1 có diversity gain | tests/test_m4.py; tests/test_semantic.py; runtime-after-patch.json; model cards | Cả hai |
| Backend | Auth/validation, bounded pagination, artifact gate | HTTP health/catalog/static đúng root; nạp M1/M4/semantic, registry7versions; API tests đạt | partial | P0 F4 versioned dataset/catalog contract; P1 F5 profiling/SQL/cache policy. Hiện request-local ML cache; chưa cache HTTP/per-user | runtime-probe-after.json; backend/app/{main,recommender,advanced_recommender,semantic_recommender}.py | Long |
| Database | Schema/constraints, seed idempotent | PostgreSQL17.5, migration head49656c99f9e2; tests upgrade/downgrade isolated schema và cross-user đạt; giữ volume game-recommender_game_db | partial | P1 F5 EXPLAIN/index theo workload; F6 isolated backup/restore chưa chạy. Không gọi schema tests là restore drill | runtime-after-patch.json; runtime-probe-after.json; backend/tests/test_api.py | Long |
| Bảo mật | Argon2/session/CSRF/Origin/role/ownership | Negative/API tests đạt; Vite6.3.5 audit high đã vá6.4.3, npm audit0 | partial | P0/P1 F5 login throttling còn thiếu; complete expiry/revocation/duplicate email/cache isolation và HTTPS configuration. npm audit0 không là full security audit | npm-audit-before/after.json; backend/tests/test_api.py; backend/app/main.py | Long |
| Kiểm thử | Unit/API và guided browser | F0 46 tests gồm3 hostile/prefix/budget regressions mới; guided real browser và i18n197 đạt | partial | P1 F1 Spark parity/fixtures; F6 automated E2E/CI/slow-failure/stale cases chưa có | runtime-after-patch.json; tests/test_f0.py; browser-smoke.json; i18n.json | Cả hai |
| Hiệu năng | M3 NumPy inference/raw timings | F0 chỉ resource inventory/source audit9,07s/233,57MiB process peak; benchmark M3/M4 là evidence cũ, không HTTP | partial | P1 F5 HTTP1/5/10 clients p50/p95/error/throughput/cold/cache và browser traces chưa đo. Target p95<1s chưa xác nhận | resources.json, resources-after.json; data-audit.json; experiments/m3/latest.json | Long + Hùng |
| Vận hành | start_local, DB Compose, same-machine venv | Server8000 từcuoi-ki; DB healthy cùng volume; locks/health; F0 thêm evidence output riêng để tránh overwrite | partial | P1 F6 CI/full-app compose/readiness/model rollback/restore/fresh machine chưa có. Chưa Git/remote cuối kì; không tạo/push | runtime-probe-after.json; scripts/check_m2.py, verify_m1.py; FINAL_WORKSPACE.md | Long |
| Quan sát | Request ID, error/fallback log | Source có X-Request-ID/private no-store và log model/fallback; browser không có JS console errors sau reload đăng nhập | partial | P1 F5/F6 structured duration/dataset/catalog/model/fallback fields chưa đầy đủ; kiểm secret/PII trong logging | backend/app/main.py; browser-console.txt; browser-requests.txt | Long |
| Tài liệu | README/cards/report giữa kì/demo | F0 report/matrix/pilot config/status/handoff mới; reports/runs giữa kì không đổi | partial | P1 F7 báo cáo cuối kì/figures/slides/demo/contributions thực/template và người khác replay; chưa có rubric/deadline mới | docs/testing/f0-report.md; configs/final/f1-pilot.json; STATUS.md; protected-after.json | Cả hai |

F0 done khi audit các hàng và tạo evidence thật, không khi tất cả hàng `verified`. F1/PySpark chưa chạy; dataset lớn hơn M1, API load, CI, restore/rollback và final reports vẫn là công việc tương lai. Hàng Dữ liệu ghi lý do/tác động/phần thay thế của V2 deferred; không tự đổi label sang hours/text hoặc claim cluster scalability.
