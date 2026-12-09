# Kiểm chứng slide Playnext cho một người · 30/11/2026

Bản tiếng Anh cho một người kế thừa số liệu và phạm vi nghiên cứu của bộ cuối kỳ 28/11. Phần thân trình bày quy trình dữ liệu, lịch sử thưa, giao thức đánh giá, xếp hạng, Apriori, bootstrap, K-means và độ phủ. Bản hai diễn giả khớp SHA-256 trong biên bản cũ sau khi chuẩn hóa CRLF của kịch bản theo Git index.

- [Tệp PowerPoint](../../output/reports/final-solo-20261130/Playnext_Final_Solo_Presentation_EN.pptx)
- [Lời thoại theo slide](../../output/reports/final-solo-20261130/Playnext_Final_Solo_Script_EN.md)
- [Receipt và SHA-256](../../output/reports/final-solo-20261130/acceptance.json)

Dựng tệp bằng PptxGenJS theo skill `pptx`. Microsoft PowerPoint mở và xuất đủ 12 slide ở 1600 × 900. Kiểm trực quan phát hiện tỷ lệ ảnh bìa và độ dễ đọc của nhãn khoảng tin cậy. Đã sửa, xuất lại và kiểm ảnh. Đối chiếu TextRange trong PowerPoint không phát hiện chữ vượt khung. Kiểm XML xác nhận 12 ghi chú khớp lời thoại riêng, mốc nối tiếp đủ 900 giây và phần demo có đúng 90 giây theo lịch.

Bộ Gốc trả trạng thái ready tại `/api/ready?context=legacy`. Ảnh là trang danh mục thật chụp trên máy ở chế độ chưa đăng nhập. Kịch bản demo có phần dự phòng khi không mở được website. Chưa tập có đăng nhập hoặc bấm giờ phần nói. Phần xếp hạng dùng kết quả phát triển F3 lưu trữ. [Khôi phục local](local-restore-20261130.md) · [Rà soát số liệu](data-mining-readiness-20261128.md)

## Bản v2

Bản v2 áp dụng yêu cầu trong `codex_prompt.txt`. Trang bìa có diễn giả và nhóm. Trang 4 ghi 61%. Trang 6 có biểu đồ đường PowerPoint với bốn chuỗi và dữ liệu Excel nhúng giữ đủ độ chính xác. Nhãn điểm, trục NDCG và khoảng NDCG trình bày đến ba chữ số thập phân. Ở mốc ba game, hai điểm làm tròn cùng 0.169. Speaker Notes giải thích thứ tự theo độ chính xác đầy đủ. Trang 8 chú thích seed 42, trang 9 ghi phạm vi K-means, trang 10 đưa kết quả lịch sử ngắn vào ghi chú và trang 12 bổ sung giới hạn cùng hướng nghiên cứu.

Microsoft PowerPoint nhận dạng biểu đồ gốc và xuất 12 ảnh ở 1600 × 900. Kiểm trực quan phát hiện ba nhãn dùng định dạng mặc định và một nhãn gần đường dữ liệu. Đã chỉnh định dạng, vị trí rồi xuất lại. Kiểm cỡ chữ đạt tối thiểu 11 pt và kiểm khung chữ đạt. Kiểm XML và bảng Excel nhúng xác nhận đủ dữ liệu gốc, 12 ghi chú khớp kịch bản và SHA-256 hai tệp v1 khớp biên bản. Lịch 15 phút gồm 90 giây demo là thời lượng dự kiến.

[PowerPoint v2](../../output/reports/final-solo-20261130/Playnext_Final_Solo_Presentation_EN_v2.pptx) · [Lời thoại v2](../../output/reports/final-solo-20261130/Playnext_Final_Solo_Script_EN_v2.md) · [Receipt v2](../../output/reports/final-solo-20261130/acceptance-v2.json)

## Bản v3 và v4 · 01/12/2026

**v3** chỉ sửa trình bày, không đổi số liệu hay lời thoại. Slide 8 dùng mũi tên thật và nhãn cách xa hơn. Slide 9 đổi dấu gạch thành dấu phẩy. Slide 10 thêm câu tóm tắt “Ranking accuracy and catalog variety are different goals.” Slide 12 căn lại các hàng và tăng cỡ chữ dòng giới hạn.

**v4** chèn slide Agenda giữa slide 1 và slide 2, nên bộ slide có 13 slide. Agenda gồm sáu phần, mỗi phần ghi số slide tương ứng, và số trang đã đánh lại thành 03–13. Lời thoại slide 1 rút còn 0:00–0:30, phần giới thiệu thứ tự trình bày chuyển sang Agenda (0:30–0:55). Tổng thời lượng vẫn 15 phút, mốc thời gian từ slide 3 trở đi giữ nguyên.

Đã kiểm v4 bằng `validate.py --original v3`. PowerPoint mở đủ 13 slide; đã xem ảnh các slide 1, 2, 3 và 13. Kiểm Speaker Notes bằng cách đối chiếu chữ của từng đoạn với kịch bản v4: khớp 13/13 slide. Tài liệu ôn tập tiếng Việt đã cập nhật chương 15 (bảng mốc thời gian) và chương 16 (một trang cho mỗi slide, ảnh xuất từ v4). PDF có 37 trang. Thời lượng thực tế vẫn cần tập thử.

[PowerPoint v4](../../output/reports/final-solo-20261130/Playnext_Final_Solo_Presentation_EN_v4.pptx) · [Lời thoại v4](../../output/reports/final-solo-20261130/Playnext_Final_Solo_Script_EN_v4.md) · [Receipt v3](../../output/reports/final-solo-20261130/acceptance-v3.json) · [Receipt v4](../../output/reports/final-solo-20261130/acceptance-v4.json) · [Tài liệu ôn tập](../../output/reports/study-guide-20261130/Playnext_Huong_Dan_On_Tap_VI.pdf)
