# Kiểm chứng các sửa đổi cuối kì ngày 09/11/2026

Bản triển khai xử lý hiệu năng của trang Khám phá, bổ sung readiness và log theo phiên bản model, rồi kiểm lại luồng đăng ký, phục hồi và gợi ý trong môi trường sạch. Phân công báo cáo và trình bày theo tỷ lệ 50/50. Việc đóng ZIP nộp được dời sang lượt sau theo yêu cầu.

## LCP và giao diện

Trace cũ cho thấy phản hồi ảnh đến khoảng 0,21–0,26 giây, trong khi trình duyệt báo LCP gần giây thứ 4. Các trace ghi nhận paint và draw gần thời điểm tải xong. Khoảng cách giữa resource timing và presentation timing cho thấy cần kiểm đường hiển thị sau khi tải, thay vì quy độ trễ cho thời gian download. [Giải thích LCP của Chrome](https://web.dev/articles/optimize-lcp) · [Trace đã lưu](../../output/final/f5/20261031-stability/)

| Lượt | Kết quả |
|---|---|
| 31/10 | 4/20 mẫu vượt 2,5 giây. Tất cả là desktop cache miss. |
| 09/11, eager và bỏ opacity gate, foreground chưa đạt | 3/20 mẫu vượt ngưỡng. Hệ điều hành ghi nhận Edge ở foreground. |
| 09/11, eager và bỏ opacity gate, xác minh foreground | 4/20 mẫu vượt ngưỡng. Chrome Playnext ở foreground trong 91 mẫu giám sát. |
| 09/11, minh họa cục bộ | 0/20 mẫu vượt ngưỡng LCP hoặc CLS. Desktop 84–264 ms, mobile 48–60 ms. |

Khung nổi bật dùng SVG do Playnext sở hữu và giữ kích thước 460×215. Tên game, đường mở chi tiết và các Steam capsule trong thẻ game và modal vẫn phục vụ hành trình khám phá. Lượt đạt xác nhận ảnh là LCP element trên desktop và tiêu đề là LCP element trên mobile. CLS cao nhất 0,0775. Cửa sổ Chrome Playnext được xác nhận foreground trong 91 mẫu, RAM trống thấp nhất 1,833 GiB.

Giao thức giữ 20 lần điều hướng, viewport 1440×900 và 390×844, clear HTTP cache, 4 giây quan sát, bốn trace CDP và toàn bộ mẫu. Các nhãn reset/retain cache vẫn nằm trong dữ liệu thô. Khung nổi bật mới không dùng endpoint artwork, nên hai nhóm này không còn đại diện cho hit/miss của ảnh nổi bật. Lượt đạt ghi nhận 0 request đến artwork API khi điều hướng. Đây là phép đo local trên bản đã sửa và phạm vi ngân sách lab đã khóa.

[Lượt chưa đạt foreground](../../output/final/f5/20261109-02/verification.json) · [Lượt eager đã xác minh foreground](../../output/final/f5/20261109-04/verification.json) · [Lượt SVG cục bộ](../../output/final/f5/20261109-05/verification.json) · [Biên bản hash nguồn](../../output/final/f6/20261109-01/source-revision-local-art.json)

## Tải API

Lượt đo mới dùng lại workload khóa trước với 11 phương thức, 0/1/3/5 support, 1/5/10 client và 2 lần lặp. Có **28.160 request đo, 264 cấu hình, 0 lỗi**. Trong 88 cấu hình ở mức 10 client, p95 lớn nhất là **264,167 ms**, dưới ngưỡng 1.000 ms. Cấu hình này dùng Content với support 5. Audit độc lập đối chiếu số request/actor và tính lại p95 của từng cấu hình từ log thô.

Peak RSS của cây tiến trình API là 271,277 MiB. RAM trống tối thiểu 2,446 GiB, thời gian quan sát khoảng 469 giây. Lượt đo dùng DB/container tạm, schema benchmark đã dọn và API đã dừng. Kết quả đo local bao gồm đo SQL trong QA. [Báo cáo tải](../../output/final/f5/f5-http-20261109-local-art/report.json) · [Audit độc lập](../../output/final/f6/20261109-01/f5-http-independent-audit.json)

## Vận hành và bảo mật

- Web gửi mật khẩu xác nhận và API từ chối khi hai trường khác nhau. Khách API cũ có thể tiếp tục gửi email và mật khẩu. Phản hồi 422 dùng thông báo chung.
- Readiness kiểm độc lập Gốc và Mở rộng, trả 503 cho context không khả dụng. Log có request ID, route template, status, duration và version/fallback trên luồng gợi ý. Test xác minh log không chứa email hoặc CSRF token của tài khoản thử. Kịch bản local tắt access log mặc định và proxy headers.
- Cài venv Python 3.11 và frontend bằng lockfile trong thư mục riêng. Gate dùng PostgreSQL tạm và các artifact nghiên cứu đã kiểm hash. Hai lượt đầu phát hiện thiếu hồ sơ đã khóa F2/F3 trong bản sao. Sau khi đồng bộ đúng 175 tệp theo manifest, revision cuối có 190 test đạt, một cảnh báo deprecation của Starlette/AnyIO. Migration, build, M1 audit và i18n đều đạt.
- Dump và restore vào database thứ hai trong container tạm. Hash các hàng của 13 bảng khớp, bao gồm hồ sơ thử. Khi tắt Bộ Mở rộng, readiness Gốc vẫn đạt và readiness Mở rộng trả 503. Sau khi bật lại, tài khoản đăng nhập được, có đúng sở thích và nhận cùng kết quả gợi ý đã kiểm.
- Chrome ở 390×844 kiểm SVG tải xong, đăng ký, onboarding, loại game đã chọn khỏi gợi ý, wishlist sau reload, đăng xuất, tách tài khoản và phản hồi đến muộn. Hai tài khoản được tạo trong DB tạm.
- Thêm workflow CI dùng PostgreSQL và catalog tổng hợp để chạy browser smoke mà không cần dữ liệu nghiên cứu riêng. Bốn khối lệnh qua `bash -n`. Gate local chạy artifact thật. Workflow hosted còn chờ repository cuối kì.

[Runbook](../operations/final-verification.md) · [Gate sạch](../../output/final/f6/20261109-01/drill-clean-local-art/runtime.json) · [Phục hồi](../../output/final/f6/20261109-01/drill-clean-local-art/f6-verification.json) · [Browser smoke](../../output/final/f6/20261109-01/browser-clean-local-art/verification.json)

## Báo cáo và phần còn lại

Bộ tài liệu gồm báo cáo Word/PDF tiếng Anh, bản IEEE LaTeX/PDF, slide có ghi chú và kịch bản demo hai người 15 phút. Hùng phụ trách dữ liệu/Spark/protocol/kết quả, Long phụ trách serving/UI/QA/demo, mỗi người 50%. Đây là phân công của nhóm. Đã rà bố cục 4 trang Word, 2 trang IEEE và 12 slide. [Biên bản kiểm tài liệu](../../output/reports/final-20261109/validation.json)

Kết quả mô hình giữ nguyên phạm vi development evaluation. Chưa có holdout mới chưa từng mở, nghiệm thu trên máy người nhận, lần chạy CI hosted, hay kiểm accessibility bằng screen reader độc lập. Sau khi chốt ZIP, cần đối chiếu allowlist và để một người khác làm theo runbook từ bản giải nén. [Bộ tài liệu](../../output/reports/final-20261109/)
