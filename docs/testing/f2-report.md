## F2 đã chạy/nghiệm thu — 21/10/2026

Đọc [report mới](f2-context-20261021.md), STATUS đầu và `output/final/f2/20261021-context/verification.json`. Primary/replay mới completed/audited,37payloadhashes exact;25.485users/2.869items/47.492pairs, traincatalog2.434/2.443/2.483.11F2/98fulltests PASS, runtime/publicDB/oldfiles giữ. Không F3modelmetrics/activation hoặc freshSpark. Bước tiếp F3 freezeconfig trướcfit/tune/evaluate. Các mục NOTRUN dưới là lịch sử; old preparation/failedruns giữ nguyên.

---

## Cập nhật kiểm chứng UI — 12/10/2026

Lượt cải thiện UI đã chạy scripts.check_m2 với output mới: 65 tests PASS, gồm 11 fixture tests F2. Các ghi chú “tests chưa chạy” ngày05/10 bên dưới là lịch sử trước lần regression này. **F2-L worker/context/dataset/replay/figures/acceptance vẫn NOT RUN**; không có lệnh build F2 thật hoặc model rerun nào trong scope UI. Giữ quyết định người dùng bàn giao F2 chưa chạy. Xem [report UI](ui-refresh-20261012.md) và output/final/ui-20261012/runtime.json.

# F2 — bàn giao phần chuẩn bị, CHƯA CHẠY, 05/10/2026

**F2 chưa nghiệm thu.** Đã soạn plan, compact reader/sparse adapter, context builder, independent audit, candidate fingerprints, tests, plot/report và acceptance CLI. Chỉ cú pháp AST và hashes được kiểm. Hai lượt tạo context bị RAM gate chặn trước khi worker khởi chạy; không có dataset/splits/candidates/CSR mới được publish. Người dùng chọn giữ ứng dụng hiện tại và bàn giao F2 chưa chạy, nên không tiếp tục launch hoặc chạy tests/regression.

Evidence thật: [preparation check](../../output/final/f2/20261004-context/preparation-check.json), [frozen plan](../../output/final/f2/20261004-context/frozen-plan.json), [resources](../../output/final/f2/20261004-context/resources-before.json), [runtime sau khôi phục DB](../../output/final/f2/20261004-context/runtime-before.json), manifests ở `experiments/final/f2-l-20261004-a/` và `f2-l-20261004-b/`. Tên evidence directory/run là nhãn; timestamps thực UTC nằm trong JSON.

## Những gì đã kiểm

| Kiểm tra | Trạng thái / bằng chứng |
|---|---|
| F1 scale acceptance read-only trước F2 | PASS:54 tests là evidence F1 cũ; M/L/restart/schemas/resources/parity đã nghiệm thu trước lượt này |
| Raw/model/F1 evidence hashes | PASS:1.059 unique files từ acceptance manifests S và scale không đổi, gồm196 historical protected files |
| Plan F2 frozen | PASS hash: `c2885ac0e8420b6fc4752143e0fbe9898c44d3a5ada9f1db6eedc3775547afe5` |
| Source/test syntax | PASS AST parse7 files; không import, không chạy code/tests |
| Runtime DB/API ban đầu | HTTP500, DB cuối kì exited(0) |
| Runtime khôi phục | `docker compose up -d --wait db`, đúng container/volume cũ; API health/catalog/static/PID/cwd/venv/model probe PASS |
| Dataset/context worker | NOT RUN: hai lượt gate-blocked, không subprocess build hoặc output publish |
| Unit/leakage tests, CSR roundtrip | NOT RUN |
| Deterministic replay, candidate/retention audit thực | NOT RUN |
| Figures, full regression, F2 acceptance | NOT RUN |
| F3 models/tuning/metrics/activation | NOT RUN |

Runtime sau phục hồi: API PID8592/8000 đúng cuoi-ki; DB schema49656c99f9e2, PostgreSQL17.5,4 users/2.235 games/7 model versions/7 experiment runs; M1/M4/semantic run IDs giống F1. Không seed/reset/đổi accounts/default models, không browser QA mới. Probe ban đầu lỗi được ghi tại `runtime-initial-failure.json`, không gọi nó là PASS.

## Gate và quyết định dừng

| Run | RAM gate 3 mẫu (GiB) | Kết quả |
|---|---|---|
| f2-l-20261004-a | 0,906 / 0,900 / 0,901 | failed run manifest, gate-blocked; worker chưa launch |
| f2-l-20261004-b | 0,820 / 0,828 / 0,861 | failed run manifest, gate-blocked; worker chưa launch |

Preflight ban đầu RAMmin2,478GiB, nhưng số đo thay đổi trước launch. F2 compact Python cần available≥2GiB, process-tree RSS≤0,5GiB, host floor1,25GiB, diskfree≥8GiB, output/temp≤1GiB, timeout180s. Đây là ngân sách **F2 compact Python mới**, không hạ Spark launch gate4GiB của F1. Diskfree56,83GiB đủ, RAM không đủ.

Khảo sát read-only cho thấy ứng dụng tương tác khác đang dùng vàiGiB; Docker VM working set khoảng544MiB, cache≈342MiB và Dirty0, không có clean-cache surplus lớn để giải quyết thiếu RAM. Không kill ứng dụng, không stop DB hoặc purge cache. Retry b tối ưu launcher lazy-import SciPy sau worker gate, giữ nguyên plan/budgets; gate vẫn chặn. Sau lựa chọn của người dùng, không thử run thứ ba.

## Code đã chuẩn bị — hành vi CHƯA kiểm chứng

- `ml/final_context.py`: kiểm pins/Parquet hashes và compact byte/row/type/ID limits; giữ full F1 user inventory/histories. Train-only loader yêu cầu accepted dataset manifest hash, trả CSR/metadata/counts/train histories mà không trả held-out cases. Evaluation reader tách validation/test. Features chỉ tags/genres, bỏ title khỏi training metadata.
- `scripts/build_f2.py`: dự kiến dựng context v1 cho seeds42/43/44; catalog có positive train + metadata, train-user rows sorted/empty rows retained. Persist splits, cases, catalogs, train corpus/counts/CSR, zero-history contract và candidates descriptors. Không fit TF-IDF/BPR/encoder hay chọn hyperparameter.
- `scripts/audit_f2.py`: dự kiến dựng lại split/support/query độc lập, đối chiếu train CSR/counts/metadata/candidate fingerprints và retention. Không gọi `make_cases` của builder để tự xác nhận kết quả.
- `scripts/run_f2.py`: measured worker → independent audit → atomic publish; gate/failure giữ manifest và namespace, không append `.incomplete`, không sửa pointers. Replay dự kiến đòi tất cả payload hashes giống nhau.
- `scripts/report_f2.py`: dự kiến vẽ history/retention/train metadata/short-observed từ số đo thật; chưa có chart được sinh.
- `scripts/verify_f2.py`: dự kiến kiểm predecessor hashes, published datasets/replay/runtime/tests/resources rồi freeze evidence. Hiện không đủ đầu vào để nghiệm thu; **không chạy `--record` bây giờ**.
- `tests/test_f2.py`:11 cases được soạn (gồm parametrized faults): perturb held-out không đổi train corpus/CSR; nested support/query; withheld support pool vẫn là candidates; zero-positive train rows; numeric label/duplicate/date/unknown/forbidden feature/budget/path traversal; loader manifest/tamper boundary. **Chưa chạy**, không cộng vào54 tests F1.

## Context được chốt về thiết kế

Plan `configs/final/f2-l.json`, dataset ID `ucsd-steam-v1-full-f2-20261004`, protocol v1 unchanged, purpose development evaluation. Source là `f1-l-20261004-a` đã accepted:25.485 users/2.869 items/47.492 joined positive pairs. Các counts này thuộc F1 toàn nguồn, **không phải counts train/test F2**. [Data card draft](../research/data-card-final.md) phân biệt hai mốc.

F1 `spark_f1.py` canonical export đọc từ persisted Parquet, được F1 readback/schema/parity/hash nghiệm thu. F2 bridge đọc export đã pin, byte cap32MiB, row cap100k/table; không chạy Spark/PyArrow mới hoặc whole-raw collect. CSR tạo từ train interactions để F3 tái dùng NumPy/SciPy hiện có. Chưa đo RAM/time thực của bridge/CSR.

User split70/15/15 theo seed; train-only catalog/counts/feature corpus, không đưa held-out positives vào training. Common cohort kiểm toàn5-item support pool, query chung, support1/3/5 prefixes; chưa cung cấp support-pool items ở k1/3 không trở thành query nhưng vẫn có trong candidates. Full catalog chỉ trừ support thực sự cung cấp; lexicographic source_id tie-break. Candidate descriptors lưu count/excluded/SHA ordered IDs thay vì materialize Cartesian user×catalog. Mọi family F3 phải dùng cùng cases/catalog/candidates của mỗi seed.

Short-observed2–5 positives báo riêng, support5 không khả dụng; user0 và user1 retained trong inventory nhưng không tạo ranking target giả. Zero-history fallback tách riêng, không tags suy từ query. Dates thiếu năm giữ null; random holdout không forecasting. Full historical source/users đã khảo sát nên không gọi splits mới là untouched final test. Train catalog size/retention/support-query out-of-catalog theo từng seed **chưa đo**.

## Tiếp quản khi người dùng cho chạy lại và RAM đủ

Các lệnh dưới là **hướng dẫn dự kiến cho code chưa nghiệm thu**, không phải quy trình đã chạy thành công. Chạy từ project root cuoi-ki. Không dùng lại failed run IDs; nếu IDs mẫu dưới đã tồn tại thì đổi nhất quán trong acceptance-inputs. Đo mới trước khi launch. Không bypass gate hoặc thay hashes để qua lỗi.

```powershell
.venv\Scripts\python.exe -m scripts.resource_preflight --samples 5 --output output/final/f2/20261004-context/resources-resume.json
# Chỉ tiếp tục khi fresh RAM >=2GiB; Spark nếu có vẫn cần >=4GiB.
.venv\Scripts\python.exe -m pytest tests/test_f2.py -q
.venv\Scripts\python.exe -m scripts.run_f2 --run-id f2-l-20261005-a
.venv\Scripts\python.exe -m scripts.run_f2 --run-id f2-l-20261005-replay --replay-of f2-l-20261005-a
.venv\Scripts\python.exe -m scripts.report_f2 --run-id f2-l-20261005-a --output output/final/f2/20261004-context/figures
.venv\Scripts\python.exe -m scripts.check_m2 --output output/final/f2/20261004-context/runtime-final.json
.venv\Scripts\python.exe -m scripts.probe_final_runtime --output output/final/f2/20261004-context/runtime-after.json
```

Sau khi sửa mọi mismatch, kiểm figures thật, cập nhật cards/report/STATUS/README/acceptance bằng counts thực. `acceptance-inputs.json` đã có planned run IDs, giữ hai failed IDs. Chỉ khi mọi gate đạt mới dùng `verify_f2 --run-dir output/final/f2/20261004-context --record`; sau đó verify read-only không `--record`. Nếu source sửa trước build, syntax/source provenance preparation snapshot cũ là lịch sử, lưu verification mới; plan/hash/input bất biến. Không gọi code syntax-only là validated CLI.

F2 chỉ done khi source lineage, train catalog/CSR/splits/cases/candidates thực và replay/leakage/regression acceptance đạt. Sau đó F3 phải freeze search space/config và validation selection trước development-test scoring, rerun Popular/Content/ItemCF/BPR/fixed-adaptive hybrid/MMR/semantic family cùng context. Không dùng metricsV1 điền cho dataset mới. F4–F7/M5/M6/load/CI/restore/rollback/final reports còn mở; không package/push/activate trong bàn giao này.
