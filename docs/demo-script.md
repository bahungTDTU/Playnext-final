# Demo M2 — dữ liệu → model → API → UI

Chuẩn bị theo README, chạy `scripts/start_local.ps1`, mở http://127.0.0.1:8000. Kiểm `/api/health` trả `ok`, `model_loaded: true`. Catalog bàn giao có 2.235 game; run M1 `20260915T050327853533Z-seed42`.

1. Đăng ký email thử mới. Lưu onboarding chưa chọn game/tag: nhận Popular với thông báo 0 lịch sử. Đây là tài khoản app, không phải user historical được nhập từ dataset.
2. Vào Gu của bạn, chọn 1 game, lưu và xem lý do gợi ý. Tăng lên 3 rồi 5 game. Game trong support bị loại khỏi danh sách; lý do gắn tags/genres thực tế, không là xác suất thích.
3. Lưu một game vào wishlist; ẩn một game khác. Tải lại, mở Đã lưu, kiểm game còn lưu; về gợi ý, game ẩn không xuất hiện. Đăng xuất/đăng nhập lại kiểm sở thích còn nguyên. Like thêm game vào hồ sơ; wishlist không tự thêm support.
4. Mở chi tiết game và game liên quan; tìm tên không tồn tại để xem trạng thái rỗng. Thu nhỏ viewport để kiểm giao diện mobile.
5. Cấp role admin bằng `python -m backend.admin <email>` trong venv, đăng nhập lại. Mở Nghiên cứu: dữ liệu lấy từ DB đã seed từ metrics thật. Đối chiếu run ID và các điểm trong `docs/research/results.md`; user thường bị API từ chối 403.
6. Giới thiệu pipeline M1, manifest/checksum và protocol. Ba baseline dùng cùng candidate/query, đánh giá riêng 1/3/5; Most Popular đang tốt hơn hai baseline cá nhân hóa trên common cohort. Không kết luận mô hình online content tốt hơn, không gọi cắt lịch sử là bằng chứng về user ít hoạt động thực tế.

Kết thúc bằng `scripts.check_m2` và báo cáo kiểm chứng. M2 chưa phải bản nghiên cứu cuối kì; benchmark máy mục tiêu và đóng gói bàn giao giữa kì thuộc M3.
