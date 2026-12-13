# Khám phá game · BA và nghiệm thu trước triển khai

Ngày 12/12/2026. PostgreSQL có 2.685 App ID, 20 thể loại, 87 hàng thiếu thể loại và một hàng thiếu tag. Sports có 95, Racing có 107 game. Bảng phục vụ thiếu ngày phát hành và số review cho toàn bộ catalog. Legacy sẵn sàng với 2.235 ứng viên artifact, F3 trả ready với f3-20261023-b-seed42. Git HEAD 11caf34, STATUS và acceptance có ghi chú local.

| Tình huống | Trở ngại quan sát từ UI/code | Luồng mong muốn và điều kiện đạt |
|---|---|---|
| Khách muốn tìm game ngay | Dành cho bạn bị chặn đăng nhập | Mở danh sách có lý do, xem chi tiết, sau đó chọn vài game yêu thích nếu muốn. |
| Người có gu rõ muốn chọn game tiếp theo | UI hỏi bộ model và phương pháp, thiếu ngày và cỡ mẫu đánh giá | Chọn thể loại và thứ tự độc lập. Ngày giảm dần, đồng điểm có thứ tự ổn định, thiếu dữ liệu được xử lý rõ. Đóng chi tiết và đổi VI/EN giữ lựa chọn. |
| Người muốn thoát gợi ý lặp | Có ẩn nhưng thiếu đường khám phá khác gu | Mở ngoài gu riêng, đọc điểm chung về cách chơi và thể loại mới. Lưu hoặc ẩn ngay trên thẻ. Lần lấy tiếp loại game đã ẩn. |

Mục tiêu lô đầu ít nhất 6 game gốc mới trong DB, ít nhất hai game phát hành trong 90 ngày, một game thể loại ít gặp. Kiểm App ID từ nguồn → PostgreSQL → API → chi tiết → gợi ý trước khi có tương tác. Nhập lại và quay lui phải bảo toàn hồ sơ và dữ liệu nghiên cứu.

Kiểm desktop/mobile, VI/EN, bàn phím, tải/rỗng/lỗi/retry. Đo riêng mức trùng gu theo metadata, đa dạng, độ phủ, và cold-item trên profile xác định trước. Cảm giác bất ngờ hữu ích và mức dễ hiểu của lời giải thích là giả thuyết cần người chơi thật. Chưa phỏng vấn.
