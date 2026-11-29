# F5 — Chẩn đoán LCP, 28/10/2026

## Kết quả

Đã hoàn tất bước chẩn đoán trên Chrome hiển thị, cùng trang discovery, viewport 1440/390 × 900, ba lần mỗi viewport, xóa HTTP cache trước mỗi lần; API local đã khởi động. Không sửa source ứng dụng hoặc model.

| Phép đo | Kết quả |
|---|---|
| RAM trước khởi chạy | 2,234–2,257 GiB khả dụng, đạt gate 2 GiB |
| Desktop LCP | 112 / 120 / 112 ms; phần tử cuối là ảnh Steam app 440 |
| Mobile LCP | 44 / 44 / 44 ms; phần tử cuối là H1 |
| CLS | Desktop 0–0,077499; mobile 0,043527 |
| Hiển thị | Cả 6 mẫu visible, không có visibility change, không tràn ngang |
| Thử trì hoãn ảnh 3500 ms | LCP 3628 ms; **fault injection**, không phải benchmark |
| Dọn môi trường | Chrome/API đã dừng, port 8002 đóng, schema QA đã xóa, public fingerprint không đổi; DB dừng, volume giữ |

## Diễn giải và giới hạn

Ở desktop, ảnh nổi bật được yêu cầu khoảng 50–60 ms sau navigation và tải trong khoảng 48–54 ms trong ba mẫu mới. H1 xuất hiện trước, sau đó ảnh lớn trở thành LCP. Khi trì hoãn riêng request ảnh, H1 vẫn xuất hiện ở 60 ms nhưng LCP ảnh tới 3628 ms: đường tải ảnh ngoài có thể làm vượt ngưỡng 2500 ms.

Mẫu 3428 ms ngày 25/10 vẫn giữ nguyên là kết quả âm. Log cũ chỉ có thời điểm LCP, không có element/resource attribution, nên **không thể quy chắc mẫu cũ cho CDN**. Sáu mẫu mới không tái hiện chậm và không đủ để đóng gate độ ổn định F5. Không trộn thử trì hoãn vào sáu mẫu tự nhiên. HTTP cache đã xóa nhưng DNS/kết nối/CDN không được reset; đây không phải mô phỏng mạng di động hoặc field p75. Timing cross-origin có responseStart/transferSize bằng 0 do giới hạn hiển thị; không diễn giải thành không truyền dữ liệu. Mobile có ảnh lazy chưa tải ngoài viewport; LCP H1 không chứng minh toàn bộ ảnh đã tải xong.

Bằng chứng: `output/final/f5/20261028/lcp-diagnosis.json`, raw CLI result, `lcp-image-delay.json`, scripts `.cjs`, `preflight.json`, `database-preservation.json`, `acceptance.json`. Kiểm hash 4 source đã supersede từ F4 vẫn khớp. 184 tests/API workload ngày 27/10 được giữ là kết quả trước; **không chạy lại** vì lượt này không sửa application source. Không gọi đây là nghiệm thu toàn F5 hoặc F6/F7/M5/M6.

## Bước tiếp theo

Thiết kế và kiểm chứng đường phục vụ thumbnail nổi bật ổn định hơn (cache/asset cùng origin với fallback), giữ ảnh minh họa tách khỏi feature/ranking. Trước thay đổi, lưu snapshot và receipt source mới; đo A/B cùng viewport, giữ mọi mẫu chậm, kiểm cả cache miss, cache hit và lỗi upstream. Không chỉ tăng priority hoặc thêm timeout rồi tự nhận đã giải quyết thời gian đáp ứng từ CDN. Sau đó mới xét đóng gate LCP với protocol được ghi rõ.
