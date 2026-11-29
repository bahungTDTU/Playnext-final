# Môi trường đã kiểm tra — 2026-09-12

- Windows 11 Home Single Language, build được Python báo 26200.
- CPU Intel Core i7-11800H @ 2.30GHz; RAM OS visible 16.555.320 KiB (~15,79 GiB).
- D: trống khoảng 100.170.887.168 bytes lúc bắt đầu, đủ hai file tải nhỏ; không dùng GPU.
- `python --version`: 3.11.9 (WindowsApps); `py -3.11` thực tế chạy Python 3.11.5 tại `C:\Users\LENOVO\AppData\Local\Programs\Python\Python311\python.exe`. Manifest ghi runtime thật; dùng nhất quán launcher này để tái lập.
- Node 22.14.0, npm 11.1.0, Git 2.49.0.windows.1. Chưa cài dependency frontend/backend/ML, chưa kiểm tra tương thích package web (M1/M2).
- Docker CLI 28.5.1 nhưng `docker info` lỗi pipe `dockerDesktopLinuxEngine` không tồn tại; chưa chạy engine. `psql` không trong PATH. Không khẳng định PostgreSQL đã cài hoặc dùng được.
- `git status --short`: không phải Git repository. Root ban đầu chỉ có hai Markdown người dùng; không tìm thấy AGENTS.md tại thư mục dự án hoặc D:\.

Sự cố truy cập đã xử lý: Python urllib chứng chỉ chain error; không tắt TLS. Invoke-WebRequest chưa hoàn tất nên hủy; giữ file dở tại data/raw/aborted-review-download.part. curl GET reviews timeout 90 giây sau 3.976.941 bytes; resume hoàn tất đủ 6.935.922 bytes. Metadata đủ 2.740.516 bytes. Gzip được đọc đến EOF thành công; SHA-256 đã pin. Downloader mới chạy lại trên file có sẵn và xác minh hash thành công; nhánh tải mới dựa trên chính curl/resume đã dùng nhưng chưa thử fresh-download lại bằng wrapper.
