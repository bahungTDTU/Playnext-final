# Vận hành danh mục khám phá

## Cập nhật catalog đang chạy · 13/12/2026

Từ thư mục `cuoi-ki`, mở Docker Desktop và khởi động DB. Trên DB đã seed theo README, chạy lần lượt:

```powershell
docker compose up -d --wait db
.venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
.venv/Scripts/python.exe -m scripts.import_discovery configs/discovery/steam-20261212.json
.venv/Scripts/python.exe -m scripts.import_release_dates
.venv/Scripts/python.exe -m scripts.import_discovery configs/discovery/storebrowse-20261212.json --preview
.venv/Scripts/python.exe -m scripts.import_discovery configs/discovery/storebrowse-20261212.json
```

Lần xuất bản thực tế thêm 50 và cập nhật 101. Nhập lại cùng phiên bản phải trả `unchanged=151`. Nếu bản ghi đã có, Playnext tìm theo Steam App ID và cập nhật tại chỗ. UI nhận dữ liệu khi mở lại chi tiết hoặc lấy feed tiếp theo. Đọc [preview ban đầu](../testing/catalog-refresh/preview.json) và [kết quả nhập](../testing/catalog-refresh/import.json) khi cần đối chiếu trạng thái trước.

### Chuẩn bị và duyệt lô mới

Dùng snapshot đã lưu để tái lập lô đã xuất bản. Khi cần thu thập mới, đặt tên phiên bản mới, thư mục staging riêng và đường dẫn manifest chưa tồn tại. Ví dụ thu thập một game từ API chính thức của Steam (các đường dẫn phải còn trống ở lần chạy đầu):

```powershell
.venv/Scripts/python.exe -m scripts.capture_discovery_batch output/catalog-refresh/demo-dying-light docs/testing/catalog-refresh/operator-demo.json --version operator-20261213-dying-light --ids 239140
```

Để lập lô hỗn hợp, bỏ `--ids` và dùng `--new 50 --existing 100`. Đối chiếu biên nhận `capture.json` với mục tiêu. Khi gián đoạn, dùng lại đúng tham số và staging để tiếp tục từ các phản hồi đã lưu. Khi có manifest hoàn chỉnh, chuyển sang preview. Muốn lấy quan sát mới hơn, dùng staging và version mới.

- **Duyệt từng hàng.** `--preview` hiển thị App ID, URL, thời điểm quan sát, phạm vi review, thay đổi từng trường, provenance trước/sau, trường bị thay thế bởi quan sát mới hơn, và dữ liệu còn thiếu. Thêm `--report <đường-dẫn-json-mới>` để lưu và đối chiếu. `excluded` ghi lý do loại hàng không phải game gốc. `invalid` chặn xuất bản toàn lô. Nếu đã publish mà muốn chỉnh dữ liệu, tạo lô mới.
- **Thứ tự và phạm vi.** App ID là khóa đối chiếu. Mỗi trường nhận quan sát hợp lệ mới nhất theo thời điểm UTC, cùng thời điểm thì dùng thứ tự version. Review gồm cặp phần trăm và cỡ mẫu cùng phạm vi `steam-store-all-time-all-languages-filtered`. Dữ liệu thiếu giữ giá trị hiện hành. Thuật lại provenance theo trường khi nhiều lô cung cấp thông tin cho cùng game.
- **Rút nhầm nguồn.** Chạy `--preview --withdraw` với đúng manifest, đối chiếu các dòng `withdrawn` và `updated`, sau đó chạy `--withdraw`. Game cũ trở về dữ liệu nền hoặc dữ liệu của các lô còn hiệu lực. Game mới chỉ mất khỏi danh mục khi mọi lô cung cấp nó đã rút. Các quan hệ với Game ID được giữ. Để kích hoạt lại, chạy importer với cùng manifest. Quan sát mới hơn từ lô khác vẫn có hiệu lực. [Bằng chứng rút lô](../testing/catalog-refresh/rollback.json)

### Demo cập nhật một game cũ

Mở [Thư viện](http://127.0.0.1:8010/#discover), tìm *Dying Light*. Chạy preview và kiểm App ID 239140, Game ID 555, hành động `updated`. Dùng lô một game đã duyệt sẵn trong repo:

```powershell
.venv/Scripts/python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json --preview
.venv/Scripts/python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json
```

Tải lại web, tìm và mở lại *Dying Light*. Snapshot ngày 13/12/2026 hiển thị **95% trên 378.764 review**. Sau khi trình diễn, chạy lệnh bên dưới và mở lại chi tiết. Trên bản bàn giao, thao tác này khôi phục game về trạng thái chưa có review đủ phạm vi. [Ảnh trước](../testing/catalog-refresh/dying-light-before.png) · [Ảnh sau](../testing/catalog-refresh/dying-light-after.png) · [Sau khi rút](../testing/catalog-refresh/dying-light-restored.png)

```powershell
.venv/Scripts/python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json --withdraw
```

### Kiểm lại bằng công cụ của đợt này

```powershell
node scripts/check_i18n.cjs
npm.cmd --prefix frontend run build
.venv/Scripts/python.exe -m scripts.check_m2 --output output/catalog-refresh-next/gate.json
.venv/Scripts/python.exe -m scripts.audit_discovery_v2 output/catalog-refresh-next/audit.json
.venv/Scripts/python.exe -m scripts.check_catalog_refresh output/catalog-refresh-next/chrome
```

Chọn đường dẫn evidence mới cho mỗi lần chạy. Audit dùng web 8010 và cùng DATABASE_URL. Chrome dựng DB PostgreSQL QA riêng, migrate đến head, mở web 8011, kiểm trước/sau trong khi API đang chạy. Fixture so với cửa sổ Steam tại thời điểm nghiệm thu tháng 12/2026. Khi thời gian dịch chuyển, phải đối chiếu lại các kỳ vọng phụ thuộc ngày. [Báo cáo và số liệu gốc](../testing/catalog-refresh-20261213.md)


Chạy từ thư mục cuối kì trong PowerShell. Catalog sản phẩm ở PostgreSQL. M1 và F3 trong Research dùng con trỏ và artifact riêng. Tài khoản có role admin mới chọn được model/context nghiên cứu. Quyền của tài khoản thường vẫn đủ để quản lý gu, lưu và ẩn.

## Lô đầu ngày 12/12/2026 · tài liệu đối chiếu

```powershell
docker compose up -d --wait db
.venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
.venv/Scripts/python.exe -m scripts.import_discovery configs/discovery/steam-20261212.json
.venv/Scripts/python.exe -m scripts.import_release_dates
npm.cmd --prefix frontend run build
.venv/Scripts/python.exe -m scripts.serve_local --port 8010
```

Từ DB trống, chạy launcher chuẩn trong README để seed catalog nghiên cứu trước khi gắn ngày lịch sử. Sau đó có thể nhập lô và bổ sung ngày ngay khi web đang chạy. Trang người chơi mở tại [Dành cho bạn](http://127.0.0.1:8010/#recommendations). API `/api/discovery` và danh sách game đọc dữ liệu vừa commit trên lần gọi tiếp theo.

## Thu thập Appdetails theo quy trình lô đầu

1. Chọn App ID từ trang game gốc của Steam. Kiểm trang mua/chơi riêng, ngày Steam đã phát hành và loại sản phẩm. Loại demo, nhạc, DLC, gói và trang sắp phát hành. Một game ít review vẫn có thể vào danh mục khi có metadata.
2. Lệnh dưới minh họa cách lấy hai ID của lô mẫu. Thay bằng ID mới và dùng thư mục staging riêng cho mỗi lô. Mỗi bản ghi hoàn chỉnh có một tệp. Tên `.partial` thể hiện lần ghi chưa xong. Mã 429 in thời gian phải chờ theo Retry-After. Với timeout hoặc 5xx, chạy lại sau khi nguồn hoạt động. Tệp hoàn chỉnh được bỏ qua. Dừng thu thập nếu nguồn yêu cầu giới hạn truy cập.
3. Đối chiếu từng trang nguồn. Appdetails có thể thiếu tag lối chơi, ngày chuẩn hoặc tổng review. Có thể tạo bản ghi bằng tay từ trang Steam công khai theo mẫu manifest. Dùng tỷ lệ Steam công bố và số lượt **All Reviews, mọi ngôn ngữ, toàn thời gian** cùng một lần quan sát. Để cả hai trường review là null khi trang chỉ cho số theo ngôn ngữ hoặc kỳ khác. Ghi URL và thời điểm UTC. Không tính ngược số lượt tích cực từ phần trăm đã làm tròn. Chỉ giữ sự kiện và metadata cần thiết, bỏ nội dung review.
4. Tạo manifest JSON có `version` mới và mảng `records` các hàng đã duyệt, theo [lô mẫu](../../configs/discovery/steam-20261212.json). Bỏ các tệp có trường `excluded`. Với nhãn franchise hoặc cơ chế chơi, lưu giá trị có căn cứ từ trang nguồn. Chọn phiên bản theo ngày và lần nhập.
5. Với manifest của lô đầu, dùng importer hiện hành như hướng dẫn phía trên. Kiểm số hàng thực nhập, số hàng cập nhật, danh sách loại và replay trước khi xem trang chi tiết.

```powershell
.venv/Scripts/python.exe -m scripts.capture_steam_games tmp/steam-staging-01 4824220 5575420
.venv/Scripts/python.exe -m scripts.import_discovery configs/discovery/steam-20261212.json
```

Trong lần bàn giao này kết nối Appdetails trực tiếp từ máy hết thời gian chờ. Sáu bản ghi được duyệt từ các trang Steam công khai có URL riêng. Importer không phụ thuộc mạng. App ảnh tải qua CDN và cache tách khỏi xếp hạng. Các header có đường dẫn theo revision cần được đối chiếu với ảnh trên trang store khi Steam đổi đường dẫn.

## Quay lui

Rút đúng lô, rồi kiểm `/api/games` và lấy lại feed. Game đã có liên kết trong wishlist hoặc hồ sơ giữ ID để người chơi vẫn mở lại được chi tiết. Cho hiện lại lô bằng cách chạy importer với chính manifest cũ, bỏ `--withdraw`. Ngày thêm lần đầu vẫn giữ nguyên. Lệnh thứ hai dưới đây chỉ cần khi muốn trả cả metadata lịch sử về trạng thái trước bổ sung.

```powershell
.venv/Scripts/python.exe -m scripts.import_discovery configs/discovery/steam-20261212.json --withdraw
.venv/Scripts/python.exe -m scripts.import_release_dates --withdraw
```

Lô lịch sử chỉ đối chiếu Steam App ID với file raw đúng SHA-256 trong `configs/m1-data.json`, ngày ISO hợp lệ và duy nhất cho ID. Original archive và catalog nghiên cứu giữ ở phiên bản cũ. [Nguồn UCSD và checksum](../research/data-card.md).

## Kiểm lại

```powershell
node scripts/check_i18n.cjs
.venv/Scripts/python.exe -m scripts.check_m2 --output output/discovery-recheck/gate.json
.venv/Scripts/python.exe -m scripts.check_discovery_browser output/discovery-recheck/chrome
.venv/Scripts/python.exe -m scripts.measure_discovery output/discovery-20261212/baseline.json output/discovery-recheck/metrics.json
```

Chọn đường dẫn output mới cho từng lần. Browser runner dùng Docker PostgreSQL tạm, Chrome, Playwright CLI và port 8011. Bộ kiểm UI tháng 12 dùng lô đã duyệt và hồ sơ Portal. Khi cửa sổ 90 ngày thay đổi, đối chiếu lại mục mới phát hành với ngày chạy. Script đo dùng API thật trên 8010, cùng DB cấu hình, diễn tập rút lô trong transaction rồi rollback.
