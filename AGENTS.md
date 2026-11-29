## F5 stability FAIL and English report handoff — 01/11/2026

Đợt đo31/10đã khóa20navigation:4/20vượt2500ms, đều desktopcachemiss(4024–4036ms), ảnhload207.7–255.6ms. Cachehitdesktop80–88ms; mobile40–48ms. RAMmin4.117GiB/145samples; foregroundwindowmonitor unknown nên không quy chắc nguyênnhân. [QA](docs/testing/f5-stability-20261031.md). Giữoutlier/rawtrace, fullF5cònmở. Tiếp phân tích đúngslowtrace vàwindowstate, không chạy lại đến khiđẹp/không nhảyF6.

BáocáoEnglish8trang và scriptEnglish2người15phút6trang tại `output/reports/final-progress-20261031/`;1669spokenwords,829/840,10slots90s, thời lượngcầnrehearsal. Đãrender/kiểm14trang, giữbảncũ. Đợt31/10đãdọnQA/API/Chrome/schema,publickhôngđổi,DBdừng/volumegiữ; ngày1/11chỉhoànthiệnDOCX/bàngiao,khôngfresh189tests hoặcAPIload.

---

## F5 — Mobile/VI–EN đạt, trace chưa tái hiện LCP chậm (31/10/2026)

[Kiểm chứng](docs/testing/f5-browser-20261031.md), receipt `output/final/f5/20261031-browser/acceptance.json`. Chrome390×844: đổiVI/EN giữ catalog draft, reload giữ locale, title nguồn nguyên; slow/failure fallback và cache-hit đạt, không overflow. 6 trace desktop không thêm rAF: cache-hit LCP112/80/76 ms; cache-miss272/212/208 ms. Không thay source; 189 tests là evidence trước. Không tái hiện outlier3428/4028/4020 ms, giữ nguyên nên F5 còn mở.

QA/API/Chrome/schema dọn; public fingerprint không đổi, DB dừng/volume giữ. Tiếp protocol LCP hữu hạn khóa trước, monitor tài nguyên + trace cùng mẫu và window/occlusion, không chạy suite nặng đồng thời. Không tự gọi fast rerun là đã sửa hoặc nhảy F6.

---

## F5 — Cache ảnh đã triển khai; LCP vẫn mở (31/10/2026)

[Kiểm chứng](docs/testing/f5-artwork-cache-20261031.md). Cache RAM bounded cho ảnh eager qua `/api/artwork/{source_id}`; 600 ms chờ rồi fallback, fetch nền tối đa 4 s; 32 entries/4 pending/512 KiB mỗi ảnh, không đổi model. Gate 28/10 đạt 189 tests/build/i18n; 31/10 desktop browser đã kiểm slow/failure fallback và hit sau tải nền. Không gọi đây là nghiệm thu đầy đủ: mẫu LCP 4020 ms mới và 4028/3428 ms cũ được giữ. rAF diagnostic không tái hiện nhưng có thể ảnh hưởng scheduling.

QA cũ/mới đã dọn, public fingerprint không đổi, DB/API/Chrome đã dừng, volume giữ. Receipt: `output/final/f5/20261031-cache/acceptance.json`; source revision cho prepare/run: `output/final/f5/20261028-cache/source-revision.json`. Tiếp trace thụ động lúc tái hiện chậm và kiểm mobile/VI–EN trên revision này khi RAM đủ; không chạy suite nặng đồng thời Chrome. Không nhảy F6.

---

## F5 — Chẩn đoán LCP hoàn tất, gate độ ổn định còn mở (28/10/2026)

[Kiểm chứng](docs/testing/f5-lcp-diagnosis-20261028.md): 6 mẫu foreground/cold HTTP cache đạt LCP desktop 112–120 ms, mobile 44 ms. Desktop LCP là ảnh Steam; trì hoãn riêng ảnh 3500 ms làm LCP 3628 ms (fault injection riêng, không benchmark). Không tái hiện mẫu cũ 3428 ms; giữ kết quả âm, chưa quy chắc nguyên nhân cũ và chưa nghiệm thu toàn F5. Không sửa app/model; 184 tests và workload ngày 27/10 là evidence trước, không chạy lại lượt này.

QA schema/API/Chrome đã dọn; public fingerprint không đổi; DB dừng, volume giữ. Tiếp theo: thiết kế đường thumbnail nổi bật ổn định hơn (cache/asset cùng origin, fallback), rồi A/B cache miss/hit/upstream failure và giữ mọi mẫu. Không nhảy F6. Evidence mới: `output/final/f5/20261028/acceptance.json`; không ghi đè receipt cũ.

---

## Latest handoff — F5 local measurements, LCP gate open (27/10/2026)

Đọc STATUS/BAN_GIAO và docs/testing/f5-performance-20261027.md, docs/operations/f5-local.md. 184tests/28160HTTPrequests passed, worst10clientp95=247.497ms; actualownedtreeRSS278.059MiB. F5 chưađạt toànbộ vìLCPsample3428ms; next=foreground LCPresource diagnosis, không tự nhảyF6. Limiter đãwire/API/UICLSfix implemented; giữsourceF4snapshot vàexplicit --revision final-source-revision.json. Khôngoverwrite acceptedruns hoặc lấylauncher-onlyRAM/hidden-tabtiming làmkếtquả. QA dọn/DBdừngvolumegiữ, public5users2685gamesunchanged.

---

## Latest handoff: F5 preparation, resource blocked — 24/10/2026

Đọc STATUS/BAN_GIAO đầu và `docs/testing/f5-preparation-20261024.md`. F5 config/prepare/measurement helpers và login limiter candidate có26unitPASS; RAMfinalmin1,255GiB <2GiB nên HTTPload/SQL/browser/securityHTTP NOTRUN. Không bậtDB/API hoặc đổiF4runtime. Limiter chưa wire; runner chưa triển khai. Resume dùng output mới; không gọi prepared_resources_ready là benchmarkcompleted. Trước khi đổi main.py/UI ởF5 hãy snapshot nguồn F4 và ghi supersession; không sửa acceptedF4receipt để khớp code mới. F4 bundle/codepins ML bấtbiến.

---

## Latest handoff: F4 core local — 24/10/2026

Đọc STATUS/BAN_GIAO đầu và `docs/testing/f4-serving-20261024.md`, `docs/operations/f4-serving.md`. F4 đã stage/audit/import/activate/rollback/re-activate local; 142tests/27browserassertions/41020parity. Không quay lại F3 training hoặc ghi đè acceptedrun/stage. Giữ `configs/f4-serving.json` và bundle đồng bộ; pointer bị hỏng chỉ vô hiệu bộ mở rộng. PublicDB2685games/5users, các hàng cũ giữ nguyên. API/QA/DB bật tạm đã dừng/volume giữ. TiếpF5 profile và security theo freshresources; chưa hoàn tất F5–F7/M5/M6.

---

## Latest handoff: F3 offline accepted — 24/10/2026

- Đọc STATUS/BAN_GIAO đầu và `docs/testing/f3-offline-20261024.md`, `docs/research/f3-model-card.md`. Runaccepted `output/final/f3/f3-20261023-b`,114trials/120980rankings/360metrics/126CI/61regressiontests. Các noteF3NOTRUN bên dưới là lịch sử.
- GiữacceptedrunB/failedA/sourceR1/planR1/R2. R2chỉtăngAprioricandidatecap300000 vìtrainpaircandidatesmax270480; khôngđổi grid/protocol/gates. Không tune theo development-test đãxem.
- Recheck `-m scripts.verify_f3 --run output/final/f3/f3-20261023-b` chỉđọc/hashreceipts; khôngoverwrite hoặc gọi đó làfreshrefit. Fullreplay dùngIDmới và `--config configs/final/f3-r2.json`, runnersemanticvenv; freshmonitoring từngworker.
- **Tiếp F4**: versionedservingcontext/catalog tương thíchF2; giữDBaccounts/source_id/preferences/wishlist, stage/audit/healthcheck trướcactivate. Website/pointers hiện giữoldmodels; F3khôngbậtDB/API/UI mới. Không chọn default từtest.
- Associationmean support5 nhỉnhPopular nhưng conditionalCI chưaủnghộ superiority; Popular dẫn1/3, semantic/BPR/hybrids cònkém. KhônggọiF3local làF4–F7/M5/M6/fullsubmission/finaluntouchedtest. CácbáocáoWord/IEEE/slide giữa kì bấtbiến.

---

# Hướng dẫn agent tiếp quản Playnext

Đọc theo thứ tự: `BAN_GIAO.md`, `STATUS.md`, `DECISIONS.md`, `KE_HOACH_GOI_Y_GAME.md`, sau đó code liên quan. Đặc tả gốc là kế hoạch; trạng thái thực tế phải đối chiếu evidence, không coi file tồn tại là đã nghiệm thu.

## Phạm vi và thao tác

- **Đây là project root cuối kì từ04/10/2026.** Mọi command nâng cấp chạy từ thư mục này; không tạo `cuoi-ki` lồng nữa. Đọc `FINAL_WORKSPACE.md` để biết phạm vi bản sao và cấu hình runtime. Không sửa source ở thư mục cha khi làm cuối kì.
- Khi được giao nâng cấp cuối kì, đọc thêm `PROMPT_NANG_CAP_CUOI_KI.md`: F0–F7 bổ sung liên môn và nghiệm thu M5/M6; không thay thế protocol/kế hoạch gốc hoặc làm lại M4/semantic đã kiểm. Phân biệt target/planned với evidence đã chạy.
- Các snapshot/checkout giữa kì ở `../submissions/`, ZIP đã nộp ở `../releases/`; giữ nguyên. Repo GitHub cuối kì là `bahungTDTU/Playnext-final`, nhánh `main`. Repo giữa kì là `bahungTDTU/Data-mining-mid`.
- `.env` và data/artifacts được copy local để tiếp tục nghiên cứu; không được đưa vào ZIP/remote. Venv và npm dependencies được tạo lại theo lockfiles. Compose name `game-recommender`, volume/DB và port15432 dùng tiếp; API8000. Chạy một bản cuối kì tại một thời điểm, không dùng `docker compose down -v`.

- Bản nộp giữa kì đã đóng riêng tại `../submissions/midterm-20260930/project`, ZIP `../releases/Playnext_Midterm_Group6_20260930.zip`; xem README riêng. Giữ bản này đóng băng M0–M3, không đưa tính năng cuối kì vào. Workspace root vẫn là bản phát triển cuối kì. Bản giữa kì có DB Compose riêng/API8001; không nhầm với API8000 của bản phát triển.

- M0–M4 đã hoàn thành với evidence29/09. Semantic embeddings đã hoàn thành với evidence30/09 (docs/research/semantic-model-card.md, experiments/semantic/verification.json). Tiếp theo: mở rộng dữ liệu/PySpark sau preflight; không đồng nghĩa M5/M6 hoàn thành. Đọc docs/research/m4-model-card.md và experiments/m4/report-latest.json; giữ M1/M4 artifacts bất biến.
- Bảo toàn thay đổi người dùng, raw, artifact và run trước. Chưa có Git ở bản bàn giao; không giả định có branch/tag. Không ghi đè snapshot giữa kì.
- Stack: React/TypeScript/Vite; FastAPI/SQLAlchemy/Alembic/PostgreSQL; Python ML offline. Không thêm microservices/dịch vụ trả phí khi không có yêu cầu.
- Windows PowerShell, Python3.11; install bằng lockfiles. Mọi command chạy từ project root, không hard-code đường dẫn máy người gửi.
- Chạy `scripts/check_m2.py` khi DB sẵn sàng; script này kiểm tests/build/Alembic/audit. Browser checks theo `docs/testing/ui-ux-report.md`; kiểm interaction thật và screenshots, không suy từ build.
- Không xuất `.env`, session/password, raw reviews, DB volume trong gói bàn giao. `DONG_GOI_DU_AN.ps1` dùng allowlist và kiểm checksum. Không dùng toàn bộ thư mục để ZIP thủ công.

## Nghiên cứu bắt buộc

- Không query/test vào training, profile, tuning hoặc onboarding. Common catalog và protocol phải giống nhau giữa models; tách0-history và1/3/5-support.
- BPR new-user fold-in chỉ support và cố định item factors. Không train vector test user trước rồi gọi là cold start.
- Validation chọn hyperparameter; lưu trials và config trước development-test. M1 test đã xem, không được gọi lại là final untouched test.
- Không giả metrics, không đòi model phải thắng Popular. Giữ kết quả âm; chưa chạy ghi “chưa đo”. Benchmark local không là latency API hoặc isolated per-model peak RAM.
- Nếu đổi protocol/dataset, ghi bằng chứng lỗi, DECISIONS, ảnh hưởng so sánh và toàn bộ run cần chạy lại.

## Bàn giao mỗi lượt

Cập nhật STATUS, README nếu lệnh chạy đổi, acceptance và báo cáo kiểm chứng: file chính, lệnh/kết quả thật, tiêu chí còn thiếu, giới hạn, bước tiếp theo. Dừng tại scope được giao; không tự nhận toàn đồ án hoàn tất.

- Ngày16/10 người dùng đã yêu cầu **tắt Docker**. Runtime hiện dừng DB15432, volume giữ nguyên. Không tự khởi động lại cho công việc tài liệu. Bộ báo cáo tiến độ mới ở `output/reports/final-progress-20261015/` (chỉnh16/10); không thay báo cáo/slide/script/ZIP giữa kì. Chúng tổng hợp evidence tới15/10, không hoàn tất F2/F3/F7/M5/M6 và không là app/model test mới. Xem QA `docs/testing/progress-reports-20261016.md`.

## F2 accepted21/10/2026 — mới nhất

- F2 completed/audited/replay/accepted ở `output/final/f2/20261021-context`; report `docs/testing/f2-context-20261021.md`. Primary `f2-l-20261021-a`, replay `f2-l-20261021-replay`,37payloadhashes exact. Note F2NOTRUN cũ là lịch sử, không làm lại theo note cũ/không overwrite failedruns.
- Full25.485users/2.869items/47.492pairs, samev1, traincatalog2.434/2.443/2.483. Không modelfit/quality/activation. Loadtrain chỉ acceptedprimarymanifestsha; khôngheldout/queryvào profile/training.
- Tiếp F3 sau freshpreflight/freezeconfig/grid/budget/sourcepins; train-onlyfit/validationselection, lockallseeds trướcdevtest, mọicomparatorcùngcases/candidates. Website giữ models cũ, không mixF2counts với oldmetrics.
- F2 có11focused/98fulltests vàpreservation/runtimechecks, khôngfreshbrowser/Spark. API/DB/Desktop bật tạm đã dừng lại/volume còn. VerifyF2 khôngrecordlại; toànF3–F7/M5/M6 chưa đạt.

## Product/UX21/10/2026 sau audit

- Đọc STATUS đầu, `docs/testing/product-ux-20261021.md` và `design-system/playnext/pages/product-ux.md`; giữ MASTER cũ. Hidden library/restore/undo, wishlist server search/sort và real-metric comparison đã có98tests/111browserchecks local. Không coi slice này là F2/F4/F5/M5/M6 hoàn tất.
- Restore chỉ bỏ HiddenGame hiện tại, không tạo like hoặc rewrite Event; phải giữ account/CSRF/idempotency/profile-version. Không reset preference draft khi restore. Search/sort state không được lẫn account; every TSX được check_i18n scan.
- Vite hiện pin6.4.5 sau advisory launch-editor mới, giữ source-map-js1.2.2 override. Không áp dụng đề xuất React19.2-specific của skill vào React19.1; không thêm chart dependency chỉ để vẽ vài bars.
- Evidence mới `output/product-ux/20261021/verification.json`, screenshots `output/playwright/product-ux-20261021`. Model/config/pointers và accepted artifacts/reports giữ nguyên. QA dọn sạch, DB/Desktop đầu lượt tắt nên đã tắt lại sau test, volume còn. Đây là runtime mới hơn audit bên dưới; không bật lại chỉ để đọc docs.

## Audit21/10/2026 và quy tắc evidence

- Xem STATUS đầu và `docs/testing/project-audit-20261021.md`, `docs/research/theory-algorithm-audit-20261021.md`. 94tests/73browserchecks/replayM1-M4-semantic-course PASS local; không là nghiệm thu F2/F3/M5/M6/final. Không đổi MLcore/protocol/config/servingpointers hoặc frozenreports trong audit.
- `scripts.verify_m1`, `verify_m4`, `verify_semantic`, `check_m1`, `check_m3` mặc định không ghi acceptance. `--record` chỉ cho run/summary mới, khôngoverwrite. Recheck dùng output timestamp ngoài immutable run; `check_m2 --output <new>/runtime.json`, child M1 audit riêng. Không tái tạo acceptedreports chỉ để đổi dòng hướng dẫn.
- Backend đã fix tag-onboarding/all-hidden emptyranking. Frontend có targeted override source-map-js1.2.2; dùng npmci theo lock, không bỏ override khi cài. One Starlette/AnyIO deprecationwarning chưa sửa; compatibilityPASS không là Pythonsecurityscan.
- Runtime cuối audit: QA8002/schema/account đã dọn, public12tables unchanged, DB15432 stopped/volume preserved. Docker Desktop vốn đang chạy trước audit nên được giữ nguyên; đây là trạng thái mới hơn note16/10 bên trên. Không bật DB chỉ để đọc/cập nhật tài liệu.

## Course extension đã kiểm 15/10/2026

- Đọc `docs/research/course-extension-model-card.md` và `docs/testing/course-extension-20261015.md`. Run accepted `course-20261015-b`: EDA/error/ablation/pairedCI, bounded Apriori, K-means trên context M1 bất biến. Đây không phải F2/F3 expanded-data acceptance; classifiers/PCA không tự thành scope phải thêm.
- Giữ `experiments/course/course-20261015-a`, `course-20261015-b` và artifacts tương ứng bất biến. `scripts.verify_course --run-id course-20261015-b` mặc định chỉ đọc; `--record` chỉ ghi run mới chưa accepted, `--output` lưu bằng chứng mới riêng. Không overwrite verification sau enable vì pointer pin cả verification SHA.
- `configs/course-serving.json` bật riêng fixedseed42/cùngcatalog/acceptedhash; không đổi default/M4/semantic pointers. UI chỉ hiển thị metrics thật; rule score không phải probability, cluster không tham gia candidate filtering. Cần namespace/audit mới khi source/model hoặc context đổi. CIconditional theo paireduser trongtừngseed, không gộpseed hoặc gọiSD làCI.
- Regression mới80tests/284i18ncalls/28browserchecks là evidence local15/10; xem output riêng, không ghi đè UI12/10 hoặc snapshot/ZIP giữa kì. QA mới phải dùng schema/output riêng và kiểmpublicDBpreservation. Đónggóicuốikì/F7 vẫn cần kiểmallowlist/tái tạo trênmáy khác; không lấy extension này làm nghiệmthu toàn dựán.

## Khi sửa giao diện song ngữ

Dùng t() và en.json cho text/aria; giữ game titles/tags nguyên nguồn. API message mới cần English mapping. Chạy node scripts/check_i18n.cjs và frontend build; kiểm chuyểnVI/EN không mất draft, reload giữlocale, mobile. Không nhầm locale với thay đổi dữ liệu/model.

Bản giữa kì đã có revision sửa lỗi04/10 tại ../submissions/midterm-20261004/project và ZIP Playnext_Midterm_Group6_20261004_reviewed.zip; ưu tiên bản này khi nộp. Giữ cả bản30/09, không đưa chức năng cuối kì vào hai snapshot.
