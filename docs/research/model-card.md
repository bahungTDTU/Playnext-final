# Model card M1 — ba baseline đã chạy

Protocol giữ nguyên v1 ở `protocol.md`; những câu “chưa chạy” trong bản protocol M0 là thời điểm chốt thiết kế, trạng thái triển khai hiện tại ở STATUS/results. Không thay research split hoặc dùng test để chọn tham số.

## Training và features

- Train14.000 users, binary CSR shape14.000×2.235, 26.174 nonzero. Catalog chỉ item có positive train và metadata. Historical users không trở thành tài khoản web.
- Most Popular: số user positive train/item. Score số đếm, không là xác suất.
- Content: lấy set tags và genres, casefold và prefix loại (`tags:action`, `genres:action` khác feature); mỗi cụm nhiều từ là một token. `TfidfVectorizer` smooth IDF mặc định `log((1+n)/(1+df))+1`, L2 per-item. User profile là tổng vectors support rồi L2, tương đương normalized mean; score cosine. Vocabulary/IDF fit chỉ metadata catalog train, không dùng review/title/sentiment/query-only metadata. Lưu vocabulary, IDF, item features.
- ItemCF: cosine giữa các cột binary user–item; chuẩn hóa L2 item–user, sparse product theo block128 items; bỏ self/zero, giữ row Top-N, tie source ID dạng chuỗi. Sau Top-N có thể bất đối xứng; score(i)=sum CF[support,i], không chuẩn hóa theo số neighbors/candidate. Không có user embedding cho validation/test.
- N chọn từ20/50/100 bằng mean validation common NDCG@10 ba mức; tie chọnN nhỏ; kết quả chọn100. File selection ghi trước evaluation test. Popular/content không có tuning ở M1.

## Suy luận và lưu artifact

`Baselines.recommend(model, support, k=10, hidden=())` chỉ nhận support, không nhận query. Loại support/hidden; không sampled candidates. Source IDs chuẩn hóa chuỗi, tie lexicographic. Không bắt buộc danh sách đổi khi thêm support. Unknown IDs bỏ khi tạo profile; nêu fallback reason nếu không còn support khả dụng. Unknown model và K ngoài1–100 báo lỗi.

0 support dùng popularity với reason cho content/CF. Toàn bộ content/CF score bằng0 dùng popularity. Nếu chỉ một phần candidate score0, vẫn xếp score0 theo ID để đủK; không giải thích là có tín hiệu tương đồng khi score0. M2 phải tạo explanation từ tags/reference thật và cơ sở fallback; M1 chưa có UI hoặc explanation endpoint.

Model lưu `features.npz`, `cf.npz`, `interactions.npz`, `arrays.npz`, `model.json` schema m1.1; load dùng `allow_pickle=False` và kiểm shape/finite/schema. Missing file báo lỗi, chưa có service fallback thiếu artifact (M2). Integrity dùng manifest hashes trong verify_m1; M2 adapter cần gọi kiểm hash trước load, không tự tin file vì có phần mở rộng npz.

`catalog` là mapping source_id↔index artifact. Metadata catalog app được lấy từ data/processed/m1/games.json và map source_id khi M2 import. Không dùng toàn sample items làm evaluation candidates của riêng content model.

## Đánh giá và giới hạn

Xem [results.md](results.md) để có số đo và link run. Recall/NDCG macro per user; empty cohort null. ILD chỉ các item vectors khác0, dưới2 vectors loại/đếm; coverage chia catalog chung. Avg recommendation popularity dùng train counts. Query không đủ vào catalog bị đếm/loại, không gán lỗi riêng một model.

Chỉ seed42, random historical holdout; mọi tín hiệu recommend boolean, dữ liệu bị thiếu metadata và có giới hạn thu thập. Một user0 positive trong file không chứng minh họ chưa từng chơi. Không suy tags onboarding từ query. Most Popular hiện thắng ranking common; content/CF có coverage cao hơn nhưng không đủ để khẳng định chất lượng tổng thể tốt hơn. Peak RAM là high-water toàn process, chưa per-model/API benchmark.
