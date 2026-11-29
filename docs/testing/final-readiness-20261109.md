# Rà soát mức độ hoàn thiện Playnext — 09/11/2026

**Playnext chưa sẵn sàng nộp cuối kì.** F0–F4 có bằng chứng đạt trong phạm vi local đã ghi nhận. F5 chưa đạt ngưỡng LCP. F6 và F7 còn thiếu nghiệm thu vận hành và bàn giao, nên M5 và M6 vẫn mở.

Phạm vi là workspace `cuoi-ki`, theo [kế hoạch gốc](../../KE_HOACH_GOI_Y_GAME.md) và [đặc tả nâng cấp](../../PROMPT_NANG_CAP_CUOI_KI.md). Chưa có rubric hoặc template cuối kì của giảng viên để đối chiếu. Bản rà soát chỉ cập nhật tài liệu trạng thái và ghi kết quả vào [thư mục kiểm chứng](../../output/final-audit/20261109-01/).

## Ma trận nghiệm thu

| Khía cạnh | Trạng thái | Bằng chứng và phần còn thiếu |
|---|---|---|
| Dữ liệu | Đạt phạm vi local | PySpark local có Parquet/readback và đối chiếu 8/8 nhóm. Full V1 có 25.485 user, 2.869 game và 47.492 cặp positive đã join. Hai lần dựng F2 khớp hash 37 payload. Reviews V2 hoãn do mẫu khảo sát thiếu nhãn `recommend`, full V1 là nguồn thay thế. [F1](f1-scale-report.md) · [F2](f2-context-20261021.md) |
| EDA | Đạt phạm vi dữ liệu hiện có | Có phân bố lịch sử, retention sau lọc catalog, nhóm common/short-observed và phân tích lỗi theo độ phổ biến. Short-observed support 5 thiếu mẫu hợp lệ, 0-history được trình bày riêng. [Data card](../research/data-card-final.md) · [Kết quả F3](../../output/final/f3/f3-20261023-b/report/report.md) |
| Thuật toán | Đạt offline | 10 phương pháp trên 3 seed, 114 lượt validation, 120.980 ranking và 360 dòng metric được audit. Có BPR fold-in, hybrid, MMR, semantic và association cùng protocol/candidate. [Model card](../research/f3-model-card.md) |
| Nghiên cứu | Đạt đánh giá phát triển, còn mở M6 | Validation lock trước development-test, có ablation, 126 khoảng tin cậy và kết quả âm. Popular dẫn NDCG@10 ở support 1/3. Ở support 5, Association 0,185439 so với Popular 0,177560, nhưng khoảng tin cậy theo từng seed chưa đủ để kết luận Association vượt trội. Chưa có holdout cuối kì chưa từng xem. [Bảng kết quả](../../output/final/f3/f3-20261023-b/report/report.md) |
| Onboarding | Đạt luồng chính local, còn gap | Chrome và HTTP đã kiểm 0/1/3/5, chỉnh sở thích, giữ bản nháp khi đổi VI/EN và phân biệt lựa chọn với support hợp lệ. Xác nhận mật khẩu hiện được kiểm ở frontend, trong khi kế hoạch yêu cầu cả backend. Chưa có usability với người dùng độc lập. [F4](f4-serving-20261024.md) · [Schema](../../backend/app/schemas.py) |
| Giao diện | Đạt một phần | Có bằng chứng desktop/mobile, bàn phím, focus, lỗi/thử lại và đổi VI/EN. Còn kiểm screen reader, zoom gốc của trình duyệt và phạm vi accessibility. [F4](f4-serving-20261024.md) · [F5 browser](f5-browser-20261031.md) |
| Cá nhân hóa | Đạt luồng chính local | Like, ẩn/khôi phục, wishlist, hồ sơ sau tải lại và isolation có kiểm chứng. Cần đưa luồng chuyển hai tài khoản và phản hồi đến sai thứ tự vào bộ E2E chạy lại từ gói sạch. [QA sản phẩm](product-ux-20261021.md) · [F4](f4-serving-20261024.md) |
| Giải thích | Đạt phạm vi local | Adapter kiểm thành phần điểm, lý do fallback và loại game đã ẩn/đã chọn. Score là điểm xếp hạng. [F4](f4-serving-20261024.md) |
| Backend | Đạt phạm vi local | API version hóa context/dataset/model/catalog. Bộ Mở rộng có cấu hình active và bundle khớp hash. Bộ Gốc vẫn là mặc định. Có HTTP workload và SQL profiling từ F5. [F4](f4-serving-20261024.md) · [F5 API](f5-performance-20261027.md) |
| Database | Đạt một phần | Có migration, kiểm import idempotent và đối chiếu các hàng account/profile trước/sau F4. Chưa có biên bản backup/restore trên DB/volume riêng và thử từ gói sạch. [F4](f4-serving-20261024.md) |
| Bảo mật | Đạt một phần | Đã kiểm session, CSRF/Origin, ownership, quyền admin, cookie và login throttle trước truy vấn DB. Throttle dùng bộ nhớ một tiến trình. Cấu hình HTTPS/proxy và phạm vi triển khai chưa được nghiệm thu. [F5 API](f5-performance-20261027.md) |
| Kiểm thử | Đạt một phần | Lượt này 166 test không cần PostgreSQL đạt. Gate đầy đủ trước đó có 189 test đạt. Có bằng chứng browser local. Chưa có pipeline CI cuối kì chứng minh chạy integration và E2E từ môi trường mới. [JUnit](../../output/final-audit/20261109-01/pytest.xml) · [Gate trước](../../output/final/f5/20261028-cache/runtime-02.json) |
| Hiệu năng | F5 chưa đạt | Đợt API 27/10 có 28.160 request, 0 lỗi, p95 tệ nhất ở 10 client 247,497 ms. Đợt browser 31/10 có 4/20 mẫu LCP 4,024–4,036 giây, đều desktop cache miss. Ngưỡng là 2,5 giây. Trạng thái cửa sổ desktop ở foreground chưa xác minh trong đợt đo, nguyên nhân chậm còn mở. [F5 API](f5-performance-20261027.md) · [F5 stability](f5-stability-20261031.md) |
| Vận hành | Đạt một phần | Có PostgreSQL Compose, script chạy app, health baseline và diễn tập bật/tắt/bật lại model F4 tại chỗ. Chưa có fresh start trên máy/volume mới, readiness cho cả Bộ Mở rộng và diễn tập phục hồi DB. [Runbook F4](../operations/f4-serving.md) · [Compose](../../docker-compose.yml) |
| Quan sát | Đạt một phần | Có request ID, log khi artifact/model lỗi và log fallback. Còn thiếu bộ log request có cấu trúc liên kết timing, dataset/catalog/model, fallback và kiểm dữ liệu nhạy cảm trong log triển khai. [Backend](../../backend/app/main.py) |
| Tài liệu | F7 chưa đạt | Có README, data/model cards, báo cáo tiến độ tiếng Anh 8 trang và kịch bản 2 người 6 trang, cả hai DOCX khớp hash. Chưa tìm thấy bộ Word/PDF và IEEE LaTeX/PDF cuối kì được chốt, slide/demo cuối kì, xác nhận đóng góp thực tế hay biên bản người khác tái lập gói. [Bộ tiến độ](../../output/reports/final-progress-20261031/README.md) |

## Kiểm tra chạy lại ngày 09/11

Các lệnh chạy từ `cuoi-ki`, dùng Python 3.11.5 và Node 22.14.0.

| Lệnh hoặc kiểm tra | Kết quả |
|---|---|
| `pytest tests backend/tests/test_api.py::test_corrupted_model_is_rejected_before_loading backend/tests/test_api.py::test_artifact_path_cannot_escape_root -q` | 166 passed, một cảnh báo Starlette/AnyIO. [Log](../../output/final-audit/20261109-01/pytest.log) |
| `node scripts/check_i18n.cjs`, `npm.cmd run build` với đích build riêng | PASS, 335 vị trí gọi dịch. [i18n](../../output/final-audit/20261109-01/i18n.log) · [Build](../../output/final-audit/20261109-01/frontend-build.log) |
| `pip check` trên ba venv và `npm.cmd audit --json` | Không xung đột Python theo kiểm tra dependency. npm trả 0 advisory trong phạm vi lockfile. [pip check](../../output/final-audit/20261109-01/pip-check.log) · [npm audit](../../output/final-audit/20261109-01/npm-audit.json) |
| `scripts.verify_m1`, `scripts.verify_f1_scale`, `scripts.verify_f2` | PASS. F1 đối chiếu 666 tệp evidence scale đã khóa. F2 audit lại hai context đã sinh và xác minh 145 tệp. [M1](../../output/final-audit/20261109-01/m1-integrity.json) · [F1](../../output/final-audit/20261109-01/f1-scale.log) · [F2](../../output/final-audit/20261109-01/f2-integrity.log) |
| `scripts.verify_f3` | 114 tệp đã nghiệm thu khớp hash, thứ tự khóa validation và mở development-test hợp lệ. Số ranking là từ run đã lưu. [F3 integrity](../../output/final-audit/20261109-01/f3-integrity.json) |
| `scripts.verify_f4_stage` | Tái chạy adapter offline và khớp thứ tự, fallback cho 41.020 lượt gợi ý trên 10 model. Kiểm thêm thành phần giải thích, fallback khi 0 support và loại toàn bộ game bị ẩn. [F4 parity](../../output/final-audit/20261109-01/f4-parity.json) |
| F4/F5 và báo cáo | 41 tệp hồ sơ F4, bundle, mã phục vụ và pointer khớp theo hồ sơ thay thế source F5. 19 hash trong biên bản LCP khớp. Tính lại từ 20 dòng đã lưu cho đúng 4 mẫu vi phạm. Hai DOCX khớp validation. [Đối chiếu](../../output/final-audit/20261109-01/integrity-and-package.json) |
| F0 | 37 tệp lịch sử trong thư mục F0 khớp hash. Manifest cũ còn tham chiếu 21 đường dẫn bên ngoài, 12 đường dẫn đã thay đổi trước lượt rà soát này. F0 là bằng chứng lịch sử, verifier cũ yêu cầu cả các tệp đang phát triển khớp snapshot. [Đối chiếu F0](../../output/final-audit/20261109-01/f0-manifest-comparison.json) |

Pytest thu thập được 189 test trong bộ đầy đủ. PostgreSQL/API chưa lắng nghe trên 15432/8000/8002 và Docker CLI không kết nối được engine trong phiên này. 23 test cần PostgreSQL, `check_m2` đầy đủ, migration, Chrome end-to-end và API load chưa chạy lại. Các số liệu HTTP/browser trong ma trận lấy từ các lần chạy local trước. Đợt này cũng chưa chạy Spark, huấn luyện lại hay diễn tập cài mới. [Danh sách test](../../output/final-audit/20261109-01/pytest-collected.log)

## Gói bàn giao

ZIP `playnext-handoff-20261101T073845296933Z.zip` qua CRC, SHA-256 và manifest 602 tệp. So với allowlist hiện tại trước khi thêm tài liệu rà soát, toàn bộ 602 đường dẫn và nội dung đều khớp. Kiểm đường dẫn trong ZIP không thấy `.env`, raw data hay dependency đã cài. [Bằng chứng ZIP](../../output/final-audit/20261109-01/integrity-and-package.json)

Gói source hiện thiếu `docker/f1.Dockerfile` mà lệnh dựng môi trường PySpark cần. Gói cũng thiếu hồ sơ F3/F5, stage/bundle/pointer F4 và hai DOCX tiến độ đã kiểm tra. Bộ Mở rộng chưa được chứng minh tái lập từ chính gói này. Chốt cách tái tạo hoặc cấp bundle có checksum cùng phần evidence và tài liệu được phép phân phối. Giữ `.env`, raw reviews, lịch sử user, session và DB volume ngoài gói.

## Thứ tự xử lý trước nộp

1. **F5.** Dùng các trace chậm đã giữ để xác minh đường tải–hiển thị của ảnh và trạng thái cửa sổ desktop, sau đó đo lại theo cùng protocol đã khóa. Giữ toàn bộ mẫu, kể cả mẫu vượt ngưỡng.
2. **F6.** Chạy gate đầy đủ với PostgreSQL tách biệt. Chứng minh cài mới, readiness của Bộ Mở rộng, backup/restore DB, rollback model và E2E/CI trên môi trường mới.
3. **F7.** Đối chiếu rubric khi có, chốt báo cáo/slide/demo và đóng góp, ghi rõ giới hạn development-test. Sửa allowlist và hướng dẫn tái lập, rồi để người khác giải nén và chạy demo từ gói mới trước khi chốt nộp.
