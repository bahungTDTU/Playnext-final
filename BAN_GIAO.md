## Bản nộp cuối kì · 13/12/2026

[ZIP nhóm 6](releases/Playnext_Final_Group6_20261213.zip) · [SHA-256](releases/Playnext_Final_Group6_20261213.sha256) · [Chạy trên Windows](SUBMISSION.md) · [Báo cáo TDTU/FIT](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf)

Chương 7 trong bản 41 trang có demo ba phút, BA và kết quả Discovery ở trang PDF 32–34. Đã đối chiếu 350 file sau giải nén trên máy phát triển với venv và DB Docker mới. Legacy và F3 sẵn sàng, Course Lab hoạt động, đủ 2.741 game. Chrome xác nhận nguồn cơ chế chơi, hai trang đầu Sports không trùng game, xem thêm đủ 19 game và cập nhật rồi rút lô Dying Light. Gate đạt 207 test, 1 cảnh báo. Chưa thử trên máy thứ hai. [Biên bản theo checksum ZIP](docs/testing/submission-20261213.json).

## Đa dạng Sports · 13/12/2026

Sports ngoài gu đạt 10 tổ hợp thể loại thực chất trong top 10, độ đa dạng 0,553 → 0,577 và 0 game trùng với Phù hợp với tôi. Bảy hồ sơ còn lại giữ nguyên thứ tự. p95 Sports 9,63 → 10,17 ms. p95 của bốn truy vấn tham chiếu 49,80 → 45,80 ms. Gate 207 test, 1 cảnh báo. [Bảng tám hồ sơ và evidence](docs/testing/catalog-refresh-20261213.md).

## Kiểm lại tám hồ sơ ngoài gu · 13/12/2026

Ngoài gu trên cùng catalog 2.741 game. Racing ít metadata nhận 10/10 gợi ý có căn cứ. Portal lọc Sports giảm từ 3 game trùng xuống 0 trong top 10, độ đa dạng thể loại giảm 0,594 → 0,553. Sáu top ngoài gu còn lại giữ nguyên thứ tự. Gate 206 test, 1 cảnh báo. [Báo cáo trước/sau và bằng chứng Chrome](docs/testing/catalog-refresh-20261213.md).

## Bàn giao Discovery · 13/12/2026

DB local đã migrate đến `bc12dc260002`, lô hoạt động `storebrowse-20261212` gồm 151 hàng. Mở [Dành cho bạn](http://127.0.0.1:8010/#recommendations). Khi dựng lại từ DB đã seed, nhập theo thứ tự trong [hướng dẫn vận hành](docs/operations/discovery.md). Công cụ thu thập là `scripts/capture_discovery_batch.py`, duyệt và rút lô bằng `scripts/import_discovery.py`. [Báo cáo và demo ba phút](docs/testing/catalog-refresh-20261213.md) có bảng tám hồ sơ, gate và ảnh Chrome. Để demo cập nhật có số liệu thay đổi thật, dùng lô một game Dying Light đã chuẩn bị. Với QA tiếp theo, ưu tiên đo khả năng hiểu nhãn và giá trị của gợi ý ngoài gu với người chơi thật, đặc biệt ca thiếu metadata và lọc Sports.

## Bàn giao luồng khám phá và danh mục sản phẩm · 12/12/2026

Mở [Dành cho bạn](http://127.0.0.1:8010/#recommendations) trên máy local. [Nghiệm thu, ảnh và demo](docs/testing/discovery-20261212.md) · [BA](docs/product/discovery-v1.md) · [Quy tắc xếp gợi ý](docs/product/discovery-rules.md) · [Lệnh nhập thêm và quay lui](docs/operations/discovery.md). Với hồ sơ Portal, có thể đối chiếu Portal 2 và Meltdown Crew, xem lý do ngoài gu, lưu và ẩn ngay trên thẻ.

## Bìa TDTU của báo cáo tiếng Anh · 09/12/2026

Bản Word và PDF hiện có 38 trang. Hai trang đầu theo Mẫu 1E và 2E của TDTU, với tên học phần và thông tin nhóm Playnext. Xem [tài liệu và nguồn của logo](output/reports/final-20261128/README.md).

## Bản báo cáo chi tiết dùng để đọc và chỉnh sửa · 28/11/2026

Dùng [Word tiếng Anh](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.docx) hoặc [PDF cùng nội dung](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf). Nguồn biên tập và script tạo bản chi tiết ở thư mục source của [bộ tài liệu](output/reports/final-20261128/README.md). Khi sửa nội dung, chạy build_detailed_report.py, export_detailed_word.ps1 bằng Word rồi verify_detailed_report.py. Bản tóm tắt 6 trang và slide dùng cho buổi trình bày.

## Bộ báo cáo dùng để trình bày · 28/11/2026

Mở [bộ tài liệu đã chỉnh](output/reports/final-20261128/README.md) và dùng [lịch từng slide](output/reports/final-20261128/DEMO_EN.md) để tập. Phân công nói, mốc CI và các bảng kết quả đã đồng bộ. Khâu đóng gói và kiểm máy nhận vẫn chờ.

## Bàn giao rà soát học thuật · 28/11/2026

Khi hoàn thiện báo cáo và slide môn Data Mining, dùng [biên bản 28/11](docs/testing/data-mining-readiness-20261128.md) cùng kết quả F3 đã khóa. Biên bản chỉ vị trí tiêu đề bảng cần sửa và cung cấp ví dụ luật, độ phủ cùng phạm vi K-means. Bản Word và slide nộp hiện ở [bộ tài liệu cuối kì](output/reports/final-20261109/README.md).

## Bàn giao chạy local · 10/11/2026

Dùng [README](README.md) và [runbook](docs/operations/final-verification.md) để mở app từ `cuoi-ki`. Đọc [cẩm nang](docs/PLAYNEXT_KIEN_THUC_VA_KIEN_TRUC.md) để học kiến trúc, dữ liệu, thuật toán và tự làm demo. [Nghiệm thu](docs/testing/acceptance.md) dẫn tới các lượt kiểm launcher, hồi quy và phục hồi.

Lượt này xác nhận cả hai bộ gợi ý dùng artifact thật trên PostgreSQL mới. Các nguồn dữ liệu và kết quả học offline dùng run đã khóa. Kết quả CI hosted ở biên bản cũ áp dụng cho commit trước sửa launcher. Phạm vi hiện tại là local. Việc đóng gói và kiểm trên máy nhận để tới lượt bàn giao nộp.

---

## Bàn giao sau xử lý các vấn đề — 09/11/2026

Đọc [trạng thái](STATUS.md), [QA cuối](docs/testing/final-remediation-20261109.md) và [runbook](docs/operations/final-verification.md). LCP và API load đã đạt ngân sách local trên revision SVG. Bản kiểm sạch có 190 test, diễn tập phục hồi riêng và Chrome E2E. Khi chạy F5 tiếp, dùng `output/final/f6/20261109-01/source-revision-local-art.json` và tên run mới.

Người dùng yêu cầu hoãn đóng ZIP. Dùng [bộ báo cáo/slide/demo](output/reports/final-20261109/README.md) theo phân công 50/50. Khi resume khâu nộp, chốt allowlist, xác minh trên máy khác, chạy workflow hosted khi có repo cuối kì và đối chiếu hướng dẫn chính thức nếu giảng viên cung cấp.

---

## Bàn giao rà soát cuối kì — 09/11/2026

Đọc [ma trận nghiệm thu](docs/testing/final-readiness-20261109.md) và [trạng thái mới](STATUS.md). Lượt này xác minh source, evidence và ZIP hiện có. F5 còn vướng 4 mẫu LCP desktop cache miss. Bước kế tiếp là phân tích trace và xác minh trạng thái cửa sổ, rồi đo lại theo protocol đã khóa. F6 cần cài mới, CI và backup/restore riêng. F7 cần cập nhật allowlist, tài liệu cuối kì và xác minh người khác chạy được gói. Giữ nguyên các run đã nghiệm thu, gói handoff và bản giữa kì.

---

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

## F5 local API/security đạt; LCP còn mở — 27/10/2026

[QA](docs/testing/f5-performance-20261027.md), [lệnh vận hành](docs/operations/f5-local.md). Fullrun `f5-tree-20261027-a`: **28.160requests/264cells/0errors**, worst10clientp95 **247,497ms**, sampledAPI process-tree peak278,059MiB/hostmin3,406GiB, ngân sách đạt. **184tests PASS**, pip/Alembic/build/M1audit; SQL16requests/4EXPLAIN. Loginthrottle đã gắn trước DB/Argon2,429/Retry-After/English, negativeauth tests đạt.

Sửa discoveryloading + scrollbar gutter: mobileCLS~.216→.044, desktop~.077; visiblecontextinteraction35,9–55,1ms (khôngINP). **LCP1/6samples=3428ms >2500ms**, nên chưa nghiệmthu toànF5. Tiếpchẩnđoán LCPelement/resource timing với tabvisible/cùngworkload, không chọn bỏmẫuchậm. F6/F7/M5/M6 chưađạt.

Public13tables fingerprint khôngđổi (5users/2685games); F3accepted114files giữ. F4source cũ ởoutput/final/f5/20261024/source-before, supersession4files tạioutput/final/f5/20261025/final-source-revision.json; không sửaoldreceipt/modelbundle. Dùng --revision khi prepare/runF5. QAAPI/browser/schema dọn, DBbật tạm dừng/volume giữ. Giữfailed24/10(3640requests/148errors),25/10AdminShutdown vàrunBlauncher-onlyRSS; chỉrun27/10dùngchốtRAM. CácnoteF5chuẩnbị dướiđây làlịchsử.

---

## F5 đang kiểm chứng — checkpoint 27/10/2026

Đã có runner `scripts.run_f5`, login throttle đã gắn API/Retry-After/English; sửa CLS discovery bằng render nội dung public sớm và giữ scrollbar gutter. Workload `f5-measurement-20261025-b` hoàn tất28.160request/264cells/0errors, max10clientp95=248,101ms; **RAM chỉ đo launcher Windows nên chưa nghiệm thu budgetRSS**, runner đã sửa cây tiến trình, cần rerun. SQL16requests/4EXPLAIN; CLSmobile~.216→.044, desktop~.077; LCP cómẫu3.428s chưađạt. Interaction2s bị backgroundthrottle, không dùng làmINP.

F4source snapshot `output/final/f5/20261024/source-before`, supersession `output/final/f5/20261025/final-source-revision.json`; giữparentreceipt/F3/modelpins. 182tests gate trướcPASS; gatecuối25/10 có181PASS/3errors doDB AdminShutdown, cần kiểm lại. QA browser schema còn `qa_f5_browser_20261025_927b8a6d64284945a41e4be5cbede178`, state ởoutput/final/f5/20261025/qa-state.json. Chưa dọn schema này; API/ChromePIDcũ không còn khiresume27/10. DBbật lại27/10, phải dừng khi xong. Đọc checkpoint này trước các noteF5chuẩn bị cũ. F5/F6/F7/M5/M6 chưa nghiệmthu.

---

## F5 chuẩn bị — PASS; đo tải BLOCKED_RESOURCES, 24/10/2026

Đã tiếp bước F4: khóa workload tại `configs/final/f5.json`, thêm `scripts.prepare_f5`, `scripts.f5_measurements` và candidate `backend/app/login_throttle.py`. [QA](docs/testing/f5-preparation-20261024.md), evidence `output/final/f5/20261024/acceptance.json`. **26 unit tests PASS**; kiểm lại41file F4acceptance, serving payloads và codepins khớp. Không sửa API/UI/model/pointer/DB đang dùng.

Gate RAM2GiB không đạt: lần chốt **1,255–1,275GiB**, disk61,123GiB. Không bậtDB/API/browser/load, không hạ gate hoặc tắt ứng dụng người dùng. Workload khóa11choices×4support×(1+5+10clients)×2repeats×20requests/client = **28.160request dự kiến**, chưa chạy. Không có p50/p95/throughput/SQL/browser metrics mới.

Limiter candidate đã kiểm clock/concurrency/bounds/expiry/PII retention; **chưa gắn login route**, chưa có HTTP429/Retry-After/EN mapping hoặc Postgres security acceptance. Hàm tổng hợp giữ timeout/error/correctness failures, tách all-attempts và successful-only percentiles. Runner HTTP/SQL, browser profiling và tích hợp limiter còn phải triển khai/test khi resume; CLI prepare chỉ đọc/hash/preflight, không tự chạy benchmark.

**Tiếp:** đủ RAM→chạy `prepare_f5` vào namespace mới→snapshot source F4 trước mọi thay đổi→runner schema riêng/API8002 với resource monitoring→before/after cùng plan→wire limiter và negative HTTP tests→fullgate/browser/cleanup. F5 chưa nghiệm thu; F6/F7/M5/M6 còn mở. Các kết quả142tests/27browser bên dưới thuộc F4, không dùng làm bằng chứng đo F5.

---

## F4 serving và core UX — PASS local, 24/10/2026

Đã tích hợp bộ gợi ý mở rộng `f4-20261024-a` từ F3 seed42 cố định; không chọn seed/default theo test. [QA](docs/testing/f4-serving-20261024.md), [vận hành](docs/operations/f4-serving.md), acceptance `output/final/f4/20261024/acceptance.json`. API trả context/dataset/protocol/model/catalog version; UI chọn Gốc/Mở rộng, giữ sở thích ngoài catalog và báo số lượng.

**142 tests PASS/1 deprecation warning**, pip/Alembic/build/M1 audit PASS; 335 i18n calls; 41.020 rankings adapter replay exact trên 10 models. Chrome có **27 assertions PASS** ở các kịch bản chốt: 0/1/3/5 onboarding, draft VI/EN, reload, keyboard, 320/390/768/1440, CSS zoom200%, wishlist/hide xuyên context và simulated503/retry. Không coi đây là độ phủ toàn bộ hoặc chứng nhận WCAG.

Public import chỉ thêm450games (2.235→2.685), 4.347game_tags, 1modelversion/1experimentrun; không đổi hàng cũ. Catalog xếp hạng F4 gồm2.434game,11lựa chọn kể cả default. Bật→tắt→bật lại PASS, lần nhập lại0game; 7bảng account/profile/session/wishlist/hidden/event khớp tuyệt đối. Pointer `configs/f4-serving.json` active cho lần khởi động API tới; mặc định sản phẩm vẫn bộ Gốc. F3 accepted114files vẫn khớp. Source cha/snapshot/report/ZIP giữa kỳ không sửa.

QA schema và API/Chrome thử đã dọn; DB bật tạm được dừng lại, volume giữ. **Tiếp F5**: fresh resource preflight, profile API/SQL/frontend với workload/version cố định, raw latency/error/throughput và auth negative tests; chỉ tối ưu sau đo. Load/per-model peakRAM, screen reader/native browser zoom, máy độc lập/fresh install/backup restore/CI và F5–F7/M5/M6 còn mở. Các dòng F4NOTRUN bên dưới thuộc lịch sử F3.

---

## F3 offline full-V1 — PASS local, 24/10/2026

Đã tiếp tục sau freshRAM3,849–3,989GiB: run **`f3-20261023-b`** completed/audited, [QA](docs/testing/f3-offline-20261024.md), [modelcard](docs/research/f3-model-card.md), [kết quả](output/final/f3/f3-20261023-b/report/report.md). **114trials/3seeds/10models**, global lock trướcdevtest; **120.980ranking replay exact/360metricrows/126pairedCI**,61focusedregressiontestsPASS. RefitBPR/encoder/trainmatrices/Apriorirules exact. Peak sampledworkerRSS415,508MiB, hostmin1,712GiB,502,260worker-seconds; khôngAPIlatency/permodelRAM.

RunA capApriori200k failed trướctest; giữevidence/sourceR1. R2 chỉtăngcap300k theo train-only270.480paircandidatesmax, khôngđổi searchgrid/protocol/resourcecaps. MeanNDCG@10support5 Association.185439 soPopular.177560; bootstrap từngseed chưa hỗtrợ superioritychắcchắn. Popular dẫn support1/3; semantic/BPR/hybrids vẫnthấp hơnPopular. Không retune/switchdefault theo test.

145F2evidence/37payloads/oldML/config/encoder/servingpins giữ; khôngbậtDocker/API/đổiDB/UI/sourcecha/snapshot/formalreports. FullAPI/browser/build/freshSpark/load/freshmachine NOT RUN. **Tiếp F4** servingcontext/catalogversion compatibility, stage/audit/activation vàproductcontracts; F4–F7/M5/M6 chưađạt. Recheck chỉđọc bằng `scripts.verify_f3 --run output/final/f3/f3-20261023-b`; không ghi vào acceptedrun. Các mục NOTRUN/blockedF3 bên dưới là lịch sử.

---

## F3 chuẩn bị — PASS; huấn luyện BLOCKED_RESOURCES, 23/10/2026

Đã thực hiện bước tiếp sau F2: [QA](docs/testing/f3-preparation-20261023.md), plan `configs/final/f3.json`, CLI `scripts.prepare_f3`, evidence `output/final/f3/20261023/`. Hash145accepted evidence/37payloads/31pins PASS; khóa10comparators,3seeds và114trials **dự kiến, chưa chạy**. Sửa preflight Windows PDH để báo swap unavailable đúng thực tế.

**53tests PASS** (18preparation+35F2/M4/semantic/course), sau một lượt46PASS/1FAIL do sandboxTemp rename; lỗi và rerun workspaceTemp được giữ. Fresh RAMmin1,085GiB; gate lúc prepare min1,405GiB <2GiB, disk45,728GiB. Không hạ gate/kill apps; không bật Docker/API, không thay model/data/serving/sourcecha/snapshot.

**F3 chưa đạt:** chưa fit/tune/test/ranking metrics/activation; staged training/evaluation/audit runner chưa triển khai. Chỉ preparation CLI đã chạy thật. Tiếp: đủ RAM → kiểm lại namespace mới → triển khai/test/monitor runner và pin bổ sung source → khóa mọi seed trước development-test → audit cùng context. Không gọi53tests là chất lượng model hoặc full API/browser acceptance; toànF4–F7/M5/M6 còn mở.

---

## Bàn giao F2 đã chạy/nghiệm thu — 21/10/2026

Đọc STATUS đầu và [report](docs/testing/f2-context-20261021.md), [data card](docs/research/data-card-final.md), `output/final/f2/20261021-context/{verification,acceptance-manifest,acceptance-inputs}.json`. Primary `f2-l-20261021-a`, replay `f2-l-20261021-replay`;37payloadhashes exact, independent source/split/train-CSR/support-query/candidate audit PASS. Dataset ở `data/processed/final/f2/<run_id>`; dùng primary manifest SHA đã accepted cho loaders, không chọn replay theo chất lượng.

25.485users/2.869items/47.492pairs, traincatalog2.434/2.443/2.483, common test175/161/174.11 focusedF2+98fulltests PASS;12.098descriptors/run,36retentionrows/figure. Source/config/protocol/parentpins không cần sửa để chạy.2.053oldfiles/106sourcefiles và public12tables giữ; runtime5users/2.235games/7versions/7runs. OwnedAPI/DB/Desktop bật tạm đã tắt lại, volume còn; không activate F2, không Spark/train/quality/browser mới.

Tiếp F3: freshpreflight → freeze model/search config/budget/pinF2 → train-onlyfit/validationselection → lockallseeds trướcdevelopment-test → samecontext/candidates comparator+audit. RecheckF2 chỉ đọc, không `--record`, không overwrite namespace/old failedruns. [Bản đồ liên môn](docs/research/final-interdisciplinary-map.md) phân biệt context cũ/mới và phần chưa đo. ToànF3–F7/M5/M6 chưa đạt; các mốc dưới giữ lịch sử.

---

## Bàn giao chức năng/UI/UX — 21/10/2026

Đọc STATUS đầu và [QA](docs/testing/product-ux-20261021.md), `output/product-ux/20261021/verification.json`. Skill ui-ux-pro-max đã đọc/search có kiểm tra match; giữ MASTER, override mới `design-system/playnext/pages/product-ux.md`. Không đổi research context/protocol/metrics.

API mới `/api/me/hidden` GET/DELETE cho chính account, restore chỉ bỏ active hide; wishlist có q/sort/recent-title-popular và pagination sau filter. UI mới `LibraryTools.tsx`, `ResearchExplorer.tsx`, `types.ts`, `product-ux.css`; App/CourseLab/en tích hợp. Restore giữ draft, idempotent/version đúng, không tạo like và không reload catalog. Đổi text/aria phải tiếp tục t()/en; check_i18n hiện scan toàn TSX.

98tests/111browserchecks/i18n325/build/pip/Alembic/M1audit PASS, npm audit0 sau pin Vite6.4.5; override source-map-js1.2.2 giữ. Fresh receipts trong product-ux; các diagnostic attempts được giữ, không overwrite mốc audit/UI trước. ML/config/pointers/artifacts/formal reports bất biến; public DB giữ fingerprint. QA/API8002/accounts dọn, Docker/DB bật tạm đã dừng lại theo trạng thái đầu lượt; không reset volume.

Không nhận toàn M5/M6/F2–F7 đã xong. Tiếp product cần máy/browser khác, screenreader/200%zoom/load/usability/CI; tiếp nghiên cứu cần F2 resource gate/ủy quyền đã ghi rồi freeze context trước F3. Đừng tự chạy lại report/model chỉ vì UI mới. Muốn chạy demo bật Docker Desktop rồi start_local theo README.

## Bàn giao audit/sửa lỗi — 21/10/2026

Đọc STATUS đầu, [QA mới](docs/testing/project-audit-20261021.md), [lý thuyết/thuật toán](docs/research/theory-algorithm-audit-20261021.md) và `output/project-audit/20261021/verification.json`. Đã sửa all-hidden tag onboarding, bảo vệ output verifiers/wrappers, pin source-map-js1.2.2 và chỉnh mô tả BPR/CI/PySpark. **94tests/73browserchecks PASS**, i18n284, npm onlineaudit0, build/pip/Alembic/M1audit và replay3seedM4/semantic/course PASS. Không thay MLcore/config/protocol/metrics/servingpointers; formal/submitted artifacts giữ nguyên.

CLI M1/M4/semantic/checkM1/checkM3 mặc định không ghi acceptance; `--record` chỉ cho run/summary mới, từ chối file cũ trước chạy. Kiểm lại lưu `--output` hoặc `--output-dir` ngoài immutable run, không dùng chung file. `check_m2 --output <namespace-moi>/runtime.json` tự dùng child `<stem>-m1-audit.json`. README/generator in lệnh tái tạo mới có explicitrecord; không regenerate report cũ. `source-before` là backup source có chọn lọc, không chứa raw/env/volume.

DB public12tables giữ fingerprint, QA8002/schema/tài khoản dọn sạch, DB dự án đã dừng/volume còn. Docker Desktop vốn bật trước audit nên giữ nguyên, không tự mở lạiDB để làm tài liệu. Thực trạng này mới hơn mốc16/10. Khôngserver8000củalượt này.

F2-L context vẫn NOT RUN, không tự launch từ audit; F3/F7/M5/M6 chưa nghiệm thu. Bước nghiên cứu tiếp: fresh preflight và kiểm ủy quyền/resource gate trước F2, sau đó freeze commoncontext/replay và rerun mọi comparator ở F3. Không tune bằng dev-test đã xem. Máy độc lập, full load/security/usability/finaltest còn chưa chạy; Starlette/AnyIO deprecationwarning được giữ minh bạch. Các mốc dưới là lịch sử.

## Bàn giao báo cáo và Docker tắt — 16/10/2026

Người dùng yêu cầu tắtDocker và cập nhật báo cáo. Docker Desktop đã dừng, không có processDesktop/backend/build hoặcDB15432listener; không xóa volume. Không mở lại cho công việc tài liệu. Các mốc “API đang chạy” bên dưới là trạng thái lịch sử.

Bộ mới [final-progress-20261015](output/reports/final-progress-20261015/README.md), chỉnh16/10: Word/PDF26trang; IEEE/PDF6trang và LaTeX đầy đủ. Phạm vi tiến độ cuối kì đếncourse15/10, không đưa vào hồ sơ giữa kì. Tập trungdata mining, thuật toán/khái niệm, kết quả thật/âm, CI, localSpark, websitecuốivàcontributiontheophâncông. 148checksPASS/0FAIL,278fileđượcbảo toàn, refreshTOCnativeWordvàkiểmmọitrang. [QA](docs/testing/progress-reports-20261016.md), `output/report-qa/final-progress-20261015/verification.json`.

Không training/model/API/browserregressionmới, khôngđổi sourceứngdụng/data/artifact/pointer/parent/snapshot/ZIPgiữakì. ChưaF2context/F3rerun/F7/M5/M6/templategiảngviên. Tiếp quản đọcSTATUSđầu; chỉtiếpF2saukhiđủresourcegatevàủyquyềnđãghi, khôngtựlaunch từyêucầucậpnhậttàiliệu. RenderWorddùngprofiletạmriênggiữtrongQA vìcleanupWindowslongpath; không góiQA/tools/scriptsvàoarchivebáocáo.

## Bàn giao course extension — 15/10/2026

Người dùng đã giao bổ sung các phần ưu tiên từ trung bình trở lên sau lecture audit. Đã làm EDA/error/ablation/pairedCI, bounded Apriori và K-means với API/UI. Đọc [modelcard](docs/research/course-extension-model-card.md), [QA](docs/testing/course-extension-20261015.md), `experiments/course/course-20261015-b/{report.md,verification.json}` và `output/course-extension/20261015/verification.json`. Scope này hoàn tất local trên context M1; F2 tậpL vẫn NOTRUN, không tự gọi là F3/M5/M6.

RunB/fixedseed42 đang bật qua `configs/course-serving.json`. Defaultmodel/M4/semantic/livecatalog vàpublicDB cũ giữ nguyên. API8000 phục vụ bản mới; QA8002/schema đãdọn.80tests/284i18ncalls/28browserchecksPASS; independent audit9.490predictions/126CI/6.697assignments; modelcard giữkếtquảâm vàgiớihạn. RunA giữnguyên, B chỉđổi stability seeds101/102 độc lập, không đổi ranking metrics/tuningbudget.

File mới: `ml/course_{models,analysis}.py`, `ml/run_course.py`, `scripts/{verify,enable}_course.py`, `backend/app/course_service.py`, `frontend/src/CourseLab.tsx` vàCSS/English. CLI verifier mặc định chỉđọc; accepted A/B không overwrite, `--record` chỉcho run mới; recheckcó `--output` riêng. Đổi mô hình/source đãfreeze phải tạo run/audit mới vàenable pointer hợp lệ; khôngsửa artifact để vượt gate. Mới dùng cùng oldsample, không fit oldmodels lại hoặc đổi protocol.

Phần giảng dạy cònchưaápdụng (classifiers/PCA/advancedminers) không tựđộng trởthành việc cầnlàm. Bước tiếp nghiên cứu mởrộng vẫn F2 theoSTATUS, sauđóF3cùngcontext mới. Khôngchỉnh báo cáo/slide/ZIP giữa kì đểnhét extension; báo cáo kỹthuật mới ởmodelcard/report riêng. Chưa fullAPIload/usability/máyđộclập/finaldelivery.

## Bàn giao slide/script data mining — 15/10/2026

Dùng [bản mới](output/reports/midterm-20261015-datamining/README.md) và [report](docs/testing/midterm-presentation-datamining-20261015.md). 17slide chính+3backup, dự kiến11:20; khoảng87% cho data mining,35giâywebsite. Hùng1–8/17, Long9–16. Script12trang: bài nói1–7, Q&A8, hướng dẫn chạy/test9–12. Appendices không đọc trong10–12phút; thử lệnh trong working copy giữa kì riêng8001/15433, không snapshot/final API8000.

104checksPASS/0FAIL,7blocksPowerShellparsePASS; mọi slide/trang render và xem đầy đủ. Không app/tests/training/DB writes mới. ZIP mới15entries,CRC/readback/checksumPASS; gồm slide/script mới và Word/IEEE không sửa hash. Bản15/10 trước và các ZIP/application cũ giữ nguyên. Hướng dẫn ghi rõ wrapper/audit có ghi verification files, giữ logtimestamp và không gọi27tests lịch sử làPASS mới. Nguồn explicit recommendation flag được giải thích rõ thành positive-only representation, không đổi protocol.

Tiếp theo: tập có bấm giờ, kiểm native PowerPoint/máy trình chiếu, chạy appendix trong working copy trước demo và dùngPDF khi cần. F2context vẫnNOT RUN; không tự launch vì yêu cầu tài liệu. Chưa hoàn tấtF7/M5/M6/final reports.

## Bàn giao tài liệu giữa kì — 15/10/2026 (bản trước)

Người dùng chốt **giữa kì, tiếng Anh, 10–12 phút**. Đọc [hướng dẫn bộ tài liệu](output/reports/midterm-20261015/README.md) và [report kiểm chứng](docs/testing/midterm-documents-20261015.md). Đã tạo bản mới Word34trang/IEEE5trang, PPTX16slide (14chính+2backup), script7trang và PDF cho mỗi loại; ZIP chỉ tài liệu cùng checksum. Không sửa snapshot/ZIP/GitHub giữa kì, source cha hoặc data/model/DB cuối kì.

Script dự kiến10:40, gồm35giây demo. Hùng trình bày1–5 và14 (4:15), Long6–13 (6:25); cả hai đọc phần hỏi đáp. Contribution trong report là trách nhiệm được giao, không xác nhận phần trăm đóng góp quá khứ. Demo bản giữa kì API8001; ảnh dự phòng là bằng chứng đã ghi, không giả phiên mới.

119 kiểm chứng PASS/0FAIL;39 ô metrics chính và biểu đồ khớp frozen M1,66 mục TOC đúng trang, mọi trang/slide render và xem đầy đủ. Receipt/hashes ở `output/report-qa/midterm-20261015`. Native Word export từng treo; PDF cuối dùng renderer LibreOffice cục bộ có checksum, IEEE dùng Tectonic có sẵn, PDF slide từ render đã review. Chưa xác minh mở PowerPoint native, tập bấm giờ, template riêng giảng viên hoặc cài máy độc lập. Không app regression/experiment mới; các kết quả27tests ghi04/10 đúng lịch sử.

Bước kế cho nhóm: tập và đo10–12phút, kiểm API8001 trước lớp, xác nhận template. Chỉ sửa bản output mới rồi render/kiểm lại; không ghi đè báo cáo đã nộp. Nghiên cứu **F2 context vẫn NOT RUN**, không launch từ yêu cầu tài liệu; F3–F7/M5/M6 chưa nghiệm thu. Các khối bên dưới giữ lịch sử.

## Bàn giao UI mới — 12/10/2026

[Báo cáo UI](docs/testing/ui-refresh-20261012.md) · [Design system](design-system/playnext/MASTER.md) · [Acceptance](output/final/ui-20261012/verification.json).

Đã cải thiện tất cả màn hình hiện có trong frontend cuối kì bằng ui-ux-pro-max. Source/build mới nằm trong cuoi-ki; source cha và các bản giữa kì giữ nguyên. Đã kiểm thật 65 tests, build, i18n 211 calls và 70 browser checks PASS/0 FAIL. Report ghi rõ một credential comparison inconclusive có kiểm functional thay thế cùng các phần NOT RUN.

DB public hashes không đổi. QA schema, tài khoản admin QA và API8002 đã dọn; API8000/PID12496 đang phục vụ build cuối. 1.059 frozen evidence files được kiểm hash. Kiểm acceptance đã lưu bằng lệnh chỉ đọc:

    .venv\Scripts\python.exe -m scripts.verify_ui_refresh --run-dir output/final/ui-20261012

Không record/overwrite run này. Nếu source UI đổi, cần một QA run mới; verifier báo source hiện tại có khớp mốc đã lưu hay không. Runtime mới cũng dùng thư mục output mới. Không start chồng API8000 hoặc seed/reset DB để chạy UI.

F2-L vẫn chưa launch/build context. 11 fixture tests F2 đã PASS trong regression UI, không thay thế nghiệm thu F2. Chỉ tiếp nghiên cứu khi người dùng cho chạy lại và fresh gate đạt; UI không hoàn tất F3–F7/M5/M6. Các khối bên dưới giữ lịch sử05/10.


## Bàn giao F2 CHƯA CHẠY — 05/10/2026

Đọc [report F2](docs/testing/f2-report.md), [data card draft](docs/research/data-card-final.md), `configs/final/f2-l.json`, `output/final/f2/20261004-context/preparation-check.json`. Source/test syntax/hash đã kiểm; code compact reader/CSR/train-only splits-catalog-cases-candidates/audit/replay/publish/figures/acceptance mới **chưa kiểm hành vi**.11 test cases chưa chạy; chưa context published, không F2 verification PASS.

RAM launch0,82–0,91GiB < F2 gate2GiB; giữ failed manifests `f2-l-20261004-a/b`. Người dùng yêu cầu giữ ứng dụng hiện tại, bàn giao chưa chạy. Không chạy lại hoặc hạ budgets/kill apps; khi được yêu cầu tiếp tục mới đo fresh RAM và dùng run IDs mới. Dự kiến `f2-l-20261005-a/replay`, acceptance-inputs chỉ planned, cập nhật nếu IDs khác. Không dùng failed IDs hoặc gọi `verify_f2 --record` trước tests/build/replay/figures/regression/docs đạt.

Source reader dự kiến kiểm Parquet hashes + compact canonical F1 đọc từ persisted Parquet, byte/row gates; không fresh Spark dưới4GiB. Train-only loader yêu cầu accepted dataset manifest SHA, không trả held-out cases. Protocol v1/user split70/15/15/seeds42–44/full-catalog/support1/3/5 nested/zero-history riêng; các counts F2 train/retention/candidates chưa đo. Không gọi dataset/context mới là untouched final test.

DB đã phục hồi từ stopped bằng Compose/volume cũ; API/DB/model probe PASS.1.059 frozen S/scale evidence hashes,196 historical files giữ. Parent/snapshots/ZIP/remote/ML old artifacts không đổi; không seed/reset/train/activate/default switch. CLI tiếp quản trong report được gắn rõ **dự kiến, chưa chạy thành công**. Bước tiếp vẫn hoàn thành F2 rồi mới F3 all-model reruns.

## Bàn giao F1 scale M/L — 04/10/2026

Đọc [report scale](docs/testing/f1-scale-report.md), `output/final/f1-scale/20261004T145500Z/verification.json`, `configs/final/f1-m.json`, `f1-l.json`. F1 local S/M/L đã đạt: M20k và L25.485; parity8/8, 5 bảng Parquet, plans/events99 stages/run, số đo time/RSS/cgroup/task I/O, L fresh-JVM restart exact và completed conversion reuse. 54 tests và runtime gates PASS; DB/model serving giữ nguyên. Scope lượt kế tiếp là **F2 context freeze**, chưa training/F3 hoặc activate ETL vào API.

Từ root chạy read-only: `.venv\Scripts\python.exe -m scripts.verify_f1_scale --run-dir output/final/f1-scale/20261004T145500Z`. L output: `data/processed/final/f1/f1-l-20261004-a/parquet/`; canonical/report: `experiments/final/f1-l-20261004-a`. Đây là ETL game set, chưa là train-only catalog/splits/candidates của F2. L eligibility trước split1/3/5:10.023/3.584/1.365; giữ2.358 zero-positive; cần báo retention sau catalog filtering.

CLI reproduce ở đầu README; image mới `playnext-f1-scale:20261004`, ID/provenance/context hashes trong scale `environment.json`. Source cgroup monitor hỗ trợ v1/v2 và tự abort RSS; guard smoke exit86 đã chạy. JDK vẫn pin local cached image ID, chưa xác nhận fresh machine. New run/conversion/context luôn namespace mới; không overwrite completed/failed/incomplete. Converter mới không resume S cũ do code fingerprint khác; S/F0 evidence giữ bất biến và verifier kiểm read-only. Không gọi `verify_f0 --record` hoặc refresh pin để thay lịch sử.

F2 phải khóa dataset/card/train-only catalog/splits/candidates/config/protocol và leakage tests trong namespace mới trước F3 all-model reruns. Không dùng query/test cho train/profile/tuning/onboarding; BPR support-only/fixed items; validation chọn config; test M1 đã xem. Không so scores khác dataset để gọi model gain. V2 recommend gate vẫn blocked. Không sửa parent/giữa kì/DB/serving, không package/publish final nếu chưa đạt F7. Phần bên dưới là lịch sử S/F0.

## Bàn giao F1 pilot — 04/10/2026 (lịch sử)

Đọc [report F1](docs/testing/f1-report.md), `output/final/f1/20261004T133500Z/verification.json`, `configs/final/f1-pilot.json` (F0 frozen) và `configs/final/f1-docker.json`. F1 S5k/fixture/restart đã nghiệm thu parity8/8, Parquet/plan/events/RSS/I/O/resume thật; M/L chưa đo. Tiếp scaleM/L sau gate mới rồi F2 contextfreeze; không training/F3 hoặc activatepilot vàoAPI ở lượt tiếp quản.

CLI từ root: `.venv\Scripts\python.exe -m scripts.verify_f1 --run-dir output/final/f1/20261004T133500Z` kiểm read-only. Lệnh reproduce/lock/Docker ở đầu README. Run mới luônID mới, không overwrite completed/failed/incomplete. `convert_f1` completed-reuse14chunks, kiểmfingerprint/hash/count; Sparkfailedstage phải rebuilt namespace mới, không appendParquet. Parquet thực nằm `data/processed/final/f1/f1-s-20261004-a/parquet/`; reports `experiments/final/<run_id>`.

Linuximage hiện `playnext-f1:20261004`, exactID trongf1-docker.json; Python3.11.17/Java17.0.15/Spark4.0.4. Native.venv-bigdata đãlock/pipcheck nhưng HadoopWindowsfail, không tảiwinutils. Dockercontext allowlist chỉcode/deps/JDK; containersjob networknone/2CPU/2GiB/--rm, khôngmountenv/raw/DB. JDKcopy từimageMavencached, localIDkhôngportable registrydigest; máy khác chưa nghiệm thu.

DB cuối kì đã dừng trước lượt, đãstartđúnggame-recommender-db-1/volume cũ; API8592/8000 giữrootcuoi-ki. DB4users/2235games/7versions/7runs trước-sau giống nhau. KhôngstartmidtermDB hoặcđổiAPI8001. 51tests/Alembic/build/pip/M1audit vàHTTPprobePASS; frontend/modelsourcekhôngđổi.

F0 evidence/plan và196historicalfiles giữhashes. F0 verifier cũ khóa cảlivingdocs: sauF1 dùngverify_f1 đểkiểmimmutableF0+F1, không chạyverify_f0rồiđèbaseline mới. Giữ nguyênsourcecha/snapshots/ZIP/remote; chưaGitcuốikì. Khôngxuấtdata/raw/env/venv/Dockerlayers tronggói. PackagingF7 cần cậpnhậtallowlistDocker/evidence vàverifyextractedpackage; lượtF1 khôngđóngZIP.

## Bàn giao F0 — 04/10/2026

F0 đã nghiệm thu phạm vi audit/runtime/resource/data sample/gap matrix/pilot specification. Đọc [báo cáo F0](docs/testing/f0-report.md), [ma trận](docs/final/upgrade-matrix.md), `output/final/f0/20261004T123500Z/verification.json`, `configs/final/f1-pilot.json`. Tiếp tục **F1**, giữ BPR/semantic đã audit. Các mục dưới là lịch sử trước F0.

API8000 hiện chạy bằng uvicorn từ cuoi-ki, source/PID/launcher/static đã kiểm. DB15432/Compose game-recommender dùng volume cũ; không reset/seed. Giữa kì8001/15433 giữ nguyên. Không launch chồng server8000 hoặc kill toàn Python. F0 tạo một QA account riêng với saved5/wishlist1/hidden1; password không ghi/bàn giao, không đổi tài khoản cũ.

46 tests/pip/Alembic/build/M1 audit/i18n197/semantic ONNX và guided browser đạt; Vite pin6.4.3/npm audit0. Kiểm runtime lần mới dùng `python -m scripts.check_m2 --output output/final/<run_moi>/runtime.json` để giữ evidence cũ. Kiểm F0 đã freeze: `.venv\Scripts\python.exe -m scripts.verify_f0 --run-dir output/final/f0/20261004T123500Z` (lần sau chỉ đọc/hash evidence).

F1 dùng V1 recommend boolean + metadata pins, seed104, S5k trước. V2 prefix thiếu recommend nên không dùng policy cũ. RAMmin3,38GiB chưa đạt gate4GiB: chạy resource_preflight mới trước cài/launch Spark, không tự dừng apps/DB để vượt gate. Pilot candidate PySpark4.0.4/Java21/Python3.11, local[2]/driver1g/process-tree cap2GiB; lock/install/ETL/parity/resume chưa thực hiện. Config có budgets/S-M-L/staging/failed-run policy.

196 protected files giữ nguyên; không sửa source cha, giữa kì/ZIP hoặc remote giữa kì. Chưa có Git/remote cuối kì. F1–F7/M5/M6, API load/CI/restore/rollback/fresh-machine/final reports còn mở.

## Tiếp quản thư mục cuối kì — 04/10/2026 (lịch sử trước F0)

Giao việc nâng cấp tiếp theo bằng `PROMPT_NANG_CAP_CUOI_KI.md` (có prompt khởi động/tiếp tục cuối file). Nếu chưa có F0 evidence thì audit/preflight/sample data đến nghiệm thuF0 rồi bàn giao; những lần tiếp tục đi theo STATUS. Đọc prompt cùng đặc tả gốc, không coi các artifact đề xuất hoặc performance targets là đã làm/đã đo. M4/semantic giữ nguyên, PySpark và M5/M6 còn cần thực hiện.

Thư mục hiện tại là project root cuối kì. Đọc `STATUS.md`, `DECISIONS.md`, `KE_HOACH_GOI_Y_GAME.md` và `FINAL_WORKSPACE.md`; mọi lệnh chạy tại đây. M0–M4/BPR/hybrid và semantic đã có source/data/artifacts/evidence copy nguyên; không train lại chỉ vì đổi vị trí. Bước tiếp theo vẫn preflight tài nguyên → pilot dữ liệu phiên bản riêng → PySpark; M5/M6 chưa đạt.

Source cha giữ làm đối chiếu trước khi tách. Snapshot/checkouts giữa kì nằm ở `../submissions`, ZIP nộp ở `../releases`; không nâng cấp trong đó hoặc push cuối kì vào remote giữa kì. Chưa tạo Git/remote riêng cho cuối kì. Dùng DB Compose `game-recommender`/15432 hiện có và API8000; một bản cuối kì chạy mỗi lần. `.env` copy local, không trao đổi secrets; venv/node_modules được cài lại. Handoff vẫn dùng allowlist; không đưa data/artifacts/private env/DB vào ZIP.

## Repository GitHub giữa kì — 04/10/2026

Đã publish bản sạch lên https://github.com/bahungTDTU/Data-mining-mid, commit `6be811d0dbfe02bcc77b1b2fde060666d985d3b4`, main. Checkout riêng `../submissions/github-midterm-20261004`; không khởi tạo Git trong workspace cuối kì. Git có77files: 74file source/reports từ ZIP nguyên byte, ignore/attributes và manifest mới. Bảo toàn các ZIP/snapshot cũ. Không đưa Markdown/hướng dẫn/AI agent, secrets, data/artifacts hoặc M4+ lên repo.

Ruleset24450899 active: 1approval/PR, dismiss stale reviews, approval lần push cuối bởi người khác, resolve threads; chặn xóa/force push main. Admin bypass qua PR, không trực tiếp. Chưa bắt CI/signature. Sau này sửa bản giữa kì bằng nhánh riêng/PR; cần quyền Write cho đồng đội để approval được tính. Username đồng đội chưa cung cấp nên chưa mời tài khoản nào. Người nhận phải tái tạo data/models và kiểm độc lập; hướng dẫn setup local giữ ngoài repo. Evidence `output/github-midterm/`, Git hashes/remote commit/effective rules đã kiểm; tests ứng dụng không chạy lại trong lượt publish.

## Gói nộp sạch theo yêu cầu mới

Gửi `../releases/Playnext_Midterm_Group6_20261004_Submission.zip` kèm `.sha256` để nộp. Có Word34trang contribution/PDF và IEEE5trang/LaTeX; 74files đã kiểm checksum, không có Markdown/hướng dẫn/prompt/AGENTS hoặc tài liệu nội bộ. Hướng dẫn cài ở README bản reviewed bên ngoài ZIP; data/model artifacts cần tái tạo. ZIP reviewed04/10 cũ giữ nội bộ. Code/nghiên cứu giữa kì không đổi.

## Rà soát giữa kì04/10/2026

Bản sửa nộp mới: `../submissions/midterm-20261004/project`; ZIP `../releases/Playnext_Midterm_Group6_20261004_reviewed.zip`. Không ghi đè bản30/09. Sửa test hard-code run_id, va chạm cookie với bản cuối kì và verifier báo cáo thiếu log/tự ghi evidence. Tái tạo baseline từ raw local đã pin;36rows metrics/cases/splits giống run gốc;27tests/Alembic/pip/build/audit đạt với run mới. Npm audit0. Browser cookie độc lập/reload/5support/mobile390 đạt. Báo cáo Word33/IEEE5trang giữ nội dung,39giá trị khớp, render/xem lại; chưa xác nhận template giảng viên hoặc máy độc lập. Phân công Hùng dữ liệu/thuật toán, Long đánh giá/tái lập/demo và kiểm chéo ở `PHAN_CONG_GIUA_KI.md`; không khai báo đóng góp lịch sử. Evidence `../submissions/midterm-20261004/verification.json`, review `project/docs/testing/review-20261004.md`. Bản mới chỉ sửa lỗi giữa kì; workspace chính tiếp tục cuối kì theo STATUS.

## Bản nộp giữa kì riêng 30/09

Đã đóng `../releases/Playnext_Midterm_Group6_20260930.zip` kèm SHA-256; source giữa kì và báo cáo cập nhật nằm ở `../submissions/midterm-20260930/project`. Đọc README_SUBMISSION trong thư mục cha. Không dùng bản nộp này để tiếp tục M4/semantic/PySpark. Workspace hiện tại vẫn là bản cuối kì; tiếp tục theo STATUS mới. ZIP không kèm data/models hoặc credentials; cần setup theo hướng dẫn riêng. Reports cũ trong output/reports giữ nguyên để đối chiếu; bản nộp mới lấy reports trong submissions.

## Bổ sung bàn giao 30/09 — semantic đã hoàn thành

Đọc trạng thái mới ở đầu STATUS và docs/research/semantic-model-card.md. Chạy theo mục Semantic extension trong README: tái tạo/audit M4, cập nhật parent IDs trong configs/semantic.json, tạo venv offline từ lock, tải encoder theo hash, encode/evaluate/audit/report rồi import DB. Restart backend sau khi bật demo. Gói source không chứa encoder, data/model artifacts hoặc configs/semantic-serving.json; không thể chỉ giải nén rồi chạy ngay. Giữ nguyên báo cáo/snapshot giữa kì. Phần tiếp theo là preflight mới và pilot dữ liệu/PySpark; không chạy lại tuning dựa trên development-test đã xem.

# Bàn giao cho đồng đội và coding agent

## Điểm bắt đầu

Đọc `AGENTS.md` → `STATUS.md` → `DECISIONS.md` → `KE_HOACH_GOI_Y_GAME.md`. M0–M3 đã hoàn thành; UI/UX đã nâng cấp thêm. Tiếp theo là M4 nghiên cứu, không mặc định mọi mục M5 đã đạt. Báo cáo giữa kì: `docs/research/midterm-report.md`; UI: `docs/testing/ui-ux-report.md`.

## Kiểm tra gói nhận được

Gửi ZIP `releases/playnext-handoff-<timestamp>.zip` và file `.sha256` cùng tên. Người nhận đối chiếu `Get-FileHash <zip> -Algorithm SHA256` với file checksum, rồi giải nén vào thư mục mới. Trong project chạy:

```powershell
py -3.11 scripts/package_project.py --verify 'DUONG_DAN_DEN_FILE_ZIP'
```

ZIP có `HANDOFF_MANIFEST.json` với checksum từng file. Không có `.env`, database/tài khoản app, raw/processed, artifacts, venv/node_modules; các screenshots là bằng chứng QA. Đây là source handoff, không phải backup production hoặc Git tag.

## Cài từ gói source

Cần Python3.11, Node/npm, Docker Desktop Linux containers và mạng để tải packages/data. Chạy trong thư mục đã giải nén:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend/requirements.lock
powershell -ExecutionPolicy Bypass -File scripts/download_data.ps1
.venv\Scripts\python.exe -m ml.run
.venv\Scripts\python.exe scripts/setup_local.py
```

Lấy `run_id` mới từ `experiments/m1/latest.json`, mở `.env` và sửa `MODEL_RUN_ID` thành run đó. Không dùng ID artifact của máy người gửi nếu chưa tái tạo artifact. Giữ DB password ngẫu nhiên vừa sinh. Sau đó:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1
# Terminal thứ hai:
.venv\Scripts\python.exe -m scripts.check_m2
```

Mở http://127.0.0.1:8000, đăng ký tài khoản mới. Admin dashboard: `.venv\Scripts\python.exe -m backend.admin email-cua-ban@example.com`, đăng nhập lại. Dừng app Ctrl+C, DB `docker compose stop db`; không xóa volume nếu cần giữ tài khoản.

Nếu dùng PostgreSQL riêng: cấu hình DATABASE_URL có psycopg trong `.env`, chạy start_local với `-LocalPostgres`. Khi Docker chưa bật, khởi động Docker Desktop trước; không factory-reset hay xóa volume để vượt lỗi. File .env riêng mỗi máy, không trao đổi password qua source.

Benchmark M3 mặc định trỏ run giữa kì cũ. Trên máy mới dùng `-m scripts.benchmark_m3 --run <run_id_moi>`, sau đó `-m scripts.report_m3`. Một số tests/benchmarks ràng buộc sample20k/seed42 theo kế hoạch; nếu thay dữ liệu phải cập nhật có bằng chứng, không sửa assertion chỉ để pass.

## Prompt giao agent khác

```text
Đọc AGENTS.md, BAN_GIAO.md, STATUS.md, DECISIONS.md và KE_HOACH_GOI_Y_GAME.md.
Kiểm tra code, môi trường và bằng chứng hiện có; nếu source mới giải nén, tái tạo
data/artifacts và cấu hình MODEL_RUN_ID theo BAN_GIAO trước kiểm chứng.
Tiếp tục STATUS: semantic embeddings rồi mở rộng dữ liệu/PySpark sau preflight.
Không ghi đè thay đổi người dùng; giữ protocol và snapshot giữa kì.
Không dùng query/test cho training/profile/tuning/onboarding; BPR fold-in chỉ support.
Thực hiện triển khai và kiểm chứng thật, giữ cả kết quả không cải thiện.
Cập nhật STATUS/DECISIONS/acceptance với lệnh, kết quả, giới hạn và bước tiếp theo.
Dừng tại milestone được giao; không coi UI upgrade là toàn M5 đã hoàn thành.
```

## Tạo gói mới

Chạy `powershell -ExecutionPolicy Bypass -File DONG_GOI_DU_AN.ps1`. Script dùng Python stdlib, không cần venv. Mỗi lượt tạo ZIP riêng, tự đọc lại tất cả file và checksum; không ghi đè gói cũ. Để thêm loại file mới, sửa allowlist `scripts/package_project.py` và kiểm tests trước đóng gói.

M4 demo: sau tái tạo/audit M4, chạy `python -m backend.seed_m4 --enable-demo` và restartbackend. Pointerlocal configs/m4-serving.json không vàoZIP; không dùngrunIDmáyngườigửi khi thiếuartifact.
