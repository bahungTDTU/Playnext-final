# Game nào xuất hiện và vì sao?

**Lọc theo thể loại** giữ những game có thể loại đó trong metadata. Gu đã chọn và game đã ẩn được loại khỏi gợi ý ở mọi mục. Khách có thể nhấn Hợp gu ngay trên thẻ hoặc tìm tên game ở thư viện. Gu của khách có hiệu lực trong lần mở ứng dụng hiện tại. Tài khoản đã đăng nhập lưu gu và danh sách ẩn trong PostgreSQL.

| Lựa chọn | Cách Playnext chọn và xếp |
|---|---|
| Phù hợp với tôi | So đặc điểm của ứng viên với tags/thể loại của các game đã chọn và tag yêu thích. Tag xuất hiện trong nhiều game đã chọn có trọng số cao hơn. Dùng cosine trên metadata và cộng tối đa 0,12 điểm theo chất lượng tham chiếu. Với hồ sơ trống, dùng điểm đánh giá đã điều chỉnh nếu có, hoặc mức phổ biến trong dữ liệu lịch sử theo thang log. Hai nguồn này có quy mô khác nhau. |
| Mới phát hành trong **Sắp xếp theo** | Ngày phát hành giảm dần trên toàn bộ tập sau lọc. Game thiếu ngày xếp cuối. Đồng ngày dùng App ID tăng dần. |
| Được đánh giá cao | Từ 20 review Steam trở lên, xếp theo `(n × phần_trăm_tích_cực + 30 × 50)/(n + 30)`, theo thang 100. Đây là quy tắc biên tập. Ví dụ 18/20 và 850/1.000 cho điểm lần lượt 66 và khoảng 84. Game thiếu thống kê hoặc dưới ngưỡng xếp sau, đồng điểm dùng App ID. |
| Mục Mới phát hành | Chỉ gồm ngày phát hành đã ghi nhận từ hôm nay lùi 89 ngày, kể cả hai đầu. Game cũ vừa nhập có thể mang nhãn Mới trên Playnext trong 30 ngày tính từ lúc thêm. |
| Đáng chú ý | Ít nhất 20 review và điểm điều chỉnh từ 75/100. Thẻ cho biết tỷ lệ công bố, cỡ mẫu và ngày quan sát. Chưa có chuỗi dữ liệu tăng trưởng để đánh giá xu hướng. |
| Khám phá ngoài gu | Với game mẫu, ưu tiên một tag lối chơi chung có ý nghĩa như Physics, Puzzle hoặc Crafting, ít nhất một thể loại chưa có trong hồ sơ, và độ trùng Jaccard tối đa 0,50 với từng game mẫu. Bỏ nhãn rộng như Indie khi xác định thể loại mới. Với hồ sơ chỉ chọn tag, có thể dùng tag cụ thể được chọn làm điểm quen thuộc, ví dụ Strategy. Thẻ nêu tag hoặc game tham chiếu và thể loại khác biệt. |
| Lối chơi độc đáo | Mở được với hồ sơ trống. Chỉ đưa game có mô tả cơ chế song ngữ đã duyệt, URL Steam và ngày kiểm trong chi tiết. |

Khi một game mẫu chỉ có đúng một nhãn và nhãn đó là thể loại Racing, Sports, Simulation, Strategy hoặc RPG, Playnext có thể dùng thể loại có ở cả hai game làm căn cứ. Thẻ ghi “Cùng thể loại” và nêu thêm một thể loại khác ngoài hồ sơ. Các điều kiện về độ khác biệt, thể loại mới, game ẩn và franchise vẫn áp dụng.

Trang ngoài gu đầu ưu tiên ứng viên chưa nằm trong 12 thẻ Phù hợp với tôi đầu tiên sau khi lọc. Khi ít lựa chọn, ứng viên trùng vẫn có thể xuất hiện. Khi lọc thể loại, trong cùng mức ưu tiên, chọn tổ hợp thể loại đã xuất hiện ít lần nhất. Nếu hòa, giảm điểm các game có tập thể loại giống những game đã chọn (0,35 nhân độ giống Jaccard trung bình). Bỏ Indie, Early Access và Free to Play khi so tập thể loại. Các lần Xem thêm dùng cùng thứ tự.

Ở mục ngoài gu, điểm gồm 45% chất lượng tham chiếu, 35% độ khác biệt và tối đa 20% cho hai tag lối chơi chung. Mỗi lần chọn tiếp trừ 0,18 điểm cho mỗi lần thể loại mới đó đã xuất hiện. Tối đa một game cho mỗi franchise nhận dạng được. Khi nguồn thiếu franchise, dùng phần tên trước dấu phân tách hoặc số phần. Quy tắc tên có thể gộp nhầm hoặc bỏ sót series. Khi còn ứng viên, Xem thêm nối tiếp cùng thứ tự và bộ lọc. Mỗi franchise xuất hiện tối đa một lần xuyên các trang ngoài gu. Khi thiếu căn cứ, mục có thể trả ít thẻ hoặc rỗng.

Một game có metadata vẫn có thể vào tập ứng viên ngay khi chưa có event. Loại khỏi feed những hàng phần mềm và những tên lịch sử có dấu hiệu rõ là demo, DLC, soundtrack, season pass hoặc công cụ bổ trợ. Metadata lịch sử thiếu loại sản phẩm chính thức ở một số hàng. Với lô mới, kiểm game gốc từ trang Steam trước khi xuất bản.

**Lưu** thêm game vào wishlist của tài khoản. **Hợp gu** thay đổi hồ sơ. **Ẩn** loại game khỏi các lần lấy gợi ý sau và vẫn giữ mục đã lưu. Khu vực Research dành cho admin giữ con trỏ, danh mục, model, version và các run đã khóa. Luồng khám phá sản phẩm không dùng query/label đánh giá offline.

**Ví dụ có nguồn.** Put Out The Sun dùng khai thác băng và băng chuyền làm cơ chế phối hợp để dập tắt một ngôi sao. Trang chi tiết có liên kết nguồn và ngày kiểm. Duyệt ngày 12/12/2026. [Steam Store](https://store.steampowered.com/app/5575420/Put_Out_The_Sun/)
