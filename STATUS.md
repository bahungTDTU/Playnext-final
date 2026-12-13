## Bản nộp cuối kì · 13/12/2026

[ZIP nhóm 6](releases/Playnext_Final_Group6_20261213.zip) · [SHA-256](releases/Playnext_Final_Group6_20261213.sha256) · [Chạy trên Windows](SUBMISSION.md) · [Báo cáo TDTU/FIT](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf)

Chương 7 trong bản 41 trang có demo ba phút, BA và kết quả Discovery ở trang PDF 32–34. Đã đối chiếu 350 file sau giải nén trên máy phát triển với venv và DB Docker mới. Legacy và F3 sẵn sàng, Course Lab hoạt động, đủ 2.741 game. Chrome xác nhận nguồn cơ chế chơi, hai trang đầu Sports không trùng game, xem thêm đủ 19 game và cập nhật rồi rút lô Dying Light. Gate đạt 207 test, 1 cảnh báo. Chưa thử trên máy thứ hai. [Biên bản theo checksum ZIP](docs/testing/submission-20261213.json).

## Đa dạng Sports · 13/12/2026

Sports ngoài gu đạt 10 tổ hợp thể loại thực chất trong top 10, độ đa dạng 0,553 → 0,577 và 0 game trùng với Phù hợp với tôi. Bảy hồ sơ còn lại giữ nguyên thứ tự. p95 Sports 9,63 → 10,17 ms. p95 của bốn truy vấn tham chiếu 49,80 → 45,80 ms. Gate 207 test, 1 cảnh báo. [Bảng tám hồ sơ và evidence](docs/testing/catalog-refresh-20261213.md).

## Kiểm lại tám hồ sơ ngoài gu · 13/12/2026

Ngoài gu trên cùng catalog 2.741 game. Racing ít metadata nhận 10/10 gợi ý có căn cứ. Portal lọc Sports giảm từ 3 game trùng xuống 0 trong top 10, độ đa dạng thể loại giảm 0,594 → 0,553. Sáu top ngoài gu còn lại giữ nguyên thứ tự. Gate 206 test, 1 cảnh báo. [Báo cáo trước/sau và bằng chứng Chrome](docs/testing/catalog-refresh-20261213.md).

## Discovery · nghiệm thu local ngày 13/12/2026

Đã xuất bản 50 game mới và cập nhật 101 game đã có trên DB phát triển. Catalog đạt 2.741 game, 147 có review cùng phạm vi. API khách trả 2.670 ứng viên chính, 54 mới phát hành, 106 đáng chú ý và 4 game có cơ chế được duyệt. Sáu trong bảy hồ sơ có gu nhận đủ 10 thẻ ngoài gu. p95 local 38,11 ms trên cache ấm. Gate 204 test, 1 warning, migration QA, audit M1, build, i18n và Chrome đạt. Diễn tập rút lô giữ dữ liệu mới hơn. Lô demo Dying Light đã rút sau khi xác nhận web. Còn thiếu đánh giá của người chơi thật và đo tải nhiều người dùng. [Báo cáo, ảnh, giới hạn và demo](docs/testing/catalog-refresh-20261213.md).

## Khám phá game theo mục tiêu người chơi · 12/12/2026

Catalog web có 2.691 game, 2.617 ngày phát hành và 2.620 ứng viên cho khách. Sáu App ID mới xuất hiện được trên web. Gate local đạt 196 test, i18n 368 lời gọi. Chrome kiểm desktop/mobile, VI/EN, lưu/ẩn và tái hiện F3/BPR cho admin. Có dữ liệu đánh giá cùng phạm vi cho 4 game. Chưa có đánh giá người chơi thật. [Kết quả, ảnh và kịch bản demo](docs/testing/discovery-20261212.md) · [Vận hành và quay lui](docs/operations/discovery.md).

## Giao diện theo taste-skill · 09/12/2026

Áp nguyên tắc của taste-skill (design-taste-frontend 2.5.1) vào toàn app, không cài kit/gate, giữ màu xanh mint và font hệ thống. Hero Khám phá dùng ảnh Steam thật, tiêu đề nêu rõ gợi ý game Steam, một số liệu thật (2.235 game) và hai nút động từ + đối tượng; bỏ dải khẩu hiệu và chú thích dưới ảnh. Thêm `frontend/src/taste.css`: một thang bo góc, vùng chạm tối thiểu 44px, hero vào một lần, thẻ nhấc 2px, ảnh zoom 1.03, nút nhấn, gạch chân vẽ khi hover; tắt khi giảm chuyển động. `check_i18n` đạt 332 lời gọi, build đạt; Chrome kiểm 1440 và 390 VI/EN, không tràn ngang, không vùng chạm dưới 44px, 0 ảnh lỗi. Chưa chạy lại full pytest/check_m2 (backend không đổi). Web local chạy ở cổng 8010 vì cổng 8000 bị project khác chiếm. [Thiết kế](design-system/playnext/pages/taste-20261209.md)

## Bìa báo cáo học phần · 09/12/2026

Word và PDF hiện có 38 trang. Bìa chính và phụ bìa sử dụng logo từ Mẫu 1E và 2E của TDTU, điều chỉnh tên loại báo cáo cho học phần Data Mining. So sánh văn bản và bản render của cả 36 trang sau bìa với PDF trước đều khớp. Bản sửa ảnh Steam đã chạy lại 7 test, build frontend và kiểm 335 lời gọi dịch. [Báo cáo và nguồn mẫu](output/reports/final-20261128/README.md).

## Tải ảnh bìa Steam · 01/12/2026

Kết nối HTTPS tới CDN Steam bị ngắt trên máy chạy local. API cũ chuyển lỗi tải thành 404. Danh sách và chi tiết nay dùng chung API ảnh, có bộ đệm ảnh dự phòng, và trả 503 cho lỗi tạm thời. Bản local ở cổng 8000 đã nạp bản sửa. API trả JPEG cho 12/12 bìa ở trang 6. Chrome hiển thị đủ cả ba bìa từng lỗi ở danh sách và chi tiết. Gate M2 đạt 192 test, build và audit M1. [Kiểm chứng](docs/testing/artwork-20261201.md)

## Slide Playnext cho một người, bản v4 và tài liệu ôn tập · 01/12/2026

Bản v4 có 13 slide: thêm slide Agenda ở vị trí 2 và đánh lại số trang. Lời thoại slide 1 rút còn 30 giây để tổng vẫn 15 phút. Bản v3 trước đó chỉ sửa trình bày ở slide 8, 9, 10 và 12. Kịch bản v4 khớp Speaker Notes ở cả 13 slide. Tài liệu ôn tập tiếng Việt 37 trang có 19 chương, trong đó một trang cho mỗi slide gồm hình, lời thoại và ý nghĩa. Các bản v1–v3 giữ nguyên. Thời lượng thực tế cần tập thử. [Slide v4](output/reports/final-solo-20261130/Playnext_Final_Solo_Presentation_EN_v4.pptx) · [Lời thoại v4](output/reports/final-solo-20261130/Playnext_Final_Solo_Script_EN_v4.md) · [Tài liệu ôn tập](output/reports/study-guide-20261130/Playnext_Huong_Dan_On_Tap_VI.pdf) · [Kiểm chứng](docs/testing/solo-presentation-20261130.md#bản-v3-và-v4--01122026)

## Slide Playnext cho một người, bản v2 · 30/11/2026

Bản tiếng Anh v2 bổ sung tên diễn giả và nhóm, nhãn dễ đọc, biểu đồ đường NDCG@10 chỉnh sửa được, giới hạn và hướng tiếp theo. Đã xuất 12 slide bằng PowerPoint và đối chiếu đủ Speaker Notes với lời thoại v2 theo mốc 15 phút. [Slide v2](output/reports/final-solo-20261130/Playnext_Final_Solo_Presentation_EN_v2.pptx) · [Lời thoại v2](output/reports/final-solo-20261130/Playnext_Final_Solo_Script_EN_v2.md) · [Kiểm chứng](docs/testing/solo-presentation-20261130.md#bản-v2)

## Slide bảo vệ Playnext cho một người · 30/11/2026

Bản PowerPoint tiếng Anh 12 slide có lời thoại đầy đủ trong Speaker Notes và kịch bản riêng theo mốc 15 phút, gồm 90 giây demo. Phần demo dùng Bộ Gốc M1 hiện chạy local và có phương án dùng ảnh chụp danh mục. Kết quả nghiên cứu lấy từ F3 đã khóa. Đã xuất 12 slide bằng PowerPoint và đối chiếu mốc nói, ghi chú và checksum. Thời lượng thực tế cần tập thử. [Slide](output/reports/final-solo-20261130/Playnext_Final_Solo_Presentation_EN.pptx) · [Lời thoại](output/reports/final-solo-20261130/Playnext_Final_Solo_Script_EN.md) · [Kiểm chứng](docs/testing/solo-presentation-20261130.md)

## Khôi phục website local · 30/11/2026

Playnext đã mở tại http://127.0.0.1:8000/ với Bộ Gốc M1 tái tạo từ dữ liệu Steam đã khớp SHA-256. API danh mục có 2.235 game. HTTP smoke đạt đăng ký, đăng nhập, lưu sở thích, gợi ý và đăng xuất. PostgreSQL và API đang chạy. Volume Playnext mới chưa có tài khoản cũ. Bộ Mở Rộng F3 và các tùy chọn M4, Semantic, Course chờ artifact local từ bản sao lưu. [Kiểm chứng](docs/testing/local-restore-20261130.md)

## Đồng bộ GitHub cuối kì · 29/11/2026

Thư mục `cuoi-ki` theo dõi nhánh `main` của [Playnext-final](https://github.com/bahungTDTU/Playnext-final). Bản đồng bộ gồm launcher hiện tại, mã nguồn, tài liệu kỹ thuật, báo cáo Word/PDF, slide và kịch bản ngày 28/11. Đã chạy `pytest tests -q` với 164 ca đạt, kiểm i18n đạt 335 lời gọi dịch tĩnh và đối chiếu 8 SHA-256 của bộ tài liệu ngay trong Git index. [Phạm vi nghiệm thu](docs/testing/acceptance.md) · [Lịch sử CI của repo](https://github.com/bahungTDTU/Playnext-final/actions/workflows/final-regression.yml)

## Báo cáo học phần tiếng Anh · 28/11/2026

Đã biên soạn báo cáo theo bố cục báo cáo tiếng Anh nhóm đã dùng tại Khoa CNTT TDTU. 8 chương, 2 phụ lục, 24 bảng, 9 hình và 13 nguồn tham khảo. Word đã cập nhật mục lục, số trang và xuất PDF 37 trang. Đã đối chiếu bảng F3 và Course, kiểm bốn cosine Semantic trong Steam mini và chạy lại ví dụ chọn láng giềng, Recall, NDCG. CI trích biên bản hosted ở commit ac410e1. Nhóm chưa có mẫu riêng của học phần; khâu đóng gói để sau. [Báo cáo](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf) · [Kiểm chứng](output/reports/final-20261128/qa/detailed/validation.json).

## Chỉnh báo cáo và slide Data Mining · 28/11/2026

Đã cập nhật báo cáo Word/PDF 6 trang, IEEE 2 trang, 12 slide và kịch bản theo lượt Hùng/Long 7 phút 30 giây mỗi người. Demo 90 giây. Các bảng ghi rõ cutoff 10, số game đã biết, kết quả theo nhóm và độ phủ; có ví dụ luật từ full V1 và cụm từ mẫu Course. CI ghi theo commit đã đo. [Bản dùng để trình bày](output/reports/final-20261128/README.md) · [Đối chiếu số liệu](output/reports/final-20261128/validation.json). Đóng gói và kiểm máy nhận chờ đợt bàn giao.

## Rà soát môn Data Mining · 28/11/2026

Phần nghiên cứu đủ để bảo vệ. Đã kiểm F2/F3, tính lại Recall@10 và NDCG@10 trên 120.980 danh sách, đối chiếu 40 ô số trong Word và kiểm lại Apriori/K-means trên mẫu Course. 164 test trong `tests` đạt. Báo cáo nộp cần làm rõ tên chỉ số, bổ sung bằng chứng EDA, luật, phân cụm và điều chỉnh thời lượng demo. Việc đóng gói và kiểm trên máy nhận còn chờ. [Kết quả và thứ tự ưu tiên](docs/testing/data-mining-readiness-20261128.md)

## Hoàn thiện chạy local · 10/11/2026

Launcher Windows seed cả baseline và bundle đang bật trên DB mới. Cổng web tùy chọn có origin ghi tương ứng. QA PostgreSQL trống đạt readiness hai bộ, 44 ca API Bộ Mở rộng, quyền Research/Course Lab, 9 bước Chrome mobile và seed lặp giữ hash các hàng đối chiếu. Hồi quy đạt 190 test, migration/build/i18n, phục hồi 13 bảng và bật lại Bộ Mở rộng sau rollback. F3 còn khớp 114 tệp trong biên bản integrity đọc lại. [Nghiệm thu](docs/testing/acceptance.md) · [Cẩm nang kiến thức và kiến trúc](docs/PLAYNEXT_KIEN_THUC_VA_KIEN_TRUC.md)

CI hosted trước lượt này đã đạt trên fixture tổng hợp ở commit `ac410e1`. Các thay đổi launcher của lượt này được kiểm local. Screen reader ngoài phạm vi theo yêu cầu. Đóng gói, chạy trên máy người nhận và M6 còn để sau. [Biên bản CI đã lưu](output/final/f6/20261110-01/hosted-ci/latest-runs.json)

---

## Xử lý các vấn đề cuối kì — 09/11/2026

**F5 đạt local.** Khung nổi bật dùng SVG nội bộ, giữ Steam capsule ở thẻ game và chi tiết. Chrome foreground có 0/20 LCP vượt 2,5 giây, tối đa 264 ms. Tải API 28.160 request, 0 lỗi, p95 lớn nhất ở 10 client 264,167 ms. [Bằng chứng](docs/testing/final-remediation-20261109.md)

**F6 đạt kiểm chứng local trên môi trường sạch.** Gate 190 test, migration/build/i18n, backup/restore 13 bảng, readiness/rollback/bật lại Bộ Mở rộng và Chrome mobile hai tài khoản. Đã thêm workflow CI. Lượt chạy hosted và máy khác còn mở. [Runbook](docs/operations/final-verification.md)

**F7 có bộ tài liệu.** Báo cáo Word/PDF và IEEE, slide, demo 15 phút và phân công Hùng/Long 50/50. Gói ZIP hoãn theo yêu cầu. M6 và nghiệm thu gói nộp vẫn mở. [Tài liệu](output/reports/final-20261109/README.md)

---

## Rà soát mức độ hoàn thiện cuối kì — 09/11/2026

**Chưa sẵn sàng nộp.** F0–F4 có bằng chứng local. F5 chưa đạt LCP với 4/20 mẫu trên 2,5 giây. F6 thiếu cài mới/CI/backup–restore và F7 thiếu gói tái lập đã được người khác chạy cùng bộ tài liệu cuối kì. M5/M6 còn mở. [Ma trận 16 tiêu chí và lệnh kiểm tra](docs/testing/final-readiness-20261109.md).

Chạy lại 166 test không cần PostgreSQL, frontend build, i18n, F1/F2/F3 integrity và 41.020 lượt đối chiếu adapter F4. ZIP handoff qua checksum 602 tệp nhưng thiếu Dockerfile PySpark, bundle F4 và một số hồ sơ/tài liệu cuối kì. DB/API không lắng nghe và Docker CLI không kết nối engine trong phiên này. Migration, HTTP integration, Chrome và load lấy theo bằng chứng cũ. [Kết quả lượt này](output/final-audit/20261109-01/).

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

## F2 full-V1 context — ĐẠT, 21/10/2026

Người dùng yêu cầu thực hiện bước tiếp theo; đã resume F2 sau fresh preflight RAMmin4,608GiB/disk45,621GiB, không hạ gate/kill apps. [Report](docs/testing/f2-context-20261021.md), [data card](docs/research/data-card-final.md), [interdisciplinary map](docs/research/final-interdisciplinary-map.md). Acceptance mới `output/final/f2/20261021-context/verification.json`. Plan `configs/final/f2-l.json` và logical dataset ID04/10 giữ nguyên; execution timestamps21/10.

Primary `f2-l-20261021-a`, replay `f2-l-20261021-replay` completed/published/audited,37payloadhashes exact. Full25.485users/2.869items/47.492pairs; seeds42/43/44 đều17.839train/3.822validation/3.824test users. Traincatalog2.434/2.443/2.483, pairs33.215/33.023/33.569. Common validation166/182/139; common test175/161/174 sau filter, same users/query ở support1/3/5. Short test support1:1.239/1.280/1.195; support3:294/325/280; support5 unavailable. Zero-history tách riêng.36retentionrows/figure thật và12.098candidate descriptors audited/run.

11 focusedF2 và98 fulltests PASS/1deprecationwarning; pip/Alembic/build/M1audit/runtime before-after PASS. Workerprimary/replay4,119/4,112s, sampledRSS98,184/99,559MiB; launchRAMmin2,086/2,479GiB, hostmin1,991/2,368GiB, budgets cũ đạt. Không gọi workerpeak là launcher/audit peak hoặc API latency. No freshSpark: compact export đã readback/pin ởF1. Không model fit/tuning/ranking quality hoặc activation mới.

2.053protectedfiles và106sourcefiles trướcF2 giữ; model/config/pointers/UI/formalreports/sourcecha/snapshots không sửa. Public12tables fingerprint không đổi; runtime hiện5users/2.235games/7versions/7runs, không dùng4users lịch sử. Owned API2440/8000 vàDB/Desktop bật tạm đã dừng lại, volume còn. Không browser/usability/load test mới;111browserchecks thuộc sliceUI trước.

**Bước tiếp F3, CHƯA CHẠY:** fresh resource preflight; freeze config/searchbudget/pin accepted primaryF2 manifest; dùng `load_training_context` chỉ train để fit Popular/Content/ItemCF/BPR/hybrids/MMR/semantic và association comparator đã khai báo; validation-only selection, lock tất cả seed trước dev-test; independent metrics/ranking replay/CI/error/ablation cùng cases/candidates trước khi xét serving. Không so trực tiếp điểm M1 với F2 như algorithm gain hoặc gọi dữ liệu lịch sử đã xem là untouched final test. Dừng lượt này tại F2; toànF3–F7/M5/M6/final submission còn mở.

Các mục F2 NOT RUN bên dưới là lịch sử; hai failed IDs04/10 giữ nguyên.

---

## Chức năng cần thiết và UI/UX bằng ui-ux-pro-max — 21/10/2026

**ĐẠT phạm vi product/UX local.** [QA](docs/testing/product-ux-20261021.md), [page design](design-system/playnext/pages/product-ux.md), `output/product-ux/20261021/verification.json`. Đây là yêu cầu sản phẩm độc lập sau audit, không tự tiếp F2 hoặc hoàn tất M5/M6.

Đã thêm thư viện game ẩn/phân trang/khôi phục và undo hide bền đến khi đóng/chuyển trang; wishlist tìm tên/sort/phân trang server; dashboard chọn run/cohort/support/metric và biểu đồ có bảng số liệu thật. Draft VI/EN giữ nguyên; restore không tạo like, không thay wishlist/lịch sử và không tải lại catalog preferences. Session logout xóa filter/dữ liệu giao diện của tài khoản. Shared types, CSS và translation checks cho mọi TSX.

Backend thêm GET/DELETE `/api/me/hidden` và query/sort cho wishlist, không migration. Tests kiểm auth/CSRF/isolation/idempotency/version/profile/query bounds. Build tool pin Vite6.4.5 sau npm audit phát hiện advisory mới của launch-editor; Node22/plugin tương thích, source-map-js1.2.2 giữ nguyên. Không thêm runtime/UI/chart dependency.

Gate chốt `runtime-vite645.json`: **98tests PASS/1warning**, pip/Alembic/build/M1audit. Chrome **104 main+7 pagination=111PASS/0FAIL**; kiểm 320/375/768/1440, landscape812×375, reducedmotion, error/retry/slow response, focus/undo contrast, last-page/all-hidden restore, real charts. i18n325calls, npm onlineaudit0. Không lấy 111 checks làm phần trăm phủ mọi luồng/đạt WCAG.

Source ML15files/config14files và511protectedfiles được đối chiếu; public12tables giữ fingerprint. QA8002/schema/accounts dọn, DB/container/volume giữ; Docker Desktop ban đầu tắt nên chỉ bật tạm rồi tắt lại. Không mở API8000 để phục vụ thường trực. Báo cáo/slide/ZIP nộp và source cha không chỉnh.

**Bước tiếp:** dùng UI mới cho demo trên models hiện có; nếu kiểm lại tạo namespace mới. Khả năng dùng thật cần kiểm screen-reader/200%zoom/browser hoặc máy độc lập, load/usability/CI E2E; chưa nghiệm thu các mục này. Nghiên cứu tiếp vẫn F2-L NOT RUN: fresh resource preflight và ủy quyền/gates đã ghi trước build/replay/freeze context; F3 rerun comparator cùng context sau đó. Không tune bằng development-test đã xem hoặc gọi slice UI này là F4/F5/M5/M6 hoàn tất.

Các mốc phía dưới giữ lịch sử.

## Audit dự án, sửa lỗi và kiểm thuật toán — 21/10/2026

**ĐẠT phạm vi local audit/sửa lỗi.** [QA](docs/testing/project-audit-20261021.md), [rà soát lý thuyết/thuật toán](docs/research/theory-algorithm-audit-20261021.md), `output/project-audit/20261021/verification.json`. Phạm vi chỉ `cuoi-ki`; không sửa source cha/snapshot/báo cáo/ZIP nộp.

- Sửa crash tag-onboarding khi không còn candidate; có red reproduction, unit/API regression. Bảo vệ verifiersM1/M4/semantic và wrappersM1/M3 khỏi overwrite acceptance; M2 kiểm output mới và child audit riêng. Pin đúng một dependency frontend `source-map-js`1.2.2 để vá advisory mức cao; online npm audit sau vá0knownvulnerabilities.
- Gate cuối `regression-closure.json`: **94tests PASS/1deprecationwarning**, pip check/Alembic/build/M1audit PASS. Chrome **73PASS/0FAIL**, i18n284calls. Có 14 tests mới so với mốc80tests15/10, gồm guard/toán chỉ mục và API edge case; fixtures không phải metrics nghiên cứu.
- Audit lại M1:3.138cases/9.414predictionmetrics/36rows; M4:66.430predictions/252rows exactreplay; semantic:18.980predictions/72rows encoder/rankingreplay; course:9.490predictions/126CI/6.697assignments PASS. F1-scale chỉ kiểm evidence lịch sử, không launchSpark. Không fit/tune lại để chọn model mới, không thay protocol hoặc kết quả âm.
- Làm rõ penalty BPR trong per-triple sum, giới hạn MMR/semantic/K-means/CI và mapping bài giảng hiện tại. Modelcards/README cập nhật; formal Word/IEEE/slide/ZIP cũ giữ nguyên. Snapshot/hash input trước sửa ở `output/project-audit/20261021/source-before/` và `before.json`, không phải full backup.

**Runtime cuối:** API QA8002/schema/tài khoản QA đã dọn; DB dự án đã dừng lại, volume giữ nguyên; public12tablefingerprints không đổi sau cả gate cuối. Docker Desktop đang chạy từ trước audit nên không tắt ứng dụng của người dùng. Không API8000 được mở để phục vụ liên tục.

**Chưa đạt/chưa chạy:** F2expandedcontext/F3comparisons/M5/M6/F7, finaluntouchedtest, máyđộclập, APIload/usability/screenreader, Pythonvulnerabilityscanđầyđủ. Một warning Starlette/AnyIO deprecatedalias còn tồn tại, không làm test fail. Không gọi các kết quả này là nghiệm thu toàn bộ cuối kì.

**Bước tiếp cụ thể:** nếu cần demo, chủ động bật DB/API theo README; kiểm lại dùng namespace output timestamp, không `--record` trên run cũ. Nghiên cứu tiếp vẫn là F2-L theo gate/ủy quyền đã ghi: fresh preflight → xác nhận đủ điều kiện và quyền chạy → build/replay/freeze context mới → F3 rerun toàn comparator cùng candidate set. Không tự launch F2 từ yêu cầu audit hiện tại. Không đổi config/tuning sau xem development-test.

Các mục16/10 trở về trước dưới đây giữ nguyên lịch sử.

## Docker đã tắt và báo cáo tiến độ đã cập nhật — 16/10/2026

Đã dừng Docker Desktop theo yêu cầu. Kiểm cuối: không còn tiến trình Desktop/backend/build và không có listener DB15432; CLI không truy cập được Desktop vì đã tắt. Không xóa volumes, không reset/seed, không mở lại Docker để làm tài liệu. Website cần DB nên hiện không phục vụ đầy đủ luồng dữ liệu. Các câu “API đang phục vụ” ở mốc trước là lịch sử.

Đã tạo **bộ báo cáo tiến độ cuối kì tiếng Anh riêng**: Word/PDF26trang và IEEE/LaTeX/PDF6trang tại [output/reports/final-progress-20261015](output/reports/final-progress-20261015/README.md), ngày chỉnh16/10, dữ liệu nghiệm thu đến15/10. Nội dung có BPR/fold-in, hybrid/MMR, semantic, Apriori, K-means, EDA/error/ablation, CI và F1 ETL; website ở chương cuối, phân công Hùng/Long trong phụ lục. Báo cáo giữa kì/slide/script/ZIP cũ giữ nguyên.

**PASS148checks/0FAIL**: đủ30rows metrics, lựa chọn/rules/clusters/intervals/error buckets, mục lục, identity, số trang và preservation278files. Word đã refresh fields và xuất bằng Word native; render_docx kiểm chéo26trang; đã xem mọi trang Word/IEEE. [QA](docs/testing/progress-reports-20261016.md) · [verification](output/report-qa/final-progress-20261015/verification.json). Đây là kiểm tài liệu, **không chạy lại80tests/28browserchecks hoặc mô hình**; các con số đó được gắn nhãn evidence15/10.

Giới hạn: Word26trang thay vì kéo giãn cho đủ30; template riêng của giảng viên chưa xác nhận, công thức Word vẫn dạng ảnh như bản trước. F2context trênL/F3rerun/M5/M6/F7 vẫn chưa nghiệm thu. **Bước tiếp:** đọc bộ báo cáo mới, xác nhận format giảng viên; nếu tiếp tục nghiên cứu thì fresh resource gate và quyền thực thi F2 theo quyết định trước, namespace mới, audit context trước model rerun. Giữ Docker tắt cho công việc tài liệu; không tự launch F2 từ yêu cầu này.

## Bổ sung kiến thức mức trung bình trở lên — PASS local, 15/10/2026

Đã triển khai đầy đủ phạm vi được giao trong `cuoi-ki`: **EDA sâu; error/ablation analysis; paired uncertainty; Apriori recommender; K-means catalog exploration**, kèm API/UI song ngữ đọc metrics thật. [Model card](docs/research/course-extension-model-card.md) · [Kết quả](experiments/course/course-20261015-b/report.md) · [QA](docs/testing/course-extension-20261015.md). Run đang bật: `course-20261015-b`, fixed demo seed42; default Content/Popular và các pointer cũ giữ nguyên.

Apriori train-only, max itemset3, grid counts5/10/20 × confidence.1/.3/.5, lift>1, validation lock trước test:113/496/21rules theo42/43/44. Có9.490predictions mới,126paired-bootstrap CI95%/2000resamples và6.697cluster assignments được kiểm độc lập. K-means k12 tốt nhất grid4/8/12, silhouette~.05; stability seeds101/102, ARI~.574–.682. RunA giữ lại; B sửa seedstability trùngprimary, **toàn bộ ranking metrics A/B giống nhau**, không retune theo test. Association+Popularbackfill NDCG@10 common support5 mean.153811 soPopular.155481; không claim cải thiện/significance.

Website thêm phương pháp Apriori trong bộ chọn gợi ý; explanations có actual antecedents/count/support/confidence/lift/weight. Admin lab có5mục, seed/support và cluster explorer, error buckets, intervals. Startup gate kiểm hashes/acceptance/catalog. `verify_course` hiện chỉ đọc mặc định; `--record` chỉ ghi run mới, không overwrite; output tái kiểm riêng tại `output/course-extension/20261015/reverification.json`.

Kiểm cuối: **80 tests PASS**, pip/Alembic/build/M1 audit PASS, i18n**284calls**, **28 browser checks PASS** (1440/390/768, VI/EN/seed-support state, loading/error/retry/keyboard, live JSON). Bốn plots và7screenshots đã xem. Public tables trước/sau cùngfingerprint, schema/APIQA8002 đã dọn; API8000 phục vụ build mới/DB15432 cũ.580prior files giữhash, snapshot/ZIP giữa kì và source cha không sửa. Source/hashes/evidence chốt tại `output/course-extension/20261015/verification.json`.

**Giới hạn:** cùng mẫu M1 đã explored, không untouched final test; CIconditional/unadjusted, không gộpseed; ruleapplicability dao động mạnh, clustering overlap, không userstudy/APIload/fullaccessibility/máyđộclập. Không thêm classifiers/PCA hoặc cài dependency mới.

**Bước tiếp:** dùng runB và modelcard cho bản phát triển cuối kì; chỉ thay accepted artifacts bằng namespace mới có audit. Nghiên cứu dữ liệu mở rộng vẫn **F2 NOT RUN**, sau freshgate/ủy quyền hiện hành mới hoàn tất context rồi F3rerun toàn family (kể cả extension nếu so sánh). Không dùng số M1 để điền bảngL, không nghiệm thu F3–F7/M5/M6 hay đóng gói/nộp cuối kì từ lượt này. Các mục phía dưới là lịch sử trước nâng cấp.

## Đối chiếu 7 bộ slide môn học — PASS audit, 15/10/2026

Đã đọc text đủ **513 trang/7 PDF** người dùng cung cấp và render/xem trực tiếp **50 trang ít text**. [Báo cáo đối chiếu](docs/research/course-alignment-20261015.md) có **61 nhóm kiến thức**, số trang PDF, dẫn chứng code/artifacts và trạng thái tách riêng snapshot giữa kì reviewed04/10 với workspace cuối kì. [CSV](output/course-audit/20261015/alignment.csv) · [Evidence/verification](output/course-audit/20261015/verification.json).

Kết luận: đã áp dụng rõ KDD, hiểu dữ liệu thưa, cleaning/integration/sampling, TF-IDF/L2/cosine và holdout/validation/ranking evaluation. ItemCF binary cosine liên hệ đúng độ đo co-occurrence trong Lec7-8 p62, nhưng **chưa có Apriori/FP-Growth/ECLAT/association rules**. Chưa có supervised classifiers hoặc clustering; BPR/hybrid/semantic/PySpark không tự thay thế các phần đó. Báo cáo phân biệt kNN classifier với ItemCF, CF-tree với collaborative filtering, user support1/3/5 với minsupport, SD với CI/k-fold. Không quy đổi thành % hoàn thành hay điểm môn học; chưa có rubric yêu cầu triển khai mọi thuật toán.

Kiểm mới: `scripts.verify_m1 --output output/course-audit/20261015/m1-readonly-verification.json` PASS **3.138 cases/9.414 predictions/36 aggregate rows**, đọc run đã lưu, không train hoặc ghi đè evidence cũ. Audit **123 PASS/0 FAIL**, inventory119 Python files;771 source/config/data/artifact/experiment files ở hai phạm vi giữ hash. M4/semantic/F1 đối chiếu acceptance lịch sử, chưa replay mới. Không sửa source ứng dụng, protocol, báo cáo/slide/ZIP đã nộp hoặc DB; không chạy app/browser/Spark trong lượt này.

**Bước tiếp:** dùng bảng để giải thích liên hệ môn học khi thuyết trình; chỉ bổ sung thuật toán khi có nhiệm vụ riêng. Nếu mở rộng cuối kì theo môn, ưu tiên một association-rule baseline train-only, sau đó clustering phục vụ câu hỏi cụ thể; đây là đề xuất **chưa triển khai/chưa đo**, không thay kế hoạch đã chốt. **F2 context vẫn NOT RUN**, giữ gate/ủy quyền trước và không nghiệm thu F3–F7/M5/M6 từ lượt audit này. Các mốc phía dưới giữ nguyên lịch sử.

## Thuyết trình giữa kì tập trung data mining — PASS tài liệu, 15/10/2026

Bản ưu tiên hiện tại: [midterm-20261015-datamining](output/reports/midterm-20261015-datamining/README.md). Theo yêu cầu mới, tách riêng Popular, TF-IDF/IDF/L2, cosine profile, sparse CSR ItemCF, support/query/leakage, Recall/DCG/NDCG và ví dụ tính điểm; giữ số liệu M0–M3. **17 slide chính +3backup**, dự kiến **11:20**,590/680giây (~87%) cho data mining/đánh giá; web35giây. Hùng1–8 và17 (5:55), Long9–16 (5:25).

Script Word/PDF **12trang**, cuối có4phụ lục chạy lần đầu, mở lại web8001/DB15433, test tự động/audit/logs và manual checks/troubleshooting. Phân biệt source flag explicit với positive-only implicit representation; không đổi protocol/nhãn. Các lệnh đối chiếu source thật và7blocksPowerShell parsePASS; **chưa chạy app/tests/installation mới**. 104checksPASS/0FAIL và đã render/xem đủ20slide/12trang. [Report](docs/testing/midterm-presentation-datamining-20261015.md) · [verification](output/report-qa/midterm-20261015-datamining/verification.json).

ZIP tài liệu mới gồm slide/script mới và báo cáo Word/IEEE giữ nguyên hash,15entries/checksum/CRC/readbackPASS. Bản15/10 trước, ZIP/source giữa kì cũ, dữ liệu/model/DB/serving giữ nguyên. Bước tiếp: tập bấm giờ, mở PowerPoint trên máy trình chiếu, dùng phụ lục trong **working copy giữa kì riêng** để test demo; không chạy các wrapper ghi evidence trong snapshot đóng băng. Native PowerPoint/máy độc lập/rehearsal chưa kiểm. **F2 context vẫn NOT RUN**, không nghiệm thu F7/M5/M6.

## Báo cáo và thuyết trình giữa kì — PASS tài liệu, 15/10/2026 (bản trước)

Theo lựa chọn của người dùng: **giữa kì, tiếng Anh, 10–12 phút**. Bộ mới nằm tại [output/reports/midterm-20261015](output/reports/midterm-20261015/README.md): Word/PDF 34 trang, IEEE/LaTeX/PDF 5 trang, PowerPoint/PDF 14 slide chính + 2 dự phòng, script Word/PDF 7 trang và Markdown, ZIP chỉ chứa tài liệu cùng checksum. Bản đóng băng ứng dụng/ZIP/GitHub giữa kì giữ nguyên; không đưa BPR/hybrid/semantic/PySpark/UI cuối kì vào kết quả M0–M3.

Đã cập nhật phạm vi, bằng chứng review04/10 và hướng dẫn tái tạo cho gói source sạch; giữ appendix phân công của Hùng/Long. Slide ưu tiên data mining, website ở gần cuối. Script dự kiến **10:40** gồm khoảng35giây thao tác; Hùng1–5 và14 (4:15), Long6–13 (6:25). Đây là phân công trách nhiệm, không chứng nhận tỷ lệ đóng góp lịch sử hoặc thời gian tập đã đo.

Kiểm tài liệu: **119 PASS/0 FAIL**, 39 ô metrics chính khớp frozen M1, bảng benchmark/ILD/popularity đúng nguồn, 66 mục TOC/danh mục hình đúng trang, 16 notes và chart/workbook đúng metrics. Tất cả34/5/16/7 trang/slide đã render và xem đầy đủ. Hash báo cáo gốc và ZIP nộp cũ không đổi. [Report](docs/testing/midterm-documents-20261015.md) · [verification](output/report-qa/midterm-20261015/verification.json).

**Chưa kiểm:** tập trình bày có bấm giờ, mở PowerPoint native, cài trên máy đồng đội và xác nhận template riêng của giảng viên. Không chạy lại app/browser/tests hoặc thí nghiệm trong lượt tài liệu; số27 tests là review04/10, không phải kết quả mới. Không sửa data/model/DB/serving hoặc source cha.

**Bước tiếp:** hai thành viên tập script, kiểm midtermAPI8001 trước buổi trình bày, xác nhận format giảng viên; dùng PDF dự phòng. Nghiên cứu cuối kì vẫn dừng ở **F2 context NOT RUN**, giữ gate/ủy quyền cũ. Bộ tài liệu giữa kì này không hoàn tất F7/M5/M6/final reports. Các mốc phía dưới giữ nguyên lịch sử.

## UI làm mới toàn diện — PASS local, 12/10/2026

[Báo cáo UI](docs/testing/ui-refresh-20261012.md) · [Design system](design-system/playnext/MASTER.md) · [Acceptance](output/final/ui-20261012/verification.json).

Theo yêu cầu dùng ui-ux-pro-max, đã cải thiện các màn hình khám phá, sở thích, gợi ý, wishlist, đăng nhập/đăng ký, chi tiết và nghiên cứu. Hệ thống nền than/xanh mint, typography, cards/forms/modal và điều hướng responsive thống nhất; trạng thái loading/empty/error rõ hơn. Feature shelf lấy game thật từ catalog. Không thêm dependency hoặc sửa dữ liệu, model, backend hay serving pointers.

PASS: build cuối, i18n 211 calls, runtime 65 tests/pip/Alembic/M1 audit và 70 browser checks (0 FAIL). Một phép so sánh credential trong read-only DOM bị redaction nên không dùng làm kết luận; đăng ký thật sau đổi locale đã chứng minh giữ password draft. Đã kiểm các màn hình tại 375/768/1024/1440 px, thêm landscape 812×375, VI/EN/draft/reload, hồ sơ 0/1/3/5 game, wishlist, model selector, feedback, browser Back và modal focus. Contrast token pairs PASS. Các giới hạn emulation reduced motion, lỗi ảnh cưỡng bức, native beforeunload, screen reader, thiết bị và usability được ghi trong report.

Fingerprint mọi public table trước/sau giống nhau: 4 users, 2.235 games, 7 model versions, 7 runs. Schema QA và API8002 đã dọn. API8000/PID12496 chạy từ cuoi-ki, health/assets/favicon khớp build cuối. 1.059 frozen evidence files và 196 historical files giữ hashes; source cha/snapshot/ZIP giữa kì không sửa.

**F2-L context build vẫn NOT RUN.** Regression UI đã chạy 11 fixture tests F2 trong tổng 65 tests, nhưng chưa tạo dataset/context/replay/acceptance F2 hoặc rerun model trên dataset nghiên cứu. Giữ quyết định người dùng bàn giao F2 chưa chạy. F3–F7/M5/M6 và final submission chưa nghiệm thu. Các mục ngày05/10 bên dưới là lịch sử trước lần UI12/10.


## F2 — chuẩn bị, CHƯA CHẠY/CHƯA NGHIỆM THU, 05/10/2026

Đã khóa `configs/final/f2-l.json` và soạn compact F1-Parquet reader, train-only sparse context builder, independent split/cohort/candidate audit, replay/publish CLI,11 test cases và report/acceptance CLI. Chỉ AST syntax7 files/hash check PASS; **tests/context build/replay/figures/regression/F2 acceptance chưa chạy**. Không cộng tests mới vào54 tests F1, không có dataset/splits/candidates/CSR F2 published. [Bàn giao F2](docs/testing/f2-report.md), [preparation evidence](output/final/f2/20261004-context/preparation-check.json), [data card draft](docs/research/data-card-final.md).

Hai run `f2-l-20261004-a/b` bị gate trước launch: RAM0,82–0,91GiB < F2 compact gate2GiB; manifests failed/monitor gate-blocked giữ nguyên, không worker hoặc output publish. Người dùng chọn **giữ ứng dụng hiện tại và bàn giao F2 chưa chạy**; không launch tiếp, không hạ gate/kill apps. F2 có budget compact Python riêng; Spark gate4GiB vẫn giữ.

DB cuối kì ban đầu dừng gâyHTTP500; đã `docker compose up -d --wait db` đúng volume cũ. Runtime probe PASS, API8592/cwd/venv/model đúng; DB4users/2235games/7versions/7runs, M1/M4/semantic run IDs giữ.1.059 frozen evidence files từ S/scale hashes còn nguyên, gồm196 historical protected. Không model fit/tune/activation, không sửa parent/giữa kì/serving/browser.

**Bước tiếp theo vẫn F2**, khi người dùng cho chạy lại và fresh available RAM≥2GiB: unit/leakage tests → build namespace mới → replay → audit/figures/retention/card → full regression/runtime → acceptance. Code/lệnh mới chưa validated; hướng dẫn dự kiến tại report F2. Chưa đi F3/F4–F7/M5/M6/final reports. Các mốc F1 dưới là nghiệm thu lịch sử còn hiệu lực.

## F1 — ĐẠT ETL local S/M/L, 04/10/2026

M20k và toàn nguồn L25.485 đã chạy Spark thật trong namespace/config mới. M: 20.000 users/2.594 items/37.199 pairs; L: 25.485/2.869/47.492, giữ 2.358 zero-positive users. M/L/L fresh-JVM restart đều đạt 8/8 exact parity, L restart canonical giống hệt; 5 bảng Parquet đọc lại, plans/events có 99 completed stages/run. [Báo cáo scale](docs/testing/f1-scale-report.md), [verification](output/final/f1-scale/20261004T145500Z/verification.json).

ETL M/L/restart: 20,20/19,98/21,17s. Peak summed Python+JVM RSS: 1.069.826.048/1.208.250.368/1.121.783.808 bytes; cgroup v1 peak đo thật và mọi budgets đạt. Guard smoke exit86 đúng khi cố ý đặt RSS limit1 byte. Image mới `playnext-f1-scale:20261004`; image/config/evidence S giữ nguyên. L conversion reuse16 chunks/0 new, manifest không đổi; S interruption/resume evidence được kiểm lại. Không tải nguồn/dependencies mới.

54 tests, pip/Alembic/build/M1 audit và HTTP/DB/model before-after PASS. Verifier scale kiểm lại 196 historical protected files và393 frozen evidence S/F0/model; không đổi M1/M4/semantic/DB/serving, parent source/snapshots/ZIP giữa kì. Không browser QA mới vì không sửa UX. Latest converter đổi code fingerprint: chỉ resume namespace mới cùng code/config; S cũ dùng verifier read-only.

**Bước tiếp theo F2:** khóa context L mới, dataset card/lineage, train-only common catalog, splits/candidates/config/protocol và leakage tests; đo retention sau catalog filtering rồi mới F3 rerun toàn model family. L là toàn V1 59.305 review observations, chưa là million-row/multi-node benchmark; S/M cohorts không chắc lồng nhau. Chưa có controlled speedup/cache comparison, F2–F7/M5/M6/final reports/fresh-machine acceptance. Các phần phía dưới giữ lịch sử theo từng mốc, không thay trạng thái đầu trang.

## F1 — ĐẠT pilot S5k, 04/10/2026 (lịch sử)

PySpark4.0.4 chạy thật bằng Docker Linux fallback sau lỗi Hadoop Windows; Python3.11.17/JDK17.0.15, local[2]/driver1g/container2CPU/2GiB. Streaming14 typed JSONL chunks, SQL schema/null/ID/conflict/dedup/join/aggregation và5 bảng Parquet đã chạy/đọc lại. Fixture + realS + fresh-JVM restart đạt8/8 exact parity; S5.000users/1.390items/9.296pairs, giữ499zero-positive. Conversion ngắt2chunks→resume hash/count đạt; old196 protected files giữ nguyên.

Evidence: [verification F1](output/final/f1/20261004T133500Z/verification.json), [report](docs/testing/f1-report.md), `experiments/final/f1-s-20261004-a`, `f1-s-20261004-restart`, `f1-fixture-20261004-linux-b`. 51tests/pip/Alembic/build/M1audit và HTTP/DB/model before-after PASS. Không đổi serving/default model, không train/tune, không browser QA mới.

S đầu: ETL18,61s + JVM3,81s + compact audit2,47s; Python+JVM peakRSS969,72MiB, host RAMmin3,776GiB; 98stages vàtask I/O lưu thật. Reference0,745s có costs/OS khác nên không claim speedup. Cgrouppeak unavailable, không gọi0 là peak; RSS sum có sampling/shared-page limits. Failed installs/Windows/gate runs giữ nguyên.

**Tiếp theo:** M20k/L25.485 chưa đo, cần freshresourcegate≥4GiB vànamespace/config riêng; sau đó F2 freeze dataset/card/train-onlycatalog/splits/candidates/protocol trước F3 rerun cả model family. S nhỏ hơnM1sample20k, chưa nghiệm thu large-data scalability. V2 không đạt policyrecommend, dùngV1. F2–F7/M5/M6/finalreports chưa đạt. Các mục phía dưới là lịch sử F0 và trước đó.

## F0 — ĐẠT phạm vi audit/preflight, 04/10/2026

F0 đã thực hiện trong project root hiện tại. F1–F7/M5/M6 chưa đạt. Evidence: `output/final/f0/20261004T123500Z/verification.json`; [báo cáo F0](docs/testing/f0-report.md), [ma trận 16 hàng](docs/final/upgrade-matrix.md), [cấu hình pilot](configs/final/f1-pilot.json). Các mục phía dưới là lịch sử trước F0.

- Runtime sau vá: **46 tests**, pip/Alembic/build/M1 audit (3.138 cases, 9.414 predictions, 36 rows) PASS; i18n 197, semantic pip/hash/ONNX 2×384 PASS. API8000 đã chạy từ cuoi-ki, PID/cwd/launcher/static assets được đối chiếu; M1/M4/semantic và 7 registry runs khả dụng. DB15432 dùng volume cũ, không reset/seed.
- Browser thật: signup/confirmation → 0/1/3/5 support → 6 model thử nghiệm; draft VI/EN, wishlist/hidden/reload, desktop1440/mobile390, reduced motion, modal Enter/Tab/Escape/focus restore PASS. Tạo một tài khoản QA riêng; không đổi tài khoản cũ.
- Sửa lỗi F0: Vite6.3.5 có npm audit high → pin6.4.3/npm ci/audit0; thêm `--output` cho check_m2/verify_m1 để giữ evidence cũ; resource_preflight cập nhật semantic/environment và runtime/samples. Thêm bounded-prefix audit và 3 tests hostile/truncation/budget. **196 files** data/artifact/run/codeML/config cũ được chụp trước F0 và đối chiếu không đổi.
- Nguồn thật tới EOF/CRC: V1 25.485 users/59.305 reviews/47.492 cleaned joined positives/2.869 items; metadata32.135 rows, không descriptions. Mẫu F0 riêng seed104:5.000 users/9.296 pairs, giữ đủ positive đã clean của selected users; không split/train/evaluate mới. V2 HTTP206 đúng1MiB/4.703 rows thiếu recommend toàn mẫu; FAIL label gate, không tải full1,34GB hoặc suy nhãn từ text/hours.
- RAM15,79GiB, CPU8cores/16threads, disk free63,42GiB; RAM min sau gates khi DB/web/browser hoạt động **3,38GiB < gate4GiB**. Chưa launch Spark; `.venv-bigdata`/PySpark/PyArrow chưa cài. Spark implementation/performance NOT RUN. V2 deferred có lý do/tác động/thay thế V1 trong ma trận.
- Bước tiếp theo **F1**: giảm tải ứng dụng khác và đo lại headroom; khi gate đạt mới environment/lock PySpark4.0.4/Windows smoke → streaming typed JSONL → Spark ETL/Parquet S5k → reference parity/plan/time/Python+JVM RAM/resume. M20k/L25.485 chỉ sau S đạt; namespace mới, không switch serving/default hoặc tune theo test đã xem.
- Chưa đo API load/Web Vitals/full accessibility/usability/CI/restore/rollback/máy độc lập/final reports. Dừng tại F0 theo yêu cầu; không nghiệm thu toàn đồ án.

## Workspace cuối kì — 04/10/2026 (lịch sử trước F0)

Đã soạn `PROMPT_NANG_CAP_CUOI_KI.md` cho nâng cấp liên môn và M5/M6, theo trạng thái đã kiểm. Prompt có F0–F7, P0/P1/P2, research contract, PySpark/data gates, model/catalog serving, UI/UX/i18n, đo hiệu năng, security/CI/backup/rollback, reports và phân công hai người. Lượt này chỉ tạo/kiểm tài liệu và links; không triển khai Spark/dataset mới, không train/tune hoặc rerun app tests. Bước tiếp theo là F0: audit16hàng, resource preflight mới, đọc sample nguồn thật và chốt pilotF1; dùng prompt mới để tránh làm lại M4/semantic đã đạt.

Kiểm prompt:16mục/347dòng,16read-dependency paths có thật và4entry documents đã liên kết;224file source/data/model/run giữ nguyên. Evidence `output/prompt-review/verification.json`. Các file/artifact tương lai trong prompt được ghi rõ là đề xuất, performance targets không phải kết quả đã đo.

Thư mục hiện tại là project root phát triển cuối kì. Đã copy513files/214.665.168bytes và kiểm SHA-256 toàn bộ trước các thay đổi tài liệu chỉ đường; nguồn là bản phát triển cha có M0–M4 và semantic, không phải snapshot giữa kì. M1/M4/semantic artifacts, dữ liệu và metrics được giữ nguyên. Các snapshot/ZIP/checkout GitHub giữa kì ở thư mục cha; bản cuối kì chưa có Git remote riêng.

Copy `.env` chỉ local, không log/xuất nội dung; không copy DB volume. Compose `game-recommender`/DB15432 dùng tiếp, API8000 chạy một bản mỗi lần. Dependencies được tạo lại theo lockfiles thay vì copy virtualenv/node_modules. Copy evidence ở `output/workspace-setup/copy-verification.json`; kiểm môi trường mới ở `output/workspace-setup/verification.json`: 43 tests, Alembic/pip/build/M1 audit/i18n197 đạt. API read-only nạp đủ M1/M4/semantic; encoder đã pin chạy2texts/384dimensions đạt. 224file source/data/model/config/run được đối chiếu nguyên vẹn; ZIP giữa kì không đổi. DB đã dừng từ trước nên khởi động lại đúng container cũ, không đổi volume/accounts. Không gọi việc đổi folder là model cải thiện hoặc hoàn thành M5/M6.

Bước tiếp theo: khảo sát lại RAM/disk/CPU và dung lượng nguồn dữ liệu; chốt pilot version riêng trước PySpark. Không thay dữ liệu hoặc train lại theo development-test đã xem; giữ model card M4/semantic và protocol. Chỉ sửa trong project root hiện tại, không sửa song song source cha hoặc bản giữa kì. Chưa chuyển server đang chạy sang folder mới, chưa browser QA lại hoặc kiểm máy độc lập; chạy API từ thư mục hiện tại khi cần demo. Chưa tạo Git remote cuối kì.

## GitHub giữa kì — hoàn thành 04/10/2026

- Đã push bản nộp sạch M0–M3 lên https://github.com/bahungTDTU/Data-mining-mid, nhánh `main`, commit `6be811d0dbfe02bcc77b1b2fde060666d985d3b4`. Repository ban đầu trống; không force push. Checkout riêng: `../submissions/github-midterm-20261004`; workspace cuối kì và snapshot không bị thay thế.
- Lấy đúng 74 file từ ZIP Submission đã kiểm; bỏ tiền tố `project/` để source chạy từ Git root, giữ `reports/` gồm Word contribution/PDF và IEEE/PDF/LaTeX. Thêm `.gitignore`, `.gitattributes` giữ nguyên byte và cập nhật đường dẫn `SHA256SUMS.txt`: tổng 77 file, 76 file có checksum. Không tài liệu hướng dẫn/AI agent, dữ liệu, model artifacts, secrets, dependencies hoặc tính năng M4/semantic/PySpark.
- Ruleset `Midterm main protection` (24450899) đã active cho default branch/main: PR với 1 approval, bỏ approval cũ khi có commit mới, người khác duyệt lần push cuối, giải quyết mọi review thread; chặn xóa và force push. Admin chỉ bypass qua PR. Không yêu cầu CI/signature khi chưa có workflow/signing được kiểm chứng.
- Kiểm chứng: package verifier PASS74files/39numericchecks; Git object hashes PASS76files, 74file gốc khớp ZIP; `git fetch`/`ls-remote` xác nhận cùng commit main. GET ruleset và effective rules của main khớp cấu hình. Evidence: `output/github-midterm/{staging-verification,publication-verification,ruleset-verification}.json`. Không chạy lại app tests trong lượt publish.
- Bước tiếp theo giữa kì: người nhận clone và tái tạo data/models, kiểm trên máy độc lập; cấp quyền Write cho thành viên còn lại để duyệt PR khi có username GitHub. Workspace cuối kì vẫn tiếp tục preflight/dữ liệu/PySpark theo trạng thái bên dưới. Không chỉnh frozen ZIP/snapshot để đồng bộ GitHub.

## ZIP nộp giữa kì đã lọc tài liệu nội bộ

Gói ưu tiên nộp: `../releases/Playnext_Midterm_Group6_20261004_Submission.zip`, kèm `.sha256`. 74 files gồm source/config/scripts chức năng, kết quả M1/M3 và báo cáo. Word34trang có Appendix B contribution và PDF; IEEE5trang cùng source LaTeX trực tiếp. Không có Markdown/README/AGENTS/prompt/kế hoạch/bàn giao/phân công nội bộ hoặc ZIP lồng; không có data/artifacts, credentials hay dependencies. 39 số liệu kiểm khớp; cả ZIP và từng entry có checksum. `scripts/package_midterm_for_submission.py` dùng allowlist; evidence ngoài ZIP ở `.verification.json`. Code không đổi, tests không chạy lại trong lượt đóng gói. Gói reviewed cũ giữ nội bộ; hướng dẫn tái tạo data/model nằm ngoài gói theo yêu cầu.

## Rà soát giữa kì04/10/2026

Bản sửa nộp mới: `../submissions/midterm-20261004/project`; ZIP `../releases/Playnext_Midterm_Group6_20261004_reviewed.zip`. Không ghi đè bản30/09. Sửa test hard-code run_id, va chạm cookie với bản cuối kì và verifier báo cáo thiếu log/tự ghi evidence. Tái tạo baseline từ raw local đã pin;36rows metrics/cases/splits giống run gốc;27tests/Alembic/pip/build/audit đạt với run mới. Npm audit0. Browser cookie độc lập/reload/5support/mobile390 đạt. Báo cáo Word33/IEEE5trang giữ nội dung,39giá trị khớp, render/xem lại; chưa xác nhận template giảng viên hoặc máy độc lập. Phân công Hùng dữ liệu/thuật toán, Long đánh giá/tái lập/demo và kiểm chéo ở `PHAN_CONG_GIUA_KI.md`; không khai báo đóng góp lịch sử. Evidence `../submissions/midterm-20261004/verification.json`, review `project/docs/testing/review-20261004.md`. Bản mới chỉ sửa lỗi giữa kì; workspace chính tiếp tục cuối kì theo STATUS.

## Bản nộp giữa kì riêng — hoàn thành 30/09/2026

- Tạo `../submissions/midterm-20260930/project` từ snapshot M0–M3 ngày18/09, kiểm checksum toàn bộ trước phục hồi. Không đưa BPR/hybrid/semantic hoặc UI nâng cấp vào bản nộp; workspace hiện tại tiếp tục dành cho cuối kì.
- Gói nộp: `../releases/Playnext_Midterm_Group6_20260930.zip` và `.sha256`, 180 files đã kiểm manifest/hash/ZIP. Có source, evidence và hai báo cáo cập nhật: Word33trang, IEEE5trang cùng source LaTeX. Không chứa .env, data/artifacts, DB/tài khoản hay dependencies; người nhận cần tái tạo theo README.
- Duy trì giữa kì: Vite6.4.3 (npm audit0), Compose riêng `playnext-midterm`, DB15433/API8001; khôi phục metrics.csv bị ZIP cũ bỏ sót theo đúng hash. Không đổi protocol/metrics; main app/source nâng cấp không bị thay thế.
- Kiểm riêng:27tests, Alembic/pip/build/M1audit đạt; browser0/1/3/5support, save/reload/hide, mobile390, dashboard1run/9rows. Reports39giá trị đối chiếu,33/5pages đã render/xem. Evidence `../submissions/midterm-20260930/verification.json`.
- Giới hạn: chưa cài máy độc lập, chưa xác nhận mẫu Word riêng của giảng viên. Native LaTeX compiler lỗi môi trường; Tectonic có sẵn biên dịch thành công. Bản giữa kì vẫn dùng UI cũ; các chức năng mới giữ cho cuối kì. Bước tiếp theo trong workspace chính vẫn preflight/dữ liệu/PySpark, không tiếp tục tính năng trong bản nộp.

## Semantic embeddings — hoàn thành 30/09/2026

Đã hoàn thành phần hiện tại: encoder MiniLM ONNX offline, semantic cosine và semantic+BPR, đánh giá/audit ba seed, tích hợp website tùy chọn. M0–M4 giữ nguyên; M5/M6 chưa hoàn thành. Các mục cũ bên dưới là lịch sử, không thay thế trạng thái này.

- Metadata không có descriptions: dùng tags/genres, cùng nguồn thông tin với TF-IDF. Pin revision/hash encoder, môi trường riêng `requirements-semantic.lock`; không dùng query/test trong profile hoặc tuning.
- Ba runs `20260930T035605426685Z-seed42`, `20260930T035640997230Z-seed43`, `20260930T035716397651Z-seed44`; audit PASS 18.980 predictions/72 rows. Alpha validation: .5/.25/0. Mean NDCG@10 support5: semantic .030334, semantic+BPR .141461, M4 fixed hybrid .147046, Popular .155481. Không tuyên bố cải thiện; giữ kết quả âm.
- Full-stack PASS 43 tests, Alembic/pip/build/M1 audit; i18n 197 calls. Browser hai model, EN/reload, mobile390, dashboard bảy runs đạt. Xem `docs/testing/semantic-report.md` và `experiments/semantic/verification.json`.
- File chính: `ml/semantic.py`, `ml/run_semantic.py`, `scripts/verify_semantic.py`, `backend/app/semantic_recommender.py`, `backend/seed_semantic.py`, `docs/research/semantic-model-card.md`. Website đang bật demo seed42; default M1 không đổi.
- Chưa đo: significance, API load, thực nghiệm người dùng, peak RAM riêng encoder; không phải final untouched test. Báo cáo giữa kì giữ nguyên lịch sử M1.
- Bước kế tiếp: chạy lại resource preflight khi bắt đầu; khảo sát nguồn dữ liệu lớn/license/schema, pilot streaming Parquet và PySpark local với giới hạn RAM. Ghi phiên bản dataset/protocol mới và chạy lại toàn bộ baseline khi đổi dữ liệu. Không so trực tiếp điểm số hai dataset khác nhau; chưa cài/chạy Spark trong phần này.

# Trạng thái bàn giao — 2026-09-29

**M0–M4 hoàn thành trong phạm vi hiện tại. Tiếp theo theo yêu cầu mới: semantic embeddings → khảo sát/mở rộng dữ liệu và PySpark. M5/M6 chưa hoàn thành.**

## M4 đã nghiệm thu — 29/09/2026

- Triển khai BPR-MF support-only fold-in, fixed/adaptive hybrid và MMR: `ml/advanced.py`, `ml/run_m4.py`, `configs/m4.json`. Không thêm ML dependency. 3seed42/43/44,7model,2cohort,3support; giữ M1 immutable. Config/trials/selection lưu trước development-test; query không vào train/fold-in.
- Runs: `20260929T024559787679Z-seed42`, `20260929T024647024446Z-seed43`, `20260929T024732960433Z-seed44`. Audit `scripts.verify_m4`: PASS66.430predictions,252metricrows; replay itemfactors từ train và mọi ranking; metrics tính lại độc lập. Seed42 khớp36rowsbaseline/cases M1.
- MeanNDCG@10 support5: Popular0.155481, fixedhybrid0.147046, BPR0.140432, adaptive0.141400. Không tuyên bố thắngPopular. MMR lambda1 cả3seed; seed43 chọnbaseadaptive, nên không diễn giải chênh lệch với fixed thành lợi íchreranking. Có mean/std, shortcohort, ablation, no-hitcounts, charts và localbenchmark.
- [Model card](docs/research/m4-model-card.md), [bảng kết quả](experiments/m4/summary-20260929T024732960433Z-seed44/report.md), [phân tích](experiments/m4/summary-20260929T024732960433Z-seed44/findings.md).
- Website optional demo seed42: gate audit/hash/DBregistry/catalog; chọnBPR/hybrid ở“Dành cho bạn”; defaultM1giữ nguyên. Import3run thật vào dashboardadmin. Explanation numericalcomponents không diễn giải xác suất. Files `backend/app/advanced_recommender.py`, `backend/seed_m4.py`, `frontend/src/App.tsx`.
- Check_m2 PASS38tests, pip/Alembic/build/M1audit; i18n195callsPASS. Browser tạo tài khoản thật cóconfirm, zero-historyfallback, đổi4model có10results đúngrun, mobile390 khôngtràn, ENreload, draftVI/EN; dashboard4runs/21commonrowsperM4. Phát hiện/sửa hashchange race khiếnsave thành công vẫn cảnh báo dirty; kiểm lại dirtyguard vàsavePASS. Chi tiết `docs/testing/m4-report.md`.
- Resourcepreflight: RAM15.79GiB, available2.24GiB lúcDockerchạy; diskfree94.68GiB; RTX3060Laptop6GiB, free4678MiB; Java21.0.3. Torch/SentenceTransformers/PySpark/PyArrow chưa cài. Evidence `experiments/preflight/20260929T025427Z/resources.json`; chưa benchmark embeddings/Spark, không tăngdataset trongM4.
- Giới hạn: development-test,3seedsamehistoricalsample; chưaCI/significance, APIload/isolatedmodelRAM; localbenchmark khôngproduction. Báo cáoWord/IEEE giữa kì giữ lịch sửM1, chưa cập nhật thành cuối kì.
- Bước tiếp theo cụ thể: audit completeness/language metadata descriptions; chọn encoder nhỏ có license/revision cố định trong venvriêng, encode traincatalog trước và đánh giá cùngcases/seedsM4. Sau đó kiểm lại headroom, streamconvert sampleParquet và pilotSpark local; khi đổidataset phải versionvàrerunmọibaseline. Không tự thêm chatbot/microservices. M5/M6 theo ma trận gốc còn mở.

Các mục phía dưới là lịch sử bàn giao; “chưa M4” trong mục cũ được thay thế bằng trạng thái trên.

## Hai báo cáo tiếng Anh — 27/09/2026

- Hoàn thành `output/reports/Playnext_Midterm_TDTU_EN.docx` (33 trang) và `output/reports/Playnext_IEEE_EN.pdf` (5 trang, IEEEtran), kèm `Playnext_IEEE_LaTeX.zip` có source và hình vector. Điền đúng giảng viên Hoàng Anh, nhóm 6, lớp 23K50201 và hai thành viên/MSSV đã cung cấp.
- Nội dung tập trung dữ liệu, thuật toán, protocol, kết quả và phân tích lỗi; website/UI ở phần cuối. Biểu đồ lấy từ run M1/M3 đã đóng băng; không train mới hoặc sửa protocol. Giữ kết quả Popular dẫn đầu Recall/NDCG và các phần chưa đo.
- Kiểm chứng: chạy make_figures.py, make_docx.py, export_word.ps1, Tectonic 0.17.0, render_pdf.py và verify_package.py trong `output/reports/source`. PASS 39 giá trị Recall/NDCG/coverage đối chiếu metrics gốc; 33/5 trang, ZIP/checksum hợp lệ. Đã xem trực quan toàn bộ trang trong quá trình soạn và kiểm lại trang sửa. Evidence: `output/reports/qa/verification.json`.
- LibreOffice không có trên máy; xuất Word qua COM rồi render PDF bằng pdfium. LaTeX còn cảnh báo underfull/font configuration, không có overfull hoặc thiếu glyph. Không chạy lại web/backend tests vì chỉ thay tài liệu.
- Giới hạn: chưa có mẫu DOCX chính thức của môn; bố cục Word theo hướng báo cáo TDTU, chưa xác nhận tuân thủ tuyệt đối. Cần đối chiếu mẫu giảng viên trước nộp. Hướng dẫn chỉnh sửa/tái tạo: `output/reports/README.md`.
- Bước tiếp theo: nhóm rà soát bản báo cáo và mẫu môn học; nghiên cứu tiếp tục M4 khi được giao, không coi hai báo cáo là nghiệm thu M4.

## Tổng hợp Data Mining — 25/09/2026

- Theo yêu cầu tổng hợp, thêm `docs/research/TONG_HOP_DATA_MINING.md`: bài toán/RQ, dữ liệu và cleaning, EDA, protocol, công thức baseline/metrics, kết quả common/short cohort, benchmark, online adapter, giới hạn và phần M4 chưa đo; README có liên kết.
- Đã đối chiếu code ML/adapter và evidence M1/M3; chạy lại `.venv\Scripts\python.exe -m scripts.verify_m1`: PASS 3.138 cases, 9.414 predictions, 36 aggregate rows. Không train mới, không đổi protocol/model hoặc kết quả chất lượng; không chạy lại browser/backend/benchmark trong lượt tổng hợp này.
- Bước tiếp theo vẫn M4 theo checklist bên dưới; tài liệu tổng hợp không phải nghiệm thu BPR/hybrid/reranking.

## Song ngữ VI/EN — hoàn tất25/09

- Thêm language picker desktop/mobile, localStorage/cross-tab, html lang/document title, bản dịch UI/accessibility/API errors và dynamic explanation/toast; tên game/tags nguồn không đổi. Files: frontend/src/{i18n.tsx,en.json,App.tsx,ui.tsx,accessibility.css}.
- `node scripts/check_i18n.cjs` đạt186static calls, persistence/storage denied, VI↔EN, dynamic notices/API errors/explanations; thêm regression tên game chứa$&. Build25/09 đạt.
- Browser24/09 đạt reload persistence, explanation tiếng Anh, switchbackVI và390px không tràn; screenshots english-desktop/mobile. Check_m2 ngày24/09 đạt29tests/build/Alembic/pip/audit. Đây là ngày evidence, không giả đã chạy lại browser/backend25/09.
- Không đổi ML/protocol. Bước tiếp theo vẫn M4 như bên dưới; UI multilingual không là nghiệm thu toàn M5. Gói source handoff mới được tạo để có ảnh và language; không ghi đè snapshot giữa kì.

## Ảnh game — 24/09

- Thêm GameArtwork dùng Steam header theo source_id cho mọi card và modal; lazy loading, tỷ lệ460/215, fallback khi lỗi/invalid ID. Frontend build/check_m2 đạt (29 tests); Playwright ảnh thật card/modal, fallback khi chặn request và mobile không tràn đạt. Không thay API/database/model/protocol. Ảnh là nguồn hiện tại, không khẳng định khớp snapshot lịch sử.
- Windows reserve cổng55432; Compose thêm POSTGRES_PORT, .env local dùng15432 đồng bộ DATABASE_URL, volume giữ nguyên.
- Bản ZIP bàn giao20/09 không chứa thay đổi này; chạy DONG_GOI_DU_AN.ps1 nếu cần gói mới.

## Bổ sung UI/UX và gói bàn giao — 20/09

- UI/UX đã triển khai theo yêu cầu riêng: mobile bottom nav, cards/icons/typography, search/filter reset, skeleton/empty/error, wishlist persisted state, onboarding sticky save/draft guard, modal inert/focus restore/Escape, password reveal. Code frontend/src/{App,ui}.tsx và style/accessibility.css. [Báo cáo](docs/testing/ui-ux-report.md).
- Rerun20/09: check_m0 đạt (hai survey), check_m2 đạt **29 tests** gồm2package tests mới, migration/build/pip/audit; check_m3 bằng .venv-m3 đạt. Model/protocol M1 giữ nguyên. Browser kiểm wishlist, focus và4viewports theo experiments/ui-ux/handoff-browser.txt.
- Đã thêm AGENTS.md, agent.md, BAN_GIAO.md, DONG_GOI_DU_AN.ps1 và scripts/package_project.py. ZIP allowlist có manifest nội bộ + SHA256 bên ngoài, tự verify file, loại secrets/raw/models/DB/dependencies. File package tests kiểm exclusions và tamper.
- Gửi ZIP handoff mới nhất trong releases/ cùng .sha256. Đồng đội phải tái tạo raw/model, chọn run ID mới theo BAN_GIAO; không có artifact giữa kì trong source ZIP. Snapshot M3 cũ được giữ nguyên.
- Chưa nghiệm thu máy của đồng đội, screen-reader/user study, toàn M5, performance production hay M4. Tiếp tục M4 như bên dưới hoặc scope cụ thể người dùng giao; không tự chuyển sang M4 trong lượt đóng gói này.

## M3 đã hoàn thành

- Báo cáo giữa kì tổng hợp bài toán, nguồn/EDA, protocol, bảng chất lượng thật, benchmark và giới hạn: [midterm-report](docs/research/midterm-report.md). Đã xem lại hình EDA6panels; giữ kết quả Popular tốt hơn content/CF, không chọn lại theo test.
- Benchmark3baseline trên Core i7-11800H8cores/16threads, RAM15,79GiB, Python3.11.5. Mỗi model subprocess riêng,125 validation common users ×3support ×5repeats; tổng5.625 measured calls, warmup riêng. Support5 p95: Popular0,2667ms, Content1,4266ms, ItemCF0,5376ms. Đây là local inference, không latency API.
- Lưu raw latency, môi trường, memory scope, code/workload hashes trong [benchmark](experiments/m3/20260918T065012656328Z/benchmark.json). Không đo isolated per-model peak RAM; số peak process bao gồm cả bundle/thư viện.
- Cài backend lock vào venv mới `.venv-m3`, kiểm27tests/audit M1, npm ci/build theo [verification](experiments/m3/verification.json). Đây là fresh environment trên cùng máy, dùng DB/raw/artifact hiện có, không là máy mới/người kiểm thử độc lập.
- [Backlog](docs/backlog.md) đối chiếu16khía cạnh cuối kì, README/demo/report hướng dẫn chạy. Source/evidence snapshot được tạo/đọc lại SHA-256 bằng `scripts.snapshot_midterm`, nằm `releases/`; không có Git tag, secrets/raw/models/DB không đóng gói.

Lệnh đã chạy: `-m scripts.benchmark_m3`, `-m scripts.report_m3`, cài `backend/requirements.lock` trong `.venv-m3`, `-m scripts.check_m3 --python .venv-m3/Scripts/python.exe`, `-m scripts.snapshot_midterm`. Script benchmark sinh thư mục run mới; report đọc latest. Code ML/protocol/artifacts M1 không đổi.

## M2 đã hoàn thành

- Full-stack React/TypeScript/Vite + FastAPI/SQLAlchemy/Alembic + PostgreSQL chạy thật. Backend phục vụ frontend build cùng origin; Compose quản lý DB và volume.
- Auth Argon2, session cookie/CSRF/Origin, role admin; catalog/search/tags/detail; onboarding 0/1/3/5; gợi ý/explanation, wishlist, like/dislike/click và persistence.
- Seed idempotent 2.235 train games; adapter kiểm hash artifact và registry; không train trong request. Dashboard đọc 36 metric rows của run M1 thật, hiển thị common test.
- 27 tests đạt (18 M0/M1 + 9 API/DB), migration roundtrip/seed lặp và không schema drift, pip check/build/audit M1 đạt. Playwright CLI đã chạy đăng ký → 0/1/3/5 → lưu/ẩn → reload → login lại; kiểm dashboard và xem screenshots desktop/mobile.
- Đã sửa refresh profile_version sau row lock để tránh dùng identity cũ. Không thay dữ liệu/protocol/thuật toán hoặc kết quả M1.

File chính: `backend/app/{main,models,recommender}.py`, `backend/migrations/versions/49656c99f9e2_initial_schema.py`, `backend/seed.py`, `backend/tests/test_api.py`, `frontend/src/App.tsx`, `scripts/start_local.ps1`, `scripts/check_m2.py`.

## Lệnh chạy và bằng chứng

```powershell
# Đã cài dependencies backend/requirements.lock; Docker Desktop phải sẵn sàng.
powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1
# Terminal khác:
.venv\Scripts\python.exe -m scripts.check_m2
```

Website: http://127.0.0.1:8000. [README](README.md) có cài đặt lần đầu, cấu hình MODEL_RUN_ID, admin CLI, Vite và PostgreSQL riêng. [.env.example](.env.example) chỉ là mẫu; không commit .env.

[Báo cáo M2](docs/testing/m2-report.md), [verification](experiments/m2/verification.json), [browser verification](experiments/m2/browser-verification.json), [acceptance](docs/testing/acceptance.md), [demo script](docs/demo-script.md). Browser checks được chạy bằng CLI có điều khiển, chưa phải automated frontend suite. Test account local không thuộc dữ liệu nghiên cứu.

## Giới hạn / chưa đo

- Chỉ sample20k, train catalog2.235, seed42; test M1 là development-test đã xem. Popular tốt hơn content/ItemCF trên common cohort. Không tuyên bố content online cải thiện chất lượng.
- Không thay protocol v1; user0 được phân biệt với support1/3/5. Tags onboarding online độc lập, chưa có đánh giá offline tương ứng. Mô phỏng cắt lịch sử không là bằng chứng trực tiếp về user ít hoạt động thực tế.
- Chưa benchmark API p50/p95/throughput, per-model peak RAM, multi-seed, BPR/hybrid/reranking; chưa nghiệm thu CI, backup/restore/rollback hay production hardening. Không coi smoke/UI checks là load test.
- Compose chỉ DB; app chạy local. Chưa kiểm máy cài mới/Linux. Raw/artifacts gitignored; license redistribution chưa rõ. Không nhập descriptions/covers.
- Chưa có Git repository, nên chưa tạo commit/tag giữa kì. Hai tài liệu giao việc gốc được giữ nguyên.

## Bước tiếp theo — M4

1. Đọc kế hoạch M4, protocol v1/DECISIONS/model-card/midterm-report; kiểm trạng thái người dùng và hash artifacts trước sửa. Giữ bản snapshot giữa kì và run M1 nguyên vẹn.
2. Triển khai BPR-MF trên train users; new-user fold-in cố định item factors, chỉ dùng support. Tests phải chứng minh query không tham gia fit/profile/fold-in; không lấy vector từ historical test user được train sẵn.
3. Giữ cùng catalog/support/query cho mọi model. Chọn dimension/regularization/epochs/alpha và MMR bằng validation; ghi tất cả trials, khóa config trước test. Phân biệt0-support với1/3/5 và cohort ngắn.
4. Thêm hybrid cố định/thích ứng, reranking, ablation, seeds42/43/44 theo kế hoạch; đo và công bố cả suy giảm. Không chọn seed đẹp, không gọi development-test đã xem là final untouched test; ghi rõ protocol final cần khóa.
5. Giữ metrics/config/model artifacts từng run; cập nhật model card/explanation contract nếu thay online adapter. Giữ giữa kì có thể chạy lại. Chỉ tăng dữ liệu sau preflight có bằng chứng, version dataset và chạy lại mọi baseline nếu đổi.
6. Chạy kiểm chứng, ghi tác động so sánh, cập nhật STATUS/acceptance rồi dừng M4. M5 sản phẩm/operations còn theo ma trận backlog; không tự đánh dấu đạt.

---

## Bằng chứng M1 được giữ nguyên

- M0 kiểm chứng lại đạt: raw checksum, 6 tests, prototype và sample không đổi. Không thay hai tài liệu giao việc gốc; thư mục vẫn chưa dùng Git.
- Cài venv Python 3.11.5 và ML dependencies có pin/lock; pip check không conflict. requirements.in/requirements.lock ghi phiên bản thực tế.
- Preflight sample5k chỉ có common validation14/test23 sau catalog filtering. Mở rộng20k theo quyết định M0, trước khi xem model scores, giữ protocol v1/seed42. Mẫu M0 giữ riêng.
- Pipeline một lệnh: kiểm raw → sample20k → split users70/15/15 → train-only catalog/features → ba baseline → validation chọn N ItemCF → khóa config → test phát triển → metrics/EDA/artifacts.
- Sample20.000 users/37.391 positives/2.614 items; train14.000 users/26.174 positives; catalog2.235. Common validation125/test123 cùng query và nested support1/3/5. Cohort ngắn test k1=986, k3=212; k5 không đủ định nghĩa, metrics null.
- Most Popular, Content TF-IDF và sparse ItemCF đã chạy. ItemCF N100 chọn từ20/50/100 bằng validation. Model lưu NPZ/JSON, reload được, không pickle.
- [Kết quả và phân tích](docs/research/results.md), [model card](docs/research/model-card.md), [acceptance](docs/testing/acceptance.md), [quyết định](DECISIONS.md) đã cập nhật.

## Run và kết quả thật

Run bàn giao: **20260915T050327853533Z-seed42**. [Manifest](experiments/m1/20260915T050327853533Z-seed42/manifest.json), [metrics](experiments/m1/20260915T050327853533Z-seed42/metrics.json), [audit](experiments/m1/20260915T050327853533Z-seed42/verification.json).

| Model | Recall@10 k1 | k3 | k5 | NDCG@10 k1 | k3 | k5 |
|---|---:|---:|---:|---:|---:|---:|
| Popular | 0.215176 | 0.220596 | 0.224661 | 0.146111 | 0.156797 | 0.161285 |
| Content | 0.038889 | 0.046341 | 0.064905 | 0.034630 | 0.024265 | 0.042373 |
| ItemCF | 0.036450 | 0.089566 | 0.122358 | 0.023343 | 0.054812 | 0.084229 |

Cùng123 common test-development users. Popular tốt hơn hai baseline cá nhân hóa ở run này; giữ kết quả không cải thiện. Coverage/ILD và cohort khác trong results, không suy kết luận tổng thể chỉ bằng một metric.

## Lệnh đã chạy và kiểm chứng

```powershell
py -3.11 scripts/check_m0.py
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install numpy==2.2.6 scipy==1.15.3 scikit-learn==1.6.1 pandas==2.2.3 matplotlib==3.10.3 pytest==8.3.5 psutil==7.0.0
.venv\Scripts\python.exe -m pip check
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m ml.run
.venv\Scripts\python.exe -m scripts.verify_m1
.venv\Scripts\python.exe -m scripts.check_m1
.venv\Scripts\python.exe -m scripts.report_m1
```

- 18/18 tests passed (gồm M0+M1): metric tính tay, split disjoint, nested support/query, catalog filtering, leakage boundaries, fallback0, hidden/support exclusion, artifact roundtrip.
- Audit độc lập3.138 cases,9.414 predictions,36 rows: input/artifact/report hashes, train-only interaction matrix/popularity, split disjoint, metric/coverage tính lại, users/candidates nhất quán.
- Hai run cùng config có metrics/cohorts/splits/features/CF bằng nhau. Run đầu20260915T050047059274Z-seed42 vẫn giữ; run sau bổ sung timing/provenance. [Bằng chứng lệnh và reproducibility](experiments/m1/verification.json).
- Lượt cuối toàn pipeline19,078 giây, peak working set toàn process224,05MiB theo Windows; không phải latency API/per-model peak. EDA đã xem trực quan, có trục/nguồn/chú thích.
- Cài dependencies thật đã thành công; chưa thử một máy hoàn toàn mới hoặc Linux. requirements.lock pin transitive versions, chưa có hashes package.

## File/đường dẫn quan trọng

- Code: ml/data.py, ml/models.py, ml/metrics.py, ml/evaluation.py, ml/run.py, ml/plots.py; tests/test_m1.py.
- Config: configs/m1.json, configs/m1-data.json; protocol gốc docs/research/protocol.md giữ v1, chi tiết cụ thể hóa ở model-card/DECISIONS.
- Model/splits/cases/predictions: artifacts/m1/20260915T050327853533Z-seed42 (gitignored).
- Metadata/input sample: data/processed/m1; raw bất biến. Audit20k: experiments/m1-data; snapshot data manifest còn trong từng run.
- Pointer run gần nhất: experiments/m1/latest.json. Mỗi run mới có thư mục riêng; không ghi đè run cũ.


## UI atmosphere — 27/09/2026

- Hoàn thành nền artwork mờ, grid, ambient glow và animation chậm trong frontend/src/GameAtmosphere.tsx, atmosphere.css; tích hợp App.tsx. Bảo vệ vùng chữ/cards, mobile nhẹ hơn, reduced-motion/forced-colors và image-error fallback.
- Build và i18n186calls PASS. Browser desktop/mobile: ảnh thật, không tràn390px, localeEN reload, search/modal/Escape, giảm chuyển động và chặn ảnh PASS. Evidence/giới hạn ở docs/testing/ui-ux-report.md; screenshots output/playwright/atmosphere-*.png.
- Không đổi protocol/model/dữ liệu. Chưa đo GPU/FPS/UX người dùng. Bước tiếp theo: người dùng xem nền mới ở127.0.0.1:8000; milestone nghiên cứu vẫn M4 khi được giao.

## Form tạo tài khoản — 27/09/2026
- Thêm xác nhận mật khẩu bắt buộc, so khớp trước gửi, lỗi song ngữ và accessibility; đăng nhập giữ nguyên. Files App.tsx, en.json, accessibility.css.
- Build/i18n188calls PASS; browser mismatch không gửi request, sửa khớp đến endpoint qua route giả lập, VI/EN giữ draft, mobile không tràn và login không có ô xác nhận. Chi tiết docs/testing/ui-ux-report.md.
- Bước tiếp theo nghiên cứu vẫn M4; không thay protocol hoặc database.

## Chốt bàn giao giữa kì — 01/10/2026

Đã kiểm lại ZIP ../releases/Playnext_Midterm_Group6_20260930.zip bằng scripts/package_midterm_submission.py --verify: PASS180files. Hoàn tất acceptance checklist còn thiếu; bản nộp và báo cáo đóng ngày30/09 giữ nguyên. Tests/browser/report QA vẫn là evidence30/09, không tuyên bố chạy lại ngày01/10. Công việc đóng gói giữa kì đã hoàn tất; bước phát triển tiếp theo chỉ ở workspace chính là preflight/dữ liệu/PySpark khi tiếp tục scope cuối kì.

## Contribution appendix added to Word

Added Appendix B Team Contributions and Responsibilities to output/reports/Playnext_Midterm_TDTU_EN_Contributions.docx (34 pages), with PDF export. English assignments follow PHAN_CONG_GIUA_KI.md; no invented historical contribution percentages. Word TOC updated and new page rendered/reviewed. Existing reviewed ZIP and 33-page report remain unchanged; use the Contributions file when submitting the updated Word report. IEEE unchanged.
