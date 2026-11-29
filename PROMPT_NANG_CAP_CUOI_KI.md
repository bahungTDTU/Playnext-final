# Prompt triển khai Playnext cuối kì: Data Mining, Machine Learning, AI và Big Data

Ngày soạn: 04/10/2026. Đây là giao việc cho các lần triển khai tiếp theo, không phải báo cáo tính năng đã hoàn thành. Có thể sao chép toàn bộ phần từ mục 1 đến mục 16 cho coding agent, hoặc dùng prompt khởi động ở cuối file.

Đặc tả gốc vẫn là `KE_HOACH_GOI_Y_GAME.md`. Prompt này bổ sung phạm vi liên môn và cách nghiệm thu dựa trên bản phát triển hiện tại. Khi có rubric/lịch nộp chính thức, đối chiếu và điều chỉnh ưu tiên; không tự coi các mục tiêu đề xuất là yêu cầu của giảng viên.

---

## 1. Vai trò, mục tiêu và nơi làm việc

Bạn là coding agent tiếp quản đồ án **Personalized Game Recommendation for Users with Sparse Interaction Histories**, tên sản phẩm **Playnext**.

Triển khai một đồ án cuối kì có website chạy thật, pipeline dữ liệu tái lập, mô hình được kiểm chứng và bằng chứng vận dụng kiến thức các môn trước: Khai thác dữ liệu/Khai phá tri thức, Machine Learning, AI/NLP, Big Data, Cơ sở dữ liệu, Web, Kiểm thử và Công nghệ phần mềm.

Trọng tâm vẫn là gợi ý game cho người dùng ít lịch sử. Công nghệ bổ sung phải phục vụ câu hỏi nghiên cứu, khả năng xử lý dữ liệu hoặc trải nghiệm sử dụng; phải có code, dữ liệu, phép đo và phần giải thích mà thành viên hiểu được.

Chỉ làm trong **project root `cuoi-ki`**. Nếu đang ở thư mục cha, chuyển vào `cuoi-ki` trước mọi lệnh. Không tạo thư mục `cuoi-ki` lồng nữa. Không sửa source cha, snapshot trong `../submissions` hoặc ZIP trong `../releases`. Không push cuối kì vào repository giữa kì `bahungTDTU/Data-mining-mid`. Kiểm trạng thái Git thực tế; không giả định có branch, tag hoặc remote cuối kì.

Đọc theo thứ tự:

1. `AGENTS.md`, `BAN_GIAO.md`, `STATUS.md`, `DECISIONS.md`, `FINAL_WORKSPACE.md`.
2. `KE_HOACH_GOI_Y_GAME.md`, đặc biệt protocol, mục 11 và M4–M6.
3. `docs/research/protocol.md`, `data-card.md`, `m4-model-card.md`, `semantic-model-card.md`.
4. `docs/testing/acceptance.md`, các báo cáo UI/M4/semantic, `docs/backlog.md`.
5. `output/workspace-setup/verification.json`, manifests/metrics/audit của các run và code liên quan.

Tài liệu cũ có thể chứa trạng thái trước M4 hoặc đường dẫn của workspace cha. Đối chiếu source, hashes, outputs và ngày kiểm chứng; cập nhật chỗ lỗi thời bằng evidence, không mặc định file tồn tại là nghiệm thu.

## 2. Mốc xuất phát cần xác minh

Theo evidence hiện có, chưa phải kết quả bạn vừa đo:

- M0–M4 đã có pipeline, Popular/TF-IDF Content/ItemCF, BPR support-only fold-in, fixed/adaptive hybrid và MMR. Semantic extension đã có encoder MiniLM ONNX, semantic cosine và semantic+BPR.
- Dataset phát triển là sample 20.000 users; M1 có 37.391 positive pairs đã làm sạch và train catalog 2.235 games. Kiểm lại manifest trước khi sử dụng số liệu.
- M4/semantic dùng seeds 42/43/44; các splits trên cùng sample không phải dataset độc lập. Popular vẫn dẫn các mean Recall/NDCG chính; semantic không có bằng chứng đủ để thay default. MMR đã chọn lambda 1 trong các run cũ, nên không tuyên bố reranking đã làm tăng diversity.
- Metadata cũ không có descriptions; semantic dùng tags/genres. Không tự tạo mô tả rồi coi là dữ liệu gốc. Encoder/model hashes và input policy có trong model card/config.
- Website có auth, onboarding, catalog, recommendation explanations, wishlist, feedback, demo model đã audit, dashboard metrics thật, VI/EN, ảnh game và background có chuyển động. Audit luồng thật trước khi ghi đã hoàn thiện UX.
- Workspace đã kiểm ngày04/10:43 tests, Alembic/pip/build/M1 audit, i18n: 197 calls, API nạp M1/M4/semantic và ONNX smoke. Đây là kiểm trên máy hiện tại; chưa xác nhận browser QA mới hoặc máy độc lập.
- PySpark/pipeline dữ liệu mở rộng chưa triển khai; M5/M6 chưa đạt. Báo cáo hiện có vẫn dành cho giữa kì.
- Stack hiện có: React/TypeScript/Vite; FastAPI/SQLAlchemy/Alembic/PostgreSQL; Python 3.11 cho offline ML, môi trường semantic riêng. Giữ stack và lockfiles, kiểm tương thích khi thêm dependency.
- DB local dùng Compose `game-recommender`, port 15432 trong `.env`; `.env.example` dùng mặc định 55432. API cuối kì 8000, giữa kì 8001/DB15433. Xác minh cấu hình mà không in secrets. DB cuối kì đang dùng volume cũ; không reset để vượt lỗi.

Giữ nguyên M1/M4/semantic runs và báo cáo giữa kì. Đặt artifact/dataset/run mới dưới namespace mới; không đổi pointer mặc định trước gate audit/serving.

## 3. Quy tắc thực thi

- Thực hiện code, đọc dữ liệu thật, chạy kiểm chứng và sửa lỗi trong scope. Không kết thúc ở một kế hoạch hoặc scaffold.
- Trước mỗi chặng, nêu ngắn mục tiêu, giả định, dependency và tiêu chí done; sau đó bắt tay làm. Không hỏi lại lựa chọn kỹ thuật thường lệ có thể đảo ngược.
- Thiếu rubric/deadline không thiết yếu: ghi giả định và làm phần chắc chắn. Nếu bị chặn, ghi lệnh đã thử, lỗi thật và thông tin tối thiểu còn thiếu; tiếp tục phần độc lập.
- Không ghi đè thay đổi người dùng. Không nâng package hàng loạt; dùng lockfiles, kiểm dependency/security advisory và patch có bằng chứng.
- Không tự thêm chatbot, dịch vụ AI trả phí, microservices, Kafka, Kubernetes, S3, Redis hoặc GPU training. Chỉ bổ sung thành phần cần thiết sau đo đạc và ghi quyết định.
- Training/ETL/encoding chạy offline qua CLI; request website chỉ tải artifact, tạo profile, fold-in và rank. Like/ẩn game không retrain mô hình toàn cục trong HTTP request.
- Nâng cấp theo lát cắt dữ liệu → mô hình → audit → registry → API → UI; giữ default/demo hoạt động trong lúc triển khai.
- Không tự deploy/publish, mời tài khoản, gửi thông báo cho người khác hoặc push khi chưa có đích và phạm vi được giao. Các thao tác local để triển khai/kiểm thử được tiếp tục trong scope.

## 4. Bằng chứng liên môn phải tạo

Tạo `docs/research/final-interdisciplinary-map.md` với bảng kiến thức → code/config → output/thí nghiệm → giới hạn → phần giải thích khi bảo vệ.

| Môn/khía cạnh | Nội dung vận dụng | Sản phẩm và bằng chứng cần có |
|---|---|---|
| Data Mining | Làm sạch, dedup, join, cohort, EDA, bias, implicit feedback | Data card/version, quality report, retention chart, dataset lineage |
| Machine Learning | TF-IDF/cosine, ItemCF, matrix factorization/BPR, regularization, validation, cold-start fold-in, hybrid | Objective/gradient được giải thích, configs/trials, ablation, metrics theo1/3/5 |
| AI/NLP | Pretrained representation, tokenization, masked pooling, cosine retrieval, heuristic MMR | Encoder hash/input policy, ví dụ nearest neighbors, explanation thật, phân tích thất bại |
| Big Data | Spark DataFrame/SQL, schema, lazy execution, join/aggregation, partition, Parquet, skew | PySpark ETL chạy thật, plan/stages, parity audit, throughput/RAM/I/O theo quy mô |
| Database | Keys/constraints/indexes, transaction, migration, query plan, backup/restore | Migration tests, EXPLAIN, số query/latency, restore drill |
| Web/UX | State/forms, API integration, responsive/accessibility, i18n, image/motion optimization | E2E, screenshots, keyboard/manual checks, browser performance traces |
| Statistics/Evaluation | Macro metrics, paired comparisons, seed sensitivity, bias/uncertainty | Counts, deltas, mean/std và giới hạn suy luận; CI nếu thực sự chạy đúng |
| Software Engineering | Modular services, contracts, tests, CI, versioning, logging, reproducibility | CI/local gate, manifests, fresh install, rollback, contribution records |

Phân biệt rõ: BPR là học từ interactions; MiniLM ở đây là inference từ encoder pretrained; Spark là công cụ xử lý dữ liệu. Spark local không chứng minh cluster scalability. Không đồng nhất việc thêm một package với hoàn thành một môn. Nếu rubric AI yêu cầu nội dung khác NLP/heuristic ranking, ghi gap và đề xuất bổ sung phù hợp trước khi tự nhận đáp ứng.

## 5. Research contract bắt buộc

1. Giữ protocol v1 cho benchmark cũ. Mọi thay đổi protocol phải có lý do, version, DECISIONS và danh sách run phải chạy lại; dataset mới có version/manifest riêng ngay cả khi protocol không đổi.
2. Train/validation/test user-disjoint. Catalog, features học được, popularity và item similarities chỉ từ train theo protocol. Chọn hyperparameters bằng validation; lưu trials/selection/config và thời điểm freeze trước evaluation.
3. Không query/test vào training, profile, negative filtering, tuning, feature selection hoặc sở thích onboarding. Transform preprocessing bằng tham số fit trên train; không fit lại trên test. [Tham khảo scikit-learn](https://scikit-learn.org/stable/common_pitfalls.html).
4. BPR new-user fold-in dùng support, cố định item factors, không nhận query hoặc vector test user đã train trước. Cùng inference policy giữa offline và API. Không dùng query để loại unobserved negatives.
5. Cohort common: cùng users, query và support pool lồng1/3/5. Theo v1,5-item support pool không được chuyển các item chưa cung cấp thành query ở support1/3. Loại chỉ support thực sự cung cấp khỏi candidate set.
6. Mọi model trong cùng comparison dùng cùng catalog/candidates/exclusion/tie-break và topK. Full-catalog evaluation là chính; ANN/candidate shortlist phải là thí nghiệm riêng, báo recall loss và không âm thầm trộn với full-catalog bảng chính.
7. Báo riêng0-history fallback, common 1/3/5 và short_observed cohort. Không gọi observed2–5 positives trong nguồn là sự thật về mức hoạt động ngoài đời. User có 1 positive không đủ support và target độc lập.
8. Báo số users/candidates/query bị loại, out-of-catalog support/query và filtering bias. Không gọi3game chọn nhưng chỉ2known-support là cohort3; UI thể hiện số game mô hình thực sự dùng.
9. Không coi click, wishlist hoặc giờ chơi là positive cùng nghĩa `recommend=True`. Thay label/weight policy phải là version/ablation mới; online demo events không nhập vào benchmark lịch sử một cách âm thầm.
10. M1/M4/semantic development-test đã xem. Đổi seed hoặc chạy lại không biến chúng thành untouched final test. Nếu cần final test mới, chốt user/data IDs chưa dùng để ra quyết định, loại các phần đã khai thác, khóa protocol/search budget và chỉ mở sau freeze; nếu không có thì công bố development evaluation.
11. Không so trực tiếp score giữa dataset/candidate khác rồi quy kết model cải thiện. DatasetV2 phải rerun toàn bộ models của bảng so sánh trên cùng context; giữ bảngV1 riêng.
12. Giữ kết quả âm và failed runs. Chưa chạy ghi “chưa đo”. Ranking score/weighted component không phải xác suất. Explanation phải xuất phát từ item similarity/support/contribution/fallback/MMR penalty thực tế.
13. Dashboard nghiên cứu đọc metrics có manifest/audit; synthetic fixtures chỉ cho test/load benchmark có nhãn rõ. Mean/std ba split seeds không phải CI hay ba dataset độc lập.
14. Bất kỳ bootstrap/kiểm định nào phải paired trên cùng cases, ghi sampling unit/config và giới hạn conditional theo dataset/training; không làm significance bằng cách coi mọi seed hoặc prediction là độc lập.

## 6. Ưu tiên và các chặng thực hiện

**P0:** tính đúng protocol, artifact integrity, dataset/ETL thực, core auth/user journey, không stale recommendations hoặc mất dữ liệu. **P1:** analysis/ablation, UI/accessibility, đo/tối ưu hiệu năng, CI/backup/rollback và tài liệu. **P2:** mô hình/công nghệ tùy chọn sau khi phần lõi đạt.

Các chặng dưới đây bổ sung kế hoạch gốc: F0–F3 là mở rộng dữ liệu/liên môn sau M4; F4–F6 phục vụ M5; F7 chốt M6. Không đánh dấu lại M4 là chưa làm hoặc xóa lịch sử M0–M4.

| Chặng | Công việc thực hiện | Điều kiện nghiệm thu |
|---|---|---|
| F0 — Audit & preflight | Xác minh baseline/source/runtime; đối chiếu16 khía cạnh; đo tài nguyên và đọc mẫu nguồn mở rộng | Gap matrix có evidence, resource report mới, data sample/quality gate, scope/config pilot chốt |
| F1 — Data & PySpark pilot | Môi trường Spark riêng; ETL từ raw đến Parquet, quality checks, parity với implementation tham chiếu | Spark chạy thật, schema/count/ID/label parity đạt trên mẫu; có time/RAM/I/O và restart/resume |
| F2 — Dataset & experiment version | Tạo sample lớn hơn nếu resource gate đạt; chuẩn hóa reader/protocol/run provenance | Namespace mới, manifests/splits/candidates/configs, reproducible pipeline và leakage tests |
| F3 — ML/AI research | Rerun model family trên context mới; ablation, cohort/error analysis, audit | Bảng cùng protocol/candidates, validation freeze, seed/counts/figures thật; giữ cả thất bại |
| F4 — Serving & website UX | Tích hợp run được audit, model/catalog contract, core journey, UI/accessibility/i18n | API/DB/UX đồng bộ, E2E0/1/3/5 và reload/feedback; screenshots/keyboard/mobile đạt |
| F5 — Performance & security | Profile/API load, SQL/index/cache, frontend optimization, auth negative tests | Before/after cùng workload, rawp50/p95/error rate, cache invalidation và isolation tests |
| F6 — Operations & regression | CI, Compose app, health/readiness, logs, migrations, backup/restore/model rollback | Một lệnh gate, isolated restore/rollback drill, fresh-start không dùng state máy gửi |
| F7 — Final delivery | Acceptance16 hàng, report/figures/demo/contributions và gói cuối kì | Bằng chứng truy vết, no-core-mock, người khác chạy theo tài liệu; gaps/unmeasured công bố |

Mỗi lần giao một chặng thì dừng tại ranh giới đó với bàn giao. Nếu không chỉ rõ chặng, lần đầu bắt đầu F0; các lần “tiếp tục” làm phần chưa đạt/chặng kế tiếp theo STATUS. Nếu được giao toàn bộ lộ trình, tiếp tục theo thứ tự dependency cho đến hoàn tất hoặc blocker thật, vẫn cập nhật trạng thái từng chặng.

## 7. F0–F2: dữ liệu mở rộng và Big Data

### 7.1 Audit/preflight trước cài hoặc tải lớn

- Chạy/đọc lại `scripts.resource_preflight`: CPU cores, RAM total/available khi DB và website hoạt động, disk, Python/Java/Spark availability. Script/tài liệu cũ còn nhãn semantic chưa làm phải được cập nhật theo evidence, không sửa outputs lịch sử.
- Đo dung lượng nén/giải nén, schema, tổng rows/users/items, unique keys, join rate, label/type/timestamp quality và completeness metadata trên nguồn thật. Ưu tiên mở rộng nguồn có cùng semantics trước thay nguồn.
- Không lấy raw review text làm item feature vì có nguy cơ chứa query/user evidence. Descriptions chỉ được dùng nếu là catalog metadata có nguồn và audit availability; nguồn cũ không có thì giữ tags/genres và ghi rõ.
- Chốt sample S/M/L, sampling seed, download ceiling, RAM budget, disk/temp budget, timeout và resume policy trước full run. Con số quy mô chọn từ phép đo, không áp đặt phải xử lý hàng triệu reviews trên máy hiện tại.
- Lấy mẫu theo user để giữ lịch sử đầy đủ của users được chọn; không cắt số dòng tùy tiện rồi gọi là lịch sử ít tự nhiên. Giữ sampling seed khác rõ với split/training seeds.
- Nếu tài nguyên không đủ, làm pilot bounded thật và phần website độc lập; ghi gap của large-data stage. Pandas fallback không đủ để nghiệm thu PySpark. Không tự chạy job dễ gây OOM hoặc tải dữ liệu vượt disk.

### 7.2 Pipeline PySpark tối thiểu

- Dùng `.venv-bigdata`/lockfile riêng; kiểm release Spark stable, Python 3.11, Java và filesystem/OS trước pin. Tài liệu Spark hiện hành yêu cầu Python 3.10+ và Java 17+; phải xác minh lại cho release được chọn. Không cài `latest` vô điều kiện. [Apache Spark installation](https://spark.apache.org/docs/latest/api/python/getting_started/install.html).
- Khởi đầu `local[2]` và driver memory theo RAM budget. Không dùng `local[*]` tùy tiện khi backend/DB cũng đang chạy. Nếu Windows gặp native/runtime issue, dùng Docker Linux hoặc WSL đã có sau preflight; không tải `winutils.exe`/binary không rõ nguồn.
- Nếu raw là gzip/literal text khó đọc song song, chuyển streaming thành các chunk JSONL có schema/provenance trước Spark. Không `eval()` raw text. Đo cả conversion time/I/O, không giấu bottleneck single-file gzip.
- Spark phải thực hiện transformations có ý nghĩa: type/schema checks, null/invalid filtering, source-ID join, conflict-aware dedup/grouping, feature/stat aggregation và ghi Parquet. Không chỉ bọc kết quả Pandas trong Spark DataFrame.
- Duy trì chính sách label/dedup/join của dataset đã chốt. Tránh `dropDuplicates` chọn row ngẫu nhiên khi nhãn/metadata mâu thuẫn; quy tắc giải quyết phải deterministic và có counts.
- Dùng native DataFrame/SQL operations khi có thể, tránh Python UDF cho thao tác SQL sẵn có. Không `.collect()`/`.toPandas()` toàn raw; bounded sample hoặc compact output cho ML phải có gate.
- Chọn partition theo volume/skew và workload, tránh nhiều tiny files hoặc high-cardinality user partition directories. Persist chỉ phần tái sử dụng, unpersist sau job; ghi physical plan/stage evidence và lý do broadcast nếu dùng.
- Mỗi stage có input/output hashes, schema version, row count, retention reasons, seed/config, Spark/Java/Python versions và trạng thái completed/failed. Output mới ghi vào temporary namespace rồi publish hoàn chỉnh, không overwrite raw/run cũ.

### 7.3 Parity và scale benchmark

- So sánh Pandas/implementation tham chiếu và Spark trên đúng cùng input sample: keys, positives, conflicts, cleaned pairs, join results, tags chuẩn hóa và cohort counts. Có fixture đối nghịch lẫn sample thật; mismatch là lỗi cần điều tra trước train.
- So sánh wall time, input/output bytes, rows/second và memory scope trên các size khả thi; cùng semantics/máy/cache policy. Báo warm-up/JVM overhead. Spark có thể chậm hơn trên sample nhỏ; giữ kết quả này.
- Ghi riêng Python RSS và JVM/driver/executor memory hoặc process-tree scope; không gọi Python-only RAM là peak memory của toàn Spark. RSS cộng có thể double-count shared pages, phải ghi giới hạn.
- DatasetV2 và stage outputs không thay thế V1. Tạo reader/adapter để compact interactions/features vào NumPy/SciPy theo budget; không nhét toàn bộ raw vào PostgreSQL giao dịch.
- Nếu có V2, chốt manifest/protocol/config và rerun Popular, Content, ItemCF, BPR, fixed/adaptive hybrid, MMR và semantic family trong bảng chính. Model không chạy được do resource phải có lý do; không dùng metricsV1 để điền ôV2.

## 8. F3: nâng cấp Machine Learning và AI có kiểm chứng

- Audit code/fixtures BPR objective, gradient/update convention, negative sampling, regularization, support-only fold-in và item-factor immutability. Kế thừa implementation đã chạy; không viết lại chỉ để đổi tên công nghệ.
- Nghiên cứu câu hỏi: chất lượng thay đổi theo1/3/5 thế nào; hybrid/semantic đóng góp gì; scale/selection bias ảnh hưởng ra sao; diversity, popularity và cost tradeoff có thực tế không.
- Trên dataset/version mới, lưu full configs, trials, selection lock, candidates/cases, metrics và run hashes; tuning budget cố định trước test. Với cùng sampleV1, không retune để “sửa” kết quả đã xem; extension chỉ được kết luận là development exploration.
- Ablation tối thiểu: Popular/Content/ItemCF/BPR; fixed vs adaptive hybrid; base vs MMR; TF-IDF vs semantic; pure semantic vs semantic+BPR. Giữ endpoint weights0/1, lambda 1 và kết quả branch bị validation loại.
- Nếu dùng descriptions ở V2, tạo information ablation: TF-IDF và semantic phải nhận cùng trường text để so representation; tags-only và tags+description ghi thành các feature conditions khác nhau, cùng cases/catalog.
- Với AI/NLP, lưu tokenization/truncation/pooling/normalization, encoder revision/license/hash và language limitation. Nearest-neighbor examples phải đọc vector thật. Không gọi pretrained English encoder là đã kiểm tốt tiếng Việt nếu chưa đánh giá.
- Explanations hybrid cho biết trọng số và contribution thật; explanation semantic có metadata/support/neighbor similarity có thể kiểm, không suy ra keyword importance mà model chưa tính. MMR chỉ nói có penalty diversity khi lambda<1 và có tác động thật.
- Không đổi default website chỉ vì tên “AI” hoặc một seed thắng. Quyết định default phải dựa trên validation đã chốt, compatibility và product constraints; lưu lý do. Giữ Popular fallback và model chưa vượt baseline vẫn trình diễn được với giới hạn.
- Bảng chính có Recall@10/NDCG@10, users/query/candidates, coverage, ILD trong cùng similarity space, mean train-popularity, seed mean/std và support availability. Fit time, offline inference, API latency và RAM là bảng riêng.
- Tạo ít nhất các hình: history/retention, cohort/bias, Recall/NDCG theo support, quality-diversity-popularity tradeoff, ETL scale, inference/API cost. Hình đọc metrics thật, caption có dataset/protocol/run/seeds; không điền số minh họa vào results.
- Error analysis dùng các cases thật đã đo: popularity bias, thiếu tags, support lệch sở thích, item ít train interactions, out-of-catalog, seed variance và fallback. Không cherry-pick chỉ cases model thắng.
- OptionalP2: ALS/ANN/content representation khác nếu budget và hypothesis rõ. ALS cho new users cần frozen item factors + support-only fold-in/equivalent có tài liệu; không bỏ test users làm mất fairness. ANN cần audited candidate recall. Không thêm model thứ 10 chỉ để tăng số lượng.

## 9. F4: serving, API và database khi thêm dataset/model

- Model loading phải kiểm schema/artifact hash/audit/registry/catalog mapping; run failed/unaudited không trở thành active. API trả dataset/protocol/model version cần thiết để truy vết.
- Hiện M4/semantic demo yêu cầu catalog khớp M1. Khi thêm V2, chọn một serving context/catalog tương thích và kiểm model family trong context đó. Không ép artifactV2 vào adapterV1 hoặc so hai ranking khác candidate như cùng thí nghiệm.
- Nếu V1/V2 cùng tồn tại trong app, namespace dataset/model rõ, chỉ cho chọn các models tương thích; hiển thị unavailable reason cho context không hợp lệ. Không âm thầm đổi run/candidate khi người dùng đổi model.
- Giữ `source_id`→DB game mapping và tài khoản/preferences/wishlist. Extend catalog bằng migration/seed idempotent; không truncate tables để import dataset mới. Xử lý sở thích ngoài catalog có count/fallback minh bạch.
- Historical research user IDs và tài khoản app thuộc hai namespace khác nhau. Không hiển thị/export raw historical identities trong UI/handoff; replay data/cases giữ local được bảo vệ, bản chia sẻ dùng aggregate hoặc IDs pseudonymized có policy. Kiểm lại packaging allowlist khi thêm case/prediction outputs vào experiments.
- Tách routes/services/ML adapter khi cần cho contract tests và profiling; không đổi toàn bộ cấu trúc nếu không có lợi ích rõ. API pagination bounded, query validation, transaction atomic và idempotent feedback.
- Auth suy user từ session; admin quyền kiểm server-side. Mọi sở thích/hidden/wishlist phải gắn đúng user, không nhận userID tùy ý để truy cập chéo.
- Cache chỉ thêm sau profile. Key bao gồm user/profile version, hidden/tag state, dataset/catalog/model/params vàK; private payload không dùng cache công khai. Mutation/rollback/change model phải invalidate hoặc đổi version đúng; TTL không thay thế correctness.
- Import/activate model có stage/audit/health check trước atomic switch. Lỗi artifact hoặc model incompatibility không làm sập catalog/auth; trả fallback/unavailable đúng contract và log có request/model ID.

## 10. F4: UI/UX cuối kì

### 10.1 Nhận diện và bố cục

- Giữ nhận diện Playnext xanh/kem, ảnh game và cinematic background mà người dùng đã chọn; phát triển phong cách gamer sạch, rõ nội dung. Tạo design tokens và reusable components cho typography, spacing, colors, surfaces, inputs, buttons, cards và statuses.
- Ảnh nền game mờ và glow/animation nhẹ, không đặt text dài trực tiếp lên ảnh hỗn tạp. Foreground đủ opaque/contrast, không nhấp nháy hoặc overlay che tương tác.
- Motion ưu tiên transform/opacity, không animate blur/filter lớn liên tục. Tôn trọng `prefers-reduced-motion`, forced colors; giảm/tắt decorative animation trên mobile hoặc khi trang không visible. Không thêm video background nặng chỉ để trang “gamer”.
- Ảnh card có aspect ratio/kích thước giữ chỗ, lazy load dưới fold, fallback thật khi remote lỗi; ảnh hero/LCP không lazy load một cách gây chậm. Không hứa Steam CDN luôn hoạt động hoặc coi ảnh là ML feature.
- Sidebar desktop/mobile navigation nhất quán; loading/empty/error/success/disabled states có hành động tiếp theo. Error không chỉ có toast biến mất; tránh modal quá nhiều tầng.

### 10.2 Hành trình phải hoàn thiện

- Đăng ký: email, password và confirm password; field-level errors, show/hide password, keyboard/autocomplete; frontend và backend kiểm consistency, không lưu confirm password. Giữ password hashing/session/CSRF semantics.
- Onboarding0/1/3/5: gợi ý cách bắt đầu cho0-history, selected games/tags rõ, search/bỏ chọn/save/draft guard dễ dùng, nói rõ selected vs known-support. Tags do người dùng khai báo, không suy từ query.
- Recommendations: card có artwork/title/tags, explanation phù hợp model, save/My taste/hide phân biệt. Phản hồi cập nhật profile/ranking và loại seen/hidden đúng; refresh/reload giữ trạng thái.
- Cho khám phá thêm bằng model selector/controls dễ hiểu, thông tin limitations và reset rõ ràng. Điều khiển diversity nếu thêm phải thực sự tác động model/params, giới hạn config đã kiểm; không hiển thị slider giả.
- Discover có search/filter/pagination và reset hữu ích; wishlist/preference edits có undo/retry phù hợp. Không yêu cầu đăng nhập admin chỉ để người dùng hiểu “vì sao gợi ý”.
- Research dashboard dành đúng role: chọn dataset/protocol/run/seed/support/model, counts/metrics/charts thật, loading/error/no-run, distinction giữa offline quality và performance. Demo UI không đưa jargon implementation vào core user journey khi không giúp ra quyết định.
- VI/EN bằng `t()`/`en.json` cho text/aria/API notices; giữ tên game/tags nguồn. Đổi language không mất draft/profile hoặc đổi model/data; reload giữ locale. Encoder ngôn ngữ khác UI locale phải được giải thích đúng.

### 10.3 Accessibility và usability

- Mục tiêu các luồng lõi theo WCAG2.2AA: contrast, focus visibility, semantic labels/headings, keyboard, error associations và screen-reader status. Focus trap/restore cho modal; không keyboard trap. [WCAG2.2](https://www.w3.org/TR/WCAG22/).
- Touch controls khoảng 44px là mục tiêu thiết kế; kiểm riêng yêu cầu target-size/spacing của WCAG, không suy AA chỉ từ kích thước này. Không dùng màu làm tín hiệu duy nhất.
- Kiểm320/390/768/1440 px,200% zoom, text dài VI/EN, tên game rất dài, ảnh lỗi, loading/slow network và tab navigation. Không overflow ngang ở luồng lõi.
- Chạy accessibility automation nếu có, kèm keyboard/manual checks thực tế. Usability với người thật nếu thực hiện được thì ghi tasks/sample/time/observations;2 thành viên tự review không đại diện user study lớn.

## 11. F5: đo và nâng cấp performance

### 11.1 Đo trước khi tối ưu

- Ghi máy/OS/CPU/RAM, runtime versions, dataset/catalog/model, server workers/threads, payload,K, auth/session, cache state, concurrency, duration, warm-up và raw samples. Đo từng model và0/1/3/5 support; dùng training-independent demo accounts để tránh đụng lịch sử đánh giá.
- Tách offline ETL/train/encode/inference, model startup, DB query, API end-to-end và browser rendering. Không dùng ms từ NumPy benchmark để công bố latency HTTP.
- Load test các mức 1/5/10 clients khả thi, có repeated runs, success/error counts, p50/p95, throughput và peak-memory scope. Báo failures/timeouts đầy đủ, không loại để đẹp p95. Chỉ benchmark app test/local, không tấn công dịch vụ bên ngoài.
- Mục tiêu ban đầu từ kế hoạch: warm recommendation API p95 < 1 second với 10 clients trên máy mục tiêu. Cache hit/miss và cold start báo riêng. Đây là mục tiêu chưa đo, không đảm bảo đã đạt; nếu không đạt ghi bottleneck và quyết định điều chỉnh.
- Browser đo LCP/CLS bằng lab traces và interaction latency bằng scenario có tương tác. Dùng Lighthouse như tín hiệu lab; TBT không phải INP. Mục tiêu UX tham chiếu LCP ≤ 2.5s, INP ≤ 200ms, CLS ≤ 0.1; công bố field percentile75 chỉ khi có field data thật. [Web Vitals](https://web.dev/articles/vitals).

### 11.2 Tối ưu theo bottleneck

- Backend: preload models một lần, không reload/encode toàn catalog mỗi request; bound profile/fold-in cost và cache; đo CPU-bound concurrency, tránh block event loop nếu đã chứng minh. Không tăng workers tùy tiện gây nhân RAM.
- SQL: ghi query count/EXPLAIN cho catalog/filter/prefs/wishlist/feedback; sửa N+1, chỉ lấy fields cần, thêm index theo workload và migration, pagination bounded. Không tạo indexes vô tội vạ.
- ML: sparse operations/vectorized score, deterministic partial topK nếu cần; regression topK/tie-break/exclusions sau tối ưu. Candidate pruning/quantization phải có accuracy/cost ablation và namespace riêng khi thay ranking.
- Frontend: request dedup/debounce/abort, xử lý stale responses, memoization theo React profiler, code split dashboard nặng, lazy images hợp lý, giảm CSS blur/motion/reflows. Skeleton có kích thước tương ứng để giảm layout shift.
- Lazy-load image/chunk không được làm mất accessibility hoặc gây flicker khi đổi locale. Logout phải clear user-specific client state/cache; không flash dữ liệu user trước ở login sau.
- So sánh before/after cùng workload/máy/data và cache policy. Lưu regression budget đã chốt trước khi claim cải thiện; nếu máy khác hoặc context khác thì không báo phần trăm tăng tốc trực tiếp.

## 12. F5–F6: bảo mật, kiểm thử và vận hành

### Bảo mật và database

- Giữ Argon2/session revocation/CSRF/Origin checks. Cookie HttpOnly/SameSite/Secure và CORS theo đúng local/HTTPSdeployment, không wildcard credentialed origins. Admin/record ownership kiểm tại backend.
- Thêm login throttling bounded theo tài khoản và IP/context phù hợp, không lockout vĩnh viễn gây DoS;429/Retry-After và test clock deterministic. In-memory limiter phải ghi giới hạn single-process, multiworker cần thiết kế nhất quán. [OWASP Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html).
- Test anonymous/admin denial, userA không đọc/sửa userB, CSRF thiếu/sai, revoked/expired session, duplicate email normalization, bad input, double-submit/idempotency, signup confirmation và cache isolation sau logout.
- Không log passwords, cookies, CSRF/session tokens, full raw reviews hoặc PII không cần thiết. Request ID/timing/model/dataset/fallback có structured fields; benchmark credentials ở config local bị ignore.
- Migration upgrade/check và rollback khi hỗ trợ chạy trên DB/schema thử. Backup restore vào DB/volume thử riêng, kiểm counts/FKs/app health trước; không restore đè DB đang dùng hoặc xóa Docker volumes.

### Kiểm thử và CI

- Data/ML fixtures có đáp án biết trước: label conflicts, join/type/null, split/eligibility/support-query, query independence, fold-in fixed items, ranking ties/exclusions/NaN, metric equations, Spark parity và artifact integrity.
- API integration dùng schema PostgreSQL riêng và cleanup, không drop public schema. Contract tests cho versioned model selection, profile/cache invalidation, migrations và error/fallback.
- E2E browser tự động: signup/login → onboarding0/1/3/5 → recommendations → like/hide/save → refresh/edit preferences → change model/VI-EN → logout/login user khác; admin dashboard access kiểm riêng.
- E2E có network slow/failure/retry, stale request response, mobile/keyboard/modal focus/reduced-motion. Screenshots và console/network errors lưu cùng test run. Fixture research nhỏ phải synthetic-labeled; dashboard production đọc runs thật.
- Tạo CI phù hợp: core ML/data unit tests, frontend build/i18n, isolated Postgres integration và một E2E smoke. Spark smoke có job/environment riêng nếu quá nặng; không tải toàn data/encoder ở mọi PR. Heavy offline research là manual/release gate, không giả là đã chạy CI.
- Có script tổng hợp gates và output machine-readable với exit codes; không chỉ badge. Chạy checks một lần phù hợp thay đổi, chỉ lặp khi sửa hoặc có vấn đề chưa giải quyết.

### Vận hành

- Compose/package có cách chạy app và DB với env placeholders, lock/pinned image, health/readiness và persistent volumes; full app container build chỉ thêm khi cần phục vụ fresh setup.
- `/health` và readiness phân biệt sống/DB/model khả dụng. Không lộ secrets hoặc paths nhạy cảm trong public response.
- Model activation/rollback drill: version auditedA →B →A, catalog/profile compatibility và response version đúng; cache cũ không còn sau switch. Nếu rollback cần metadata context thì atomic switch cả context, không xóa preferences.
- Fresh setup trên folder/env mới và nếu có thể máy đồng đội: tải data theo manifest, rebuild/audit artifacts, migrate/seed, start và E2E. Phân biệt same-machine fresh venv với clean-machine acceptance.
- Handoff dùng allowlist + SHA256/manifest; không private env/raw reviews/models/DB/dependencies. Data/model lớn dùng script tái tạo/tải nguồn đã pin. Evidence research nhỏ có thể đi cùng nếu không chứa user IDs/PII nhạy cảm.

## 13. Tài liệu và artifact cần bàn giao

Các đường dẫn mới dưới đây là **đề xuất phải tạo khi thực hiện**, chưa phải files đã có. Có thể đổi tên nhất quán theo repo, không đổi artifacts cũ:

| Artifact | Nội dung phải đọc được và tái lập |
|---|---|
| `docs/final/upgrade-matrix.md` |16 hàng mục 11: baseline giữa kì, hiện trạng verified, thay đổi cuối kì, evidence, gap, owner |
| `docs/research/final-interdisciplinary-map.md` | Bản đồ liên môn và nội dung mỗi thành viên giải thích |
| `docs/research/data-card-v2.md`, protocol/version mới nếu cần | Source/license/schema/labels/cohorts/bias/hash/splits; không overwriteV1 |
| `configs/final/` | Resource/dataset/ETL/ML/tuning/benchmark configs đã version và freeze |
| `experiments/final/<run_id>/` | Manifest/config/trials/selection/cases/metrics/raw benchmark/figures/verification |
| `docs/research/final-results.md` | Bảng1/3/5,0history riêng, negative results, ablation/error analysis/limits |
| `docs/testing/final-qa.md`, `final-performance.md` | Commands/results, screenshots/traces, config/workload, before/after, chưa đo |
| `docs/operations/` | Install/start, backup/restore, model activation/rollback, secret handling |
| `output/reports/final/` | Báo cáo Word/PDF và IEEE LaTeX/PDF tiếng Anh, figures/source/bibliography |
| `docs/final/contributions.md`, demo/slide outline | Phân công, evidence contribution thực, demo script/Q&A theo môn |
| `STATUS.md`, `README.md`, `BAN_GIAO.md`, acceptance | Trạng thái mới, lệnh chạy thật, dependency, chặng kế tiếp và gaps |

Báo cáo cuối kì phải giữ Data Mining/ML/AI/Big Data là nội dung chính: dataset/ETL/EDA/protocol/objectives/fold-in/ablation/results/error/performance; phần cuối mô tả website/UI/backend/demo. Giữ English và định dạng IEEE/Khoa CNTT TDTU theo yêu cầu đã có; xác minh template chính thức nếu chưa được cung cấp, không tự tuyên bố mẫu công khai là mẫu giảng viên. Giữ báo cáo giữa kì nguyên và tạo final outputs riêng. Mỗi figure/table liên kết run/metrics thật và caption đủ bối cảnh.

## 14. Phân công cho nhóm hai người

Nhóm 6, lớp 23K50201: **523K0006 — Nguyễn Bá Hùng**, **523K0014 — Nguyễn Bảo Long**. Môn đã cung cấp: *Khai thác dữ liệu và Khai phá tri thức*; giảng viên *Hoàng Anh*.

- Hùng chủ trì data card/ETL/PySpark, ML/AI objectives, training/validation/ablation và các phần báo cáo dữ liệu/thuật toán. Cần hiểu và giải thích preprocessing, BPR, fold-in, semantic, Spark plan và parity.
- Long chủ trì serving/API/database, UI/UX/i18n, performance/security/E2E/CI/operations và các phần báo cáo hệ thống/đánh giá vận hành. Cần hiểu và giải thích contract/cache, query plans, request measurements, accessibility và rollback.
- Cả hai cùng chốt protocol, kiểm metrics/cohort, review phần còn lại, demo/Q&A và kiểm fresh setup. Người khác chạy lại để kiểm chéo; không chia theo cách mỗi người chỉ biết một nửa hệ thống.
- Đây là trách nhiệm đề xuất để thực hiện tiếp, không phải lịch sử đóng góp đã xác nhận. Ghi contribution thực bằng file/commit/run/test/review; không tự chia 50/50 hoặc gắn người làm vào công việc agent đã làm nếu chưa xác nhận.

## 15. Definition of Done và bàn giao từng lượt

Một chặng chỉ done khi có implementation chạy thật và evidence tương ứng. Một hàng trong ma trận được phân loại `verified / partial / planned / deferred / blocked`; mọi deferred phải có lý do, tác động và phần thay thế. Core P0 chưa đạt không được đánh dấu hoàn thành toàn dự án.

Template16 khía cạnh để agent audit, chưa đánh dấu hoàn thành:

| Khía cạnh theo mục 11 | Chặng chính | Bằng chứng cuối kì cần kiểm |
|---|---|---|
| Dữ liệu | F0–F2 | Source/hash/schema, quality/parity, scale gate, dataset lineage |
| EDA | F2–F3 | Cohort/retention/bias charts từ dữ liệu thật |
| Thuật toán | F3 | BPR/hybrid/MMR/semantic configs, audit, cùng candidate set |
| Nghiên cứu | F3/F7 | Locked validation, ablation, seeds/counts, negative/error analysis |
| Onboarding | F4 |0/1/3/5, tags do user khai báo, draft/save/edit/known-support |
| Giao diện | F4 | VI/EN, mobile/keyboard/focus/contrast/loading/error/motion |
| Cá nhân hóa | F4–F5 | Like/hide cập nhật ranking, wishlist riêng, stale/cache regression |
| Giải thích | F3–F4 | Model components/support/fallback/MMR đúng score thật |
| Backend | F4–F5 | Contracts/version/context, pagination/profiling, invalidation |
| Database | F5–F6 | Constraints/index/query plan, migration và isolated restore |
| Bảo mật | F5–F6 | Session/CSRF/CORS, throttling, ownership/admin negative tests |
| Kiểm thử | F6 | Data/ML/API/integration/E2E và ranking/data regressions |
| Hiệu năng | F5 | Raw workload/p50/p95/error/throughput, browser traces, before/after |
| Vận hành | F6 | CI/local gate, fresh start, health/readiness, rollback |
| Quan sát | F5–F6 | Request/dataset/model IDs, timing/fallback, không secrets |
| Tài liệu | F7 | README/reproduce/cards, English reports, contribution/demo/fresh install |

Bàn giao cuối mỗi lượt gồm:

1. Chặng/scope đã làm và các file chính; thay đổi nào tác động data/protocol/serving.
2. Commands đã chạy, cấu hình môi trường và kết quả thực, link evidence; tests/traces nào chưa chạy.
3. Acceptance đạt/chưa đạt, model tốt hơn hay không theo số liệu, P0 gaps còn lại.
4. Hạn chế tài nguyên, evaluation/UX/security/performance chưa đo, failed/negative runs giữ lại.
5. STATUS/README/BAN_GIAO/acceptance cập nhật, next step cụ thể và dependency đủ để agent khác tiếp quản.

F7 chỉ đạt khi research/data/model provenance có thể replay, website core không mock,16 hàng mục 11 được đối chiếu, security/data isolation đúng, performance đã đo hoặc gap được công bố, backup/rollback/install drills có kết quả và báo cáo khớp metrics. Không coi UI đẹp, Spark installed hoặc số tests tăng là tỷ lệ hoàn thành toàn đồ án.

## 16. Bắt đầu công việc ngay

Nếu chưa có F0 evidence, bắt đầu **F0** trong project root hiện tại. Kiểm môi trường và các lệnh hiện có trước; các lệnh sau có thật trong repo, không phải CLI cho pipeline mới:

```powershell
.venv\Scripts\python.exe -m scripts.resource_preflight
.venv\Scripts\python.exe -m scripts.check_m2
node scripts/check_i18n.cjs
.venv-semantic\Scripts\python.exe -m pip check
```

`check_m2` cần PostgreSQL sẵn sàng và frontend dependencies đã cài. Kiểm container/volume hiện tại trước start; không reset DB. Kiểm server phục vụ đúng source mới khi browser QA; không suy từ việc port8000 trả200 hoặc kill toàn bộ Python processes.

Tạo16-hàng gap matrix, đọc một sample nguồn thật cho scale stage, ghi resource/data report và chốt scope pilot F1. Sửa bugs cốt lõi tìm được trong F0 và kiểm phù hợp; không retune model hoặc download lớn khi chưa qua gate. Đừng chỉ bổ sung kế hoạch.

Nếu STATUS đã có F0 được nghiệm thu, tiếp tục chặng chưa đạt/tiếp theo; đối chiếu evidence trước khi bỏ qua. Những CLI/config mới cho Spark/final experiments phải được triển khai và chạy thật rồi mới đưa vào README như lệnh khả dụng.

---

## Prompt khởi động ngắn để gửi agent

```text
Làm việc trong thư mục cuoi-ki, đọc AGENTS.md, BAN_GIAO.md, STATUS.md,
DECISIONS.md, FINAL_WORKSPACE.md, KE_HOACH_GOI_Y_GAME.md và
PROMPT_NANG_CAP_CUOI_KI.md. Thực hiện chặng chưa đạt theo prompt mới;
nếu chưa có F0 evidence thì làm F0 đến nghiệm thu, gồm kiểm runtime,
resource preflight, đọc sample dữ liệu thật và gap matrix16 khía cạnh.
Không chỉ lập kế hoạch, không làm lại BPR/semantic đã được audit, không
sửa bản giữa kì/cha, không giả kết quả. Giữ research contract và artifacts;
triển khai theo dependency, chạy kiểm chứng, cập nhật STATUS và bàn giao.
```

## Prompt tiếp tục / audit cuối kì

```text
Đọc STATUS.md và PROMPT_NANG_CAP_CUOI_KI.md trong project root cuối kì.
Đối chiếu chặng đang làm và ma trận mục 11 của kế hoạch với evidence mới.
Hoàn tất acceptance còn thiếu; nếu chặng đã đạt thì triển khai chặng tiếp.
Giữ V1/M4/semantic bất biến, data mới namespace riêng, cùng cases/candidates
khi so model và không dùng query/test cho quyết định. Báo số đã đo/chưa đo,
negative results và gap P0/P1/P2. Thực hiện code/test và cập nhật bàn giao;
không tuyên bố toàn M5/M6 hoàn thành chỉ vì có files hoặc giao diện mới.
```

Tài liệu kỹ thuật sơ cấp được kiểm khi soạn prompt: Apache Spark installation, scikit-learn common pitfalls, OWASP Authentication, W3C WCAG2.2 và web.dev Web Vitals (các link đặt cạnh yêu cầu liên quan). Agent triển khai phải kiểm lại docs của phiên bản được pin; không tự nâng phiên bản theo trang `latest`.
