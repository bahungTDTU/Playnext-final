# Data card M0 — UCSD Steam, khảo sát 12/09/2026

## Cập nhật M1 — 15/09/2026

Nguồn, checksum, cleaning và ý nghĩa timestamp giữ nguyên; chỉ mở rộng sample user từ 5.000 lên 20.000, seed42. `configs/m1-data.json` ghi output riêng nên không thay mẫu M0. Khảo sát M1: 20.000 users, 37.391 positive pairs, 2.614 items; 1.855 user0 và 10.229 user1 positive. Train có 14.000 users/26.174 pairs/2.235 items, matrix sparsity99,916%. Không user k-core filtering.

Sau protocol train-catalog filter: common validation125/test123; short-observed test k1=986, k3=212, k5=0 (không đủ định nghĩa). Common test ban đầu159 user đủ lịch sử, loại35 vì support ngoài catalog và1 vì query rỗng. Sample M0 preflight chỉ14/23 common val/test, nên mở rộng trước khi xem điểm mô hình. Xem [results.md](results.md) và `experiments/m1-data/{survey,manifest}.json`; số M0 phía dưới là snapshot riêng, không dùng như thống kê sample M1.

## Nguồn và điều kiện

[Landing page UCSD](https://cseweb.ucsd.edu/~jmcauley/datasets.html#steam_data) liên kết hai file đã tải:

| File | Phiên bản | Bytes tải thực tế | SHA-256 |
|---|---|---:|---|
| [australian_user_reviews.json.gz](https://mcauleylab.ucsd.edu/public_datasets/data/steam/australian_user_reviews.json.gz) | reviews V1 | 6.935.922 | `a934bf74d8579bb25bc7bf24e652a87e2ccc91064e429a4cb4af5809178687a8` |
| [steam_games.json.gz](https://cseweb.ucsd.edu/~wckang/steam_games.json.gz) | metadata V2 | 2.740.516 | `717f4653a26585fec8f463f59311a654127c2ed66b07b9f78b4c0ce64961c740` |

Ngày truy cập/tải: 2026-09-12; manifest UTC trong `experiments/m0/manifest.json`. Landing page yêu cầu cite nguồn; chưa xác định được license phân phối lại rõ ràng. Không gọi đây là public-domain/open-license; dùng local cho nghiên cứu, không publish raw, review text hoặc handles. Điều kiện phát hành lại phải xác minh riêng nếu phát sinh.

Không dùng con số tổng reviews V2 trên landing page như thống kê file V1. Chọn V1 vì nhẹ và chứa boolean recommend rõ; metadata V2 là catalog lịch sử khác snapshot, nối bằng Steam app ID. Không thêm dữ liệu nguồn khác hoặc fuzzy match tên.

## Schema quan sát trực tiếp

File gzip chứa Python dict literals từng dòng: parse `ast.literal_eval`, fail với số dòng khi lỗi. Review file là một user với list reviews, không phải một review mỗi dòng. Các trường user: user_id, user_url, reviews. Review có item_id, recommend boolean, posted, last_edited, helpful, funny, review. Metadata có id, app_name/title, tags, genres, release_date, price và một số trường thiếu. Field presence đầy đủ ở survey JSON.

Dùng user ID chỉ trong pipeline (sample xuất ID SHA-256 có namespace, không bảo đảm ẩn danh), item_id/id để nối, recommend để tạo nhãn, title fallback app_name, tags/genres làm feature tương lai. Không dùng review text, sentiment/metascore, helpful hoặc global popularity trong features để tránh đưa tín hiệu đánh giá toàn nguồn vào model.

`posted` là ngày đăng review; có 49.186 ngày parse đủ năm và 10.119 dòng không đủ ngày hợp lệ. Không phải timestamp chơi game. Không suy năm; random holdout đã chọn. `last_edited`, release_date và HTTP Last-Modified không thay thế interaction time. File không cung cấp timestamp thu thập xác minh cho từng interaction.

## Data gate — kết quả đo trên TOÀN BỘ hai file

| Phép đo | Kết quả |
|---|---:|
| Dòng user / user duy nhất | 25.799 / 25.485 |
| Review / item trong reviews | 59.305 / 3.682 |
| Recommend True / False (trước dedup) | 52.473 / 6.832 |
| Dòng metadata / ID metadata duy nhất | 32.135 / 32.132 |
| Metadata thiếu ID / ID trùng | 2 / 1 |
| Dòng user trùng ID / user rows rỗng | 314 / 28 |
| Review dư theo cặp user–item | 874 (1,47% số review) |
| Review không nối metadata | 5.317 (8,97%) |
| Positive unique trước join / không nối | 51.692 / 4.200 |
| Positive unique sau join / item | 47.492 / 2.869 |
| User còn 0 positive / 1 positive | 2.358 / 13.104 |
| User history min / mean / max sau clean | 0 / 1,864 / 10 |
| Độ thưa (25.485 × 2.869) | 99,935% |
| Joined items thiếu tags / genres | 1 / 91 |

Không có lỗi parser trong lần đọc toàn file; không quan sát cặp nhãn mâu thuẫn ở run thật. Metadata thiếu tên sau title/app_name fallback được đếm trong survey. Không diễn giải max history=10 là hành vi tự nhiên: có thể phản ánh cơ chế thu thập, chưa xác minh nguyên nhân. Histogram interactions/user, interactions/item và tag counts có đầy đủ trong survey JSON; biểu đồ EDA và target popularity sau split thuộc M1/M3.

Quy trình: metadata bỏ ID thiếu → gộp metadata ID giữ dòng đầu → flatten reviews → kiểm ID/boolean → gộp user–item, loại mâu thuẫn nếu có → lấy positive → join ID. Từng số loại nằm trong counts; counter không xuất hiện nghĩa là 0 lần quan sát trong run này. Không loại user theo k-core. Mẫu giữ đủ positive đã làm sạch liên quan đến user được chọn; raw negatives không bị xóa khỏi file nguồn nhưng không đưa vào positive training artifact.

## Khả dụng cohort (chưa split, chưa lọc candidate train)

| Scope | Users | Positive pairs | Items | >=2 items (k=1) | >=4 (k=3) | >=6 (k=5) |
|---|---:|---:|---:|---:|---:|---:|
| Toàn V1 sau join | 25.485 | 47.492 | 2.869 | 10.023 | 3.584 | 1.365 |
| Mẫu user seed 42 | 5.000 | 9.168 | 1.352 | 1.961 | 673 | 242 |

Các con số này là cận trên đủ k support + tối thiểu 1 query, **không phải số user đánh giá test**. M1 chia user rồi lọc theo catalog train, báo riêng cả phần bị loại. Mẫu 5.000 nhỏ cho chạy thử; nếu validation/test common cohort ít, mở rộng 20.000 theo quyết định đã ghi và chạy lại các baseline, không chọn sample theo điểm mô hình.

## Kết luận gate và giới hạn

**PASS cho prototype/M0 và thí nghiệm phát triển M1**: file khả dụng, đọc hết không lỗi, nối ID có tín hiệu nội dung và có cohort 1/3/5. Chưa chứng minh sample đủ power thống kê; chưa nghiệm thu thí nghiệm cuối.

Dữ liệu lịch sử, lệch về người viết review; positive recommend không bao hàm mọi sở thích. Khác snapshot metadata gây thiếu item và có thể có metadata cập nhật sau review. Chỉ nghiên cứu static historical recommendation, không tuyên bố online future forecasting. Item chưa tương tác không là negative thật. Giảm catalog theo sample làm thay đổi độ khó; cross-source version join phải giữ minh bạch. Chưa có dữ liệu onboarding tags độc lập, không đánh giá tags cho nhóm 0 bằng query.
