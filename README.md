# Playnext · Gợi ý game cho người dùng có ít lịch sử tương tác

**English submission package.** Extract [Final_G6_523K0006_523K0014.zip](releases/English/Final_G6_523K0006_523K0014.zip) and open the [English README](releases/English/README.md). The Report folder contains the PDF, Word document and presentation. The development notes below are separate from the submission.

**Bản nộp cuối kì của nhóm 6.** Mở [hướng dẫn chạy bản đã giải nén](SUBMISSION.md) để khởi động ứng dụng trên cổng 8012 với các mô hình và catalog đi kèm. Demo Discovery ba phút, phân tích nghiệp vụ và số liệu tám hồ sơ lần lượt ở mục 7.3–7.5 của [báo cáo PDF](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf).

**Bản Discovery ngày 13/12/2026.** Khởi động trên PostgreSQL local, nhập lô 151 App ID và thử cập nhật một game cũ theo [hướng dẫn vận hành](docs/operations/discovery.md). [Số liệu trước/sau và demo ba phút](docs/testing/catalog-refresh-20261213.md).


## Khám phá game theo gu · 12/12/2026

Mở **Dành cho bạn** để lọc theo thể loại, chọn thứ tự hoặc thử game ngoài gu. [Khởi động, nhập game Steam và quay lui catalog](docs/operations/discovery.md) · [Quy tắc chọn game](docs/product/discovery-rules.md) · [Nghiệm thu và demo](docs/testing/discovery-20261212.md).

Đồ án cuối kì môn Data Mining tại TDTU. Playnext dùng lịch sử chơi ngắn và metadata game Steam để xếp hạng gợi ý. Ứng dụng gồm frontend React/TypeScript, API FastAPI, PostgreSQL và pipeline học máy offline bằng Python/PySpark.

- [Báo cáo học phần (PDF, 41 trang)](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf) · [Bản Word](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.docx) · [Slide thuyết trình](output/reports/final-20261128/slides/Playnext_Final_Presentation_EN.pptx) · [Kịch bản demo](output/reports/final-20261128/DEMO_EN.md)
- [Kiến trúc và thuật toán](docs/PLAYNEXT_KIEN_THUC_VA_KIEN_TRUC.md) · [Giao thức đánh giá](docs/research/protocol.md) · [Kết quả F3](docs/research/f3-model-card.md)
- [GitHub Actions](https://github.com/bahungTDTU/Playnext-final/actions/workflows/final-regression.yml) chạy từ bản clone với catalog tổng hợp, kiểm thử xếp hạng, build giao diện, migration PostgreSQL và luồng trình duyệt.

Để chạy demo với game Steam thật, cần chuẩn bị dữ liệu và các bộ mô hình đã huấn luyện trên máy. [Runbook local](docs/operations/final-verification.md) mô tả cách khởi động sau khi có các đầu vào đó. Các đường dẫn đến lượt chạy cũ trong nhật ký bên dưới thuộc workspace nghiên cứu của nhóm.

## Báo cáo học phần Data Mining · 28/11/2026

Báo cáo tiếng Anh gồm ví dụ Steam mini, phương pháp, thực nghiệm, kiến trúc và tài liệu tham khảo. Bản cập nhật có bìa chính và phụ bìa tiếng Anh theo Mẫu 1E và 2E của TDTU. [Word](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.docx) · [PDF](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf).

## Báo cáo và slide cuối kì · 28/11/2026

Dùng [bộ tài liệu Data Mining](output/reports/final-20261128/README.md) để trình bày. [Kịch bản 15 phút](output/reports/final-20261128/DEMO_EN.md) ghi thời gian từng slide và demo 90 giây.

## Chạy bản cuối kì local · 10/11/2026

Từ thư mục này, chạy `powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1` sau khi đã cài Python dependencies theo mục Windows bên dưới. Launcher chuẩn bị cả Bộ Gốc và các bundle đang bật trên PostgreSQL mới. Mở `http://127.0.0.1:8000` rồi kiểm `/api/ready?context=legacy` và `/api/ready?context=f3`. [Runbook local](docs/operations/final-verification.md) · [Cẩm nang kiến thức và kiến trúc](docs/PLAYNEXT_KIEN_THUC_VA_KIEN_TRUC.md) · [Nghiệm thu](docs/testing/acceptance.md)

## Kiểm chứng bản cuối kì ngày 09/11/2026

Xem [runbook F6](docs/operations/final-verification.md) để cài từ lockfile, chạy gate trên PostgreSQL tách biệt, thử phục hồi và chạy Chrome smoke. Dùng `/api/ready?context=f3` để kiểm Bộ Mở rộng sau khi khởi động. [Tài liệu trình bày](output/reports/final-20261109/DEMO_EN.md) và [checklist nghiệm thu](docs/testing/acceptance.md) ghi phạm vi kiểm chứng hiện tại.

> Báo cáo cập nhật và kịch bản English hai người khoảng15phút: [thư mục bàn giao](output/reports/final-progress-20261031/README.md). Hoàn thiện01/11/2026, số đo đến31/10; LCP stability4/20FAIL, chưa nghiệmthu toànF5.

> Cập nhật 31/10/2026: ảnh nổi bật dùng cache cùng origin với fallback bounded; [kiểm chứng và giới hạn](docs/testing/f5-artwork-cache-20261031.md). Prepare/run F5 dùng `--revision output/final/f5/20261028-cache/source-revision.json` và output mới. F5 còn mở vì LCP.

## F5 đã đo local — 27/10/2026

184tests PASS;28.160HTTPrequests/0errors, worst10clientp95=247,5ms. Loginthrottle429/Retry-After đã bật; UIgiảmCLS. **LCPcòn1mẫu3,428s vượt2,5s nên F5chưađạt toànbộ.** [Kết quả/giới hạn](docs/testing/f5-performance-20261027.md) · [chạybenchmark, source revision và bảo mật](docs/operations/f5-local.md).

APIQA/schema đãdọn, DBdừngvolumegiữ. Khi mởdemo local, dùng `--no-proxy-headers`; khôngtựtinX-Forwarded-For. Cácnote candidate chưawire/runner chưaimplemented bên dưới làlịchsử.

---

## F5 đang chuẩn bị; chưa đo tải — 24/10/2026

26unit tests PASS; workload đã khóa, API/UI/bộ mô hình F4 giữ nguyên. RAMfinalmin1,255GiB dưới gate2GiB nên chưa bậtDB/API/load. [Chi tiết và phần còn thiếu](docs/testing/f5-preparation-20261024.md).

```powershell
# Dùng tên output mới mỗi lần. Chỉ kiểm hash/tài nguyên, không chạy benchmark.
.venv/Scripts/python.exe -m scripts.prepare_f5 --output output/final/f5/NEW-ATTEMPT.json
# Exit0 = tài nguyên sẵn sàng cho bước triển khai/chạy kế tiếp; exit2 = chưa đủ RAM.
# Unit tests không cần DB; basetemp cũng dùng tên mới.
.venv/Scripts/python.exe -m pytest -q --basetemp=output/final/f5/NEW-TEMP tests/test_login_throttle.py tests/test_f5_preparation.py
```

HTTP/SQL load runner và browser profiler chưa triển khai; login limiter mới là candidate chưa gắn route. Không có số đo p95/API throughput mới và chưa thể nhận F5 đạt.

---

## F4 đã tích hợp — 24/10/2026

Bộ **Mở rộng** đã được đăng ký và kích hoạt local; người dùng chọn trong trang Dành cho bạn. Bộ Gốc vẫn mặc định. [QA và giới hạn](docs/testing/f4-serving-20261024.md) · [lệnh activation/rollback](docs/operations/f4-serving.md). 142tests,27browserassertions,41.020ranking parity PASS; không phải benchmark API/load.

API/DB kiểm thử đã dừng lại; khi muốn chạy ứng dụng từ project root:

```powershell
docker compose up -d db
.venv/Scripts/python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Mở `http://127.0.0.1:8000` (frontend đã build). Local pointer cần bundle tại `output/final/f4/f4-20261024-a/bundle` và registry/catalog tương ứng. Không copy riêng pointer sang máy khác; source ZIP không chứa pointer/bundle và chưa được nghiệm thu cài mới F4. Bước tiếpF5 đo hiệu năng/bảo mật; các đoạn chưaactivate bên dưới là lịch sử.

---

## F3 nghiên cứu offline đã chạy — 24/10/2026

**PASS local:** `f3-20261023-b`,114trials/10models/3seeds,120.980ranking replay,360metrics,126pairedCI;61regressiontests. [QA/giới hạn](docs/testing/f3-offline-20261024.md) · [modelcard](docs/research/f3-model-card.md) · [bảng và hình](output/final/f3/f3-20261023-b/report/report.md).

```powershell
# Read-only integrity/receipts; không train lại hoặc ghi đè acceptedrun.
.venv/Scripts/python.exe -m scripts.verify_f3 --run output/final/f3/f3-20261023-b
# Chỉ khi muốn chạy toàn pipeline mới, thay NEW-ID, luôn chỉ rõ configR2:
# .venv/Scripts/python.exe -m scripts.run_f3 --run-id f3-NEW-ID --config configs/final/f3-r2.json
```

Runner dùng `.venv-semantic` theo lock sẵn có; backend-adapter tests dùng `.venv`. Mỗiworker có freshresourcegate/monitor; không dùng lại runID hoặc overwrite failure. R2 chỉ tăng Apriori enumerationcap sau train-only diagnosis, giữsearchgrid/protocol. `prepare_f3`/planR1 bên dưới là lịch sử chuẩn bị; runnerđã triểnkhai. Associationmean support5 nhỉnhhơnPopular nhưng CI chưa đủ kết luậnvượttrội. Website/pointers/DB vẫn dùng models cũ; bước tiếpF4compatibility/serving, chưaactivate.

---

## F3 chuẩn bị và kiểm điều kiện chạy — 23/10/2026

Đã khóa config/grid/source trong `configs/final/f3.json` và thêm CLI chỉ chuẩn bị:

```powershell
# Mỗi lần dùng output mới; không dùng lại receipt đã tồn tại.
.venv/Scripts/python.exe -m scripts.prepare_f3 --output output/final/f3/20261023/attempt-02
```

CLI kiểm accepted F2/encoder/source hashes và fresh RAM/disk; không train/evaluate. Exit0=prepared, exit2=blocked resources; lỗi input/provenance là thất bại. Lượt23/10 đã kiểm145evidence/37payloads, **53regression tests PASS**, nhưng RAMmin tại gate1,405GiB <2GiB nên **chưa chạy F3**. Training runner chưa triển khai;114trials là ngân sách dự kiến. [Kết quả/giới hạn/bước tiếp](docs/testing/f3-preparation-20261023.md). Website/model hiện tại giữ nguyên.

---

## F2 context dữ liệu mở rộng — ĐẠT, 21/10/2026

Đã build/audit độc lập và replay exact **37 payload files** cho **25.485 users /2.869 games /47.492 positive pairs** từ accepted F1 L. Primary `f2-l-20261021-a`, replay `f2-l-20261021-replay`, dataset ở `data/processed/final/f2/<run_id>`. Protocol v1/config/pins giữ nguyên; ba seed có train catalog2.434/2.443/2.483 và common test sau lọc175/161/174.

11 focusedF2tests và98 fulltests PASS;12.098candidate descriptors/run,36retentionrows/figure thật; resource/runtime/publicDB/preservation đạt. [Report](docs/testing/f2-context-20261021.md) · [Data card](docs/research/data-card-final.md) · [Bản đồ liên môn](docs/research/final-interdisciplinary-map.md) · [Acceptance](output/final/f2/20261021-context/verification.json).

Kiểm lại chỉ đọc: `.venv/Scripts/python.exe -m scripts.verify_f2 --run-dir output/final/f2/20261021-context`. Không `--record` lại hoặc dùng lại run/output đã accepted. API/DB/Docker bật tạm đã tắt lại, volume còn.

**Tiếp theo F3:** fresh preflight → khóa config/grid/budget/pin accepted F2 manifest → train-only fit và validation-only selection → lock mọi seed trước development-test → so sánh/audit cùng context/candidates. Website vẫn dùng models cũ đã kiểm; F2 không có model-quality metrics/activation. ToànF3–F7/M5/M6 chưa nghiệm thu. Các mục dưới là lịch sử.

---

## Chức năng thư viện và UI/UX — 21/10/2026

Đã nâng cấp bằng **ui-ux-pro-max**, giữ giao diện tối xanh mint và mô hình đã kiểm chứng:

- **Gu của bạn → Quản lý game đã ẩn:** xem theo trang, khôi phục game; không tự thêm sở thích. Nút **Hoàn tác ẩn game** trên trang gợi ý giữ đến khi đóng/chuyển trang. Quản lý game ẩn không làm mất draft hoặc tải lại catalog đang chỉnh.
- **Đã lưu:** tìm theo tên, xóa tìm kiếm, sắp xếp theo lưu gần đây/tên/độ phổ biến; lọc và phân trang phía server, không thay đổi hồ sơ gợi ý.
- **Nghiên cứu:** biểu đồ NDCG từ metrics thật; chọn run/cohort/support/Recall hoặc NDCG trong registry thay vì cuộn toàn bộ các run. Cohort không đủ điều kiện vẫn ghi chưa đo.

**98 tests +111 browser checks PASS**, build/pip/Alembic/M1audit/i18n325calls PASS; npm onlineaudit0 sau pin Vite6.4.5 (advisory mới), giữ override source-map-js1.2.2. Không thêm thư viện UI/chart hoặc migration DB. [QA và giới hạn](docs/testing/product-ux-20261021.md) · [Design guidance](design-system/playnext/pages/product-ux.md) · [Receipt](output/product-ux/20261021/verification.json).

ML/config/serving pointers và artifact/báo cáo cũ giữ nguyên; không training hoặc đổi protocol. QA dùng DB/schema/tài khoản riêng, sau đó dọn sạch và tắt lại DB/Docker Desktop đã bật tạm. Muốn chạy website, bật Docker Desktop rồi dùng `scripts/start_local.ps1` ở project root này. **Đây là lát cắt sản phẩm/UI, không nghiệm thu toàn M5/M6 hoặc F2–F7.**

## Kiểm tra và sửa lỗi — 21/10/2026

Đã rà soát code, lý thuyết và thuật toán trong bản cuối kì: **94 tests**, build/Alembic/pip check, **73 browser checks**, i18n284calls và npm audit trực tuyến PASS. M1/M4/semantic/course replay khớp kết quả đã lưu; không đổi protocol, tuning, model hoặc metrics. [QA và lệnh kiểm tra](docs/testing/project-audit-20261021.md) · [Công thức, thuật toán và giới hạn](docs/research/theory-algorithm-audit-20261021.md) · [Evidence](output/project-audit/20261021/verification.json).

Đã sửa crash khi onboarding theo tags mà toàn bộ game bị ẩn; bảo vệ acceptance khỏi bị verifier/wrapper ghi đè; vá `source-map-js`1.2.1→1.2.2 trong build toolchain. Lý thuyết được làm rõ: regularization BPR theo triple, CI có điều kiện khác SD/significance, MMR lambda1 không tạo diversity gain, PySpark F1 local khác F2 expanded-context chưa chạy. Báo cáo/slide/ZIP đã nộp giữ nguyên; bản giải thích hiện tại nằm ở tài liệu audit mới.

**Cách kiểm mới:** `verify_m1`, `verify_m4`, `verify_semantic`, `check_m1`, `check_m3` mặc định không ghi acceptance. Chỉ dùng `--record` lần đầu trên run/summary mới; file đã có bị từ chối. Dùng `--output` (M1/wrappers) hoặc `--output-dir` (M4/semantic) với namespace mới để lưu lần kiểm lại. `check_m2` dùng `--output` mới như ví dụ phía dưới. Các wrapper vẫn chạy tests/install/build theo chức năng, không phải mọi thao tác đều chỉ đọc.

DB và API QA đã dừng; schema/tài khoản QA đã xóa, fingerprint12bảng public giữ nguyên và volume còn nguyên. Docker Desktop vốn đang chạy khi bắt đầu audit nên được giữ trạng thái đó. Website chưa được mở lại để phục vụ thường trực. **F2-L context NOT RUN; F3–F7/M5/M6 chưa nghiệm thu.** Lượt này là audit/sửa lỗi, không hoàn tất toàn đồ án. Các mốc dưới đây là lịch sử.

## Báo cáo cập nhật và trạng thái máy — 16/10/2026

**Docker Desktop đã tắt theo yêu cầu**, không còn DB listener15432; volumes và dữ liệu giữ nguyên. Các lệnh khởi động phía dưới chỉ dùng khi chủ động chạy lại dự án, không cần để đọc báo cáo.

[Bộ báo cáo tiến độ tiếng Anh mới](output/reports/final-progress-20261015/README.md): Word/PDF26trang, IEEE/PDF6trang kèm LaTeX, công thức/biểu đồ thật,30rows so sánh10mô hình, phân tích lỗi/CI và phân công thành viên. Tách riêng các bản giữa kì đã nộp. [QA148checksPASS](docs/testing/progress-reports-20261016.md); không có app/model test mới trong lượt tài liệu. F2expanded context/F3rerun/M5/M6 vẫn chưa nghiệm thu.

## Nghiên cứu bổ sung từ bài giảng — 15/10/2026

Đã bổ sung **EDA sâu, phân tích lỗi/ablation, paired bootstrap CI, Apriori association recommender và K-means catalog explorer** trong workspace cuối kì. Run được audit và đang bật: `course-20261015-b`. [Model card](docs/research/course-extension-model-card.md) · [Kết quả/biểu đồ thật](experiments/course/course-20261015-b/report.md) · [QA local](docs/testing/course-extension-20261015.md).

Trên website: vào **Dành cho bạn → So sánh cách gợi ý → Luật kết hợp · Apriori**. Quản trị viên vào **Nghiên cứu → Phòng nghiên cứu dữ liệu** để xem5mục, đổi seed42/43/44 và support1/3/5. Dữ liệu dashboard lấy từ run đã audit, không dùng fixtures; API mới `/api/admin/course-study` cần quyền admin. Registry SQL cũ được giữ; extension có file registry riêng với manifest/acceptance hashes. Không đổi model mặc định hoặc dữ liệu người dùng.

NDCG@10 common support5 mean: association+Popular backfill **0.153811**, Popular **0.155481**; không tuyên bố model mới tốt hơn. K-means chọn12 trong grid4/8/12, silhouette~0.05 và còn chồng lấn. CI95% paired2000resamples có điều kiện theo từng fit/seed/cases, khác mean/SD và không là significance test.

Kiểm local: **80 tests**, dependency/migration/build/M1 audit, i18n284calls và **28 browser checks** PASS. Public database fingerprint không đổi; schema/API QA8002 đã dọn. Bản chính8000 dùng DB15432/volume cũ. **Bản giữa kì và artifact cũ giữ nguyên; F2 context trên tập L vẫn NOT RUN**, không coi extension trên mẫu M1 là F3/M5/M6.

Đọc lại accepted run mà không ghi đè:

```powershell
.venv/Scripts/python.exe -m scripts.verify_course --run-id course-20261015-b
```

Tái tạo trong namespace mới, cần các M1/M4/semantic parents đúng IDs/hashes trong `configs/course-study.json` và dependencies theo lockfiles hiện có:

```powershell
$courseRunId = 'course-' + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssfffZ')
.venv/Scripts/python.exe -m ml.run_course --run-id $courseRunId
.venv/Scripts/python.exe -m scripts.verify_course --run-id $courseRunId --record
.venv/Scripts/python.exe -m scripts.enable_course --run-id $courseRunId
```

`--record` chỉ ghi acceptance lần đầu, từ chối overwrite; `--output` dùng cho evidence kiểm lại riêng. Không chạy lại vào `a/b`. Sau enable, restart API từ root bằng lệnh hiện có; pointer mới `configs/course-serving.json` không thay các pointer M1/M4/semantic. Muốn tắt extension, chuyển pointer này sang tên khác rồi restart. Máy mới cần tái tạo/audit parents và khóa config riêng; không giả các IDs của máy hiện tại tồn tại ở mọi nơi. Không cần cài thư viện hoặc chạy Spark cho extension này.

## Slide/script giữa kì tập trung data mining — 15/10/2026

[Bản mới ưu tiên sử dụng](output/reports/midterm-20261015-datamining/README.md) · [Kiểm chứng](docs/testing/midterm-presentation-datamining-20261015.md).

17slide chính+3backup, thời lượng dự kiến11:20; khoảng87% cho khái niệm, biểu diễn,3baseline, công thức, ví dụ tính điểm và đánh giá. Script12trang có4phụ lục cuối hướng dẫn cài/mở lại web, health, test tự động, audit, manual checks và xử lý lỗi cho **bản giữa kì8001/15433** trong working copy riêng. Bộ ZIP mới kèm PDF và báo cáo Word/IEEE giữ nguyên. 104checksPASS;7commandblocksparsePASS; không app/model/test run mới. Cần tập bấm giờ và mở deck trên máy trình chiếu. Các bản trước giữ nguyên.

## Bộ báo cáo/thuyết trình giữa kì — 15/10/2026 (bản trước)

[Tài liệu và hướng dẫn](output/reports/midterm-20261015/README.md) · [Báo cáo kiểm chứng](docs/testing/midterm-documents-20261015.md).

Bản tiếng Anh mới: Word/PDF34trang, IEEE/LaTeX/PDF5trang, PowerPoint/PDF16slide (14chính +2dựphòng), script7trang có phân công Hùng/Long và thời lượng dự kiến10:40. ZIP tài liệu nằm cùng thư mục, có SHA256; không chứa source ứng dụng, dữ liệu, QA hay hướng dẫn AI. Bản nộp ứng dụng giữa kì cũ giữ nguyên.

Phạm vi M0–M3; số liệu M1/M3 và review04/10 giữ nguyên, website demo dùng bản giữa kì8001. Đã kiểm119assertions và render/xem tất cả trang/slide. Chưa tập có bấm giờ, mở PowerPoint native hay kiểm máy độc lập. Đây là lượt tài liệu, không chạy app tests/model mới và không hoàn tất F2/F7.

## Giao diện mới cuối kì — 12/10/2026

[Báo cáo UI](docs/testing/ui-refresh-20261012.md) · [Design system](design-system/playnext/MASTER.md) · [Acceptance](output/final/ui-20261012/verification.json).

UI nền than/xanh mint đồng bộ cho tất cả màn hình, song ngữ VI/EN, responsive và focus keyboard. Không đổi ML/dataset/serving hoặc lockfiles. Kiểm local: 65 tests, 211 translation calls và 70 browser checks PASS; giới hạn nằm trong report. F2-L context vẫn NOT RUN; 11 fixture tests đã chạy trong regression UI không là nghiệm thu F2.

Mốc12/10 đã phục vụ build mới trênAPI8000/DB15432; hiệnDocker đã tắt theo mục đầu. Khi chủ động khởi động lại từ root cuoi-ki và đã có .env/dependencies/data/artifacts hợp lệ:

    npm --prefix frontend run build
    docker compose up -d --wait db
    # Chỉ chạy khi cổng8000 chưa có server cuối kì:
    .venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

Mở http://127.0.0.1:8000. Không seed/reset DB hoặc regenerate historical artifacts để chạy UI. Kiểm evidence đã freeze:

    node scripts/check_i18n.cjs
    .venv\Scripts\python.exe -m scripts.verify_ui_refresh --run-dir output/final/ui-20261012

Runtime/QA mới dùng thư mục run mới, không đè output/final/ui-20261012. QA8002/schema đã cleanup. Chưa package/publish/kiểm máy độc lập hoặc nghiệm thu F3–F7/M5/M6.


## F2 đang chuẩn bị, CHƯA CHẠY — 05/10/2026

[Bàn giao F2](docs/testing/f2-report.md) · [Preparation check](output/final/f2/20261004-context/preparation-check.json) · [Data card draft](docs/research/data-card-final.md). Đã soạn plan/compact reader/train-only sparse context/audit/candidates/replay/tests/report/acceptance code; chỉ kiểm AST syntax và hashes. Hai launch bị RAM gate0,82–0,91<2GiB chặn trước worker. **Chưa dataset/context F2 published, chưa11 tests mới/regression/replay/figures hoặc F2 acceptance**.54 tests là nghiệm thu F1 trước đó.

Theo lựa chọn người dùng, giữ các ứng dụng hiện tại và bàn giao chưa chạy; không bypass gate/kill apps. DB stopped gâyHTTP500 đã phục hồi đúng volume cũ, runtime/model/account counts giữ;1.059 frozen S/scale evidence hashes không đổi. Bước tiếp vẫn hoàn thành F2 khi được cho chạy lại và fresh RAM≥2GiB; Spark nếu dùng vẫn cần4GiB. Code/CLI F2 chưa validated, hướng dẫn tiếp quản dự kiến nằm trong report, không là quy trình đã chạy thành công. Chưa train/tune/activate hoặc nghiệm thu F3–F7/M5/M6.

## F1 local S/M/L đã kiểm — 04/10/2026

[Report scale](docs/testing/f1-scale-report.md) · [Verification](output/final/f1-scale/20261004T145500Z/verification.json). M:20.000 users/2.594 items/37.199 pairs; L:25.485/2.869/47.492, giữ2.358 zero-positive. M/L/L fresh-JVM restart đạt8/8 exact parity, Parquet/readback/plans/events/time/RSS/cgroup/task I/O thật. 54 tests/pip/Alembic/build/M1 audit/runtime probes PASS; DB/model serving giữ nguyên. **Tiếp theo F2 context freeze** trước F3 all-model reruns. F2–F7/M5/M6/final reports chưa đạt.

Runtime đã kiểm: `playnext-f1-scale:20261004`, ID `sha256:4c9873db0d421c1571b75d6b1f9c4e487155fdca50bced49189aa6048fce2564`, Python3.11.17/JDK17.0.15/Spark4.0.4. Cgroup v1 counters đo thật; guard abort đã kiểm. Image S/config F0 không đổi. Từ project root, verify read-only hoặc reproduce với **namespace mới**:

```powershell
.venv\Scripts\python.exe -m scripts.verify_f1_scale --run-dir output/final/f1-scale/20261004T145500Z
.venv\Scripts\python.exe -m scripts.resource_preflight --samples 5 --output output/final/f1-scale-next/resources.json
# M: launcher tự chặn nếu RAM<4GiB/disk<8GiB; không bỏ gate.
.venv\Scripts\python.exe -m scripts.convert_f1 --plan configs/final/f1-m.json --destination data/processed/final/f1/conversion-m-next
.venv\Scripts\python.exe -m scripts.run_f1 --run-id f1-m-next --plan configs/final/f1-m.json --conversion data/processed/final/f1/conversion-m-next --docker-image playnext-f1-scale:20261004
.venv-bigdata\Scripts\python.exe -m scripts.audit_f1_events --run-id f1-m-next
# L đầy đủ, fresh gate cho từng Spark launch:
.venv\Scripts\python.exe -m scripts.convert_f1 --plan configs/final/f1-l.json --destination data/processed/final/f1/conversion-l-next
.venv\Scripts\python.exe -m scripts.run_f1 --run-id f1-l-next --plan configs/final/f1-l.json --conversion data/processed/final/f1/conversion-l-next --docker-image playnext-f1-scale:20261004
.venv-bigdata\Scripts\python.exe -m scripts.audit_f1_events --run-id f1-l-next
.venv\Scripts\python.exe -m scripts.run_f1 --run-id f1-l-next-restart --plan configs/final/f1-l.json --conversion data/processed/final/f1/conversion-l-next --restart-of f1-l-next --docker-image playnext-f1-scale:20261004
.venv-bigdata\Scripts\python.exe -m scripts.audit_f1_events --run-id f1-l-next-restart
.venv\Scripts\python.exe -m scripts.check_m2 --output output/final/f1-scale-next/runtime.json
```

Rebuild source hiện tại vào image/context mới (đã chạy thật trong lượt scale; cần cached Maven image ID khớp `f1-docker.json`):

```powershell
.venv\Scripts\python.exe -m scripts.build_f1_docker --wheelhouse output/final/f1/20261004T133500Z/dependencies-ranges --context output/final/f1-scale-next/docker-context --image playnext-f1-scale:rebuild
.venv\Scripts\python.exe -m scripts.check_f1_memory_guard --image playnext-f1-scale:rebuild --output output/final/f1-scale-next/guard-smoke
```

Rebuild image ID có thể đổi khi source đổi; ghi provenance cho run mới, không thay acceptance cũ. Không mount root/raw/.env/DB. JDK pin local ID chưa là portable registry digest; máy độc lập chưa kiểm. Converter code fingerprint đã đổi: **S conversion cũ chỉ verify read-only**, không gọi resume bằng code mới; dùng directory mới khi code/config đổi. `verify_f1_scale --record` chỉ để freeze bộ evidence mới đã đủ acceptance-inputs/runtime/events/docs; không gọi lại trên accepted directory.

L là toàn nguồn V1 hiện có59.305 reviews, chưa multi-node/million-row benchmark; S/M không bảo đảm nested cohorts, time chưa controlled speedup/cache comparison. Game set ETL chưa train-only catalog hoặc model dataset. Chưa package/publish final; F7 cần allowlist và kiểm gói giải nén. Các mục dưới giữ lịch sử theo mốc; ưu tiên trạng thái và lệnh đầu trang.

## F1 pilot S5k đã kiểm — 04/10/2026 (lịch sử)

[Report F1](docs/testing/f1-report.md) · [Acceptance](output/final/f1/20261004T133500Z/verification.json). Spark4.0.4 thật/5tablesParquet/8-group exactparity/fixture/realS/restart/resume đạt. S5.000users/1.390items/9.296pairs, giữ499zero-positive. 51tests/pip/Alembic/build/M1audit/HTTPDBmodelprobePASS; M1/M4/semantic/serving giữ nguyên. M/L chưađo; S nhỏ hơnM1sample20k; F2–F7/M5/M6 chưađạt.

NativeWindows đãcài.venv-bigdata từlock nhưng Hadoopfilesystemfail; đường chạy đãkiểm làDockerLinuximage `playnext-f1:20261004` (pin trongconfigs/final/f1-docker.json), 2CPU/2GiB/no-network. Mọi lệnh từ projectroot, ID/directory mới đểkhôngđèrun cũ:

```powershell
# Verify acceptance read-only (không train, không sửa runs cũ):
.venv\Scripts\python.exe -m scripts.verify_f1 --run-dir output/final/f1/20261004T133500Z
# Đo mới; chỉ launch khi RAMavailable≥4GiB, diskfree≥8GiB:
.venv\Scripts\python.exe -m scripts.resource_preflight --samples 5 --output output/final/f1-next/resources.json
# Chuyển đổi/reuse; giữ plan F0 và input hashes. Directory mới nếu code/config đổi:
.venv\Scripts\python.exe -m scripts.convert_f1 --destination data/processed/final/f1/conversion-next
.venv\Scripts\python.exe -m scripts.run_f1 --run-id f1-s-next --conversion data/processed/final/f1/conversion-next --docker-image playnext-f1:20261004
.venv-bigdata\Scripts\python.exe -m scripts.audit_f1_events --run-id f1-s-next
.venv\Scripts\python.exe -m scripts.run_f1 --run-id f1-s-next-restart --conversion data/processed/final/f1/conversion-next --restart-of f1-s-next --docker-image playnext-f1:20261004
# Regression có evidence mới:
.venv\Scripts\python.exe -m scripts.check_m2 --output output/final/f1-next/runtime.json
```

Tạo môi trường nếu cần: `py -3.11 -m venv .venv-bigdata`; cài `setuptools==80.9.0`, `wheel==0.45.1` theohash dònglock trước, rồi `pip install --require-hashes --no-build-isolation -r requirements-bigdata.lock`; `install_f1_env` tựtáchbuildtools vàgiámsátgate/budgets. Fileđãtải local: `output/final/f1/20261004T133500Z/dependencies-ranges`; dùng `--wheelhouse` đểno-index. Nếu tải fullPyPI treo, `download_f1_parallel --dependency-plan .../dependency-plan.json --destination output/final/f1-next/dependencies` dùngboundedranges/hash. `prepare_f1_env` dùngđểtạo lock lầnđầu, refuseoverwrite; khônggọiđểrefreshpin tựđộng.

Để rebuild fallback local (cầncachedMavenimageIDkhớpf1-docker.json), dùng `.venv\Scripts\python.exe -m scripts.build_f1_docker --wheelhouse output/final/f1/20261004T133500Z/dependencies-ranges --context output/final/f1-next/docker-context --image playnext-f1:rebuild`; contextallowlistkhôngraw/env/DB. Rebuild code hiện tại cóthểimageIDkhác, ghi lạiprovenancecho runmới; chưaverifyfreshOS/máykhác. JDKlocalIDkhônglàregistrydigestportable. ChưađóngZIPcuốikì; F7cầnallowlistDocker/evidence/verifygói mới.

Thời gian S đầuETL18,61s/JVM3,81s, peakPython+JVM969,72MiB,98stages. Đây làlocalETLmeasurement, chưacontrolledspeedup/cachebenchmark/APIload/cluster. **Tiếp theoM/L saugate riêng rồiF2freeze context trướcF3rerun tấtcảmodels.** Các phầnF0bêndưới làlịch sử; verify_f1 làsuccessor kiểmimmutableF0+F1 vìverify_f0cũ đãfreezedocs tạiF0.

## F0 cuối kì đã kiểm — 04/10/2026

[Báo cáo F0](docs/testing/f0-report.md) · [Ma trận 16 khía cạnh](docs/final/upgrade-matrix.md) · [Evidence nghiệm thu](output/final/f0/20261004T123500Z/verification.json) · [Cấu hình pilot F1](configs/final/f1-pilot.json).

46 tests/pip/Alembic/build/M1 audit, i18n197, encoder/runtime ba model families và browser0/1/3/5/model/VI-EN/reload/mobile/keyboard đạt. Vite6.4.3/npm audit0. API8000 đã chạy đúng root này; DB15432 dùng volume cũ. F0 đọc toàn V1 và mẫu riêng5k users/9.296 pairs; V2 prefix4.703 rows thiếu recommend nên không mở rộng bằng nguồn này theo label hiện tại. Không train hoặc đổi model default.

Bước tiếp theo là F1; PySpark chưa triển khai. RAMmin3,38GiB dưới gate4GiB: đo lại trước cài/chạy Spark. Nguồn V1 cùng semantics, S5k → M20k/L25.485 sau parity/resource gate; local[2]/driver1g. F0 không là nghiệm thu M5/M6.

```powershell
# Kiểm F0 đã freeze, không train hoặc sửa run cũ:
.venv\Scripts\python.exe -m scripts.verify_f0 --run-dir output/final/f0/20261004T123500Z
# Runtime/preflight lần mới: đặt namespace mới để giữ lịch sử:
.venv\Scripts\python.exe -m scripts.check_m2 --output output/final/runtime-check-moi/runtime.json
.venv\Scripts\python.exe -m scripts.resource_preflight --output output/final/preflight-moi/resources.json
```

## Gói nộp đã loại hướng dẫn nội bộ

[ZIP nộp giữa kì](../releases/Playnext_Midterm_Group6_20261004_Submission.zip) · [SHA-256](../releases/Playnext_Midterm_Group6_20261004_Submission.sha256). Gói74files gồm source/config, kết quả thí nghiệm và Word34trang có contribution/PDF, IEEE5trang/LaTeX. Không có Markdown hoặc tài liệu hướng dẫn/AI agent. Gói không có dữ liệu/model artifacts, dependencies hoặc database; cần tái tạo trên máy nhận, không phải bản portable. Hướng dẫn setup giữ bên ngoài ZIP này. Kiểm gói bằng `python scripts/package_midterm_for_submission.py --verify ../releases/Playnext_Midterm_Group6_20261004_Submission.zip`.

## Project root cuối kì — từ04/10/2026

Prompt triển khai: [PROMPT_NANG_CAP_CUOI_KI.md](PROMPT_NANG_CAP_CUOI_KI.md). Bao gồm8chặng F0–F7 và checklist16khía cạnh. F0 và local F1/F1-scale có evidence riêng như phần đầu; F2 context và F3–F7 chưa nghiệm thu.

Đây là bản phát triển cuối kì đã tách khỏi source cha. Đọc [FINAL_WORKSPACE.md](FINAL_WORKSPACE.md) và [STATUS.md](STATUS.md). Đã copy source/docs/config/data/artifacts/runs M1/M4/semantic và báo cáo hiện có; venv/npm được tạo lại theo lockfiles. Mọi lệnh bên dưới chạy từ thư mục này; API8000 và DB15432 dùng tiếp Compose `game-recommender`. Không chạy đồng thời API8000 từ source cha. Source cha giữ làm bản đối chiếu, giữa kì ở `../submissions`/`../releases`; chưa tạo remote Git cuối kì.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1
# Terminal kiểm chứng khác, cũng tại project root này:
$qaRun = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
.venv\Scripts\python.exe -m scripts.check_m2 --output "output/runtime/$qaRun/runtime.json"
```

Không cần tạo lại dữ liệu/model đã copy chỉ để đổi folder. Các kết quả nghiên cứu hiện có vẫn giữ protocol và metrics; bước tiếp theo là preflight tài nguyên rồi pilot dữ liệu/PySpark. M5/M6 chưa hoàn thành. Các mục giữa kì phía dưới là lịch sử bàn giao, không phải scope để nâng cấp.

Kiểm lúc tách folder đạt43tests, Alembic/pip/build/M1 audit, i18n197; API/encoder smoke đạt. Xem [evidence lịch sử](output/workspace-setup/verification.json). F0 đã khởi động server từ root này và browser QA như phần đầu; DB dùng container/volume cũ. start_local dùng khi cần khởi động lại, không chạy chồng server8000.

## Repository GitHub giữa kì

[Data-mining-mid](https://github.com/bahungTDTU/Data-mining-mid) đã nhận bản M0–M3 sạch ngày04/10/2026, commit `6be811d0dbfe02bcc77b1b2fde060666d985d3b4`; gồm source và `reports/`, không kèm hướng dẫn/AI agent hoặc nâng cấp cuối kì. Checkout local riêng: `../submissions/github-midterm-20261004`. 74 file gốc khớp ZIP từng byte; Git có thêm ignore/attributes và manifest đổi đường dẫn, tổng77files. Source cần tái tạo data/model, không phải portable demo.

[Ruleset nhánh chính](https://github.com/bahungTDTU/Data-mining-mid/rules/24450899) đang active: thay đổi qua nhánh riêng → PR → 1 người duyệt; review lại sau push mới và giải quyết thảo luận. Chặn force push/xóa main; admin bypass chỉ qua PR. Chưa đặt required CI vì chưa có workflow được kiểm chứng. Hướng dẫn setup giữa kì vẫn giữ local bên ngoài repository theo yêu cầu; dùng README của `../submissions/midterm-20261004/project`. Evidence publish ở `output/github-midterm/`; không chạy lại app tests trong lượt này.

## Rà soát giữa kì04/10/2026

Bản sửa nộp mới: `../submissions/midterm-20261004/project`; ZIP `../releases/Playnext_Midterm_Group6_20261004_reviewed.zip`. Không ghi đè bản30/09. Sửa test hard-code run_id, va chạm cookie với bản cuối kì và verifier báo cáo thiếu log/tự ghi evidence. Tái tạo baseline từ raw local đã pin;36rows metrics/cases/splits giống run gốc;27tests/Alembic/pip/build/audit đạt với run mới. Npm audit0. Browser cookie độc lập/reload/5support/mobile390 đạt. Báo cáo Word33/IEEE5trang giữ nội dung,39giá trị khớp, render/xem lại; chưa xác nhận template giảng viên hoặc máy độc lập. Phân công Hùng dữ liệu/thuật toán, Long đánh giá/tái lập/demo và kiểm chéo ở `PHAN_CONG_GIUA_KI.md`; không khai báo đóng góp lịch sử. Evidence `../submissions/midterm-20261004/verification.json`, review `project/docs/testing/review-20261004.md`. Bản mới chỉ sửa lỗi giữa kì; workspace chính tiếp tục cuối kì theo STATUS.

# Gợi ý game cho người dùng ít lịch sử

## Bản nộp giữa kì riêng ngày30/09

[ZIP nộp nhóm6](../releases/Playnext_Midterm_Group6_20260930.zip) · [SHA-256](../releases/Playnext_Midterm_Group6_20260930.sha256) · [Hướng dẫn bản nộp](../submissions/midterm-20260930/README_SUBMISSION.md).

Bản M0–M3 nằm trong `../submissions/midterm-20260930/project`, gồm ba baseline và UI giữa kì; Word33trang/IEEE5trang đã sửa theo đúng scope ở `project/output/reports`. Source ZIP cần tái tạo data/models, không gồm secrets/database/runtime. Local demo tách biệt tại8001/DB15433; workspace chính giữ các nâng cấp cuối kì. Kiểm checksum: `.venv/Scripts/python.exe scripts/package_midterm_submission.py --verify ../releases/Playnext_Midterm_Group6_20260930.zip`. Không sửa bản nộp khi tiếp tục cuối kì.

Báo cáo tiếng Anh: [Word 33 trang](output/reports/Playnext_Midterm_TDTU_EN.docx), [IEEE PDF 5 trang](output/reports/Playnext_IEEE_EN.pdf), [nguồn LaTeX](output/reports/Playnext_IEEE_LaTeX.zip). [Hướng dẫn và giới hạn định dạng](output/reports/README.md): bố cục Word cần đối chiếu mẫu chính thức của giảng viên.

Đặc tả: [KE_HOACH_GOI_Y_GAME.md](KE_HOACH_GOI_Y_GAME.md). **M4 và semantic V1 đã hoàn thành**; website và metrics thật giữ nguyên. Đọc [báo cáo giữa kì](docs/research/midterm-report.md), [benchmark thô](experiments/m3/latest.json) và [STATUS.md](STATUS.md) để tiếp quản F1 data/PySpark sau F0.

## Giao dự án cho đồng đội / agent khác

Toàn bộ phần dữ liệu, thuật toán, protocol, kết quả thật, benchmark và hướng nghiên cứu còn thiếu được tổng hợp tại [Tổng hợp Data Mining](docs/research/TONG_HOP_DATA_MINING.md).

Đọc [BAN_GIAO.md](BAN_GIAO.md) để cài từ ZIP, tái tạo model và lấy prompt tiếp quản. Quy tắc agent nằm trong [AGENTS.md](AGENTS.md); [agent.md](agent.md) là điểm vào phụ.

```powershell
powershell -ExecutionPolicy Bypass -File DONG_GOI_DU_AN.ps1
```

Gửi ZIP `releases/playnext-handoff-*.zip` mới nhất cùng `.sha256`. Gói chứa source, docs, evidence và manifest kiểm checksum từng file; không chứa .env, DB/tài khoản, raw/processed/models hoặc dependencies. Đồng đội tái tạo M1 và đặt MODEL_RUN_ID mới trong .env theo BAN_GIAO; không dùng run ID cũ khi chưa có artifact. Script không cần thư viện ngoài Python3.11.

UI/UX đã nâng cấp: thanh điều hướng mobile, onboarding sticky/draft guard, filter/search/empty states, trạng thái đã lưu, modal keyboard/focus và biểu mẫu. [Báo cáo và giới hạn UI](docs/testing/ui-ux-report.md). Việc này không thay nghiên cứu M1 và không đánh dấu toàn M5 hoàn thành.

## Tái lập và giữ mốc giữa kì M3

```powershell
.venv\Scripts\python.exe -m scripts.benchmark_m3
.venv\Scripts\python.exe -m scripts.report_m3
# Kiểm môi trường Python mới trên cùng máy (DB phải đang chạy):
py -3.11 -m venv .venv-m3
.venv-m3\Scripts\python.exe -m pip install -r backend/requirements.lock
.venv\Scripts\python.exe -m scripts.check_m3 --python .venv-m3/Scripts/python.exe
.venv\Scripts\python.exe -m scripts.snapshot_midterm
```

Benchmark dùng validation common supports và model đã khóa, không tune chất lượng; lưu raw latency/cấu hình máy/hash mỗi lượt riêng. Script check M3 chạy tests/audit bằng venv mới và npm ci/build; vẫn dùng raw/artifacts/PostgreSQL hiện có, không tương đương cài máy mới. Báo cáo [verification M3](experiments/m3/verification.json) ghi đúng phạm vi.

Snapshot trong `releases/` gồm source/evidence + manifest SHA-256, không chứa `.env`, raw/processed, model, dependencies hoặc DB. Chưa dùng Git nên không có tag. Để phục hồi: giải nén vào thư mục mới, đối chiếu hashes trong manifest, cài theo README và tái tạo M1 hoặc dùng artifact local đã kiểm hash; cấu hình MODEL_RUN_ID trước seed. ZIP local không phải backup PostgreSQL hoặc gói dữ liệu để phát hành.

## Chạy website cuối kì trên Windows

Cần Python 3.11, Node.js/npm và Docker Desktop đang chạy Linux containers. PostgreSQL 17.5 chạy trong Compose; API và frontend build chạy trên máy, cùng origin. Đây chưa phải bộ container triển khai production.

```powershell
# Run from this final-term project root (cuoi-ki), not the parent or a midterm snapshot.
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend/requirements.lock
# Nếu chưa có raw/artifacts: thực hiện download_data.ps1 và -m ml.run ở mục M1.
powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1
```

Mở `http://127.0.0.1:8000`. OpenAPI ở `/docs`. Launcher tạo `.env` với mật khẩu DB ngẫu nhiên nếu thiếu, bật DB, migrate, chạy `npm ci` và build. Sau đó launcher seed M1 và các artifact M4, Semantic, F4 đang bật rồi chạy API. Dùng artifact đã audit trong workspace để khởi động mà không cần train lại. `MODEL_RUN_ID` mặc định trỏ bản bàn giao `20260915T050327853533Z-seed42`. Nếu chọn một run M1 khác, các model phụ thuộc cần catalog tương thích.

Đăng ký tài khoản qua website; không seed tài khoản/mật khẩu mặc định. Để xem dashboard, cấp quyền cho tài khoản đã đăng ký bằng lệnh quản trị local:

```powershell
.venv\Scripts\python.exe -m backend.admin your-email@example.com
$qaRun = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
.venv\Scripts\python.exe -m scripts.check_m2 --output "output/runtime/$qaRun/runtime.json"
```

Đăng xuất/đăng nhập lại để UI cập nhật role. Check M2 chạy tests với schema PostgreSQL riêng, migration roundtrip, kiểm seed lặp, build và audit M1; lưu stdout/kết quả tại đường dẫn `--output` mới; acceptance M2 lịch sử không ghi đè. Không chạy trên database production bằng tài khoản production.

Ctrl+C dừng API/web. `docker compose stop db` dừng DB và giữ volume. Có PostgreSQL riêng thì đặt `DATABASE_URL` và dùng `scripts/start_local.ps1 -LocalPostgres`. Compose mặc định bind `127.0.0.1:55432`, cấu hình local của workspace dùng 15432. Mật khẩu trong `.env` phải khớp PostgreSQL của volume hiện tại. Dùng `-Port 8011` để đổi cổng web, launcher tự thêm các origin loopback của cổng đó cho tiến trình API. Khi phát triển frontend, chạy API, vào `frontend` rồi dùng `npm run dev` với proxy API. Nếu tự cấu hình frontend ở origin khác, đưa origin đó vào `ALLOWED_ORIGINS`. HTTPS dùng `COOKIE_SECURE=true`.

[Demo script](docs/demo-script.md) · [Bằng chứng M2](docs/testing/m2-report.md) · [API](docs/architecture/api-contract.md). Benchmark tải, CI và backup/restore chưa được nghiệm thu ở M2.

## Chạy M1 trên Windows

Python 3.11.5 đã kiểm chứng. Dependencies trực tiếp pin trong `requirements.in`; `requirements.lock` khóa toàn bộ phiên bản đã cài trên Windows (không phải hash lock). Không cần Docker/GPU cho M1.

```powershell
# Run from this final-term project root (cuoi-ki), not the parent or a midterm snapshot.
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.lock
powershell -ExecutionPolicy Bypass -File scripts/download_data.ps1
.venv\Scripts\python.exe -m ml.run
.venv\Scripts\python.exe -m scripts.verify_m1 --record
.venv\Scripts\python.exe -m pytest -q
```

Sau cài dependencies và tải raw, **một lệnh `-m ml.run`** kiểm hash raw → tái tạo mẫu 20.000 user → split → fit/tune validation → khóa N ItemCF → đánh giá development-test → lưu metrics/EDA/model. Mỗi lần có thư mục run riêng; `experiments/m1/latest.json` trỏ run gần nhất. Không ghi đè model run trước. Mẫu M0 5.000 vẫn giữ riêng.

Kiểm tra tính tái lập: chạy `-m ml.run` lần thứ hai, rồi `.venv\Scripts\python.exe -m scripts.check_m1`. Script này cần hai run cùng config, so dữ liệu/splits/features/CF/metrics và chạy tests. Tạo lại báo cáo từ run gần nhất bằng `.venv\Scripts\python.exe -m scripts.report_m1`.

- [Kết quả và phân tích thật](docs/research/results.md), [model card](docs/research/model-card.md).
- `experiments/m1/<run_id>/`: config, manifest, metrics CSV/JSON, validation trials/selection, cohort audit, EDA và verification.
- `artifacts/m1/<run_id>/`: sparse NPZ + JSON, splits/cases/predictions (local, gitignore). `Baselines.load(path)` được adapter M2 dùng để tải model đã kiểm hash.
- [Bằng chứng kiểm chứng M1](experiments/m1/verification.json): 18 tests, real-data audit và so sánh hai run.

M1 dùng seed 42, random holdout; test này là phát triển, không phải test cuối M6. Chưa đo API hoặc chứng minh mô hình cá nhân hóa tốt hơn popularity.

## Chạy M0 trên Windows

Không cần package ngoài Python standard library. Runtime đã kiểm chứng: `py -3.11` → Python 3.11.5 (khác lệnh `python` trên máy này, vốn trả 3.11.9). `.python-version` pin runtime đã dùng; launcher có thể chọn patch khác trên máy khác, xem manifest để truy vết. Không có dependency lockfile vì M0 không cài package nào. M1/M2 phải pin/lock khi cài ML/web dependencies.

```powershell
# Run from this final-term project root (cuoi-ki), not the parent or a midterm snapshot.
py -3.11 --version
powershell -ExecutionPolicy Bypass -File scripts/download_data.ps1
py -3.11 scripts/survey_data.py --config configs/m0.json
py -3.11 -m scripts.verify_sample
py -3.11 -m unittest discover -s tests -v
py -3.11 scripts/check_m0.py
```

Downloader dùng `curl.exe`, giữ TLS validation, ghi `.part`, có resume và SHA-256 pin; file raw có sẵn phải khớp checksum. Thay đổi nguồn phải điều tra và ghi quyết định, không sửa checksum để vượt lỗi. Hai file nén tổng khoảng 9,68 MB; raw/processed được gitignore, không đưa lên repository. Prototype parse bằng `ast.literal_eval`, không `eval`. Trên Linux/macOS tải đúng URLs trong manifest bằng curl, kiểm tra SHA-256 rồi chạy Python 3.11; quy trình này chưa thử trên Linux/macOS.

Outputs:

- `experiments/m0/survey.json`: thống kê đầy đủ nguồn, histogram, field presence và sample eligibility; không chứa review text/user handles.
- `experiments/m0/manifest.json`: hashes, runtime, config/seed, thời gian thật.
- `experiments/m0/verification.json`: kết quả 6 tests, hai lượt survey kiểm tra hashes tái lập và kiểm tra toàn vẹn mẫu, sinh bởi `check_m0.py`.
- `data/processed/m0/{games.json,users.json,interactions.jsonl}`: mẫu 5.000 users có thể tái tạo, ID user băm để hạn chế lộ handles (không bảo đảm ẩn danh).
- [Data card](docs/research/data-card.md), [protocol](docs/research/protocol.md), [kiến trúc/schema](docs/architecture/overview.md), [API contract](docs/architecture/api-contract.md), [acceptance](docs/testing/acceptance.md).

Chạy lại survey sẽ tái tạo derived outputs, không sửa raw; timestamp/duration manifest thay đổi nhưng hashes sample phải giữ nguyên. Không lưu công việc thủ công trong generated output directories.

Nguồn: [UCSD Steam datasets](https://cseweb.ucsd.edu/~jmcauley/datasets.html#steam_data). Chỉ dùng local cho đồ án nghiên cứu; chưa có license phân phối lại rõ trên landing page, không đóng gói lại raw/review text để phát hành.

## Ảnh game

Card và chi tiết dùng Steam header capsule theo source_id (Steam app ID), tải trực tiếp từ shared.steamstatic.com, lazy loading cho card, không gửi referrer. Ảnh lỗi/ID không hợp lệ dùng artwork chữ dự phòng. Ảnh hiện tại có thể khác tên/snapshot lịch sử UCSD (ví dụ game đổi tên); không là feature nghiên cứu. Cần mạng để xem ảnh; ZIP source không đóng gói ảnh bên thứ ba.

Nếu Windows báo cổng55432 bị cấm bind: kiểm `netsh interface ipv4 show excludedportrange protocol=tcp`, chọn cổng ngoài dải đó, đặt POSTGRES_PORT và cổng DATABASE_URL giống nhau trong .env rồi chạy lại start_local. Máy hiện tại dùng15432; named volume được giữ nguyên.

## Ngôn ngữ giao diện

Chọn Tiếng Việt/English ở thanh trên cùng. Lựa chọn lưu tại localStorage `playnext.language`, đồng bộ các tab cùng origin; mặc định tiếng Việt. Không đổi hồ sơ/model; tên game và tags giữ theo nguồn. Bản dịch nằm `frontend/src/en.json`, logic/dynamic messages ở `i18n.tsx`. Khi thêm UI text hoặc API error, cập nhật bản dịch và chạy `node scripts/check_i18n.cjs` cùng `npm --prefix frontend run build`. Thông báo API mới chưa có trong từ điển sẽ giữ nguyên thay vì tự dịch sai.


## M4 — BPR, hybrid và demo đã kiểm chứng

[Model card và hướng dẫn](docs/research/m4-model-card.md), [kết quả3seed](experiments/m4/summary-20260929T024732960433Z-seed44/report.md), [phân tích/giới hạn](experiments/m4/summary-20260929T024732960433Z-seed44/findings.md).

```powershell
.venv/Scripts/python.exe -m ml.run_m4
.venv/Scripts/python.exe -m scripts.verify_m4 --record
.venv/Scripts/python.exe -m scripts.report_m4
.venv/Scripts/python.exe -m backend.seed_m4 --enable-demo
.venv/Scripts/python.exe -m scripts.resource_preflight
```

M4 đọcsample đóng băng và `source_run` trong configs/m4.json; trên máy mới dùngrunM1 đãtáitạo. KhôngghiđèM1. Restartbackend sauenable-demo, vào Dànhchobạn → So sánh cách gợi ý. Chỉrun đãaudit/hashđúng vàđăngkýDBđượcphục vụ; modelmặcđịnhgiữM1. configs/m4-serving.json làpointerlocal khôngđónggói. Tắt demo bằngđổitênpointervàrestart. Dashboardadmin đọc3runM4 thật; Popular dẫn mean Recall/NDCG trong nhóm M4. Semantic đã hoàn thành riêng30/09; local PySpark F1 có evidence tháng10, F2 expanded context chưa chạy.


## Semantic extension (30 September 2026)

Implemented and audited; see [model card](docs/research/semantic-model-card.md) and [verification](docs/testing/semantic-report.md). Semantic+BPR does not beat Popular in the current mean results. This does not complete M5/M6.

Run from project root after recreating and auditing M4. On a new machine update `base_runs` in `configs/semantic.json` to those local M4 IDs; preserve existing runs.

```powershell
py -3.11 -m venv .venv-semantic
.venv-semantic/Scripts/python.exe -m pip install -r requirements-semantic.lock
.venv-semantic/Scripts/python.exe -m scripts.download_encoder
.venv-semantic/Scripts/python.exe -m ml.run_semantic
.venv-semantic/Scripts/python.exe -m scripts.verify_semantic --record
.venv-semantic/Scripts/python.exe -m scripts.report_semantic
docker compose up -d --wait db
.venv/Scripts/python.exe -m backend.seed_semantic --enable-demo
$qaRun = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
.venv/Scripts/python.exe -m scripts.check_m2 --output "output/runtime/$qaRun/runtime.json"
node scripts/check_i18n.cjs
```

Restart the backend after enabling the demo. The existing web launcher then shows Semantic and Semantic+BPR under For you → Compare recommendation methods. The main API environment loads NumPy artifacts; ONNX dependencies stay offline. Three measured comparison runs appear in the admin Research view. Default M1 recommendations remain unchanged. To disable, move `configs/semantic-serving.json` outside configs and restart. This local pointer, encoder, data, environments and model artifacts are excluded from source handoff; recipients must regenerate them. Local PySpark F1 ETL/scale has separate October evidence. The next research context is F2, still NOT RUN; it needs the recorded authorization and fresh resource gates.
