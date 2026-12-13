# Discovery · nghiệm thu cập nhật danh mục ngày 13/12/2026

## Đa dạng thể loại khi lọc Sports · 13/12/2026

Với hồ sơ thích *Portal* và chỉ lọc Sports, **độ đa dạng top 10 ngoài gu tăng từ 0,553 lên 0,577**, vẫn có **0 game trùng với top 10 Phù hợp với tôi**. Có 19 ứng viên trước và sau trên cùng revision catalog 1446 (2.741 game). Cả 10 thẻ có lời giải thích khớp metadata, thuộc 10 franchise nhận diện khác nhau và thẻ đã ẩn bị loại khi lấy lại feed.

| Hồ sơ QA | Số thẻ ngoài gu trước → sau | Game trùng hai top 10 | Đa dạng ngoài gu trước → sau |
|---|---:|---:|---:|
| guest | 0 → 0 | 0 → 0 | – → – |
| tag-physics | 10 → 10 | 0 → 0 | 0,796 → 0,796 |
| tag-strategy | 10 → 10 | 0 → 0 | 0,787 → 0,787 |
| portal | 10 → 10 | 0 → 0 | 0,668 → 0,668 |
| sparse-racing | 10 → 10 | 0 → 0 | 0,675 → 0,675 |
| mixed-three | 10 → 10 | 0 → 0 | 0,756 → 0,756 |
| mixed-five | 10 → 10 | 0 → 0 | 0,656 → 0,656 |
| strict-sports | 10 → 10 | 0 → 0 | 0,553 → 0,577 |

Độ đa dạng là khoảng cách Jaccard trung bình của 45 cặp game trong top 10, dùng toàn bộ tập thể loại như ở lần nghiệm thu trước. Tất cả danh sách Phù hợp với tôi và bảy danh sách ngoài gu ngoài ca Sports giữ nguyên từng App ID và thứ tự. Các phép kiểm dùng [tám hồ sơ đã khóa](../../configs/discovery/qa-profiles-v2.json), [kết quả trước](sports-diversity/before.json) và [kết quả sau](sports-diversity/after.json).

**Điều người chơi nhìn thấy.** *Pool Nation* và *Golf With Your Friends* vào top 10. *Urban Trial Freestyle* chuyển xuống vị trí 11 và *art of rally* ra khỏi top 10. Khi chỉ xét các tổ hợp thể loại thực sự khác nhau sau khi bỏ Indie, Early Access và Free to Play, số tổ hợp tăng từ 8 lên 10 và khoảng cách trung bình tăng từ 0,555 lên 0,604. Với tập thể loại nguyên nguồn, số tổ hợp tăng từ 9 lên 10. Chrome xác nhận cả 12 thẻ đầu đều khác trang đầu Phù hợp với tôi, mở được chi tiết *Pool Nation* và **Xem thêm** trả đủ 19 game đúng thứ tự API. [Từng game trước](sports-diversity/before-lineup.json) · [Từng game sau](sports-diversity/after-lineup.json) · [Kết quả Chrome](sports-diversity/browser.json) · [Ảnh Sports](sports-diversity/sports.png)

**Quy tắc chọn.** Khi người chơi lọc theo một thể loại, các game đã đủ điều kiện ngoài gu tiếp tục được ưu tiên theo việc chúng có xuất hiện trên trang Phù hợp đầu hay chưa. Trong cùng mức ưu tiên, chọn tổ hợp thể loại đã xuất hiện ít lần nhất. Nếu bằng nhau, kết hợp điểm ngoài gu hiện có với độ giống Jaccard trung bình so với những game đã chọn. Quy tắc áp dụng chung cho bộ lọc thể loại, không phụ thuộc tên game hay App ID. Mức 0,577 vẫn thấp hơn 0,594 của bản cũ từng trùng ba game; đánh giá của người chơi thật vẫn chưa đo.

| Latency HTTP local | p50 trước → sau | p95 trước → sau |
|---|---:|---:|
| Bốn truy vấn tham chiếu, 48 request | 27,23 → 26,91 ms | **49,80 → 45,80 ms** |
| Riêng ngoài gu Portal lọc Sports, 50 request | 8,59 → 8,40 ms | **9,63 → 10,17 ms** |

Đo trên cùng máy, API loopback cổng 8010, một client tuần tự và cache ấm. Nhóm tham chiếu dùng main, recent, notable và ngoài gu Portal như các lần trước. Sports được đo riêng ngay sau đó với `shelf=outside&genre=Sports&limit=10&guest_like=1800`, hai request làm nóng rồi 50 request lấy mẫu. p95 dùng hạng gần trên. Chênh lệch trên mô tả hai lần đo local. Tái lập bằng `.venv/Scripts/python.exe -m scripts.audit_discovery_v2 output/sports-recheck.json --filtered-timing` với đường dẫn mới.

Gate local đạt 207 test, 1 cảnh báo, migration, build và audit M1. Test hồi quy kiểm cả trường hợp cùng tổ hợp nhưng khác nhãn Indie, trang kế và thao tác ẩn. [Gate](sports-diversity/gate.json) · [Kiểm thử](../../tests/test_discovery.py)


## Cập nhật ngoài gu sau nghiệm thu catalog · 13/12/2026

Cùng 2.741 game, 147 snapshot review và tám hồ sơ QA đã khóa, đo lại hai bản trên cùng máy. Các top 10 **Phù hợp với tôi** giữ nguyên từng App ID và thứ tự cho cả tám hồ sơ. Đoạn dưới ghi kết quả của lần chỉnh ngoài gu. Các bảng ở phần tiếp theo lưu phép đo lúc nhập lô Steam.

| Hồ sơ | Thẻ ngoài gu trước → sau | Game trùng với top 10 phù hợp | Đa dạng thể loại ngoài gu¹ | Thẻ có căn cứ sau |
|---|---:|---:|---:|---:|
| guest | 0 → 0 | 0 → 0 | – → – | – |
| tag-physics | 10 → 10 | 0 → 0 | 0,796 → 0,796 | 10/10 |
| tag-strategy | 10 → 10 | 0 → 0 | 0,787 → 0,787 | 10/10 |
| portal | 10 → 10 | 0 → 0 | 0,668 → 0,668 | 10/10 |
| sparse-racing | 0 → 10 | 0 → 0 | – → 0,675 | 10/10 |
| mixed-three | 10 → 10 | 0 → 0 | 0,756 → 0,756 | 10/10 |
| mixed-five | 10 → 10 | 0 → 0 | 0,656 → 0,656 | 10/10 |
| strict-sports | 10 → 10 | 3 → 0 | 0,594 → 0,553 | 10/10 |

¹ Trung bình khoảng cách Jaccard giữa tập thể loại của từng cặp thẻ. Dấu – là mục rỗng. Cả bảy hồ sơ có gu đều nhận 10/10 lời giải thích kiểm được, không lặp franchise nhận diện được và loại được game đầu sau khi ẩn. Khách trống vẫn có thể dùng mục Lối chơi độc đáo. Với sáu hồ sơ ngoài hai ca mục tiêu, từng top 10 ngoài gu giữ nguyên cả thứ tự. [Baseline đo lại](outside-refinement/before.json) · [Kết quả cuối và từng thẻ](outside-refinement/after-release.json)

**Racing ít metadata.** *Sprint Cars Road to Knoxville* chỉ có thể loại và tag lịch sử Racing. Với một game mẫu có đúng một đặc điểm thuộc nhóm thể loại được hỗ trợ, Playnext có thể dùng thể loại đó nếu hai game đều có nó trong trường thể loại. Ứng viên vẫn phải có thể loại khác ngoài hồ sơ, đáp ứng giới hạn tương đồng và quy tắc franchise. Ví dụ *Code Velocity* có Racing và Action. Chrome hiện “Cùng thể loại Racing (Sprint Cars Road to Knoxville) · Thử thể loại khác Action”. Đã đối chiếu cả 10 thẻ với DB và kiểm cách diễn đạt VI/EN trên mobile. [Metadata của từng thẻ](outside-refinement/racing-evidence.json) · [Ảnh Chrome](outside-refinement/racing-mobile.png)

**Lọc Sports với Portal.** Trước sửa, cả hai top 10 cùng có *Deer Hunting - The Season 2*, *Rally Panic with the BRO!* và *Next Car Game: Wreckfest*. Bản mới ưu tiên game đủ điều kiện chưa xuất hiện trong 12 vị trí đầu của mục Phù hợp với tôi, dưới cùng hồ sơ, bộ lọc và danh sách ẩn. Nếu ít lựa chọn, game trùng vẫn được dùng. Trang kế giữ thứ tự ổn định. Chrome ghi nhận 12/12 thẻ trang đầu ngoài gu khác trang đầu phù hợp. Xem thêm đưa tổng lên 19 thẻ. Chỉ số đa dạng trong top 10 Sports giảm từ 0,594 xuống 0,553. Chưa đo sở thích của người chơi thật đối với sự đánh đổi này. [Hai danh sách trên Chrome](outside-refinement/browser.json)

**Hiệu năng và kiểm thử.** Cùng bốn truy vấn HTTP ở phần đo bên dưới, hai vòng làm nóng và 48 request đo. p50 đi từ 27,09 đến 25,59 ms và p95 từ 39,23 đến 41,09 ms. Bản thử đầu quét lại mọi ứng viên ở từng lượt chọn có p95 60,98 ms. Bản cuối chỉ so đầu các nhóm có cùng mức điều chỉnh, trả cùng kết quả cho cả tám hồ sơ. Gate đạt **206 test, 1 cảnh báo** cùng migration, build và audit M1. Kiểm i18n đạt 381 lời gọi. [Bản thử đầu](outside-refinement/after.json) · [Gate cuối](outside-refinement/gate.json) · [Audit M1](outside-refinement/gate-m1-audit.json)

**Tái đo.** Dùng web local cổng 8010 và PostgreSQL theo hướng dẫn vận hành, chạy `.venv/Scripts/python.exe -m scripts.audit_discovery_v2 output/outside-recheck.json` từ thư mục cuối kì, dùng tên tệp mới cho mỗi lần. Hồ sơ đầu vào nằm ở [qa-profiles-v2.json](../../configs/discovery/qa-profiles-v2.json). Hai bài hồi quy trong [test_discovery.py](../../tests/test_discovery.py) kiểm lời giải thích thể loại, trường hợp thiếu căn cứ, danh sách ẩn, phân trang và trường hợp phải dùng lại game phù hợp.

## Nghiệm thu lô cập nhật catalog trước khi chỉnh ngoài gu


Lô `storebrowse-20261212` đã xuất bản trên PostgreSQL local. Các con số dưới đây đo trên bản đang phục vụ, trước và sau lần nhập ngày 12/12. Kiểm lại API ngày 13/12 sau khi khởi động lại cho cùng số ứng viên ở các mục khách. [Tiêu chí BA trước triển khai](../product/catalog-refresh.md) · [Hồ sơ QA đã khóa](../../configs/discovery/qa-profiles-v2.json) · [Kiểm sau khởi động](catalog-refresh/restart.json)

| Chỉ tiêu | Trước · 19:12, 12/12 (giờ VN) | Sau · 19:20, 12/12 |
|---|---:|---:|
| Tổng game đang hiện | 2.691 | 2.741 |
| Game mới thực nhập | 6 ở lô đầu | thêm 50/50 ở lô này |
| Game cũ nhận review | 4 game có review trong cả catalog | thêm 100/100 game lịch sử lần đầu có review cùng phạm vi, làm mới thêm 1 game đã có review |
| Độ phủ review | 4/2.691 (0,15%) | 147/2.741 (5,36%) |
| Ứng viên chính của khách | 2.620 | 2.670 |
| Mới phát hành trên Steam / Đáng chú ý | 4 / 4 | 54 / 106 |
| Lối chơi độc đáo / Ngoài gu của khách trống | chưa có mục / 0 | 4 / 0 |
| Hồ sơ có gu nhận đủ 10 thẻ ngoài gu | 5/7 | 6/7 |
| p50 / p95 HTTP (ms) | 91,83 / 145,60 | 25,94 / 38,11 |

**Dữ liệu và đường đi tới người chơi.** Migration trước là `aa12dc260001`, sau là `bc12dc260002`. Baseline đã có dữ liệu lịch sử, ngày UCSD và lô `steam-20261212`. Đợt này truy vấn Steam cho game đã phát hành, xen kẽ Indie, Sports, Racing và danh sách chung. Đối chiếu 180 App ID, giữ 151 hàng, loại 3 ID không khả dụng hoặc không phải game gốc đã phát hành. 26 hàng còn lại nằm ngoài tiêu chí hoặc hạn mức chọn. Trong 50 game mới có 39 Indie, 14 Sports và 14 Racing (một game có thể thuộc nhiều nhóm). 43/50 có review đủ căn cứ. Tổng 147 gồm 4 cũ, 100 lần đầu được bổ sung và 43 game mới. Phạm vi review là bản tổng hợp Steam Store đã lọc, mọi ngôn ngữ và toàn thời gian, ghi nhận cùng lúc cả phần trăm và số lượt. Lô không chứa văn bản review. [Manifest](../../configs/discovery/storebrowse-20261212.json) · [Biên nhận thu thập](catalog-refresh/capture.json) · [Preview trước khi nhập](catalog-refresh/preview.json) · [Kết quả nhập và chạy lại](catalog-refresh/import.json)

- **Game mới.** Chrome trên DB QA tìm thấy *Near The Fear* trong Mới phát hành. Steam App ID 1927200, ngày phát hành 01/12/2026. Chi tiết hiển thị ngày Steam và ngày thêm vào Playnext với hai nhãn riêng. [Trang nguồn](https://store.steampowered.com/app/1927200/) · [Ảnh chi tiết](catalog-refresh/new-detail.png)
- **Game cũ.** Portal (App ID 400) giữ Game ID 1800 khi cập nhật. Trước đó trang chi tiết thiếu review, sau khi nhập cùng tiến trình web hiển thị 98% trên 176.111 lượt theo snapshot. [Trang nguồn](https://store.steampowered.com/app/400/) · [Trước](catalog-refresh/portal-before.png) · [Sau](catalog-refresh/portal-after.png)
- **Bằng chứng để chọn game.** Mới phát hành dùng đúng cửa sổ 90 ngày. Đáng chú ý yêu cầu ít nhất 20 review và điểm điều chỉnh đạt 75/100, thẻ hiện tỷ lệ gốc, cỡ mẫu và ngày quan sát. Chrome xác nhận thẻ Stardew Valley ghi 98% trên 910.381 lượt ngày 12/12/2026, trùng API. [Ảnh Đáng chú ý](catalog-refresh/notable.png) · [Đối chiếu thẻ](catalog-refresh/notable-web.json). Bốn mô tả cơ chế được duyệt từ trang game, dùng được cho khách và có nguồn trong chi tiết. Ba lựa chọn sắp xếp ở danh sách chính được giữ nguyên. [Quy tắc](../product/discovery-rules.md) · [Giao diện khách](catalog-refresh/mechanics.png)

## Chất lượng top 10 theo hồ sơ

Mỗi cặp giá trị theo thứ tự **Phù hợp với tôi / Khám phá ngoài gu**. “Trùng” đếm App ID chung giữa hai mục. “Lặp” là số thẻ vượt quá một thẻ trong cùng franchise nhận dạng được ở mỗi mục. “Đa dạng” là trung bình khoảng cách Jaccard giữa các tập thể loại của từng cặp thẻ trong cùng mục, từ 0 đến 1. “Có căn cứ” đếm số lời giải khớp đúng metadata hoặc thống kê trên tổng thẻ. Phép thử ẩn loại thẻ đầu rồi lấy lại cùng mục. Dấu – chỉ mục rỗng.

| Hồ sơ | Bản | Số thẻ | Trùng | Lặp | Đa dạng | Có căn cứ | Ẩn có hiệu lực |
|---|---|---:|---:|---:|---:|---:|---|
| guest | trước | 10 / 0 | 0 | 0 / 0 | 0.879 / – | 10/10 / – | đạt / – |
| guest | sau | 10 / 0 | 0 | 1 / 0 | 0.701 / – | 10/10 / – | đạt / – |
| tag-physics | trước | 10 / 10 | 1 | 0 / 0 | 0.748 / 0.815 | 10/10 / 10/10 | đạt / đạt |
| tag-physics | sau | 10 / 10 | 0 | 0 / 0 | 0.748 / 0.796 | 10/10 / 10/10 | đạt / đạt |
| tag-strategy | trước | 10 / 0 | 0 | 2 / 0 | 0.233 / – | 10/10 / – | đạt / – |
| tag-strategy | sau | 10 / 10 | 0 | 2 / 0 | 0.233 / 0.787 | 10/10 / 10/10 | đạt / đạt |
| portal | trước | 10 / 10 | 0 | 0 / 0 | 0.696 / 0.748 | 10/10 / 10/10 | đạt / đạt |
| portal | sau | 10 / 10 | 0 | 1 / 0 | 0.691 / 0.668 | 10/10 / 10/10 | đạt / đạt |
| sparse-racing | trước | 10 / 0 | 0 | 1 / 0 | 0.681 / – | 10/10 / – | đạt / – |
| sparse-racing | sau | 10 / 0 | 0 | 1 / 0 | 0.681 / – | 10/10 / – | đạt / – |
| mixed-three | trước | 10 / 10 | 0 | 0 / 0 | 0.787 / 0.779 | 10/10 / 10/10 | đạt / đạt |
| mixed-three | sau | 10 / 10 | 0 | 0 / 0 | 0.695 / 0.756 | 10/10 / 10/10 | đạt / đạt |
| mixed-five | trước | 10 / 10 | 0 | 0 / 0 | 0.716 / 0.725 | 10/10 / 10/10 | đạt / đạt |
| mixed-five | sau | 10 / 10 | 0 | 1 / 0 | 0.684 / 0.656 | 10/10 / 10/10 | đạt / đạt |
| strict-sports | trước | 10 / 10 | 2 | 0 / 0 | 0.635 / 0.572 | 10/10 / 10/10 | đạt / đạt |
| strict-sports | sau | 10 / 10 | 3 | 0 / 0 | 0.629 / 0.594 | 10/10 / 10/10 | đạt / đạt |

- **Chỉ chọn tag.** Physics có 10 thẻ ngoài gu ở cả hai bản, số thẻ trùng với mục phù hợp giảm từ 1 xuống 0. Strategy từ 0 lên 10. Chrome thấy *Mount & Blade: Warband* cho tài khoản chỉ chọn Strategy. Sau thao tác lưu và ẩn, wishlist còn game, feed loại game ngay. Tài khoản khác cùng gu vẫn thấy game đó.
- **Có game mẫu.** Với Portal, *BattleBlock Theater®* có tag Platformer quen thuộc và mang thể loại Casual khác với game mẫu. Đã kiểm lời giải trên mobile. Ngoài gu cho phép phân trang qua 287 franchise đủ điều kiện. Con số 257 của bản cũ đếm ứng viên trước khi khử franchise và không so trực tiếp với 287. [Ảnh mobile](catalog-refresh/mobile-outside.png)
- **Giới hạn.** Ca ít metadata (App ID 12590) vẫn không có cầu nối đủ căn cứ. Lọc Sports làm số thẻ chung giữa hai mục tăng từ 2 lên 3. Với Portal và cả hai hồ sơ hỗn hợp, khoảng cách thể loại trong top ngoài gu giảm. Nhận diện franchise dựa trên metadata rồi mới tới quy tắc tên, có thể bỏ sót. Đã thử số phần, số La Mã, dấu gạch dài, ký hiệu thương hiệu. Chưa đo mức hài lòng, khả năng tự hiểu nhãn của người chơi thật hoặc cảm giác “bất ngờ nhưng hữu ích”. Bộ tám hồ sơ QA được khóa trước khi chỉnh quy tắc, độc lập với query/test nghiên cứu. [Số liệu và từng thẻ trước](catalog-refresh/before.json) · [Sau](catalog-refresh/after.json)

## Chi phí API và tính nhất quán

Cùng máy, PostgreSQL và client HTTP đồng bộ trên loopback 8010, hai vòng làm nóng rồi 12 vòng đo. Mỗi vòng gọi theo thứ tự `/api/discovery?shelf=main`, `?shelf=recent`, `?shelf=notable`, `?shelf=outside&guest_like=1800` trên cùng endpoint. Thống kê gộp 48 request, p95 theo hạng gần trên. Không đo đồng thời nhiều người.

| Đường phục vụ | p50 | p95 |
|---|---:|---:|
| Catalog cũ | 91,83 ms | 145,60 ms |
| Catalog mở rộng, vẫn đọc lại catalog theo request | 101,82 ms | 163,35 ms |
| Catalog mở rộng, cache catalog đã ấm | 25,94 ms | 38,11 ms |

Median của phép đọc toàn catalog và tổng hợp tag riêng là 57,83 → 66,87 ms. Xếp hạng khách riêng là 19,86 → 21,44 ms. `EXPLAIN ANALYZE` trên phép tổng hợp tag ở DB đã mở rộng đo 27,219 ms. Cache trong mỗi tiến trình giữ catalog dùng chung. Mỗi request kiểm revision ở PostgreSQL và áp hồ sơ cùng danh sách ẩn của người hiện tại. Bài test đếm SQL kiểm đường cache ấm và việc đọc lại sau thay đổi đã commit. [Đo trên catalog mở rộng trước tối ưu](catalog-refresh/expanded-uncached.json) · [Kế hoạch SQL thực tế](catalog-refresh/restart.json) · [Kiểm thử cache và importer](../../backend/tests/test_catalog_refresh.py)

## Xuất bản, rút lô và nghiệm thu

Preview liệt kê trường cũ/mới, dữ liệu thiếu, URL, thời điểm, phạm vi, hàng loại và ID. Import thực tế thêm 50, cập nhật 101. Chạy lại đúng manifest giữ nguyên cả 151. Công cụ gộp từng trường theo thời điểm quan sát, bảo toàn giá trị hợp lệ khi lần sau bỏ trống. Trong diễn tập PostgreSQL, nhập một quan sát Portal mới hơn, rút lô 151 hàng, kiểm Portal còn ID 1800 và review đến sau, rồi kích hoạt lại đủ 50 game. Rút thử lô v1 cũng giữ Put Out The Sun nhờ có bản ghi đến sau. Transaction diễn tập đã rollback. Bài test quan hệ kiểm sở thích, wishlist và lượt ẩn. [Diễn tập rút chọn lọc](catalog-refresh/rollback.json) · [Hướng dẫn vận hành](../operations/discovery.md)

Gate cuối ngày 13/12 đạt **204 test, 1 warning**. Gate kiểm dependency, migration, backend, frontend build và audit artifact M1. i18n kiểm 380 lời gọi tĩnh. Chrome chạy qua luồng khách, hồ sơ game và tag, chuyển VI/EN, mobile, bàn phím, đổi thể loại, danh sách rỗng, xem thêm (12 → 24), quay lại đúng vị trí và focus, lưu và ẩn giữa hai tài khoản. Việc nhập lô thật giữa hai lần kiểm Chrome dùng DB QA riêng. [Gate cuối](catalog-refresh/gate-passed.json) · [Audit M1](catalog-refresh/gate-m1-audit.json) · [Chrome trước](catalog-refresh/browser-before.json) · [Chrome sau](catalog-refresh/browser-after.json)

## Demo ba phút

1. **0:00–0:45 · Khách.** Mở [Dành cho bạn](http://127.0.0.1:8010/#recommendations), chọn **Lối chơi độc đáo**, mở *Put Out The Sun*. Đọc mô tả dùng băng và băng chuyền rồi mở nguồn ở chi tiết.
2. **0:45–1:35 · Người có gu.** Dùng hồ sơ chỉ thích Portal, bỏ bộ lọc thể loại, chọn **Khám phá ngoài gu**. Mở *BattleBlock Theater®*, đối chiếu Platformer và Casual rồi quay lại cùng vị trí. Có thể tạo gu tại thư viện bằng nút **Hợp gu** trên Portal.
3. **1:35–3:00 · Người vận hành.** Trong thư viện tìm *Dying Light*, mở chi tiết trước khi nhập. Chạy preview rồi publish đúng lô một game theo khối lệnh trong hướng dẫn. Tải lại trang và mở lại game. Cùng ID 555 hiện **95% trên 378.764 lượt**. Rút riêng lô demo, mở lại để xác nhận về trạng thái trước. Lô demo đã rút sau khi kiểm để sẵn sàng trình diễn. [Lệnh](../operations/discovery.md#demo-cập-nhật-một-game-cũ) · [Kết quả API và Chrome](catalog-refresh/operator-web.json) · [Ảnh sau khi nhập](catalog-refresh/dying-light-after.png)
