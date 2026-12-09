# Khôi phục website Playnext local · 30/11/2026

Playnext chạy tại http://127.0.0.1:8000/ với giao diện build từ source và Bộ Gốc M1 mới tái tạo. PostgreSQL 17.5 chạy trên loopback cổng 55432 với volume Playnext mới. Docker không có volume Playnext cũ khi bắt đầu lượt khôi phục. Tài khoản và dữ liệu người dùng cũ cần bản sao lưu để phục hồi.

## Các bước đã chạy

- Cài `backend/requirements.lock` trong `.venv` dùng Python 3.13 có sẵn trên máy. `pip check` đạt.
- `scripts/download_data.ps1` tải hai tệp Steam và đối chiếu SHA-256 với pin của dự án. `python -m ml.run` tạo run mới `20261130T071628644187Z-seed42` theo cấu hình M1 hiện hành. `python -m scripts.verify_m1 20261130T071628644187Z-seed42 --record` đạt 3.138 ca, 9.414 dự đoán và 36 dòng tổng hợp.
- `docker compose up -d --wait db` báo healthy. Alembic nâng đến head. `npm.cmd run --prefix frontend build` đạt. Đặt `MODEL_RUN_ID` trong `.env` local thành run mới và chạy `python -m scripts.serve_local --port 8000`.

## Kiểm chứng HTTP

Trang chủ trả 200, `/api/health` báo model đã nạp và `/api/ready?context=legacy` trả 200. API danh mục có 2.235 game. Kiểm qua HTTP hoàn tất đăng ký, đăng nhập, lưu một game yêu thích, nhận 10 gợi ý và đăng xuất. Tài khoản kiểm thử đã được xóa và số tài khoản trước, sau đều bằng 0. Website được mở trên trình duyệt mặc định.

`/api/ready?context=f3` trả 503 vì thiếu bundle và con trỏ local. Các tùy chọn M4, Semantic và Course cũng cần artifact đã kiểm tương ứng. Để khôi phục các tính năng này hoặc tài khoản cũ, cần bản sao lưu Playnext chứa các đầu vào tương ứng. PostgreSQL và API được giữ chạy để sử dụng website.

[Biên bản HTTP](../../output/runtime/20261130-restore/acceptance.json) · [Kiểm mô hình M1](../../experiments/m1/20261130T071628644187Z-seed42/verification.json)
