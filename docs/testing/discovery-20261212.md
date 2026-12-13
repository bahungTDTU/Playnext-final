# Kiểm chứng Playnext Discovery · 12/12/2026

Bản triển khai local trên React, FastAPI và PostgreSQL. Cuối lượt, trang [Dành cho bạn](http://127.0.0.1:8010/#recommendations) phục vụ catalog sản phẩm thật. [Khảo sát và tiêu chí đặt trước](../product/discovery-v1.md) · [Quy tắc chọn game](../product/discovery-rules.md) · [Vận hành và quay lui](../operations/discovery.md).

## Catalog trước và sau

| Chỉ tiêu | Trước | Sau |
|---|---:|---:|
| Steam App ID duy nhất | 2.685 | 2.691 |
| Có ít nhất một thể loại | 2.598 | 2.604 |
| Số nhãn thể loại | 20 | 20 |
| Thiếu tags | 1 | 1 |
| Có ngày phát hành trong DB web | 0 | 2.617 |
| Ngày phát hành gần nhất | DB chưa có trường này | 10/12/2026 |
| Có tỷ lệ và số lượng review cùng phạm vi | 0 | 4 |
| Ứng viên trước khi có hồ sơ | 2.235 trong Legacy M1 mặc định | 2.620 trong feed sản phẩm |
| Số game của lô mới xuất hiện trên web | 0 | 6 |

Đối chiếu lại chính các App ID trước nhập bằng snapshot UCSD cho thấy ngày muộn nhất tìm lại được là 25/12/2017, Atom Universe. Có 2.611 ngày trong archive đủ điều kiện và 6 ngày của lô Steam mới. Trong DB hiện còn 74 game thiếu ngày, 87 thiếu thể loại và 2.687 thiếu thống kê review so sánh được. Racing tăng 107 → 109, Sports 95 → 97. Một game có thể thuộc nhiều thể loại. Hai cột ứng viên dùng hai quy tắc khác nhau. Chênh lệch 385 còn gồm game cũ được đưa vào bằng metadata. [Baseline](discovery-evidence/baseline.json) · [Kết quả đo và nguồn của từng game](discovery-evidence/product.json).

**Nguồn → web.** Meltdown Crew, Steam App ID 4824220, ngày phát hành 10/12, kiểm và thêm ngày 12/12. Trước thao tác hồ sơ mẫu, tổng event của sáu game mới trong DB phục vụ là 0. API danh mục và chi tiết trả đúng Steam URL, ngày phát hành, ngày thêm. Chrome thấy cả sáu tựa khi sắp theo ngày, bốn tựa trong mục 90 ngày và hai tựa cũ mang nhãn Mới trên Playnext. Kiểm phản hồi lưu/ẩn dùng DB QA riêng. [Nguồn Steam](https://store.steampowered.com/app/4824220/Meltdown_Crew/) · [Danh sách sáu bản ghi đã duyệt](../../configs/discovery/steam-20261212.json).

**Tái lập.** Import đầu inserted=6, nhập lại unchanged=6, inserted=0. Bổ sung ngày lịch sử lần hai added_dates=0. Diễn tập rút lô trong transaction cho catalog 2.685 hàng, đối chiếu chính xác tập App ID, rollback phục hồi 2.691. Import chỉ thực hiện trên catalog sản phẩm. Các run và protocol nghiên cứu vẫn được tái hiện riêng ở Research.

## Chất lượng và độ phủ

Đo top 10 trên cùng hai đầu vào, khách trống và hồ sơ chỉ thích Portal (App ID 400). Baseline lấy từ artifact M1 trước khi thay đổi. Độ trùng gu là Jaccard tags ∪ thể loại với Portal, lấy trung bình trên thẻ. Độ đa dạng là trung bình khoảng cách Jaccard giữa tập thể loại của 45 cặp trong danh sách. Các số này mô tả metadata và phụ thuộc độ đầy đủ của nhãn.

| Danh sách | Trùng gu | Đa dạng | Thể loại khác nhau | Game mới trong top 10 |
|---|---:|---:|---:|---:|
| M1, khách | — | 0,7829 | 9 | 0 |
| Sản phẩm, khách | — | 0,8568 | 8 | 4 |
| M1, Portal | 0,4273 | 0,6730 | 6 | 0 |
| Phù hợp với tôi, Portal | 0,4789 | 0,6963 | 6 | 0 |
| Ngoài gu, Portal | 0,1672 | 0,7480 | 12 | 2 |

Độ phủ quan sát trên top 10 của **hai danh sách chính** là 20/2.235 (0,89%) trước và 20/2.620 (0,76%) sau. Thêm lối ngoài gu cho Portal, có 27 App ID khác nhau trên 2.620 ứng viên sản phẩm (1,03%). Mục ngoài gu có 257 ứng viên qua điều kiện ban đầu, rồi đa dạng hóa trước khi hiện. Các mẫu số rất nhỏ về số hồ sơ. Chưa đánh giá mức hài lòng hay mức “bất ngờ nhưng hữu ích” của người chơi thật. Điểm NDCG/Recall trong Research chỉ áp dụng cho run đã khóa.

## Nghiệm thu trên ứng dụng

| Tình huống | Kết quả quan sát |
|---|---|
| Khách và hồ sơ trống | Dành cho bạn mở ngay, có lý do ở thẻ. Mục ngoài gu hướng dẫn chọn gu khi thiếu tín hiệu. Không có bộ chọn model trên trang người chơi. |
| Sort, filter, ngôn ngữ, quay lại | Kiểm ngày thực, đồng ngày, top theo review, giữ Simulation và sort sau Browser Back và đổi VI/EN. Chrome mobile giữ locale sau reload. Bản nháp chọn Portal và ô tìm kiếm giữ nguyên khi đổi VI/EN trước lúc lưu. Khách chọn Portal từ thư viện thấy Portal 2 ngay trong Dành cho bạn. Unit test bao gồm 1 review tích cực, thiếu ngày, ngày biên và đồng điểm. |
| Hai mục của Portal | Fit bắt đầu bằng Portal 2. Ngoài gu bắt đầu bằng Meltdown Crew có chung Physics với Portal và thêm thể loại Simulation. Lưu rồi ẩn trên thẻ, API lần kế loại Meltdown Crew và wishlist vẫn còn game. |
| Tải, rỗng và lỗi | Giữ một response để nhìn thấy skeleton. Mô phỏng một HTTP 503, bấm Thử lại lấy dữ liệu thật. Kiểm mục ngoài gu trống khi chưa có hồ sơ. |
| Phân quyền và tái hiện | Tài khoản thường nhận 403 khi gọi lựa chọn model qua cả đường dẫn admin và đường dẫn cũ. Trên DB tạm, tài khoản được cấp admin chuyển sang F3/BPR, cả 10 vị trí trên UI khớp API của f3-20261023-b-seed42. |
| Hồi quy | Gate M2 đạt 196 test, pip check, Alembic check, build Vite và audit M1. i18n kiểm 368 lời gọi tĩnh. Một cảnh báo deprecation đang có trong Starlette TestClient. |

Chrome desktop 1440×960 và viewport mobile 390×844. Đã dùng Enter mở chi tiết và Browser Back để về đúng danh sách. Kiểm trên thiết bị cầm tay vật lý, screen reader và đánh giá với người chơi thật còn mở. Hai lần kiểm đầu giúp phát hiện lỗi dữ liệu fixture trùng family và locator đọc nhãn select. Trong lượt browser còn phát hiện đường dẫn ảnh Steam mới cần revision, đã sửa và kiểm ba ảnh đầu tải được. Browser smoke dùng trong CI cũng đã chạy đạt trên PostgreSQL local với bốn App ID fixture, gồm đăng ký, onboarding, wishlist, đổi tài khoản và response muộn. [Biên nhận smoke local](discovery-evidence/ci-local.json). Các log từng lần ở `output/discovery-20261212`.

[Ảnh ban đầu](discovery-evidence/before.png) · [Desktop EN](discovery-evidence/desktop.png) · [Chi tiết](discovery-evidence/detail.png) · [Mobile VI](discovery-evidence/mobile.png) · [Biên nhận Chrome](discovery-evidence/browser.json) · [Biên nhận Research](discovery-evidence/research.json) · [Gate M2 local](../../output/discovery-20261212/gate-final.json).

## Demo khoảng hai phút

1. Mở **Dành cho bạn**, chọn **Sắp xếp theo → Được đánh giá cao**. Đọc tỷ lệ tích cực và số lượt ngay trên thẻ. Chọn **Simulation** để thấy bộ lọc thu hẹp phạm vi. Bỏ bộ lọc trước bước sau.
2. Mở mục **Mới phát hành**, chọn **Meltdown Crew**. Đối chiếu ngày phát hành 10/12/2026 với ngày thêm 12/12/2026, rồi quay lại bằng nút Back. Ví dụ này thuộc cửa sổ 90 ngày tính tại thời điểm bàn giao.
3. Trong **Gu của bạn**, tìm đúng **Portal**, chọn và lưu. So sánh **Portal 2** ở **Phù hợp với tôi** với **Meltdown Crew** ở **Khám phá ngoài gu**. Cả hai phía của cầu nối có tag Physics. Game mới đưa người chơi sang Simulation. Lưu, ẩn, rồi mở lại ngoài gu và wishlist để đối chiếu hai tác dụng.
