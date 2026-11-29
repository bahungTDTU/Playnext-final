# Nâng cấp kiến thức môn học - kiểm chứng local 15/10/2026

## Phạm vi và kết luận

**PASS local** cho bốn nhóm được giao: EDA sâu hơn; phân tích lỗi/ablation/độ bất định; Apriori association recommendation; K-means catalog exploration. Tích hợp API/UI song ngữ, không chỉ tạo notebook hoặc kế hoạch.

Run ưu tiên: `experiments/course/course-20261015-b/`. [Model card](../research/course-extension-model-card.md) · [Measured report và biểu đồ](../../experiments/course/course-20261015-b/report.md) · [Audit thuật toán](../../experiments/course/course-20261015-b/verification.json). Evidence tích hợp nằm tại `output/course-extension/20261015/`.

Giữ nguyên sample/context M1 và protocol v1 của từng seed; dùng predictions đã audit của M4/semantic cho các so sánh cũ. Đây là development extension, không phải F2/F3 trên tập L, không hoàn tất M5/M6. Các báo cáo, slide, snapshot/ZIP giữa kì và source cha không sửa.

## Nghiệm thu

| Tiêu chí | Trạng thái | Bằng chứng |
|---|---|---|
| EDA thật: quartiles/IQR/outlier flags, missingness, sparsity, long tail/Gini, retention | PASS | `seed*/eda.json`, `eda.png`; flags không xóa observations |
| Apriori bounded, train-only baskets, exact support/confidence/lift và rule artifacts | PASS | `artifacts/course/course-20261015-b/seed*/itemsets.json`, `rules.json` và độc lập recount |
| Chọn tham số bằng validation, khóa trước test, cùng cases/catalog/candidates | PASS | 9 trials/seed, selection hashes/timestamps, parent pins; 9.490 new predictions replay |
| So sánh/ablation và error cases thật | PASS | frozen comparator outcomes, `seed*/errors.json`, mean/SD và phân tích theo train popularity |
| Độ bất định paired, không gộp prediction/seed thành quan sát độc lập | PASS | 126 intervals, 2.000 bootstrap/user-pairs/seed/support, independent recomputation |
| Clustering thật và intrinsic diagnostics/stability | PASS | 6.697 assignments, centers/SSE/silhouette, seeds101/102 độc lập; không đổi candidates |
| Serving chỉ từ accepted run, cùng catalog; explanation từ rule thật | PASS | `CourseService`, hash-pinned pointer, real API/inference/exclusion tests |
| Quyền truy cập/response privacy | PASS | Admin-only lab; 401/403/503, no-store; web summary không chứa user IDs/query histories |
| UI VI/EN, seed/support, cluster explorer, responsive/state checks | PASS local | 28 browser checks, desktop1440/mobile390/tablet768, 284 static translation calls |
| Regression, dependency/migration/build/M1 | PASS | `regression-final.json`: 80 tests, pip/Alembic/build/M1 audit |
| Public database preservation và dọn schema QA | PASS | `database-preservation.json`; fingerprint các public tables trước/sau giống nhau |
| Full expanded-data F2/F3, final untouched test, user study, full performance/a11y certification | NOT RUN | Không nằm trong scope extension này |

## Lệnh và kết quả thực tế

Chạy từ root `cuoi-ki`:

```powershell
.venv/Scripts/python.exe -m ml.run_course --run-id course-20261015-a
.venv/Scripts/python.exe -m scripts.verify_course --run-id course-20261015-a --preserve output/course-extension/20261015/protected-before.json
.venv/Scripts/python.exe -m ml.run_course --run-id course-20261015-b
.venv/Scripts/python.exe -m scripts.verify_course --run-id course-20261015-b --preserve output/course-extension/20261015/protected-before.json
.venv/Scripts/python.exe -m scripts.enable_course --run-id course-20261015-b
.venv/Scripts/python.exe scripts/check_m2.py --output output/course-extension/20261015/regression-final.json
node scripts/check_i18n.cjs
node output/course-extension/20261015/browser-qa.cjs
```

Các lệnh tạo/audit `a/b` trên ghi lại lịch sử đã chạy khi verifier còn tự ghi canonical acceptance. **Không chạy lại để overwrite.** Verifier hiện được sửa an toàn: mặc định chỉ đọc, `--record` chỉ dùng cho run mới chưa có acceptance; `--output` tạo evidence mới ngoài run. Hướng dẫn tái tạo hiện hành ở model card/README.

- Apriori/K-means/EDA/bootstrap đã chạy thật cả3seed. Mỗi seed có 9 trials Apriori; selected rules113/496/21. Có 9.490 predictions mới, 126 CI và 6.697 cluster assignments được audit.
- B giữ nguyên mọi ranking metric của A; chỉ sửa thiết kế stability seeds thành101/102, khác cả ba seed chính. A và các output cũ giữ lại, không chọn lại ngưỡng theo test.
- Bốn figure cuối đã xem trực tiếp: EDA/Lorenz, SSE/silhouette, paired intervals và model comparison. Bytes của các figure B khớp A; không dùng hình giả.
- Kiểm i18n: **284 literal calls** gồm component CourseLab. Bổ sung English mapping cho các API/explanation messages mới. Không dịch game titles/tags/feature source values.
- Gate cuối: **80 passed**, một deprecation warning từ dependency TestClient/anyio; pip check, Alembic check, Vite build và M1 audit PASS. Không nâng dependency chỉ để giấu warning.
- Chrome thật qua Playwright bundle: **28 checks PASS**, không uncaught page errors. Chỉ fake HTTP503 cho kiểm unavailable state và trì hoãn response thật để kiểm loading; mọi metrics/rules/clusters hiển thị đọc từ accepted run thật.

## Kiểm trình duyệt

Tạo PostgreSQL schema `qa_course_20261015_*`, migrate và copy catalog/registry hiện có; đăng ký tài khoản QA và cấp admin chỉ trong schema đó. Không sửa tài khoản public, không nhập feedback QA vào dataset nghiên cứu. API QA chạy8002; môi trường chính8000/DB15432.

Đã kiểm: đăng nhập admin bằng UI; association0history fallback; chọn support từ antecedent của rule thật; thứ tự/API/explanation không dùng query; lab EDA/metrics; 9 tổ hợp seed-support khớp JSON; applicability/rule table; cluster selector/representatives; paired CI; error buckets; VI/EN không mất section/seed/support; reload giữ locale; mobile390/tablet768 không body overflow; keyboard focus order; loading/unavailable/retry; admin no-store.

Ảnh đã xem: `association-desktop-en.png`, `association-explanation-en.png`, `lab-desktop-en.png`, `clusters-desktop-en.png`, `intervals-desktop-en.png`, `clusters-mobile-vi.png`, `cluster-details-mobile-vi.png`. Capture cuối fast-forward CSS transitions để không chụp trạng thái màu đang chuyển. Ảnh Steam có thể phụ thuộc mạng; fallback ảnh là hành vi có sẵn, không là lỗi mô hình.

## Lỗi phát hiện và cách xử lý

1. Lần browser đầu không định danh chính xác select lồng trong label; bổ sung explicit translated `aria-label` cho seed/support/cluster. Lần cuối PASS; failed evidence giữ tại `browser-failed-a.json`.
2. Unit/regression dưới Windows sandbox có4 lỗi permission ở thao tác atomic replace trong temp directory của các tests cũ. Chạy lại ngoài sandbox đạt65 tests thuần Python; không sửa thuật toán hay làm yếu assertions để né lỗi. Gate cuối cảbackend đạt80.
3. Vite ban đầu lỗi `EPERM realpath` trong sandbox; build ngoài sandbox PASS, không đổi Vite/lockfile.
4. Docker ban đầu crash ở transient AF_UNIX `dockerInference` socket. Dừng đúng lần Desktop vừa mở, đổi tên thư mục `Docker/run` sang bản backup `run.playnext-backup-20261015`, mở lại. Engine phục hồi; dùng đúng container cũ và volume `game-recommender_game_db`, không factory reset/down-v/delete volume. Backup socket ngoài repo giữ nguyên. Chỉ sửa runtime tạm, không đổi settings hoặc credentials.
5. CLI Playwright local không khả dụng; dùng package Playwright bundle với Chrome có sẵn. Không cài trình duyệt/dependency mới.

## Giới hạn và bàn giao

- Apriori + Popular backfill chưa thắng Popular toàn diện; NDCG@10 support5 mean0.153811 so0.155481. Applicability dao động mạnh theo seed, phải xem cùng bảng quality; không gọi toàn bộ output là rule-only recommendation.
- Silhouette~0.05 và k12 ở biên grid; không tuyên bố clusters tách tốt/tối ưu toàn cục. ARI~0.574-0.682 là initialization sensitivity trên một feature space, không độc lập dataset.
- CI có điều kiện theo model đã fit và cases/dataset cố định, không multiple-comparison correction; mean/sampleSD3seed vẫn là một summary khác. Không p-value/causal/significance claim hoặc retune từ các error cases đã xem.
- Chưa đo full API load/Web Vitals, screen reader/usability, máy độc lập hay cold-item/onboarding utility. Không suy từ browser checks thành các nghiệm thu này.
- Bước tiếp của nghiên cứu mở rộng vẫn là F2 theo gate/ủy quyền hiện hành, sau đó F3 cùng context mới. Nếu chuyển extension sang context L phải rerun các comparator/rules/clustering trong namespace mới; không dùng số M1 để điền bảng L. Không tự thêm classifiers/PCA/thuật toán ngoài scope.
