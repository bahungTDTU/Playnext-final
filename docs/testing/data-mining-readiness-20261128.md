# Rà soát trước khi nộp môn Data Mining · 28/11/2026

**Phần thực nghiệm đủ để bảo vệ một đồ án gợi ý game dựa trên lịch sử thưa. Nên sửa cách trình bày trong báo cáo và slide trước khi nộp.** Đánh giá này dựa trên câu hỏi nghiên cứu của nhóm, nội dung môn đã đối chiếu và các kết quả lưu trong bản cuối kì. Nhóm chưa có rubric chính thức. Gói nộp và việc chạy trên máy người nhận vẫn chờ theo kế hoạch.

## Nội dung đã kiểm chứng

| Hạng mục | Kết quả và phạm vi |
|---|---|
| Nguồn và biến đổi dữ liệu | Hai tệp reviews và metadata khớp SHA-256 trong data card. 59.305 lượt đánh giá gốc, trong đó có 52.473 lượt `recommend=true`. Sau xử lý và ghép theo mã Steam còn 47.492 cặp người–game được đề xuất, 2.869 game và 25.485 người trong danh sách người dùng, kể cả người có 0 cặp giữ lại. |
| Chia tập và chống rò rỉ | Verifier F2 đạt. Hai lần dựng dữ liệu có 37 tệp kết quả khớp hash. Mỗi lần chia tách người dùng theo tỷ lệ 70/15/15. Catalog và đặc trưng học từ train. Ở nhóm so sánh chung, mỗi người có cùng tập game dùng chấm điểm khi số game cung cấp tăng từ 1 lên 3 rồi 5. |
| Thí nghiệm xếp hạng | 10 phương pháp, 3 seed, 114 lượt chọn cấu hình trên validation. Verifier F3 kiểm tra toàn bộ 114 tệp và thứ tự khóa cấu hình trước chấm development-test. Tính độc lập Recall@10 và NDCG@10 từ 120.980 danh sách đã lưu khớp với 360 dòng tổng hợp, gồm 60 dòng có 0 người và chỉ số để trống. Cả 40 ô số của bảng Word khớp với trung bình ba seed đến 6 chữ số thập phân. |
| Apriori và K-means | Trên mẫu Course, verifier kiểm lại 9.490 dự đoán, 126 khoảng bootstrap và 6.697 lượt gán game vào cụm qua ba seed. Kiểm số đếm luật, tâm cụm, SSE và silhouette đều đạt. [Biên bản chạy lại 28/11](../../output/final-audit/20261128-01/course.json) |
| Ứng dụng minh họa | 164 test trong thư mục `tests` đạt, 1 cảnh báo thư viện. Frontend build và kiểm 335 vị trí dịch đạt. Gate có PostgreSQL, Chrome và phục hồi 13 bảng đã đạt ở lượt trước. Ngày 28/11 cổng DB local 15432 không nhận kết nối. |
| Tài liệu | Sáu tệp đối chiếu khớp hash hồ sơ kiểm tài liệu, gồm Word, bản PDF tương ứng, bài IEEE, slide, kịch bản và nguồn LaTeX. Bản báo cáo chính thức có 4 trang, bài IEEE có 2 trang. |

[Nguồn và số liệu F2](../research/data-card-final.md) · [Thiết kế thực nghiệm F3](../research/f3-model-card.md) · [Tính lại các chỉ số](../../output/final-audit/20261128-01/rescore.json) · [Test local](../../output/final-audit/20261128-01/pytest.log)

## Những điểm cần sửa trong tài liệu nộp

1. **Ghi đúng tên các cột của Bảng 1.** Báo cáo Word ghi “NDCG at 1”, “NDCG at 3”, “NDCG at 5”, “Recall at 5”. Chú thích đã mô tả đúng cách tính, nhưng người đọc riêng bảng có thể hiểu đây là độ sâu của danh sách. Đổi lần lượt thành “NDCG@10 (1 known game)”, “NDCG@10 (3 known games)”, “NDCG@10 (5 known games)” và “Recall@10 (5 known games)”. Giữ các số hiện tại khi xuất lại Word và PDF.
2. **Cập nhật trạng thái CI trong tài liệu.** Báo cáo Word còn ghi lượt chạy hosted đang chờ. Hồ sơ ngày 10/11 xác nhận commit `ac410e1` đạt trên dữ liệu tổng hợp. Sửa câu này trong nguồn tạo Word, đồng bộ PDF và ghi chú diễn giả khi dùng slide. Thay đổi launcher sau commit đó đã kiểm local.
3. **Đưa biến đổi dữ liệu và EDA vào báo cáo chính.** Nguồn, số cặp và quy tắc chọn nhãn đã có. Bổ sung một hình thể hiện từ lượt đánh giá, qua gộp và ghép metadata, đến ma trận người–game. Đặt cạnh hình một bảng nhỏ cho thấy vì sao lịch sử thưa. Trong toàn nguồn có 13.104 người chỉ có một cặp được đề xuất. Ở seed 42, ma trận train có 17.839 người × 2.434 game và chỉ 33.215 ô có tương tác. Ô trống nghĩa là thiếu quan sát. Ví dụ Steam mini có thể dùng ngay để minh họa phép biến đổi.
4. **Trả lời câu hỏi nghiên cứu bằng kết quả đã có.** Bảng chính đang tập trung vào nhóm có đủ lịch sử để mô phỏng việc chỉ biết 1/3/5 game. Thêm số người và kết quả của nhóm vốn chỉ có 2–5 game, với các mức support đủ điều kiện. Ở support 5 nhóm này không còn game giữ lại để chấm. Bổ sung một hình/bảng cho câu hỏi về độ chính xác và độ phủ. Chẳng hạn, ở nhóm chung, support 5, Popular đạt NDCG@10 0,1776 và phủ khoảng 0,60% catalog. ItemCF đạt 0,1023 và phủ khoảng 30,93%. Độ phủ là tỷ lệ game khác nhau từng xuất hiện trong danh sách top 10 của cả nhóm.
5. **Cho người chấm nhìn thấy luật kết hợp và cụm game.** Chọn một luật thật từ train, ghi số đếm và cách suy ra confidence/lift. Đưa K-means vào một mục khám phá riêng, ghi rõ mẫu 20.000 người của nghiên cứu Course, đặc trưng tag/thể loại, cách chọn k và chất lượng cụm. Điều chỉnh mục thứ hai của kịch bản để cả Hùng và Long cùng trình bày nội dung khai phá dữ liệu. Có thể giữ chia đều thời lượng và dành khoảng hai phút cho demo ứng dụng.

[Báo cáo Word hiện tại](../../output/reports/final-20261109/Playnext_Final_Report_EN.docx) · [Câu hỏi nghiên cứu](../../KE_HOACH_GOI_Y_GAME.md) · [CI đã lưu](../../output/final/f6/20261110-01/hosted-ci/latest-runs.json) · [Kịch bản 15 phút](../../output/reports/final-20261109/DEMO_EN.md)

## Kết quả có thể trình bày khi bảo vệ

Popular dẫn đầu theo NDCG@10 trung bình ở mức biết 1 hoặc 3 game. Ở mức biết 5 game, Apriori kết hợp điền các vị trí còn trống bằng Popular đạt 0,185439, còn Popular đạt 0,177560. Khoảng bootstrap 95% của chênh lệch chứa 0 ở cả ba seed. Kết luận có thể bảo vệ là luật kết hợp có điểm trung bình cao hơn ở điều kiện này, còn bằng chứng về ưu thế ổn định vẫn thiếu.

| Seed | Người ở nhóm chung, support 5 | Có luật áp dụng | Chênh NDCG@10 so với Popular | Khoảng bootstrap 95% |
|---|---:|---:|---:|---|
| 42 | 175 | 3 | 0,00000 | [0,00000 đến 0,00000] |
| 43 | 161 | 153 | 0,00524 | [−0,01590 đến 0,02779] |
| 44 | 174 | 158 | 0,01839 | [−0,00573 đến 0,04329] |

Seed 42 cho một ví dụ có thể tính tay. Trong 17.839 giỏ train, 34 giỏ có cả Left 4 Dead 2 và Dota 2. Trong số đó, 17 giỏ còn có Team Fortress 2. Quy tắc từ hai game đầu tới Team Fortress 2 có confidence 17/34 = 50%, support 17/17.839 ≈ 0,0953% và lift 0,50 ÷ (2.503/17.839) ≈ 3,56. Đây là sự đồng xuất hiện trong các giỏ game được đề xuất. Tần suất luật áp dụng ở bảng trên cho thấy vì sao cần đọc kết quả Apriori cùng cơ chế điền từ Popular.

K-means nhóm game theo tag/thể loại trong nghiên cứu Course. Cả ba seed đều chọn k = 12 trong các giá trị 4, 8 và 12. Silhouette khoảng 0,05 cho thấy các cụm chồng lấn nhiều. Có thể trình bày một cụm bằng các tag nổi bật và game gần tâm rồi giải thích giới hạn đó. Phần so sánh 10 bộ xếp hạng trên full V1 thuộc một thí nghiệm riêng.

[Luật seed 42](../../output/final/f3/f3-20261023-b/seed42/train/rules.json) · [Tổng hợp theo nhóm, mô hình và support](../../output/final/f3/f3-20261023-b/report/summary.json) · [Kết quả phân cụm và kiểm tra độ ổn định](../research/course-extension-model-card.md)

## Giới hạn và điều kiện bàn giao

Đợt rà soát tính lại điểm từ các danh sách có sẵn. Quy trình train đầy đủ và Spark dùng bằng chứng của lượt đã khóa. Nguồn dữ liệu từng được khảo sát, nên phạm vi kết luận là đánh giá phát triển trên dữ liệu lịch sử. Một tập độc lập chỉ cần thiết nếu nhóm muốn khẳng định khả năng tổng quát hóa trên dữ liệu mới hoặc giảng viên yêu cầu. Với phạm vi môn hiện tại, các sửa đổi ưu tiên dùng số liệu đã có. Khâu đóng gói, kiểm cài/chạy trên máy người nhận và đối chiếu yêu cầu nộp khi có hướng dẫn là các việc còn lại lúc bàn giao.
