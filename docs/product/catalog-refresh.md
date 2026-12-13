# Discovery · quyết định và tiêu chí trước triển khai

12/12/2026, nối tiếp lô steam-20261212. Khóa tám hồ sơ tại configs/discovery/qa-profiles-v2.json trước khi thay code xếp hạng. Các ID là tình huống QA thủ công. Benchmark qua HTTP loopback 8010, một client đồng bộ, bốn truy vấn cố định (main/recent/notable và outside với Portal), hai vòng làm nóng, 12 vòng đo, xen kẽ đúng thứ tự. Đo riêng tải catalog gồm aggregate tag và rank. Giữ toàn bộ mẫu.

| Ai, quyết định gì | Tiêu chí kiểm trên ứng dụng |
|---|---|
| Khách muốn biết có gì mới để chơi | Mục Steam 90 ngày cho biết ngày phát hành. Game cũ chỉ mang ngày thêm khi biết. Xem thêm nối tiếp đúng thứ tự và quay lại từ chi tiết giữ vị trí. |
| Người chọn từ Đáng chú ý | Thấy phần trăm, cỡ mẫu và ngày chốt đánh giá, mở chi tiết kiểm nguồn. Ngưỡng hiện có giữ nguyên. |
| Có game mẫu hoặc chỉ chọn tag | Mỗi thẻ ngoài gu có căn cứ quen thuộc và khác biệt. Ca thiếu metadata hoặc lọc hẹp được phép trả ít hoặc rỗng. |
| Khách muốn thử cơ chế mới | Đọc được một cơ chế cụ thể ở mỗi thẻ đã biên tập, không cần hồ sơ. Chi tiết có nguồn và ngày duyệt. |
| Người vận hành cần sửa catalog đang phục vụ | Preview từng App ID và trường; publish nguyên tử, thử lại, chống quan sát cũ/thiếu, rút riêng lô, đối chiếu ID và quan hệ cá nhân sau mọi thao tác. |

Phạm vi QA gồm VI/EN, mobile, bàn phím, lưu/ẩn, hai tài khoản, trang kế và về đúng thẻ, dữ liệu mới/cũ tới web. Đánh giá top 10 trước/sau theo từng hồ sơ; không điều chỉnh trọng số để tối ưu một ví dụ. Không có phỏng vấn trong đợt này.
