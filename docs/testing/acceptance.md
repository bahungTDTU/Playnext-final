## Bản nộp cuối kì · 13/12/2026

[ZIP nhóm 6](../../releases/Playnext_Final_Group6_20261213.zip) · [SHA-256](../../releases/Playnext_Final_Group6_20261213.sha256) · [Chạy trên Windows](../../SUBMISSION.md) · [Báo cáo TDTU/FIT](../../output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf)

Chương 7 trong bản 41 trang có demo ba phút, BA và kết quả Discovery ở trang PDF 32–34. Đã đối chiếu 350 file sau giải nén trên máy phát triển với venv và DB Docker mới. Legacy và F3 sẵn sàng, Course Lab hoạt động, đủ 2.741 game. Chrome xác nhận nguồn cơ chế chơi, hai trang đầu Sports không trùng game, xem thêm đủ 19 game và cập nhật rồi rút lô Dying Light. Gate đạt 207 test, 1 cảnh báo. Chưa thử trên máy thứ hai. [Biên bản theo checksum ZIP](submission-20261213.json).

## Đa dạng Sports · 13/12/2026

Sports ngoài gu đạt 10 tổ hợp thể loại thực chất trong top 10, độ đa dạng 0,553 → 0,577 và 0 game trùng với Phù hợp với tôi. Bảy hồ sơ còn lại giữ nguyên thứ tự. p95 Sports 9,63 → 10,17 ms. p95 của bốn truy vấn tham chiếu 49,80 → 45,80 ms. Gate 207 test, 1 cảnh báo. [Bảng tám hồ sơ và evidence](catalog-refresh-20261213.md).

## Kiểm lại tám hồ sơ ngoài gu · 13/12/2026

Ngoài gu trên cùng catalog 2.741 game. Racing ít metadata nhận 10/10 gợi ý có căn cứ. Portal lọc Sports giảm từ 3 game trùng xuống 0 trong top 10, độ đa dạng thể loại giảm 0,594 → 0,553. Sáu top ngoài gu còn lại giữ nguyên thứ tự. Gate 206 test, 1 cảnh báo. [Báo cáo trước/sau và bằng chứng Chrome](catalog-refresh-20261213.md).

## Làm giàu catalog và Discovery · 13/12/2026

Đạt trên DB phát triển và DB QA riêng. Đã kiểm publish 50 mới + 101 cập nhật, replay 151 unchanged, rút lô chọn lọc, sửa dữ liệu quan sát cũ/thiếu, Chrome trước/sau khi nhập, 8 hồ sơ cố định và so latency trước/sau. Gate cuối 204 test, 1 warning. Chưa đo hài lòng người chơi thật và tải đồng thời. [Báo cáo, số liệu và demo](catalog-refresh-20261213.md) · [Gate cuối](catalog-refresh/gate-passed.json).

## Khám phá game và mở rộng catalog · 12/12/2026

Đã kiểm 6/6 game mới trên giao diện, nhập lặp, rút lô, thứ tự ngày/điểm, đường đi của Portal tới gợi ý ngoài gu, hành động lưu/ẩn và quyền Research. [Bảng nghiệm thu, ảnh và giới hạn](discovery-20261212.md). Gate local 196 test và 368 lời gọi i18n. Demo dùng Chrome 1440×960 và 390×844.

## Kiểm tra hai trang bìa TDTU · 09/12/2026

- [x] Word và PDF có bìa chính và phụ bìa bằng tiếng Anh. Hai ảnh logo nhúng khớp với ảnh của Mẫu 1E và 2E. Phụ bìa có giảng viên, lớp, nhóm và MSSV của hai tác giả.
- [x] Đã xem bản render hai trang bìa, kiểm mục lục và đối chiếu 36 trang tiếp theo. Cả chữ và ảnh render đều khớp với bản PDF trước. [Biên bản QA](../../output/reports/final-20261128/qa/detailed/validation.json).

## Tải ảnh bìa Steam · 01/12/2026

- [x] Tái hiện 404 cho ba App ID và ghi nhận lỗi kết nối TLS tới CDN Steam trước khi có phản hồi HTTP. API mới trả 200 JPEG cho đủ 12 bìa ở trang 6.
- [x] Chrome xác nhận ba bìa 460 × 215 ở danh sách và chi tiết. Portal đạt trên viewport 390 × 844. Đổi sang tiếng Anh giữ bản nháp tìm kiếm, tải lại giữ ngôn ngữ. Khi giả lập lỗi ở cả hai nguồn, danh sách và chi tiết cùng hiển thị chữ P.
- [x] `scripts/check_m2.py` đạt 192 test, kiểm dependency, migration, build và audit M1. i18n đạt 335 lời gọi dịch tĩnh. Readiness HTTP của cả Original và Expanded trả 200 sau khi nạp bản sửa. [Biên bản](artwork-20261201.md)

## Tài liệu trình bày Playnext cho một người, bản v2 · 30/11/2026

- [x] Đã kiểm yêu cầu chỉnh sửa của 12 slide. Chữ trên slide tối thiểu 11 pt. Biểu đồ đường gốc có 4 chuỗi, giữ số trong Excel nhúng và hiển thị NDCG đến 3 chữ số thập phân.
- [x] Đã xuất 12 ảnh bằng PowerPoint, chỉnh nhãn biểu đồ và kiểm lại. Lời thoại khớp 12 Speaker Notes và giữ lịch 15 phút. Đã đối chiếu SHA-256 của hai tệp gốc.

[Kiểm chứng](solo-presentation-20261130.md#bản-v2) · [Receipt v2](../../output/reports/final-solo-20261130/acceptance-v2.json)

## Tài liệu trình bày Playnext cho một người · 30/11/2026

- [x] PowerPoint tiếng Anh 12 slide. Lời thoại trong 12 Speaker Notes khớp kịch bản riêng. Lịch 900 giây gồm 90 giây demo.
- [x] PowerPoint xuất đủ 12 ảnh. Đã kiểm bố cục, sửa tỷ lệ ảnh bìa và tăng cỡ chữ các khoảng bootstrap.
- [x] Xác nhận Bộ Gốc local sẵn sàng. Slide demo có ảnh danh mục và lời thoại dự phòng.
- [ ] Tập nói và chạy thử demo có đăng nhập trước buổi bảo vệ.

[Kiểm chứng](solo-presentation-20261130.md) · [Receipt](../../output/reports/final-solo-20261130/acceptance.json)

## Khôi phục website local · 30/11/2026

- [x] Build frontend, migrate PostgreSQL mới, đối chiếu SHA-256 đầu vào Steam và kiểm độc lập run M1 mới.
- [x] Trang chủ và readiness Bộ Gốc trả 200. Danh mục có 2.235 game. Đăng ký, đăng nhập, sở thích, gợi ý và đăng xuất đạt qua HTTP. Tài khoản kiểm thử đã dọn.
- [ ] Phục hồi tài khoản cũ và Bộ Mở Rộng F3 từ bản sao lưu. Readiness F3 hiện trả 503. Các tùy chọn M4, Semantic và Course cần artifact local tương ứng.

[Biên bản khôi phục](local-restore-20261130.md)

## Đồng bộ mã nguồn và tài liệu lên GitHub · 29/11/2026

- [x] Kiểm tra qua GitHub API xác nhận `bahungTDTU/Playnext-final` là repo riêng tư, nhánh mặc định `main`. Lịch sử trước bản đồng bộ kết thúc ở `ac410e1`.
- [x] Kiểm cây tệp trong Git index, quét các giá trị bí mật của cấu hình local và đối chiếu tám SHA-256 với hai biên bản của bộ tài liệu 28/11. Dữ liệu Steam, bundle đã train, volume và kết quả chạy thô ở workspace local.
- [x] `pytest tests -q` đạt 164 ca và `node scripts/check_i18n.cjs` đạt 335 lời gọi dịch tĩnh. CI của từng commit dùng catalog tổng hợp. [GitHub Actions](https://github.com/bahungTDTU/Playnext-final/actions/workflows/final-regression.yml)

Kiểm trên máy người nhận và đóng ZIP nộp bài là hai mục còn mở của F7.

## Báo cáo chi tiết theo bố cục học phần CNTT · 28/11/2026

- [x] Word và PDF tiếng Anh 37 trang có mục lục, danh mục hình/bảng, công thức, ví dụ đã giải, đánh giá thí nghiệm, sơ đồ kiến trúc và tài liệu tham khảo.
- [x] Đối chiếu 40 ô điểm chính, 16 ô nhóm ít lịch sử, 18 ô chất lượng/độ phủ/đa dạng, 15 ô theo nhóm phổ biến và 3 cấu hình k đối với seed 42. Đã mở bản render của Word, đối chiếu bốn cosine thực và chạy lại ví dụ mini trong môi trường Playnext.
- [ ] Đối chiếu quy cách riêng của lớp nếu giảng viên cung cấp mẫu. Đóng gói để sau theo yêu cầu nhóm.

[Hồ sơ kiểm chứng](../../output/reports/final-20261128/qa/detailed/validation.json)

## Bộ tài liệu Data Mining sau chỉnh sửa · 28/11/2026

- [x] Báo cáo 6 trang và bản IEEE 2 trang, sơ đồ biến đổi, kết quả EDA, luật Apriori, phân cụm Course và kết quả theo nhóm. Các bảng chính, nhóm ngắn và độ phủ trong Word đã đối chiếu số đo F3.
- [x] 12 slide có ghi chú và lịch Hùng/Long 450 giây mỗi người. Demo chiếm 90 giây trong phần Long. Word và PowerPoint đã xuất trực quan để kiểm bố cục. Phạm vi CI trong tài liệu khớp biên bản.
- [ ] Đóng gói và kiểm máy người nhận để sau.

[Bản đã xác minh](../../output/reports/final-20261128/README.md) · [Biên bản](../../output/reports/final-20261128/validation.json)

## Rà soát môn Data Mining · 28/11/2026

- [x] Verifier F2 và F3 đạt. Đã tính lại Recall@10, NDCG@10 từ 120.980 danh sách và kiểm 40 ô số của Bảng 1 bản Word.
- [x] Verifier Course đạt cho 9.490 dự đoán, 126 khoảng bootstrap và 6.697 lượt gán game vào cụm qua ba seed. 164 test local trong thư mục `tests`, frontend build và i18n đạt.
- [ ] Cập nhật cách ghi chỉ số, các kết quả khai phá dữ liệu trong báo cáo/slide và trạng thái CI trong tài liệu. Đóng gói và chạy trên máy nhận chờ đợt bàn giao.

[Đánh giá và bằng chứng](data-mining-readiness-20261128.md)

## Nghiệm thu phạm vi local · 10/11/2026

- [x] Khởi động Windows với `-LocalPostgres -Port 8011` trên PostgreSQL trống. Readiness hai bộ đạt, catalog có 2.685 game và registry có bốn run phục vụ.
- [x] Khởi động qua Compose trên project và volume mới. Trang web cùng readiness hai bộ trả 200. Đã dọn project và volume QA.
- [x] 44 ca API cho 11 lựa chọn Bộ Mở rộng ở support 0/1/3/5. Kiểm phân quyền Research/Course Lab, 9 bước Chrome mobile và dữ liệu tách theo tài khoản. Bootstrap lặp cho hash hàng đã đối chiếu giống nhau.
- [x] Hồi quy local 190 test, một cảnh báo deprecation từ phụ thuộc, migration, frontend build, audit M1 và 335 vị trí dịch. Phục hồi 13 bảng và kiểm rollback/bật lại Bộ Mở rộng trên DB đã restore.
- [x] Kiểm integrity F3 đọc lại 114 tệp đã nghiệm thu, gồm biên bản 120.980 xếp hạng và 360 dòng metrics.
- [x] CI hosted trên commit `ac410e1` của lượt trước đã đạt với fixture tổng hợp. Kết quả local ở trên áp dụng cho launcher hiện tại.

Screen reader ngoài phạm vi lượt này. Đóng gói, kiểm cài trên máy người nhận và nghiệm thu M6 để sau.

[Launcher](../../output/final/local-20261110-01/verification.json) · [Compose](../../output/final/local-20261110-01/compose-verification.json) · [Hồi quy](../../output/final/local-20261110-01/f6-regression/runtime.json) · [Phục hồi](../../output/final/local-20261110-01/f6-regression/f6-verification.json) · [F3](../../output/final/local-20261110-01/f3-integrity.json) · [CI](../../output/final/f6/20261110-01/hosted-ci/latest-runs.json)

## Kiểm chứng sau sửa cuối kì — 09/11/2026

- [x] F5 local. Chrome foreground 20/20 dưới ngưỡng LCP và CLS. Tải API 28.160 request, 0 lỗi và p95 10 client lớn nhất 264,167 ms.
- [x] F6 local. 190 test, migration, build, i18n, readiness hai context, backup/restore và rollback. Chrome mobile kiểm hai tài khoản và phản hồi wishlist đến muộn.
- [x] Báo cáo tiếng Anh Word/PDF và IEEE, slide và demo 15 phút, phân công hai người 50/50.
- [ ] CI hosted, kiểm screen reader độc lập, cài máy người nhận và nghiệm thu gói nộp. Đóng ZIP hoãn theo yêu cầu. M6 còn mở.

[Biên bản kiểm chứng](final-remediation-20261109.md)

## Rà soát nghiệm thu cuối kì — 09/11/2026

- [x] 166 test không cần PostgreSQL, build frontend, 335 vị trí dịch, kiểm dữ liệu F1/F2 và integrity F3.
- [x] Adapter F4 tái đối chiếu 41.020 lượt gợi ý. ZIP bàn giao khớp manifest 602 tệp.
- [ ] F5. LCP 4/20 mẫu vượt 2,5 giây. HTTP integration, migration, browser và load chưa chạy lại ngày 09/11.
- [ ] F6 và M5. Cần cài mới, CI/E2E, readiness và diễn tập phục hồi PostgreSQL trên môi trường độc lập.
- [ ] F7 và M6. Cần gói tái lập được trên máy khác, tài liệu cuối kì và xác nhận rubric/template. ZIP hiện là gói handoff source.

[Ma trận 16 tiêu chí và evidence](final-readiness-20261109.md).

## LCP stability and documents — 01/11/2026

- [x] Fixed20samples executed31/10, allattempts andtraces retained.
- [ ] LCP2500ms target:4/20FAIL; fullF5notaccepted.
- [x] Englishreport8pages and two-speaker15minutescript6pages rendered and visuallychecked.
- [x] Publicdata preserved and QAruntimecleaned.

[Evidence](f5-stability-20261031.md).

## Browser 31/10/2026 — bổ sung

- [x] Mobile viewport390×844, catalog draft VI/EN, reload locale, cache/fallback runtime.
- [x] 6 trace desktop cache hit/miss có focus/visibility.
- [ ] LCP stability/full F5: outliers cũ chưa giải thích; không quy fast rerun là fix.

[Báo cáo](f5-browser-20261031.md).

## Cache ảnh 31/10/2026

- [x] 189 tests, build/i18n (28/10); desktop cache/fallback runtime (31/10).
- [x] Dọn schema/API/Chrome/DB, public fingerprint không đổi.
- [ ] Full F5/LCP ổn định; mobile/VI–EN runtime trên revision mới.

Xem [báo cáo](f5-artwork-cache-20261031.md).

## Bổ sung LCP 28/10/2026

- [x] Chẩn đoán 6 mẫu foreground và fault injection riêng; cleanup/public preservation PASS.
- [ ] Độ ổn định LCP/F5 đầy đủ: còn mở; mẫu cũ 3428 ms chưa được giải thích chắc chắn.

Xem [báo cáo](f5-lcp-diagnosis-20261028.md).

# F5 local gates — 27/10/2026

- [x]184fulltests, build/i18n/Alembic/pip/M1audit.
- [x]28,160rawHTTPrequests,264cells,0errors; all10clientp95<1s; independentrawcount/percentileaudit.
- [x]SampledownedtreeRSS278.059MiB andhostfloor respected; privateDB/publicpreservation/cleanup.
- [x]Loginthrottle429/Retry-After and securitynegative regressions; no distributed-securityclaim.
- [x]SQL16requests/4plans; targetedCLSfix measuredbefore/after; visibleinteractionmeasurements.
- [ ]LCPtarget<=2.5s:1of6afterfixsamples=3.428s. FullF5NOTACCEPTED; nextforegroundresource diagnosis.
- [ ]FieldINP/p75, freshmachine/deployment/fullsecurity/accessibilityreview/F6/F7/M5/M6.

[Evidence and limits](f5-performance-20261027.md).

---

# F5 preparation — PASS / runtime BLOCKED_RESOURCES, 24/10/2026

- [x] Frozen workload/context/budgets and F4 parent acceptance hash.
- [x]41parent files + bundlepayload/codepins verified; no production source/pointer/DB changes.
- [x]26unit tests: limiter bounds/concurrency/expiry and correct handling of failed/timeout measurements, integrity and resource boundaries.
- [x]Fresh preflight recorded; final1,255–1,275GiB <2GiB; no runtime launched.
- [ ] HTTP/SQL runner implementation and real1/5/10client measurements: NOTRUN.
- [ ] Login limiter HTTP wiring/429/Retry-After/i18n/Postgres security regression: NOTRUN.
- [ ] Browser lab profiling, fullcheck_m2 and before-after optimization evidence: NOTRUN.
- [ ] F5/F6/F7/M5/M6 complete: NO. [QA](f5-preparation-20261024.md).

---

# F4 core serving / UX — PASS local, 24/10/2026

- [x] Bundle audited/hash-pinned, fixedseed42;41020predictions khớp; no trainCSR/history/query in serving payload.
- [x] Context/catalog/model contracts;11choices, outside-support count; faulty-pointer degradation and account isolation.
- [x] Insert-only/import idempotency; public original rows preserved; activation→disable→reactivation health and pointer loaded.
- [x]142fulltests, pip/Alembic/build/M1 audit; i18n335calls; F3integrity114files.
- [x]27Chrome assertions: onboarding0/1/3/5, draft VI/EN/reload, keyboard, mobile/desktop/CSSzoom, save/hide/context, simulated503/retry. [QA](f4-serving-20261024.md).
- [x] QA namespace/runtime cleanup, package selection excludes localF4pointer/outputfinal.
- [ ] Independent-machine/fresh-install/load/isolated-per-modelRSS/nativezoom/screen-reader/fullWCAG/CI/restore: NOT RUN this milestone.
- [ ] F5–F7/M5/M6/final submission remain open; no untouched-test claim.

---

# F3 offline full-V1 — PASS local, 24/10/2026

- [x] FreshRAM gate, frozenF2primary,10models/3seeds/114trials; documented train-only capacityrevision, failedrun kept.
- [x] Train-onlyfit/support-onlyfold-in; globalallseedlock beforedevtest, samecases/candidates, zero-historyseparate.
- [x]120980rankingreplay/360independentrows/126pairedCI; selectedBPRrefit/encoderreplay/trainmatrix/Apriorirebuild exact.
- [x]61focusedregressiontests, semanticpipcheck,10monitoredstages withinbudgets;114acceptedfiles readonlyverified.
- [x]3figures visuallychecked; negative/uncertainresults reported, [QA](f3-offline-20261024.md)/modelcard/handoff updated.
- [ ] F4serving/activation/productcontracts: NOT RUN, oldwebsite unchanged.
- [ ] API/browser/load/fullcheck_m2/freshmachine/finaluntouchedtest/F5–F7/M5/M6: notaccepted by this offline milestone.

---

# F3 preparation — PASS phần chuẩn bị / BLOCKED huấn luyện, 23/10/2026

- [x] Accepted primaryF2/145evidence/37payloads/31pins khớp streaming hashes.
- [x] Freeze10comparators/3seeds/114plannedtrials, validation-only/all-seed-lock policy, budgets.
- [x] Preparation CLI immutable receipts, fresh resource gate; Windows PDH unavailable explicit.
- [x] 53synthetic regression tests PASS; giữ failedsandboxTemp log. [QA](f3-preparation-20261023.md).
- [ ] Launch RAM>=2GiB: FAIL, min1,405GiB tại gate. Không train.
- [ ] F3 staged runner/monitor, fit/select/global lock/evaluate/replay/CI/error/ablation: NOT RUN/chưa triển khai runner.
- [ ] FullF3/M5/M6/F4–F7: chưa nghiệm thu. Không metrics mới/activation/fullAPI/browser từ lượt này.

---

# F2 full-V1 context — ĐẠT, 21/10/2026

- [x] Freshresourcegate/usercontinuation, plan/pins/protocol/budgets không đổi.
- [x] Full25.485users/2.869items/47.492pairs;3seed train-onlyCSR/catalog/splits/support-query/candidates/zero-history published.
- [x] Independent audit12.098descriptors/run,37payloadhashes exact replay;36retentionrows/figure/data card thật.
- [x] 11focusedF2 và98fulltests PASS; pip/Alembic/build/M1audit/runtimebefore-after. Không gọi98 là số tests mới viết ởF2.
- [x]2.053oldfiles/106sourcefiles/public12tables giữ; ownedruntime tắt lại/volume còn; acceptance mới/old failedruns giữ.
- [x] [Report](f2-context-20261021.md), data/interdisciplinarymap/status/handoff cập nhật; recordonce/read-only recheck.
- [ ] F3newcontextquality/activation và toànF4–F7/M5/M6 chưa nghiệmthu bởiF2.

---

# Chức năng và UI/UX — ĐẠT slice local, 21/10/2026

- [x] ui-ux-pro-max đã dùng với match được xác minh; MASTER giữ, page override mới.
- [x] Hidden GET/restore, auth/CSRF/isolation/idempotency/version; wishlist q/sort/page và literal wildcard escaping.
- [x] Undo bền, restore không thêm like/mất draft/refetch catalog, keyboard focus/last-page/all-restored.
- [x] Real metric bars/tables và run/cohort/support/metric selectors; null cohort giữ chưa đo.
- [x] 98tests +111browserchecks PASS; 325i18ncalls, build/pip/Alembic/M1audit; npm onlineaudit0 với Vite6.4.5.
- [x] 320/375/768/1440/landscape, VI/EN, reduced motion, lỗi/retry/phản hồi chậm và undo contrast đã kiểm local.
- [x] [QA](product-ux-20261021.md), handoff/docs cập nhật; finalreceipt kiểm ML/config/artifact/DB preservation và runtime cleanup.
- [ ] F2–F7/M5/M6 đầy đủ, user study/screenreader/200%zoom/browser/máy độc lập/APIload/CI E2E chưa nghiệm thu bởi slice này.

# Audit/sửa lỗi — ĐẠT phạm vi local, 21/10/2026

- [x] Kiểm kế hoạch/status/code/protocol trước sửa; backup source và hash evidence có chọn lọc.
- [x] Fix tag-onboarding all-hidden crash; unit red/green và API empty-success regression.
- [x] CLI/wrapper protection không ghi đè acceptance; output recheck riêng, regression cho guard/collision.
- [x] Vá source-map-js1.2.2; npmci/build/onlineaudit0; i18n284calls.
- [x] Gate cuối94tests PASS/1deprecationwarning, pip/Alembic/build/M1audit;73browserchecks PASS.
- [x] Independent replays M4/semantic/course và kiểm F1 historical evidence; không đổi metrics/tuning/protocol.
- [x] [Rà lý thuyết](../research/theory-algorithm-audit-20261021.md), modelcards/README/STATUS/DECISIONS/AGENTS/BAN_GIAO cập nhật.
- [x] Frozen evidence/report preservation và DB/public/schema/process cleanup được kiểm trong [QA](project-audit-20261021.md), `output/project-audit/20261021/verification.json`.
- [ ] F2 context, F3 expanded comparisons, M5/M6/F7/finaltest/máy độc lập/load/usability/security toàn diện: chưa nghiệm thu bởi audit này.

Các mục dưới là lịch sử theo phạm vi/ngày được ghi.

# Slide/script data mining — ĐẠT phạm vi tài liệu, 15/10/2026

- [x] 17main+3backup,11:20 dự kiến,590/680giây cho data mining; riêng Popular/TF-IDF/L2/cosine/ItemCF/CSR, worked example, support/query/leakage, Recall/DCG/NDCG/coverage/diversity.
- [x] Script12trang; appendixA–D cuối cho cài mới, mở lại web/health, automated test/audit/log và manual checks/troubleshooting; đúng bản giữa kì8001/15433 và working copy riêng.
- [x] 104checksPASS/0FAIL,7PowerShellblocksparsePASS, native table/charts/workbooks và formula arithmetic đúng,20slide/12trang render/xem đầy đủ.
- [x] ZIP mới15entries/checksum/CRC/readbackPASS; Word/IEEE và deliverables/ZIP cũ không đổi hash, không AI guides/source/data/secrets tronggói.
- [ ] Các lệnh source-checked, chưa cài/test app mới hoặc chạy thí nghiệm. Tập bấm giờ, nativePowerPoint và máy độc lập còn cần kiểm.
- [ ] F2context vẫnNOT RUN; không nghiệm thuF7/M5/M6/final reports từ lượt tài liệu.

Evidence: [report](midterm-presentation-datamining-20261015.md), [verification](../../output/report-qa/midterm-20261015-datamining/verification.json). Các mốc dưới giữ lịch sử.

# Bộ tài liệu giữa kì — ĐẠT phạm vi tài liệu, 15/10/2026 (bản trước)

- [x] Người dùng chốt giữa kì, tiếng Anh, 10–12phút; giữ M0–M3/ba baseline, không nhập kết quả cuối kì.
- [x] Word34trang/IEEE5trang và nguồn LaTeX, contribution được giữ; sửa phạm vi/review/hướng dẫn source sạch, không đổi số liệu.
- [x] PowerPoint16slide (14chính+2backup),16notes,2nativecharts/workbooks và PDF; data mining là nội dung chính, website gần cuối.
- [x] Script7trang Word/PDF và Markdown; phân công Hùng/Long, timeline10:40, handover/demo fallback/Q&A; không gọi thời lượng dự kiến là đã đo.
- [x] 119 kiểm chứng PASS/0FAIL;39 ô metrics chính, bảng ILD/popularity/benchmark,66 mục TOC, chart/workbook, cấu trúc/pagecounts/hash bản gốc đều đạt.
- [x] Mọi trang/slide cuối đã render và xem đầy đủ; ZIP tài liệu dùng allowlist/checksum, loại source/QA/tools/AI guides/data/secrets.
- [ ] Tập có bấm giờ, native PowerPoint open, template riêng giảng viên và máy đồng đội chưa kiểm. Dùng PDF fallback và kiểm midtermAPI8001 trước buổi trình bày.
- [ ] Không app/browser regression/experiment mới trong lượt tài liệu. F2context vẫnNOT RUN; F3–F7/M5/M6/final reports không được nghiệm thu từ bộ này.

Evidence: [report](midterm-documents-20261015.md), [verification](../../output/report-qa/midterm-20261015/verification.json), [outputs](../../output/reports/midterm-20261015/README.md). Các mục dưới giữ lịch sử.

# F2 — chuẩn bị, CHƯA NGHIỆM THU, 05/10/2026

- [x] Đọc prompt/handoff/protocol/cards và kiểm read-only F1 scale acceptance; plan F2 frozen/source pins/budgets mới rõ scope.
- [x] Soạn7 source/test files; AST syntax PASS,1.059 frozen S/scale evidence hashes giữ,196 protected historical files nguyên. Đây là static checks, không functional acceptance.
- [x] Hai gate-blocked launch được giữ với failed manifests, RAM0,82–0,91<2GiB, worker chưa chạy/output chưa publish. User chọn giữ apps/bàn giao chưa chạy; không lower gate/kill apps.
- [x] DB stopped/HTTP500 đã phục hồi đúng volume/Compose; runtime source/model/counts PASS. Không seed/reset/activate, không UX/browser change.
- [ ] Unit/leakage tests11cases, dependency behavior và compact reader roundtrip chưa chạy.
- [ ] Dataset/CSR/train-only catalog/splits/cases/candidate fingerprints thực, retention/bias/zero-history checks chưa đo.
- [ ] Fresh-process replay/payload hashes, independent audit/figures/resources chưa chạy.
- [ ] Full regression/runtime after, acceptance freeze F2 chưa chạy. Không dùng54 tests F1 như kết quả F2 mới.
- [ ] F3 all-model reruns/validation lock/test scores vàF4–F7/M5/M6/final reports còn mở.

Evidence: [report F2](f2-report.md), [preparation check](../../output/final/f2/20261004-context/preparation-check.json). **Bước tiếp vẫn F2**, chưa chuyển sangF3. Các mốc dưới là acceptance lịch sử.

# F1 — ĐẠT ETL local S/M/L, 04/10/2026

- [x] Plan M/L khóa trước chạy, namespace riêng, source/positive policy/seed/features/budgets giữ nguyên; raw projection chunks giống S, selected IDs đúng sample và full histories/negative rows.
- [x] M20k:20.000/2.594/37.199; L toàn nguồn:25.485/2.869/47.492, giữ2.358 zero-positive; exact parity8groups, eligibility/quality/hist/tag/genre, 5 bảng Parquet/schema/hash/PAR1/readback/Join/Aggregate/Window thật.
- [x] M/L/L fresh-JVM restart:99 completed stages/run, không stage failure; L restart canonical exact; L conversion reuse16/0, manifest không đổi; S interruption/resume/fixtures/failed runs evidence giữ và kiểm lại.
- [x] Measured conversion/ETL/startup/audit/bytes/throughput/task I/O; actual Python+JVM RSS và cgroup v1 peak/cap2GiB, host RAM launch4/floor1,25/disk8/temp2/time600 gates đạt; guard smoke abort exit86 đúng. Không gọi missing cgroup peak S là0.
- [x] 54 tests, pip/Alembic/build/M1 audit/HTTP/runtime before-after đạt; DB/model serving không đổi;196 protected historical files và393 frozen S/F0/model evidence giữ hashes. Source backups/provenance/docs/README/verifier/handoff cập nhật.
- [ ] Controlled-cache/OS/output-cost benchmark, million-row/multi-node scaling và fresh machine chưa đo. L chỉ toàn V1 hiện có59.305 reviews; S/M samples không chắc lồng nhau.
- [ ] **F2** dataset/card/train-only common catalog/splits/candidates/config/protocol/leakage tests còn mở; chưa model reruns/activation. F3–F7/M5/M6/load/CI/restore/rollback/final reports còn mở; V2 recommend gate vẫn blocked.

Evidence: [scale verification](../../output/final/f1-scale/20261004T145500Z/verification.json), [report scale](f1-scale-report.md). Read-only: `.venv\Scripts\python.exe -m scripts.verify_f1_scale --run-dir output/final/f1-scale/20261004T145500Z`. Evidence bất biến; source/docs sống lưu provenance, được tiến tiếp sau nghiệm thu. Các sections phía dưới là lịch sử, không thay trạng thái đầu trang.

# F1 — ĐẠT pilot S5k, 04/10/2026 (lịch sử)

- [x] Lock/hash/separate.venv-bigdata/pipcheck; nativeWindowsfailure vàDockerLinuxfallbackpin/provenance giữ. Khônguntrustedwinutils.
- [x] Streamingliteralbounded/typeprojection/14chunks, giữcompleteuserhistories/negativeobservations; input/config/code/chunkhashes/counts vàcheckpointresume2reused/12new đượcchạythật.
- [x] SparkSQLschema/null/ID/filter/Windowmetadata/conflictgroup/dedup/date/join/featurestats thật;5tablesParquet đãreadback/rowsschema/hash/PAR1 kiểm.
- [x] Fixture hostile/null/duplicate/conflict/invalidbool/date/emptyuser +realS exact8groups; sameF0sample exact;5.000/1.390/9.296 và499zero-positive giữ.
- [x] FreshJVM/containerrestart exactcanonical; failedruns/incomplete giữ, chỉpublishsauparity/khôngoverwrite.
- [x] Physicalplans/events(98stagesS),time/phases/throughput/bytes/taskIO/Python+JVMRSS vàlimits côngbố; local[2]/driver1g/2CPU/2GiB/RAMgate4/floor1,25/timeout600 enforced.
- [x] 51tests/pip/Alembic/build/M1audit/HTTPbeforeafterPASS, DB/models/static giữ; old196historicalfiles vàfrozenF0evidenceplanhash đạt; docs/handoff/verifier cậpnhật.
- [ ] M20k/L25.485 scale mới vàcontrolledcachecomparison chưađo; SnhỏhơnM1sample20k, khôngclaimlarge-data/clusterperformance.
- [ ] F2–F7/M5/M6/newcontext/models/serving/load/CI/restore/rollback/freshmachine/finalreports vẫn mở. V2recommendlabelgate vẫnblocked.

Evidence: [F1 verification](../../output/final/f1/20261004T133500Z/verification.json), [F1 report](f1-report.md). `python -m scripts.verify_f1 --run-dir output/final/f1/20261004T133500Z` read-only; source/docs provenance cóthểtiếnlênF2, evidence/data/modelsđãfreeze khôngđổi. PhầnF0bêndưới làlịch sử.

# F0 — ĐẠT phạm vi audit/preflight, 04/10/2026

- [x] Đọc prompt/tài liệu/protocol/cards/evidence/code; xác nhận chưa có F0 và chưa Git/remote cuối kì.
- [x] Runtime thật: DBhealthy/volume cũ; API8000/PID/cwd/launcher/static/registry đúng cuoi-ki, M1/M4/semanticloaded.
- [x] 46tests/pip/Alembic/build/M1 audit, i18n197/semantic pinned ONNX smoke PASS; Vite vá6.4.3/npm audit0. Evidence F0 riêng, không overwrite runs cũ.
- [x] Resource report khi DB/web/browser active; CPU/RAM/disk/Python/Java/environments và memory gate công bố.
- [x] Full V1/hash/CRC/schema/dedup/labels/join/timestamps và5k complete-user sample riêng; V2 HTTPRange1MiB/4.703rows, công bố FAIL recommend gate, không suy label hoặc dùng prefix làm training history.
- [x] Ma trận16hàng cóbaseline/verified scope/status/gaps/P0-P1/evidence/owner; F1 source/S-M-L/seed/runtime/budgets/resume/parity specification chốt.
- [x] Guided browser signup/0/1/3/5/6models/draftVI-EN/wishlist-hidden-reload/desktop-mobile/reduced motion và Enter/Tab/Escape/focus restore; screenshots đã xem.
- [x] 196protected files giữ hashes; STATUS/README/BAN_GIAO/DECISIONS/backlog/report và machine verifier F0 cập nhật.
- [ ] **F1 launch gate:** RAMmin3,38<4GiB; cần preflight mới. Spark/lock/ETL/parity/scale/resume NOT RUN. V2 không đạt label policyV1; thay bằng nguồn V1.
- [ ] F2–F7/M5/M6: dataset/context/final evaluation mới, API load/fullaccessibility/CI/login throttling/restore/rollback/fresh machine/final reports còn mở.

Evidence: [verification F0](../../output/final/f0/20261004T123500Z/verification.json), [report](f0-report.md), [matrix](../final/upgrade-matrix.md). `python -m scripts.verify_f0 --run-dir output/final/f0/20261004T123500Z` kiểm hashes/gates, không train hoặc ghi vào run cũ. Các phần dưới là lịch sử trước F0.

# Nghiệm thu tách workspace cuối kì — 04/10/2026

Prompt nâng cấp được soạn ở [PROMPT_NANG_CAP_CUOI_KI.md](../../PROMPT_NANG_CAP_CUOI_KI.md):16mục, F0–F7 và checklist16khía cạnh. Kiểm tài liệu/paths/entry links đạt,224file source/data/model/run giữ nguyên; evidence `output/prompt-review/verification.json` tại project root. Đây là phạm vi planned cho các lượt tiếp theo, chưa nghiệm thu F0/PySpark/dataset mới/M5/M6 và không chạy lại app tests trong lượt soạn prompt.

- [x] Copy513files/214.665.168bytes sang project root cuối kì, SHA-256 từng file đạt trước thay đổi tài liệu chỉ đường. Data/artifacts/runs giữ nguyên; không lồng submissions/releases hoặc dependencies/cache.
- [x] Python3.11.5 và hai môi trường backend/semantic tạo mới từ lockfiles; pip check đạt. Npm ci/build đạt, i18n197calls đạt.
- [x] `python -m scripts.check_m2` đạt43tests, Alembic check, frontend build và M1 audit. Tests dùng schema PostgreSQL riêng; không sửa accounts công khai.
- [x] API TestClient tại root mới health/catalog200, nạp M1/M4/semantic; encoder ONNX hash pin và smoke2x384/unit norm đạt. 224file source/data/model/config/run giữ nguyên qua kiểm.
- [x] Private env chỉ copy local/không log; dùng tiếp container/volume DB cũ. DB dừng từ trước đã khởi động lại, không reset hoặc tạo database mới. ZIP giữa kì kiểm hash không đổi.
- [x] README/STATUS/BAN_GIAO/AGENTS/DECISIONS chỉ đúng root cuối kì; evidence [workspace verification](../../output/workspace-setup/verification.json).
- [ ] Browser QA/máy độc lập chưa chạy trong lượt tách folder; server chưa chuyển sang root mới. Chưa tạo remote Git cuối kì hoặc hoàn thành M5/M6.

# Nghiệm thu publish GitHub giữa kì — 04/10/2026

- [x] Repository `bahungTDTU/Data-mining-mid` ban đầu trống; push main thành công, commit `6be811d0dbfe02bcc77b1b2fde060666d985d3b4`; không force push.
- [x] 74file payload từ ZIP Submission giữ nguyên byte; thêm ignore/attributes và manifest Git, 77files;76checksums kiểm trực tiếp Git objects. Không hướng dẫn/Markdown/AI agent/secrets/data/model/runtime hoặc nâng cấp cuối kì.
- [x] Fetch và ls-remote xác nhận commit main bằng local; working tree sạch.
- [x] Ruleset24450899 active cho default/main: 1review/PR, dismiss stale reviews, last-push approval, resolve threads; chặn xóa/force push, admin bypass PR-only. GET cấu hình/effective branch rules xác nhận; không thử thao tác phá hủy để kiểm.
- [x] Evidence lưu ngoài repo tại `output/github-midterm/`; không đồng nhất publish checks với rerun app tests.
- [ ] Đồng đội có quyền Write/review PR và kiểm setup trên máy độc lập; chưa có username GitHub hoặc evidence máy khác.

# Nghiệm thu gói nộp đã lọc tài liệu nội bộ

- [x] ZIP Submission riêng, 74files theo allowlist; checksum ZIP và từng file đạt.
- [x] Word34trang với contribution và PDF; IEEE5trang cùng source LaTeX. 39 giá trị metrics đối chiếu đạt.
- [x] Không Markdown/README/AGENTS/prompt/kế hoạch/bàn giao/phân công nội bộ hoặc ZIP lồng. Không private env/data/artifacts/runtime.
- [x] Gói reviewed/handoff trước bảo toàn; evidence đóng gói lưu ngoài ZIP ở releases/Playnext_Midterm_Group6_20261004_Submission.verification.json.
- [ ] Máy nhận tái tạo dữ liệu/model; chưa có xác nhận máy độc lập hoặc mẫu riêng giảng viên.

Lượt này chỉ đóng gói; không tuyên bố chạy lại tests hoặc audit model. Scripts chức năng và .env.example (placeholder) là cấu hình kỹ thuật được giữ để source có thể tái tạo; mọi hướng dẫn nằm ngoài gói.

# Nghiệm thu hiện tại: M3 + UI/UX và bàn giao — 2026-09-20

Rerun M0/M2/M3 đạt ngày20/09: **29 tests**, build, migration/schema check, pip check và M1 artifact audit. UI browser kiểm focus restore, wishlist persisted và320/390/768/1440 không tràn ngang. Xem [UI report](ui-ux-report.md). Thêm package tests chống lọt runtime/private files và checksum tamper. Hướng dẫn [BAN_GIAO](../../BAN_GIAO.md), AGENTS.md và script đóng gói có manifest/checksum. Chưa kiểm trên máy đồng đội và không đánh dấu toàn M5 đạt.

| Tiêu chí M3 | Bằng chứng và giới hạn |
|---|---|
| EDA/báo cáo bước đầu | midterm-report.md, EDA6panels M1 đã xem; quality metrics thật giữ nguyên |
| Benchmark máy mục tiêu | scripts/benchmark_m3.py, raw times/cấu hình/hashes;3baseline,1/3/5,125users,5repeats |
| Hướng dẫn/demo/kiểm chứng | README + demo script; fresh venv27tests, npm ci/build, audit M1 theo verification M3 |
| Mốc phiên bản | Chưa dùng Git nên không tạo tag; snapshot source/evidence ZIP + manifest SHA-256, verify từng file |
| Giới hạn/backlog | docs/backlog.md đủ16khía cạnh; STATUS M4 có phụ thuộc và protocol guardrails |

M3 đạt phạm vi kỹ thuật giữa kì. Chưa có người khác/máy khác thực hiện nghiệm thu độc lập. Không gọi snapshot là backup DB, không gọi benchmark local là API load hoặc per-model peak RAM. [Báo cáo](../research/midterm-report.md), [kiểm chứng](../../experiments/m3/verification.json).

---

# Nghiệm thu hiện tại: M2 đạt — 2026-09-18

| Tiêu chí M2 | Kết quả / bằng chứng |
|---|---|
| Database/auth/onboarding/catalog/recommendations/wishlist/feedback | Đạt: backend API + PostgreSQL migration/seed; 9 API integration tests trên schema riêng |
| Backend tải artifacts, frontend dùng API thật | Đạt: hash/version gate, run M1, 2.235 train games; kiểm browser + audit M1 |
| Dashboard đọc metrics thật | Đạt: DB seed 36 rows; admin UI 9 common-test rows, API user thường 403 |
| Đăng ký → onboarding → gợi ý → lưu/phản hồi → tải lại | Đạt: Playwright CLI 0/1/3/5, wishlist/ẩn/reload/relogin; DB đối chiếu |
| Kiểm chứng regression | Đạt: 27 tests, pip check, Alembic check, build, verify_m1 |
| Handoff | README, STATUS, DECISIONS, kiến trúc/API, demo và báo cáo M2 cập nhật |

Bằng chứng: [verification](../../experiments/m2/verification.json), [browser](../../experiments/m2/browser-verification.json), [báo cáo M2](m2-report.md). Các mục lịch sử dưới đây phản ánh thời điểm M0/M1; trạng thái hiện tại ưu tiên bảng M2 này. Benchmark, CI, production operations và nghiên cứu nâng cao chưa nghiệm thu; xem STATUS phần M3.

---

# Acceptance checklist

## M1 — ĐẠT, 2026-09-15

| Tiêu chí | Bằng chứng đo/kiểm tra |
|---|---|
| Một lệnh tái tạo thí nghiệm nhỏ | `.venv\Scripts\python.exe -m ml.run`; verify pinned raw → sample20k → split → fit/tune → metrics/EDA/artifacts |
| Ba baseline chạy thật | ml/models.py: popularity, train-only TF-IDF, sparse ItemCF; model NPZ/JSON reload được |
| Cùng protocol/candidates; cohort1/3/5 | v1, seed42, catalog2.235; common validation125/test123, support lồng nhau/query chung; cohort ngắn báo tách riêng |
| Metric/split/cold-user tests | 18 tests passed, bao gồm M0 và M1; metric tính tay, parser, leakage boundaries, filtering, roundtrip |
| Audit artifact thực | verify_m1 đối chiếu3.138 cases,9.414 predictions,36 aggregate rows; train-only matrix, split disjoint, query/support, metrics/coverage tính lại |
| Tái lập | Hai run cùng config cho metrics/cohorts/splits/features/CF giống nhau; experiments/m1/verification.json |
| Số liệu/version/EDA | metrics.csv/json, manifest với raw/input/code/config/dependency hashes, cohort audit, static EDA đã xem trực quan; results/model-card |
| Bàn giao | STATUS.md và README cập nhật; không triển khai vượt sang M2 |

Run bàn giao `20260915T050327853533Z-seed42`. Run đầu `20260915T050047059274Z-seed42` giữ nguyên; run thứ hai thêm timing/provenance và cho cùng metrics. Chưa có nhiều seed/CI, API p50/p95, per-model peak RAM hoặc full-stack; các phần đó không bị đánh dấu đạt M1.

## M0 — ĐẠT, 2026-09-12

| Tiêu chí | Kết quả kiểm chứng | Bằng chứng |
|---|---|---|
| Kiểm tra repo, môi trường, giả định | Đạt: repo mới chỉ có tài liệu; runtime/CPU/RAM/storage/Docker được kiểm tra | environment.md, DECISIONS.md |
| Nguồn thật khả dụng | Đạt: 2 file gzip tải hoàn tất, SHA-256 pin, parse tới EOF | manifest.json, downloader, data-card.md |
| Data gate | Đạt cho M0: full source counts, dedup/missing/join, histogram, eligibility, semantics/timestamp và điều kiện nguồn được ghi | survey.json, data-card.md |
| Prototype đọc/nối | Đạt: sample 5.000 users, 1.352 games, 9.168 unique positive pairs; tất cả FK và output hashes đúng | scripts/survey_data.py, scripts/verify_sample.py |
| Parser/logic quan trọng | Đạt: 6 tests gồm chặn executable literal, unicode/boolean, ID, missing year, target độc lập, duplicate/conflict/empty users | tests/test_survey.py, verification.json |
| Tái lập | Đạt: chạy survey hai lượt cùng config, 3 output SHA-256 giống nhau | verification.json |
| Protocol + data card | Đạt ở mức thiết kế: không coi pre-split eligibility là test cohort, catalog train chung, support/query độc lập | docs/research/protocol.md, data-card.md |
| Schema + API + kiến trúc | Đạt mức M0: bảng/keys/constraints/auth/response contract đã thiết kế; chưa chạy DB/API | docs/architecture/overview.md, api-contract.md |
| Kế hoạch khả thi và tiếp quản | Đạt: backlog có phụ thuộc và bước M1 cụ thể; rủi ro cohort nhỏ đã ghi | docs/backlog.md, STATUS.md |

Paths JSON ở bảng thuộc `experiments/m0/`. Raw/processed nằm local và gitignore. Bằng chứng chạy máy đọc được tại verification.json, gồm command args, exit code, stdout/stderr; không dùng fixture giả làm nghiên cứu.

## Backlog lịch sử sau M0/M1 (đã được bảng M2 phía trên cập nhật)

- M1 đã nghiệm thu ở phần đầu; lịch sử M0 bên dưới giữ để truy vết.
- M2: migrations/DB, auth API, frontend, dashboard và hành trình lưu dữ liệu xuyên suốt.
- M3–M6: EDA trực quan đầy đủ, benchmark, BPR/hybrid/reranking, multi-seed, UX/negative tests, CI/backup/restore/rollback và final report.
- Docker daemon chưa chạy; PostgreSQL chưa kiểm chứng. License redistribution chưa rõ. Không phải blocker cho prototype local M0.
- Per-model peak RAM, API latency và power thống kê: chưa đo. M1 đã đo chất lượng ba baseline và peak RAM toàn process như phần đầu. Không có tiêu chí yêu cầu mô hình phải thắng baseline.

### Bổ sung24/09: ảnh game

Đạt build/check_m2 và browser real image + modal + fallback request failure + mobile no-overflow; xem ui-ux-report.md và experiments/ui-ux/game-images-check.txt. Không xác nhận mọi game có ảnh Steam; fallback được kiểm.

### Song ngữ VI/EN25/09

Đạt i18n checks/build; browser24/09 xác nhận persistence, đổiVI/EN, explanationEN và mobile. Xem ui-ux-report.md; M4/M5 còn lại không đổi trạng thái.

## Báo cáo tiếng Anh — 2026-09-27

- [x] Word 33 trang và IEEEtran PDF 5 trang, đúng thông tin nhóm và tiếng Anh.
- [x] Nội dung ưu tiên data mining; 13 hình trong Word, website ở chương 8.
- [x] Đối chiếu 39 giá trị metrics với artifact đóng băng; không train/tuning lại.
- [x] Render và xem các trang; sửa nhãn tiếng Việt còn sót, kiểm bảng/công thức.
- [x] ZIP LaTeX theo allowlist, kiểm checksum và giải nén từng entry trong bộ nhớ.
- [ ] Xác nhận định dạng Word theo mẫu chính thức riêng của môn (chưa được cung cấp).

Evidence: `output/reports/qa/verification.json`; commands/limitations: `output/reports/README.md`. Không thay nghiệm thu M4.

## UI atmosphere 27/09
- [x] Artwork thật, opacity/mask giữ vùng đọc rõ; animation transform chậm.
- [x] Build/i18n, mobile390 không tràn, EN persistence, search/modal/Escape.
- [x] Reduced motion tắt animation, ảnh lỗi ẩn, trang trí không bắt pointer.
- [ ] Đo hiệu năng thiết bị thật và usability (chưa đo).
Evidence: docs/testing/ui-ux-report.md, output/playwright/atmosphere-desktop.png và atmosphere-mobile.png.

## M4 — ĐẠT, 2026-09-29

- [x] BPR train-only; new-user fold-in chỉ support, item factors read-only, không giữ train-user embeddings để phục vụ.
- [x] Fixed/adaptive hybrid, candidate min-max, MMR, ablation và mọi validation trial được lưu.
- [x] Khóa selection trước test; giữ common catalog/cases trong từng seed, common1/3/5 và short cohort riêng.
- [x] Seeds42/43/44, mean/std, negative results, no-hit analysis, local inference benchmark; M1 seed42 tái tạo đúng.
- [x] Audit66.430predictions/252rows, train-only factors replay; full-stack38tests và195i18ncalls đạt.
- [x] Website optional demo chỉ audited/registered/catalog-compatible models, explanation numericalcomponents; admin đọc metrics thật.
- [x] Browser desktop/mobile,0support, đổi4model, locale/draft, saveguard, dashboard thật. Bằng chứng docs/testing/m4-report.md.
- [ ] Semantic embeddings — bước mở rộng kế tiếp theo yêu cầu mới, không phải kết quả M4 hiện tại.
- [ ] Dữ liệu lớn/PySpark — đã inventory tài nguyên, chưa triển khai.
- [ ] M5/M6: APIload, CI/E2E, backup/restore/rollback, final locked study và máy độc lập.


## Semantic extension — ĐẠT, 2026-09-30

- [x] Khảo sát metadata thật; encoder license/revision/hash pin, dependency lock riêng.
- [x] Semantic và semantic+BPR support-only; giữ protocol/candidates/ILD M4.
- [x] Validation selection trước test; ba seed, bảng/chart và kết quả âm.
- [x] Replay encoder/ranking/metrics: 18.980 predictions, 72 rows.
- [x] Full-stack 43 tests, build/Alembic/pip/M1 audit, i18n197.
- [x] Website hai model thật, EN, mobile/reload và dashboard metrics thật; ảnh đã xem.
- [x] STATUS/README/AGENTS/BAN_GIAO và model card đã cập nhật.
- [ ] Dữ liệu lớn/PySpark: bước tiếp theo, chưa triển khai.
- [ ] M5/M6 và kiểm chứng production/final study: còn mở.

Evidence: docs/testing/semantic-report.md, experiments/semantic/verification.json. Mục semantic chưa hoàn thành ở checklist M4 phía trên là lịch sử trước30/09.

## Bản nộp giữa kì riêng — chốt bàn giao 01/10/2026

- [x] Snapshot M0–M3 riêng, ba baseline; không có code/model nâng cấp cuối kì trong ZIP.
- [x] Báo cáo tiếng Anh cập nhật đúng bản nộp: Word33 trang, IEEE5 trang, source LaTeX;39 giá trị đối chiếu metrics.
- [x] Kiểm chứng30/09:27 tests, build/Alembic/pip/M1 audit; browser0/1/3/5 support, save/reload/hide, mobile và dashboard1run.
- [x] ZIP allowlist và checksum; ngày01/10 kiểm lại toàn bộ180 entry đạt. Không thay bản nộp đã đóng băng.
- [x] README/STATUS/AGENTS/BAN_GIAO phân biệt rõ bản giữa kì và workspace cuối kì.
- [ ] Xác nhận mẫu Word riêng của giảng viên và cài trên máy độc lập.

Gói: releases/Playnext_Midterm_Group6_20260930.zip. Evidence gốc: submissions/midterm-20260930/verification.json. Kiểm ZIP ngày01/10 không được tính là chạy lại tests/browser ngày01/10. Gói source cần tái tạo data/models theo README riêng.

## Rà soát giữa kì04/10/2026

Bản sửa nộp mới: `submissions/midterm-20261004/project`; ZIP `releases/Playnext_Midterm_Group6_20261004_reviewed.zip`. Không ghi đè bản30/09. Sửa test hard-code run_id, va chạm cookie với bản cuối kì và verifier báo cáo thiếu log/tự ghi evidence. Tái tạo baseline từ raw local đã pin;36rows metrics/cases/splits giống run gốc;27tests/Alembic/pip/build/audit đạt với run mới. Npm audit0. Browser cookie độc lập/reload/5support/mobile390 đạt. Báo cáo Word33/IEEE5trang giữ nội dung,39giá trị khớp, render/xem lại; chưa xác nhận template giảng viên hoặc máy độc lập. Phân công Hùng dữ liệu/thuật toán, Long đánh giá/tái lập/demo và kiểm chéo ở `PHAN_CONG_GIUA_KI.md`; không khai báo đóng góp lịch sử. Evidence `submissions/midterm-20261004/verification.json`, review `project/docs/testing/review-20261004.md`. Bản mới chỉ sửa lỗi giữa kì; workspace chính tiếp tục cuối kì theo STATUS.

- [x] Kiểm lại baseline, bản sửa và phân công chuẩn bị hai thành viên.
- [ ] Máy thứ hai, mẫu môn học và thành viên xác nhận phần việc.
