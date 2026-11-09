# Protocol v1 — chốt tại M0

Đây là thiết kế thí nghiệm; chưa chạy split, baseline hay test ranking. Mọi thay đổi sau M0 phải ghi DECISIONS.md, tăng protocol version và xác định run cần chạy lại.

## Nguồn và nhãn

UCSD Steam reviews V1, nối metadata V2 bằng Steam app ID, không bằng tên. Một positive là cặp user–item có `recommend is True`; không xem sở hữu, giờ chơi hay click là positive. Loại cặp có nhãn mâu thuẫn; gộp trùng và đếm số loại. Không k-core. Giữ user có 0 positive để thống kê; không đánh giá ranking khi thiếu target. M0 lấy 5.000 user ngẫu nhiên từ ID duy nhất đã sắp xếp, seed 42, giữ toàn bộ positive đã làm sạch của mỗi user. Đây là tập phát triển, không đại diện ngẫu nhiên cho toàn bộ người chơi Steam.

## Split và support/query

- Chia user duy nhất 70/15/15 bằng RNG với seed, thứ tự ID đầu vào ổn định; floor cho train/validation, phần còn lại test. Ghi manifest IDs. Không chuyển user giữa split vì kết quả xấu.
- Do `posted` có dòng thiếu năm và timestamp là ngày review, dùng random holdout; không gọi là dự đoán tương lai. Các seed dự kiến 42, 43, 44; M1 chạy seed 42 trước.
- Với mỗi validation/test user, permutation items xác định bởi seed + hash user. User có ít nhất 6 positive: lấy 5 item đầu làm support pool, toàn bộ phần còn lại làm query chung; support 1/3/5 là prefix lồng nhau. Item trong support pool chưa được cung cấp ở mức 1/3 không trở thành query. Chỉ loại support thực sự cung cấp khỏi candidates.
- Cohort bổ sung cho k: user có từ k+1 đến 5 positive dùng k support đầu và phần còn lại query. Báo cáo tách khỏi cohort chung; không so trực tiếp trung bình khác thành phần user để quy kết tác động độ dài.
- Công bố số user trước/sau điều kiện candidate và số query bị loại ngoài catalog. Query rỗng sau lọc: loại khỏi trung bình, đếm và báo rõ; cohort chung phải có query hợp lệ chung ở cả ba mức.
- Nhóm ít lịch sử tự nhiên là user có tổng 2–5 positive quan sát được trong nguồn, báo riêng. Không gọi mô phỏng lịch sử bị cắt là bằng chứng người dùng ít hoạt động ngoài đời.
- 0 support chỉ kiểm thử fallback. Không suy tags onboarding từ query. User có một positive không đủ vừa support vừa target độc lập.

## Train, catalog và tuning

Catalog so sánh chính là item có ít nhất một positive từ train và có metadata nối được. Mọi mô hình dùng cùng catalog và cùng policy lọc. Fit vocabulary/IDF chỉ trên metadata trong catalog train; thống kê popularity và item similarity chỉ từ train interactions. Không fit trên support/query của validation/test.

Support ngoài catalog được ghi tỷ lệ và bỏ nhất quán trong so sánh chính; báo cả số support được cung cấp và số support trong catalog. Không âm thầm gọi một user còn 2 item khả dụng là support 3: bảng chính chỉ giữ user mà toàn bộ 5 support pool nằm trong catalog; bảng bổ sung theo k giữ đủ k. Báo selection bias do lọc này. M1 phải thống kê lại khả dụng sau split; eligibility M0 chỉ là cận trên.

Đánh giá toàn bộ catalog, loại support, không sampled negatives ở mặc định. Offline không giả lập dislike/wishlist từ query. Online loại support và dislike; wishlist chỉ lưu, không tự cộng positive. Tie-break theo source_id ổn định. Game chưa tương tác là chưa quan sát, không phải negative xác nhận.

Chọn hyperparameter bằng validation, tối ưu macro NDCG@10 trên cohort chung ba mức; lưu mọi thử nghiệm. Khóa config trước test, không chọn seed tốt nhất. M1 thử nghiệm phát triển phải phân biệt với test cuối M6. BPR M4 giữ item factors cố định và fold-in user chỉ bằng support; cùng thủ tục cho API. Hybrid scale, alpha và MMR chỉ chọn trên validation.

## Metrics và báo cáo

Recall@10 = hits / số query hợp lệ; NDCG@10 dùng relevance nhị phân, DCG=sum(rel_rank/log2(rank+1)), IDCG trên min(10, query count). Tính theo user rồi macro mean. Top-K nhỏ hơn 10 khi candidates thiếu, không lặp item để bù.

Coverage = số item từng xuất hiện trong recommendation / catalog train chung. ILD = mean(1-cosine) trên các cặp có vector khác 0; danh sách có dưới hai vector hợp lệ không đóng góp, báo số loại. Popularity trung bình dùng số train users positive/item. Báo Recall/NDCG, user count, candidate size, out-of-catalog rate theo từng k/model/seed.

M4–M6 giữ run từng seed, mean/std, ablation và kết quả không cải thiện. Thời gian fit, RAM, p50/p95 API và error rate đo riêng, ghi cấu hình máy và cache state. Chưa đo thì ghi “chưa đo”.
