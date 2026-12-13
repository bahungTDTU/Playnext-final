## Đa dạng top ngoài gu sau lọc thể loại · 13/12/2026

Giữ ưu tiên tránh trang Phù hợp đầu, luân phiên tổ hợp thể loại thực chất và dùng độ giống Jaccard trung bình để phân biệt các tổ hợp có cùng số lần xuất hiện. Loại ba nhãn Indie, Early Access và Free to Play khi tính tổ hợp. [Nghiệm thu](docs/testing/catalog-refresh-20261213.md).

## Ngoài gu cho hồ sơ ít metadata và lọc hẹp · 13/12/2026

Dùng thể loại chung làm căn cứ khi game mẫu chỉ có một thể loại đủ cụ thể và ứng viên cùng thể loại, có thêm một thể loại mới. Ưu tiên ứng viên ngoài 12 thẻ Phù hợp với tôi trong trang ngoài gu đầu. Cho phép dùng lại thẻ khi thiếu lựa chọn. [Đánh giá trên tám hồ sơ cố định](docs/testing/catalog-refresh-20261213.md).

## Cập nhật Steam theo phiên bản và cache catalog · 13/12/2026

Giữ Game ID khi làm giàu. Lưu lịch sử quan sát theo lô bất biến, tính lại từng trường từ các lô đang hoạt động để có thể rút riêng một nguồn. Chọn store snapshot mọi ngôn ngữ/toàn thời gian, khóa cặp cỡ mẫu và tỷ lệ. Cache phần catalog dựa trên revision PostgreSQL sau khi đo p95 trên catalog mở rộng ở đường đọc cũ là 163,35 ms. Sở thích và lượt ẩn được áp dụng riêng từng request. Chấp nhận tag người chơi chủ động chọn làm điểm quen thuộc khi hồ sơ chỉ gồm tag. Mục cơ chế riêng dùng mô tả biên tập song ngữ có nguồn. Các thay đổi thuộc Discovery sản phẩm. [BA](docs/product/catalog-refresh.md) · [Kết quả và giới hạn](docs/testing/catalog-refresh-20261213.md).

## Catalog sản phẩm tách khỏi catalog nghiên cứu · 12/12/2026

Feed người chơi xét metadata hiện hành, tín hiệu hồ sơ trực tiếp và chất lượng có nguồn. Đưa lựa chọn model/context sang Research có kiểm quyền server. Dùng tỉ lệ tích cực đã điều chỉnh theo cỡ mẫu, ngày phát hành riêng ngày thêm, và lô tăng thêm có thể rút bằng trạng thái hiển thị. Snapshot nghiên cứu, split và metrics giữ nguyên. [Quy tắc](docs/product/discovery-rules.md) · [Nguồn và kết quả](docs/testing/discovery-20261212.md).

## Bootstrap theo cấu hình phục vụ local · 10/11/2026

DB mới chỉ seed baseline nên lifespan thiếu registry đã kiểm cho các bundle đang bật. Launcher dùng lại importer hiện hành để seed baseline, M4, Semantic và F4 theo con trỏ. Tắt F4 qua rollback vẫn có hiệu lực. Đăng ký model là bước bootstrap, tách khỏi migration schema và khỏi train. Quyền origin cho cổng web tùy chọn được thêm vào tiến trình local, giữ cấu hình môi trường trên đĩa. [Launcher](scripts/serve_local.py) · [Kiểm chứng DB sạch](output/final/local-20261110-01/verification.json)

---

## Artwork, readiness và nghiệm thu local — 09/11/2026

Đổi ảnh lớn của khung Khám phá sang SVG Playnext tải cùng origin. Lượt bỏ opacity và dùng decode eager vẫn tái hiện 4/20 mẫu chậm với Chrome foreground, nên đường ảnh Steam giữ ở thẻ game và modal. Cùng viewport, quan sát và ngưỡng, revision SVG đạt 20/20. Tách ảnh hưởng của thiết kế mới khỏi nhãn cache backend trong protocol. Kết quả thô và revision eager đã lưu.

Web đăng ký gửi trường xác nhận để server đối chiếu. API vẫn nhận payload cũ của các client đã tích hợp. Thêm readiness riêng cho mỗi context, giữ health baseline và log metadata request theo route template. Gate chạy từ thư mục sạch, cài dependency mới, dùng DB/volume tạm và artifact đã khóa. [Kiểm chứng](docs/testing/final-remediation-20261109.md)

Người dùng chọn phân công 50/50, hoãn đóng ZIP và chưa có mẫu giảng viên. Báo cáo dùng phạm vi development evaluation, theo run đã khóa.

---

## Fixed stability evidence and report scope — 01/11/2026

20sampleprotocol frozen before31/10run. 4desktopcachemiss LCPfail retained; post-load gap reproduced, exact rootcause andphysicalocclusion unresolved. Englishreport/script use currentF2/F3 and honestF5FAIL, not oldsamplemetrics or fullacceptance. Originalreports retained; 15minute speaker allocation is planned rehearsal, not contribution attribution.

---

## Browser evidence boundary — 31/10/2026

Mobile catalog draft/locale/fallback runtime đạt. Passive CDP traces cache-hit/miss không tái hiện chậm; source không đổi, không gọi là fix. Giữ mọi outlier và khóa protocol hữu hạn trước đợt stability check kế tiếp. Xem docs/testing/f5-browser-20261031.md.

---

## Bounded artwork cache — 31/10/2026

Giới hạn chờ ảnh ngoài 600 ms, fallback ổn định và fetch nền có giới hạn; chấp nhận mất ảnh lần xem đầu khi upstream chậm. Cache same-origin chỉ ảnh eager, không dùng cho recommendation features. Unit/HTTP/desktop states đạt nhưng LCP vẫn có outlier sau load; không đóng F5 dựa trên rAF diagnostic hoặc nội dung fallback. Xem docs/testing/f5-artwork-cache-20261031.md.

---

## LCP attribution — 28/10/2026

Sáu mẫu tự nhiên không tái hiện chậm; desktop LCP là ảnh Steam, fault injection ảnh xác nhận phụ thuộc tải ngoài. Không suy ngược root cause mẫu 25/10 thiếu attribution, không thay source chỉ để đạt số đẹp. Giữ full F5 mở; bước kế tiếp là đường thumbnail ổn định và kiểm cache miss/hit/failure. Xem docs/testing/f5-lcp-diagnosis-20261028.md.

---

## F5 measured decisions — 27/10/2026

APIworkload frozen28,160/264cells PASS without cache/index/worker/modelchanges; worst10clientp95=247.497ms. SQL3–11queries/request, no provenN+1growth; do not optimize speculatively. Fixlogin limit/Retry-After and measuredCLS loading/footer shift. Gate184testsPASS. LCPoutlier3428ms remainsnegative; no fieldINP/p75claim.

Windowsvenv launcher required treeRSS;25/10root-only4MiB invalid forRAMbudget, preserveit. Revisedrunner monitors/terminates descendants and savesfailedcleanupreceipts; full27/10peak278.059MiB. ExplicitF4source supersession snapshots verify originals/current4changedfiles; preserve frozenresearchpins. Browserbackground paint/timing discarded as invalid; visibleinteraction35.9–55.1ms. FullF5/F6/F7/M5/M6remainopen pendingLCP and latergates.

---

## F5 resource gate và candidate security — 24/10/2026

- Freeze plan `configs/final/f5.json` trước đo: contextF3 seed42/11choices/support0,1,3,5/K10/clients1,5,10/2repeats/20measured requests perclient; tổng28.160planned. Warmup/setup/login riêng, fixed synthetic app accounts, không dùng research histories. No response cache.
- Giữ launch RAM2GiB; runtime floor1,25GiB/serverRSS1GiB/timeout1800s là ngân sách dự kiến của runner. RAM thực tế1,21–1,35GiB ở các lượt, finalmin1,255GiB: hoãn launch. Không thêmworkers/caches/index hoặc tuning khi chưa profile.
- Candidate limiter đếm tất cả attempt trước password hashing, window60s: pair5/account10/peer30,4096bucketsmax, lock atomic, HMAC opaque keys. Reject không kéo dài expiry; fullcapacity failclosed tới expiry gần nhất, khôngevict activekeys. Accountbudget có thể gây temporarylockout, không lock vĩnh viễn. Singleprocess/restartreset, chưa phù hợp distributed/multiworker.
- Candidate chưa tích hợp vào login; HTTPhandler hiện chưa preserve exception headers nên khi wire phải kiểm429/Retry-After, genericVI/EN, peer từ kết nối tin cậy, negative authcases/Postgres. Không gọi unit tests là bảo vệ API đã bật.
- Raw measurements phải giữ mọi attempt/status/correctness/timeout/elapsed, percentile tuyến tính(n−1)*p, all-attempts và successful-only riêng; throughput dùng walltimebatch. Nếu không có success thì successp95=null, không fake0ms. Helpers chỉ được test synthetic fixtures, không sinh benchmark metrics.

---

## F4: context riêng và import chỉ thêm — 24/10/2026

- Dùng F3 seed42 đã định trước cho demo, không chọn theo quality; giữ default product Content/tags/Popular và bộ Gốc mặc định. Không so ranking khác catalog như cùng thí nghiệm.
- Serving bundle nhỏ5.967.896bytes gồm weights/features/rules/metadata, không cases/raw historical IDs/query/predictions/train CSR/encoder runtime. Hash/schema/codepins và DBregistry/full source_id mapping kiểm lúc load.
- Catalog mở rộng có2434items; DB union2685items, giữ nguyên metadata/id/tài khoản/lịch sử cũ. Sở thích ngoài catalog được giữ/count rõ; source_id ánh xạ ổn định. Seed idempotent transaction, pointer atomic sau health/parity; rollback chỉ disable context, không xóa game/preferences.
- Cache không thêm khi chưa profile. Lỗi pointer mới không làm mất auth/catalog/legacy. API trả versions; UI chọn context rõ, model reset default khi đổicontext, sessionStorage theo account và giữlocale/draft.
- Package source loại f4-serving.json như các local serving pointers; output/final không nằm allowlist. Không tạo ZIP mới, không phân phối dữ liệu nghiên cứu/tài khoản.
- Gate local142tests và27browserassertions không thay thế load/freshmachine/accessibility audit đầy đủ. Giữ log lỗi selector/race/hộp thoại của QA trước rerun; không tính lượt đó là PASS. Bước kế tiếpF5.

---

## F3 offline accepted — 24/10/2026

RunB hoàn tất23/10UTC/24/10AsiaSaigon:114trials,globalallseedlock trướcdevtest,120980rankingreplays/360rows/126CI,61regressiontests. Exact selectedBPRrefit/semanticre-encode/trainmatrix/rulesaudit. R2capacitychange dướiđây giữ khôngđổi search/grid hoặc resourcecaps; source/core/configold khôngđụng. GiữfailedA/sourceR1 và3dotenv-test failures do chọn sai venv; finalbackendvenv61PASS, semanticpipcheckPASS.

Associationmean NDCGsupport5 .185439 >Popular.177560 nhưng CIperseed includezero, seed42delta0; khôngclaimsuperiority/defaultswitch. Popular dẫn support1/3; semantic/BPR/hybrids không vượtPopular, giữnegativeevidence. Modelcard/QA ghi rõdevelopment-only vàsampledworkerRAM/localinference scope. KhôngchạyDB/API/browser/build hoặcactivation; tiếpF4, khôngtựnghiệmthuF4–F7/M5/M6. AcceptedrunB bấtbiến, reverifyoutput ngoài namespace, không gọiverifyintegrity lànewretrain.

---

## F3 capacity revision trước development-test — 23/10/2026

Run `f3-20261023-a` dừng tại Apriori train seed42: `Candidate budget exceeded`, sau29validation trials, chưa có test scoring/global lock. Giữ failedrun và source snapshot `output/final/f3/20261023/runner-source-r1`.

Đếm train-only min_count5:731/736/733 frequent singletons ⇒266.815/270.480/268.278pair candidates, vượt cap200.000 kế thừa sampleM1. `configs/final/f3-r2.json` tăng duy nhất capcandidate lên300.000, có parent/diagnosis hashes. Giữ min_count/confidence grids,3seeds,cases/candidates/protocol,38trials/seed, RSS1GiB/hostfloor1,25GiB/launch2GiB/timeout3600s. Không thay selection theo test; toàn bộ3seeds chạy lại trong namespace mới. Cap là tài nguyên tính toán, không phải top-N recommendation candidates. Validator từ chối mọi thay đổi khác so với frozenparent. Không sửa F2 hoặc accepted course/M4 artifacts.

---

## F3 preparation và resource block — 23/10/2026

1. Tiếp F3 theo F2 accepted21/10, không rerun sampling hoặc đổi source. Freeze `configs/final/f3.json`,10models/3seeds,114selection trials dự kiến kế thừa M4/semantic/course. Giữ negative results và development-only label; tất cảseed lock trước test.
2. Fresh RAM1,085GiB, lần prepare1,405GiBmin <2GiB nên không launch train. Giữ F2 launch2GiB/disk8GiB/hostfloor1,25GiB; dự kiến F3 cap1GiBRSS/2GiBoutput/3600s/stage/sequential, không là đo thực tế. Không tự đóng ứng dụng hoặc bật Docker.
3. Windows PDH counter thiếu không được làm mất toàn bộ resource inventory: swap null+reason, RAM thật vẫn kiểm. Không chỉnh hệ điều hành.
4. Preparation receipt immutable, streaming check145accepted evidence/37payloads, chưa parse heldout cases. CLI không thay thế train/evaluate runner (chưa có); cần bổ sung source pins trước worker thật.53testsPASS là synthetic regression; fail sandboxTemp cũ giữ log, rerun temp riêng đạt.
5. F3 chưa nghiệm thu; không tạo metrics/activate hoặc đổi protocol. Report `docs/testing/f3-preparation-20261023.md`; runtime/API/browser/fullcheckM2 NOT RUN.

---

## F2 resumed/context accepted — 21/10/2026

1. Yêu cầu mới “thực hiện bước tiếp theo” resume F2 theo STATUS; fresh five-sample RAMmin4,608GiB/disk45,621GiB đạt. Mỗi worker gate lại, giữ budgets2GiBlaunch/0,5GiBRSS/1,25GiBhostfloor/180s, không kill apps/hạ gate.
2. Giữ plan/pins/protocol/codeparents04/10, chỉ đọc canonical đãreadbacktừ F1Parquet; không Spark/downloadraw. Giữ logicaldatasetID đã freeze, newrunIDs21/10/timestamps thật; old failedruns bất biến.
3. Code prepared F2 chạy thành công không cần sửa. Publish train-onlyCSR/catalog/metadata/splits/cases/candidates/zero-history; independent oracle và37payloadhashes exact trước acceptance. Không fit/tune/quality/activation.
4. Common test175/161/174 là post-filter, không dùng eligibilityF1 làm finalcounts. Queryattrition tính trên historyeligible trước admission. Worker~4,1s/~98–100MiB sampledRSS không là API latency hoặc total workload peak; fullV1 không là million-row dataset.
5. TemporaryDB/API cho before-after/private-schema regression; public12tables giữ,5users hiện tại không bị đổi thành4userslịch sử.2.053oldfiles/106sourcefiles giữ; no parent/midterm/formalreport edits. Ownedruntime tắt lại/volume còn.
6. Record newacceptanceonce, subsequentread-only. Tiếp F3 phải pin acceptedcontext/freezegrid trước train/validation lock/dev-test; không switch website sangcatalogmới khi chưa có auditedmodels. ToànF3–F7/M5/M6 còn mở.

---

## Product functions/UI/UX — 21/10/2026

1. Theo yêu cầu mới dùng ui-ux-pro-max, chọn ba thiếu hụt trực tiếp: khôi phục hidden, search/sort wishlist và khả năng đọc metrics. Đây là product slice độc lập; không launch F2 hoặc sửa accepted research/giữa kì. Đọc MASTER; query UX retry một lần, React cleanup và categorical bars được xác minh phù hợp web/React19.1. Giữ MASTER, thêm page override.
2. Dùng HiddenGame có sẵn, không migration. GET/DELETE có account isolation/CSRF/user lock; restore idempotent, chỉ tăng profile_version khi xóa hide, không tạo like hoặc rewrite Event. Event cũ là lịch sử, active hide là trạng thái hiện tại; không tự đưa online feedback vào offline training.
3. Wishlist search là literal icontains/autoescape, sort whitelist recent/title/popular và phân trang sau filter. Giữ submit form, không thêm autocomplete/API requests mỗi keystroke. Reset focus/search, stale-response guard và account logout clearing được kiểm.
4. Chart dùng CSS thanh ngang, direct labels và table, không thêm thư viện. Chọn từng run/cohort/support/metric, không ghép các row khác protocol/context; null giữ chưa đo. Chart lengths tương đối, không probabilities. MMR lambda/metrics/model selection không đổi.
5. Restore trong preferences không refetch catalog hoặc reset draft; undo notice không timeout. Native controls có tên truy cập gọn; reduced motion/fixed bars/error/retry và focus trên pagination được kiểm Chrome. Số test/check không là usability/WCAG certification.
6. Fresh npm online audit phát hiện Vite6.4.3/launch-editor Windows advisories đã cập nhật sau audit trước. Pin6.4.5, lock chỉ đổi Vite/root pin; giữ React/plugin/source-map override, Node22.14 tương thích. Chạy lại gate/browser/audit. Kết quả bảo mật cũ giữ đúng mốc, không overwrite.
7. Docker Desktop đầu lượt đã tắt, khác trạng thái audit trước. Chỉ bật tạm DB và private schemas để test, dọn QA/public fingerprints rồi dừng DB/Desktop, volume giữ. 98tests/111browserchecks là local product acceptance, không F2/M5/M6/final delivery.

## Audit và sửa lỗi — 21/10/2026

1. Yêu cầu kiểm tra/sửa dự án và toàn bộ lý thuyết/thuật toán được thực hiện trong cuoi-ki. Không tự mở F2 hoặc thay scope thành model nghiên cứu mới; source cha/bản nộp/formal reports giữ nguyên.
2. Fix candidate-array dtype trong adapter tags giải quyết crash khi mọi game bị ẩn. Không đổi công thức/model/candidate protocol ở thí nghiệm; không cần chạy lại nghiên cứu chất lượng. Unit red→green và API empty-success test làm bằng chứng.
3. Verifiers M1/M4/semantic và wrappers M1/M3 mặc định không ghi acceptance. Explicitrecord chỉ tạo file mới, externaloutput độc lập và khôngoverwrite. Đây là sửa quản lý evidence; canonical acceptance/hash serving cũ giữ nguyên. M2 từ chối mainoutput cũ và child audit gắn với reportname. Không chạy lại reportgenerators để sửa acceptedreports.
4. Npm audit online phát hiện GHSA-68fv-2mgg-jv7q trên source-map-js1.2.1. Pin override đúng1.2.2, npmci và chỉ đổi lockentry này; không nâng stack hàng loạt. Offlinecachedaudit0 trước đó không là bằng chứng securitycurrent. Pythonpipcheck chỉ compatibility, không vulnerabilityaudit.
5. Công thức BPR được viết rõ penalty trong sumtriple, đúng code/finite-difference. M4 oldnoCI/semantic oldnoSpark được ghi đúng mốc, liên kết conditionalcourseCI/localF1. Không đổi hyperparameter, protocol, data/MLcore/pointers. Nghiên cứu cũ không bị retune; development-test vẫn đã xem.
6. DockerDesktop đã bật từ ngoài trước audit; chỉ bật lại existingDB để testprivate schemas. Dọn QA, xác minhpublichashes và dừng DB, giữvolume/Desktopinitialstate. 94tests/73browserchecks và independentreplays là bằng chứng local, không chứng nhận F2/M5/M6/finaldelivery.

## Course extension theo bài giảng — 15/10/2026

1. Theo yêu cầu bổ sung các mục mức trung bình trở lên: EDA sâu/error/ablation/paireduncertainty, một association-rule baseline và K-means catalog exploration. Không thêm classifiers/PCA/các thuật toán ít phù hợp, không sửa frozen giữa kì hoặc tự mở rộng scope thành toànF2–F7.
2. Dùng context M1/M4/semantic bất biến và currentfullcandidates/protocolv1. Namespace `experiments/course/` và `artifacts/course/` mới; model cũ không fit/tune lại. Đây là development extension trên dữ liệu đã explored; không dùng metrics đó như kết quả contextL/F2 hoặc untouched final test. Không đổi protocol, vì vậy các run cũ không cần chạy lại.
3. Chọn Apriori bounded maxitemset3 (đủ học join/prune/rules, phù hợp currentdataset/tài nguyên), không cài thư viện hoặc launchSpark. Uniformtrain-user positive baskets, giữemptybaskets trongdenominator; mincount5/10/20, confidence.1/.3/.5, strictlift>1, candidate/rulebudgets hardfail. Chọn bằng validationNDCG1/3/5, locktấtcảseedtrước test. Max confidence×log2lift, Popularbackfill cóexplanation riêng; không diễn giải rankingutility thành probability.
4. K-means trên traincatalogTF-IDF/L2, EuclideanSSE/silhouette, k4/8/12/n_init10; chọnintrinsic, không querylabels, khôngcandidatefiltering. Bảo lưu runA; runB đổi stabilityseeds từ43/44 sang101/102 vì trùngprimaryseed ởA. Grids/weights/data/cases/candidates/ranking khôngđổi, aggregate metricsA/Bkhớpexact. Không chọnlạingưỡng theo test; không làm lạiM1/M4/semantic.
5. Bootstrap paireduser2000resamples/95%, từng fixedseed/common/support; so7comparisons bằng frozenpredictions. CIconditional, khôngmultiple-comparisonadjustment, khôngpvalue/significance/cross-seedpooling. Mean/sampleSD cũ vẫngiữnghĩacũ. Errorcasesquery chỉdùng phân tích hậu kiểm, khôngfeedback vào tuning hoặc onboarding.
6. Extension dùng auditedfile registry (manifest+verificationhash+catalog) đểkhông thay SQLregistry/userdata/defaultmodel cũ. Admin-onlylab đọcsummary thật, khôngexpose historicaluserIDs/queries; regularusers cóthểchọnassociationtrongexistingselector. Không đổi .env/DBschema/lockfiles; no-store choresponsesadmin.
7. QA dùngisolatedschema. Dockerstartup crash sockettạm; giữbackupDocker/run, dùnglạicontainer/volume cũ, khôngreset. Các lỗiVite/temp-rename doWindows sandbox xửlýbằngchạygate ngoàisandbox, khônglàm yếutest.80tests/28browserchecksPASS, publicDBfingerprint giữ. Các acceptance cũ giữbấtbiến; sourceUI/backend mới cóevidence riêng, không rebaseline UI12/10.

Evidence: [modelcard](docs/research/course-extension-model-card.md), [QA](docs/testing/course-extension-20261015.md), `experiments/course/course-20261015-b/verification.json`. Tiếp theo theoSTATUS; F2/F3/M5/M6 chưa nghiệmthu bởi extension này.

## UI toàn bộ theo ui-ux-pro-max — 12/10/2026

1. Người dùng giao scope UI riêng trong cuoi-ki; không tiếp F2 chỉ vì RAM hiện tăng. Quyết định giữ ứng dụng và bàn giao F2-L chưa chạy vẫn hiệu lực.
2. Skill search theo gaming/catalog, React forms và keyboard modal. Dùng nền than/mint để giữ nhận diện; điều chỉnh đề xuất 3D/font mạng/animation nặng thành surfaces tĩnh, font hệ thống và ảnh Steam từ catalog. Feature shelf là library sample, không phải model/ranking mới. Không thêm dependency.
3. Giữ API/data/protocol/model pointers. Summary nghiên cứu đếm registry thật; không giả metrics hoặc gọi development-test là final untouched test. Feedback/wishlist khi xóa thẻ phải giữ focus; modal game tương tự trả focus về opener ban đầu.
4. UI integration dùng schema disposable migrate + copy catalog/registry; quyền admin chỉ trong schema đó rồi cleanup. Fingerprint public tables trước/sau giống nhau. Runtime 65 tests gồm 11 fixture tests F2, không launch worker/context F2-L.
5. Acceptance chỉ UI local với 70 browser checks/65 tests/build/i18n211/contrast token pairs. Report ghi rõ một credential comparison bị redaction có functional registration thay thế và các giới hạn chưa kiểm. Source đã nghiệm thu được archive; evidence freeze, verifier chỉ đọc và báo current source match, không khóa living STATUS/README vĩnh viễn.


## F2 chuẩn bị và dừng theo RAM/user decision — 05/10/2026

1. Khóa plan `f2-l.json` trước thực thi, source F1 L accepted/pins/Parquet readback compact bridge, protocol v1/seeds42–44/full-catalog giữ nguyên. Không đổi research semantics, không model fit; features train chỉ tags/genres, training CSR/user histories tách held-out cases, loader cần accepted manifest SHA. Source/plan đơn thuần chưa là context được nghiệm thu.
2. RAM preflight đầu2,478GiB nhưng trước launch chỉ0,82–0,91GiB. F2 compact Python gate2GiB/RSS0,5/floor1,25/disk8/temp1/time180; ngân sách mới khác workload Spark, không hạ Spark gate4. Failed run a/b giữ trước worker launch, không staged dataset/output. Retry b lazy-load SciPy để giảm launcher, budgets nguyên, vẫn blocked. Không nhắm clean-cache purge vì Docker cache nhỏ; không kill user apps.
3. Người dùng chọn giữ ứng dụng hiện tại và bàn giao F2 chưa chạy. Dừng dependent execution/tests/regression; chỉ AST syntax7 files và frozen hashes được kiểm.11 tests mới, independent audit, CSR/candidates/replay/figures/acceptance **NOT RUN**; không gọi code tồn tại là verified CLI hoặc suy số cohorts từ F1.
4. HTTP500 ban đầu do DB cuối kì stopped; Compose up đúng volume cũ, không reset/seed; probe đạt với DB4/2235/7/7 và old model IDs.1.059 frozen S/scale evidence hashes nguyên,196 historical protected giữ. Source cha/giữa kì/default serving không sửa.
5. Tiếp quản F2 sau fresh gate và người dùng cho chạy lại: tests/build/replay/audit/retention/figures/regression/docs rồi freeze acceptance. F3 search space/validation selection phải khóa trước test scoring và rerun tất cả models cùng context; historical source đã explored nên giữ development-evaluation label. F4–F7/final reports chưa đạt.

Evidence: [F2 report](docs/testing/f2-report.md), `output/final/f2/20261004-context/preparation-check.json`. Date labels/timestamps phân biệt; các mục dưới là lịch sử.

## F1 scale M/L và actual memory guard — 04/10/2026

1. Sau S đạt và fresh RAM gate, khóa `f1-m.json`/`f1-l.json` trước chạy. Kế thừa raw/policy/seed104/features/budgets F0; active_stage/dataset ID/namespace mới. Giữ toàn observation (âm/trùng) trước clean; M20k, L toàn25.485 raw users. S/M uniform sample độc lập theo n nên không bảo đảm lồng nhau. Không đổi research protocol hoặc tạo model metrics trong F1.
2. Converter chọn stage từ frozen plan; invalid stage/count bị chặn trước tạo namespace. Đổi code fingerprint nên không resume conversion S cũ; dùng namespace mới hoặc verifier read-only. S conversion/run/artifacts giữ bất biến; source-before backups khớp provenance S. M/L projection raw chunks giống S; selected chunks khác đúng seed/count. L completed reuse16/0 và fresh-JVM restart canonical exact đã chạy.
3. Rebuild image mới `playnext-f1-scale:20261004` từ cached locked dependencies/JDK. Không sửa pin/image S. Cgroup thực là v1: sửa sampler đọc v1/v2, null khi unavailable, không sửa raw memory evidence S. Bổ sung abort RSS trong worker và kiểm actual Linux RSS/breach/status trước publish. Smoke128MiB với RSS budget1 byte exit86 đúng; không claim physical OOM test. Kernel cap2GiB và host launch/floor/time/disk/temp gates giữ nguyên.
4. M/L/restart parity8/8, Parquet/readback/schema, plans/events99 stages, time/RSS/cgroup/task I/O và54 tests/runtime đạt. L25.485/2.869/47.492 khớp F0 toàn nguồn. Existing V1 chỉ59.305 raw reviews; không gọi đây là million-row hoặc cluster scaling. Reference Windows và Spark Linux có output/audit/cache khác nhau, không controlled speedup. Không drop cache trong scale, không đổi serving/train/default model/DB.
5. F1 scale hoàn thành; bước tiếp F2 freeze L context/card/train-only catalog/splits/candidates/config/protocol/leakage tests. F3 phải rerun toàn model family cùng context mới. Historical M1/M4/semantic/model hashes và393 frozen S/F0 evidence kiểm lại; giữ negative results. V2 thiếu recommend vẫn blocked; không thay nhãn bằng text/hours. Fresh-machine/F4–F7/final reports chưa đạt.

Evidence: [report scale](docs/testing/f1-scale-report.md), `output/final/f1-scale/20261004T145500Z/verification.json`. Các mục dưới là lịch sử.

## F1 pilot S và fallback runtime — 04/10/2026 (lịch sử)

- Giữ source/policy/hash/seed104/configF0. S5k chỉ pilotETL, nhỏ hơnhistoricalM1sample20k. KhônggọiS làlarge-dataupgrade, không tạo split/query/profile/tuning hay metrics model mới. M/L cầnrun/config/gate riêng trướcF2/F3.
- Separate lock gồmPySpark4.0.4/Py4J0.10.9.9 vàbuildtools theoSHA256PyPI, khônglatest; downloads435,8MB+Pythonofficiallayers48,25MB<1GiB. Lượt tải lớn treo được giữ; boundedranges32I/Oslots/1MiB/≤32MiBbuffers hoàn tất, không đổi versionpin.
- WindowsPython3.11.5/Java21 đãcàiSpark nhưng HadoopfilesystemfailHADOOP_HOME/winutils. DùngfallbackF0 đãchốt: DockerLinux/Python3.11.17/JDK17.0.15cached/local[2]/driver1g/container2CPU/2GiB/no-network. Chỉ runtimepatch/OS đổi, label/data/samplingsemantics giữexactparity fixture+S+restart. Khôngtảiwinutils ngoài. Pin/provenancef1-docker.json; localJDKimageID chưaportable registrydigest.
- Typedprojection bỏreviewtext, khôngcleanfinalpairs ởPython rồi bọcSpark. Spark nativeSQL/schema/NULL/filter/Windowfirstmetadata/conflictminmax/group/date/join/taggenre/histories/Parquet. Compactcleanedexports≤100krows/table; no rawcollect/Pandas/UDF. Parity exact8groups vàF0sample; giữ499zero-positiveusers.
- Conversioncheckpoint fingerprintinput/config/code +chunkhash/size/count; interrupted2chunks preserved/reused; orphanpartial abandoned. Sparkfails rebuildnamespace mới; outputrename chỉsauparity; newJVMrestartcanonicalexact. Khôngoverwriteold196/M1/M4/semantic/artifacts.
- RAMgate4GiB khônghạ: từ3,49→5,52GiB rồiDockerbuildcache khiến1,90GiB. Đọcproc evidenceclean3,26GiB/Dirty0, sync+drop_caches1, khôngstopapps/DB; launchchỉsaugatemới≥4. Timingcachekhôngcontrolledcold/warmbenchmark. RSSPython+JVMsample0,5s,shared-pagecaveat; cgrouppeakmissing đượccoi unavailable/null, khôngzero.
- F1 timing vàSparkstage/taskIO làđoETLlocal, khôngAPIlatency/per-modelRAM/multi-nodescale. Stdlibreferencekhácoutputauditcosts/OS nênkhôngclaimsSpeedup. M/L chưađo. F0originalverifierfrozenlivingdocsđượcbảo toàn; F1successor kiểmimmutableevidence+historicaldata, ghi provenance riêng cho livingdocs/source.

## F0 và scope F1 — 04/10/2026

1. F0 chỉ audit/runtime/resource/source/gaps và chốt pilot; không train/tune/activate context mới. Bảo toàn196files data/artifact/run/codeML/config cũ bằng pre/post hashes. check_m2/verify_m1 thêm --output, dùng F0 output riêng. API dùng saved semantic vectors; encode nằm semantic venv. Không đổi protocolV1.
2. Ưu tiên nguồn V1 cùng recommend semantics:25.485users/47.492joined positives. S5k/M20k/L25.485 seed104; giữ đủ selected-user observations trước clean, không cắt rows/k-core. Mẫu F0 chỉ quality, không split/model dataset. F1/F2 tạo namespace mới, F3 rerun cả family; không quy kết model gain từ scores hai dataset khác nhau.
3. V2reviews FAIL policy cũ: HTTP2061MiB/4.703records thiếu recommend, user_id chưa đầy đủ; early_access/hours/text không là nhãn boolean. Không tải full1,34GB, không tự đổi label. Muốn dùng V2 cần source/label/identity decision/version/ablation mới và rerun comparators; prefix không chứng minh đủ histories/cohorts.
4. F1 candidate PySpark4.0.4 theo stable maintenance/docs đúng phiên bản (Python3.9+/Java17+); máy3.11.5/21.0.3 phù hợp version, Windows/lock/job chưa test. local[2]/driver1g/process-tree2GiB; gate RAM4GiB/temp2GiB/free8GiB/time600s. RAMđo3,38GiB chưa launch Spark; không kill apps/stop DB hoặc install Spark trong F0. Resume/failure policy ở configs/final/f1-pilot.json.
5. Npm audit Vite6.3.5 high → targeted patch6.4.3/lock/npm ci/audit0/build. Không nâng ML/backend chỉ vì deprecation warning. Static build được FastAPI phục vụ; dev server loopback. Npm audit0 không là full security acceptance.
6. Browser F0 qua QA account riêng, HTTP thật/screenshots; không admin promotion/old-account change. Model selector reset default sau reload theo code hiện tại; profile/hidden/wishlist/locale giữ. Guided checks không là CI/WCAG/usability/load test. Owner Hùng/Long trong matrix là đề xuất cho bước sau, không lịch sử contribution.

Evidence/commands: docs/testing/f0-report.md và output/final/f0/20261004T123500Z/verification.json. Không đổi protocol/data/model quality nên không cần rerun nghiên cứu V1; F1/F2 chỉ chuẩn bị context mới.

## Rà soát giữa kì04/10/2026 (lịch sử)

Bản sửa nộp mới: `../submissions/midterm-20261004/project`; ZIP `../releases/Playnext_Midterm_Group6_20261004_reviewed.zip`. Không ghi đè bản30/09. Sửa test hard-code run_id, va chạm cookie với bản cuối kì và verifier báo cáo thiếu log/tự ghi evidence. Tái tạo baseline từ raw local đã pin;36rows metrics/cases/splits giống run gốc;27tests/Alembic/pip/build/audit đạt với run mới. Npm audit0. Browser cookie độc lập/reload/5support/mobile390 đạt. Báo cáo Word33/IEEE5trang giữ nội dung,39giá trị khớp, render/xem lại; chưa xác nhận template giảng viên hoặc máy độc lập. Phân công Hùng dữ liệu/thuật toán, Long đánh giá/tái lập/demo và kiểm chéo ở `PHAN_CONG_GIUA_KI.md`; không khai báo đóng góp lịch sử. Evidence `../submissions/midterm-20261004/verification.json`, review `project/docs/testing/review-20261004.md`. Bản mới chỉ sửa lỗi giữa kì; workspace chính tiếp tục cuối kì theo STATUS.

# Quyết định — 2026-09-12

## Bản nộp giữa kì riêng — 2026-09-30

Theo yêu cầu người dùng, phục hồi snapshot M0–M3 ngày18/09 vào ../submissions/midterm-20260930/project thay vì tắt tính năng trong workspace cuối kì. Kiểm archive và từng file theo manifest gốc. Không dùng các model/kết quả M4/semantic hoặc UI nâng cấp để trình bày giữa kì. Báo cáo tiếng Anh được sửa mô tả/hình UI và giới hạn đúng bản nộp, giữ metrics M1/benchmark M3. Những thay đổi bảo trì: Vite6.4.3 xử lý advisories từ npm audit, DB Compose/ports riêng, khôi phục metrics.csv bị snapshot bỏ sót theo hash. Không thay protocol/dataset và không cần chạy lại thí nghiệm chất lượng. Kiểm27tests và audit lại; ZIP allowlist source/evidence/reports có checksum, không có credentials/data/models/runtime. Máy nhận cần tái tạo pipeline. Bản chính và snapshot/report cũ giữ nguyên.

1. **Phạm vi M0**: thư mục ban đầu chỉ có kế hoạch/prompt, không AGENTS.md, STATUS.md, DECISIONS.md hay `.git`. Bảo toàn hai file gốc. Chưa khởi tạo Git/commit; chưa xây full-stack hoặc baseline vượt milestone.
2. **Stack**: giữ React + TypeScript + Vite; FastAPI, SQLAlchemy/Alembic, PostgreSQL; pandas/NumPy/SciPy/scikit-learn ở M1. M0 stdlib Python 3.11.5, không dependencies ngoài, không có lý do cài frontend/backend lúc này. Pin/lock và kiểm tra tương thích ở lần cài thực tế.
3. **Nguồn**: reviews UCSD V1 (6.94 MB) + metadata UCSD V2 (2.74 MB). V2 reviews khoảng 1.34 GB theo HEAD, chưa cần tải ở M0. Không nhập nhằng thống kê V2 với V1. Hai bản nối bằng Steam app ID có provenance; khác snapshot có thể gây thiếu metadata/bias, không join tên và không sử dụng global sentiment/metascore làm feature.
4. **Nhãn/clean**: `recommend is True`, unique user–item, cặp mâu thuẫn loại, metadata duplicate giữ dòng đầu. `title` fallback `app_name`. Missing metadata loại khỏi positive catalog và báo số lượng. Thiếu tags giữ lại, fallback được thiết kế ở M1. Không k-core.
5. **Timestamp**: ngày review `posted` không phải giờ chơi; dữ liệu có ngày thiếu năm. Không suy năm từ collection/Last-Modified. Protocol chính random holdout nhiều seed, không chronological prediction. `release_date` không là timestamp interaction; `last_edited` không dùng để dựng lịch sử.
6. **Sample**: seed 42, 5.000 raw users unique ngẫu nhiên, giữ toàn bộ positive đã làm sạch liên quan. Catalog giảm là hệ quả sample user, phải báo ảnh hưởng độ khó. User 0 positive vẫn được đếm. 242 users đủ k=5 trước split; M1 phải kiểm tra số sau train-catalog filtering. Có thể mở rộng tới 20.000 users nếu cohort quá nhỏ; giữ seed/protocol và version dataset, chạy lại toàn bộ baseline.
7. **Điều kiện sử dụng**: landing page cung cấp dữ liệu nghiên cứu và yêu cầu trích dẫn; chưa thấy license tái phân phối cụ thể. Local academic prototype khả thi, không mặc định giấy phép mở/redistribution. Lưu URL/checksum và không publish raw. Citation khởi đầu của nguồn Steam: Kang & McAuley (ICDM 2018), Wan & McAuley (RecSys 2018), Pathak et al. (SIGIR 2017); kiểm tra paper liên quan khi viết literature review M3.
8. **Môi trường tải**: urllib qua lệnh `python` gặp certificate-chain error; không tắt TLS. Invoke-WebRequest tải chậm/bị gián đoạn, chuyển curl.exe với resume + hash. Docker CLI có nhưng daemon chưa chạy, psql không trong PATH; xử lý setup PostgreSQL tại M2, không là blocker M0.
9. **Auth/API**: session server-side, cookie HttpOnly và CSRF/Origin, role check backend; tags preferences tách bảng; lịch sử nghiên cứu không thành tài khoản. Đây là thiết kế, chưa được chứng minh bằng API/DB tests.

## Bổ sung M1 — 2026-09-15

10. **Mở rộng sample trước khi xem model scores**: kiểm chứng lại M0 đạt; preflight mẫu 5.000 sau split/candidate có catalog 1.118, common validation 14 và test 23. Dùng quyền mở rộng đã chốt ở quyết định 6 để lấy 20.000 user, cùng seed42 và cleaning; output/config mới tách M0. Common cohort mới validation125/test123. Không đổi protocol v1, không chọn mẫu dựa trên metrics. Mọi baseline M1 dùng cùng sample mới; không so trực tiếp điểm 5.000 và 20.000.
11. **Dependency cài thật**: venv Python3.11.5; NumPy2.2.6, SciPy1.15.3, scikit-learn1.6.1, pandas2.2.3, matplotlib3.10.3, pytest8.3.5, psutil7.0.0. Các wheel Windows được cài thành công, pip check không conflict; freeze toàn bộ transitive versions vào requirements.lock. [Hướng dẫn chính thức sklearn1.6](https://scikit-learn.org/1.6/install.html) đã đối chiếu; không khẳng định đây là phiên bản mới nhất.
12. **Chi tiết triển khai baseline**: TF-IDF smooth IDF, tags/genres nguyên cụm có namespace, L2 vectors/profile; không title/review/sentiment features. ItemCF cosine trên binary train matrix, block sparse 128 items, self=0, row Top-N; sum support neighbors, không shrinkage. N=[20,50,100] chọn bằng validation macro NDCG ba mức, tie nhỏ N; chọn100 trước test phát triển. Đây là cụ thể hóa protocol, không thay split/metrics.
13. **Candidate/fallback**: catalog sorted source_id dạng chuỗi, tie cùng score theo thứ tự đó. Mọi model loại đúng support đã cung cấp và hidden, không loại query. Cold/unknown support hoặc hoàn toàn không có tín hiệu → popularity, trả reason; partial zero-score candidates vẫn có thể xuất hiện khi cần đủ K, score0 không là xác suất. Nếu thiếu file/schema model thì loader báo lỗi rõ; fallback vận hành và log startup thuộc adapter M2.
14. **Bằng chứng M1**: hai run giữ nguyên config và metrics bằng nhau, 18 tests đạt, audit độc lập 3.138 cases/9.414 predictions/36 rows. Run đầu giữ nguyên; run thứ hai chỉ bổ sung instrumentation thời gian/provenance, không đổi ranking. Most Popular tốt nhất common cohort trong run này; không thay config theo test để đòi cải thiện. M1 development-test không được trình bày như test cuối M6 chưa dùng để phát triển.

## Bổ sung M2 — 2026-09-17

15. **Full-stack local**: React19.1/TypeScript5.8.3/Vite6.3.5, FastAPI0.115.12, SQLAlchemy2.0.41/Alembic1.16.1, psycopg3.2.9, PostgreSQL17.5-alpine. backend/requirements.lock tách root ML lock; frontend/package-lock.json khóa npm. Đã pip check, build và migration trên runtime thật; không tuyên bố phiên bản mới nhất.
16. **Online inference**: giữ nguyên run M1, không train trong request. Content TF-IDF cho support; Popular cho 0 support/no signal. Tags khai báo độc lập dùng train vocabulary/IDF; chưa đánh giá offline onboarding tags. Lựa chọn content cho demo không phải tuyên bố tốt hơn Popular. M1 common metrics vẫn cho Popular tốt hơn. Explanation chỉ dùng tín hiệu model, score không là xác suất.
17. **DB và auth**: schema thực tế trong architecture/overview; Argon2, server sessions token hash, HttpOnly/SameSite cookie, Origin + CSRF, quyền admin ở backend. Tài khoản historical không nhập thành tài khoản app. Seed 2.235 train games + 36 metric rows idempotent và có checksum. Không seed tài khoản mặc định; admin cấp bằng CLI local.
18. **Support hiệu lực**: bảng preferences là trạng thái hiện tại; PUT thay toàn bộ, like/dislike cập nhật cùng event append-only. Không replay like cũ để ghi đè lựa chọn mới. Wishlist/click không đổi support. Profile row lock refresh tránh dùng version cũ khi identity đã load trước một transaction khác.
19. **Vận hành phạm vi M2**: Compose chỉ DB, FastAPI phục vụ frontend build cùng origin. Dùng 127.0.0.1 thay localhost cho PostgreSQL sau lỗi kết nối IPv6 trên máy này. Ngày17/09 Docker Desktop không start do stale socket/reparsepoint; đã đổi tên hai thư mục runtime thành run.stale-20260917 và docker-secrets-engine.stale-20260917, giữ backup và database volume. Không factory reset. Không coi việc này là benchmark hay khả năng phục hồi production.
20. **Protocol**: không thay protocol/data split/features/metrics M1; audit artifacts vẫn đạt. M2 tests dùng tài khoản thử và catalog thật, không tạo kết quả nghiên cứu mới. M3 tiếp theo hoàn thiện gói giữa kì, benchmark máy mục tiêu; M4/M5 chưa nghiệm thu.

## Bổ sung M3 — 2026-09-18

21. **Benchmark độc lập với chất lượng**: dùng125 validation common users tại1/3/5, toàn train catalog trừ support, K10. Mỗi baseline chạy subprocess riêng, warmup125 rồi5 lượt; pin thread libraries=1. Chỉ timing recommend, không HTTP/SQL và không dùng query/tuning. Lưu raw times và hash workload/code. Peak working set bao gồm toàn bundle/thư viện, numeric array bytes không là per-model peak RAM. Không suy throughput production hoặc thống kê nhiều seed từ repeated calls.
22. **Không sửa baseline/protocol**: bổ sung report/benchmark/check/snapshot ở scripts; code ML và artifacts giữ nguyên, audit lại. Văn bản protocol v1 vẫn giữ phần lịch sử tại M0, trạng thái thực thi được làm rõ ở báo cáo M3. Không cần chạy lại quality experiments vì không đổi thuật toán/dữ liệu.
23. **Fresh environment**: venv mới .venv-m3 với backend lock và npm ci trên cùng Windows, dùng PostgreSQL/raw/artifacts đã có. Báo kết quả thực tế trong experiments/m3/verification.json; không gọi là clean OS hoặc independent user acceptance. Bản chụp ZIP source/evidence có checksum thay cho Git tag vì hiện chưa có .git; không mang theo secrets/raw/models/DB.

## UI/UX và bàn giao — 20/09/2026

24. Nâng UI/UX theo yêu cầu riêng trước M4: giữ API/model semantics, SVG/CSS assets không có claim ảnh Steam chính thức; CLI browser evidence và regression tests. M5 chưa hoàn tất toàn diện.
25. Gói đồng đội source-only theo allowlist, manifest SHA256 nội bộ và checksum ZIP; không gửi .env/DB/tài khoản/raw/model/dependencies. Người nhận tái tạo bằng pipeline đã pin và đặt MODEL_RUN_ID mới. Không gọi source ZIP là backup DB hoặc cài độc lập đã kiểm trên máy khác. AGENTS.md là quy tắc chính, agent.md trỏ về đó.

26. **Ảnh game24/09**: Steam header capsule remote theo numeric source_id, không thêm cộtDB hoặc download vào dataset. Card và modal dùng chung GameArtwork, fallback artwork chữ khi lỗi, ảnh hiện tại có thể khác snapshotUCSD. Không dùng ảnh làm training feature. Tham khảo loại header capsule: https://partner.steamgames.com/doc/store/assets/standard?l=english ; endpoint440/header.jpg đã trả HTTP200 image/jpeg khi kiểm.

27. **Song ngữ25/09**: i18n frontend nhẹ không thêm package; Vietnamese source keys + en.json, dynamic patterns cho message hiện tại. Language lưu browser, không DB profile và không thay request/model; tên game/tags nguyên nguồn. Thông báo API chưa có mapping giữ nguyên; khi thêm API message phải cập nhật dictionary/check. Tests kiểm ký tự$ trong tên game để tránh replacement expansion.

## M4 — thiết kế khóa trước chạy, 29/09/2026

28. Giữ sample20k, protocol v1, train-only catalog, nested1/3/5 và short_observed của M1. Seeds42/43/44 thay split/fold seed trên cùng sample; không đổi sampling seed dataset. Seed42 bắt buộc khớp cases và metrics baseline M1. Không ghi đè artifact/pointer M1 hoặc báo cáo giữa kì.
29. BPR NumPy không thêm dependency: objective pairwise log-sigmoid + L2 mỗi triple, bootstrap observed pairs đều; negative đều từ catalog trừ train positives của user. Mini-batch256 synchronous SUM gradients, lr0.03, dimensions16/32, reg0.01/0.1, epochs20/40. Đây là triển khai tham khảo nhỏ, không thư viện phân tán. Công thức BPR tham khảo Rendle et al., UAI2009, https://arxiv.org/abs/1205.2618 .
30. New-user fold-in khởi tạo vector0, frozen item factors,40 bước mean-gradient lr0.1,16negative/support/bước, seed từ sorted support + run seed. Không nhận userID/query; trừ chỉ support khỏi negative sampling. Query có thể bị lấy như unobserved negative vì hệ thống không biết query; không dùng query để lọc. Train-user vectors không lưu/phục vụ.
31. Hybrid dùng min-max từng nhánh trên eligible candidates trước trộn (flat scores→0), CF branch là BPR. Fixed alpha0/.25/.5/.75/1; adaptive alpha=a/(a+n), a=.5/1/3/5/10. MMR top50 với similarity TF-IDF, lambda.5/.75/1; chọn base fixed/adaptive bằng validation. Primary criterion macro common validation NDCG1/3/5, ties first grid entry. Không tối ưu dựa trên test hoặc đặt điều kiện phải thắng Popular. PureContent/BPR/fixed/adaptive/before-afterMMR là ablation. MMR lambda1 có thể đồng nhất baseline; giữ tradeoff validation để không che kết quả âm.
32. Lưu grid/config/trials/selection trước development-test; từng seed tuning riêng. Ba seed là sensitivity trên cùng sample, không CI hoặc test độc lập. Benchmark local tính cả fold-in, xóa score cache mỗi call; không latency API. BPR/hybrid online chỉ tích hợp sau gate artifact/evaluation; hiện M1 website vẫn chạy như trước.

33. **M4 kết quả29/09**: 3seed hoàn thành, audit66.430predictions/252rows. Popular vẫn dẫn meanRecall/NDCG; không tănggrid sau xemtest. Tất cảMMRlambda1; seed43baseadaptive nên delta aggregate không là rerankgain. Demo cố địnhseed42 không best-seed selection; chỉauditedregisteredcatalog-compatible, UIcho chọnthử, defaultM1giữnguyên. Localpointer khôngđónggói.
34. **Mở rộng theo yêu cầu liên môn**: sau nghiệm thuM4, bước tiếp là semanticembeddings trêncatalog hiện tại rồi data/PySpark saupreflight. Inventory29/09 chỉRAMtrống2.24GiB lúcDockerchạy; chưa cài encoder/Spark hoặc tảiV2reviews. Phải pinencoderrevision/license/environment riêng, auditdescription trước; datasetmới versionriêng vàmọibaselinechạylại. Không coiSpark local làcluster hoặc invent chất lượngAI.


## Semantic extension — 2026-09-30

Khảo sát thực tế 32.135 metadata records không có description; chọn tags/genres (không title/reviews), giữ cùng thông tin với TF-IDF. Dùng pretrained all-MiniLM-L6-v2 Apache-2.0 revision1110a243fdf4706b3f48f1d95db1a4f5529b4d41 với ONNX CPU, hash cố định và venv riêng. Không fine-tune hoặc gọi dịch vụ trả phí. Giữ splits/cases/candidates M4 và ILD trong không gian TF-IDF. Alpha được chọn bằng validation và ghi selection trước development-test; .5/.25/0 là kết quả ba seed. Không đổi protocol/dataset, không phải chạy lại M1/M4; baseline được đối chiếu nguyên vẹn. Kết quả không hỗ trợ đổi default sang semantic. Website chỉ thêm demo có gate audit/registry/catalog. Chưa triển khai PySpark; cần preflight và dataset version riêng trước bước đó.


## Tách workspace cuối kì — 04/10/2026

Theo yêu cầu người dùng, phát triển từ thư mục cuối kì hiện tại, giữ source cha làm bản trước khi tách. Copy513files source/docs/config/data/artifacts/evidence; bảo toàn runs và protocol. Không lồng snapshot/ZIP giữa kì hoặc Git remote giữa kì; không chuyển/move dữ liệu nguồn. Tạo lại môi trường Python3.11/backend và semantic từ lockfiles, npm từ package-lock; không copy virtualenv. Giữ .env chỉ local và dùng tiếp Compose game-recommender/DB15432 để giữ tài khoản; một API8000 mỗi lần. Không thay dataset/protocol/siêu tham số hoặc tạo kết quả nghiên cứu mới trong thao tác tách thư mục. Bước kế tiếp vẫn resource/data preflight rồi pilot PySpark; M5/M6 chưa hoàn thành.
