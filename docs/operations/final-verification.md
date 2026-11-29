# Kiểm chứng bản cuối kì

## Chạy ứng dụng local

Từ `cuoi-ki` với Docker Desktop đang chạy và `.venv` đã cài, dùng `powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1`. Lệnh migrate, build UI rồi seed baseline và các bundle M4, Semantic, F4 đang bật. Course Lab tự kiểm artifact lúc nạp. Bootstrap đọc con trỏ serving và giữ nguyên cấu hình kích hoạt. Chọn `-LocalPostgres` để dùng PostgreSQL đã chuẩn bị, hoặc `-Port 8011` để đổi cổng web và thêm origin loopback tương ứng cho tiến trình.

Mở trang web và kiểm `/api/ready?context=legacy`, `/api/ready?context=f3`. Lượt 10/11 trên PostgreSQL trống kiểm cả 44 ca đề xuất ở Bộ Mở rộng, Research và Course Lab, 9 bước Chrome ở viewport 390 px và hash hàng qua lần bootstrap thứ hai. Lượt kiểm lệnh Compose thường dùng tạo project và volume riêng, xác nhận web cùng hai readiness probe rồi dọn project tạm. [Biên bản launcher](../../output/final/local-20261110-01/verification.json) · [Biên bản Compose](../../output/final/local-20261110-01/compose-verification.json) · [Cẩm nang kiến trúc](../PLAYNEXT_KIEN_THUC_VA_KIEN_TRUC.md)

## Gate local và diễn tập phục hồi

Các lệnh chạy từ `cuoi-ki`. Cần Python 3.11, Node 22, Chrome, Docker chạy được và các artifact đã audit ở workspace này. Gói bàn giao có thể tái tạo các đầu vào theo runbook khi chốt đóng gói. Môi trường dùng cho lượt kiểm sạch ngày 09/11 có venv/npm mới, source và đầu vào đã khóa được sao chép từ workspace, PostgreSQL mới và không có `.env` của workspace chính.

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r backend/requirements.lock
npm.cmd ci --prefix frontend
.venv/Scripts/python.exe -m scripts.check_f6 --output output/final/f6/NEW-DRILL
.venv/Scripts/python.exe -m scripts.check_final_browser --output output/final/f6/NEW-BROWSER
```

`check_f6` tạo container PostgreSQL tạm tên riêng, bind cổng ngẫu nhiên trên loopback và dùng filesystem tạm. Nó chạy migration, `check_m2` và i18n, seed từ artifact thật, tạo tài khoản thử, dump rồi restore vào database thứ hai. Nó đối chiếu từng dòng bằng hash và kiểm lại đăng nhập, sở thích, gợi ý, readiness và rollback. File dump chỉ tồn tại trong container tạm. Biên bản giữ số hàng và trạng thái kiểm tra.

`check_final_browser` dùng container riêng và API tạm trên 8000. Hãy bảo đảm cổng này còn trống. Trước đó cần frontend build, ví dụ `npm.cmd run --prefix frontend build`. Browser smoke kiểm đăng ký, onboarding, wishlist sau reload và dữ liệu tách biệt qua hai tài khoản. CI dùng dữ liệu tổng hợp nhỏ và PostgreSQL thật để kiểm cùng luồng mà không cần tài sản nghiên cứu. Gate local chạy các test integration sử dụng đầy đủ artifact thật.

## Đo lại LCP

```powershell
.venv/Scripts/python.exe -m scripts.check_final_browser --lcp --output output/final/f5/NEW-LCP
```

Cần cổng 8002 trống. Chạy Chrome ở foreground và giữ cửa sổ Playnext ở trước đến khi hết bốn batch. Bộ chạy giữ giao thức 20 lượt và đối chiếu hash các script đã khóa ngày 31/10. Cần ít nhất 2 GiB RAM trống trước khi bắt đầu và 1,25 GiB trong lúc đo. Kết quả lưu từng batch, trace, mẫu RAM và trạng thái foreground. Bản dùng SVG cục bộ vẫn clear HTTP cache theo mỗi lượt. Nhãn cache backend chỉ dùng để truy vết lịch protocol, vì khung nổi bật không còn gọi endpoint artwork.

## Readiness và cấu hình phục vụ

- `/api/health` phục vụ các probe baseline hiện có. `/api/ready?context=legacy` và `/api/ready?context=f3` kiểm DB và trạng thái nạp từng bộ model. Probe trả 503 khi context chưa sẵn sàng.
- Log request chứa ID, route template, mã phản hồi và thời gian đến khi tạo phản hồi. Log gợi ý thêm context, model và thông tin version có sẵn. Cấu hình local tắt access log mặc định để tránh ghi query string.
- Local mặc định dùng loopback và tắt proxy headers. Triển khai HTTPS cần `COOKIE_SECURE=true`, origin HTTPS phù hợp và chỉ khai báo proxy được tin cậy. Login throttle của ứng dụng dùng bộ nhớ một tiến trình.
- Bật/tắt bundle và rollback con trỏ theo [runbook F4](f4-serving.md). Kiểm readiness sau mỗi lần khởi động.
