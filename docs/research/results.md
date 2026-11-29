# Kết quả M1 — đo thực tế, seed 42

Run: `20260915T050327853533Z-seed42`. Đây là test phát triển M1, không phải test cuối M6. Chưa có nhiều seed/CI hoặc chứng minh thống kê.

Mẫu 20000 user; 37391 positive pairs; train/validation/test = 14000/3000/3000. Catalog chung 2235 item, toàn bộ candidate catalog; loại đúng support đang cung cấp. Model chỉ fit train. ItemCF N=100 được chọn từ [20, 50, 100] bằng validation; khóa trước tính test.

## Cohort chung (cùng 123 test users và query ở mọi mức)

| Model | Support | Users | Recall@10 | NDCG@10 | Coverage@10 | ILD | Avg train popularity |
|---|---:|---:|---:|---:|---:|---:|---:|
| popular | 1 | 123 | 0.215176 | 0.146111 | 0.004922 | 0.738018 | 787.611 |
| content | 1 | 123 | 0.038889 | 0.034630 | 0.255481 | 0.536848 | 34.149 |
| itemcf | 1 | 123 | 0.036450 | 0.023343 | 0.285906 | 0.849660 | 143.164 |
| popular | 3 | 123 | 0.220596 | 0.156797 | 0.005817 | 0.736127 | 749.888 |
| content | 3 | 123 | 0.046341 | 0.024265 | 0.219687 | 0.556010 | 38.413 |
| itemcf | 3 | 123 | 0.089566 | 0.054812 | 0.302013 | 0.862635 | 193.069 |
| popular | 5 | 123 | 0.224661 | 0.161285 | 0.006711 | 0.737230 | 719.221 |
| content | 5 | 123 | 0.064905 | 0.042373 | 0.187919 | 0.538722 | 36.271 |
| itemcf | 5 | 123 | 0.122358 | 0.084229 | 0.283221 | 0.865081 | 240.493 |

## Cohort lịch sử ngắn quan sát được (tách riêng)

k=1 dùng user có 2–5 positives; k=3 dùng 4–5. Thành phần user khác nhau, không dùng chênh lệch trung bình để quy kết tác động tăng support. k=5 không có user phù hợp trong nhóm này: metrics null, không ghi 0.

| Model | Support | Users | Recall@10 | NDCG@10 |
|---|---:|---:|---:|---:|
| popular | 1 | 986 | 0.322262 | 0.212619 |
| content | 1 | 986 | 0.045892 | 0.034621 |
| itemcf | 1 | 986 | 0.108942 | 0.068714 |
| popular | 3 | 212 | 0.283019 | 0.186630 |
| content | 3 | 212 | 0.084906 | 0.044075 |
| itemcf | 3 | 212 | 0.143868 | 0.081467 |

## Cohort và query bị loại

| Split | Eligible common | Support ngoài catalog | Query rỗng sau lọc (còn lại) | Included | Query ngoài catalog / query trước lọc |
|---|---:|---:|---:|---:|---|
| validation | 167 | 40 | 2 | 125 | 11 / 334 |
| test | 159 | 35 | 1 | 123 | 10 / 333 |

Query ngoài catalog ở bảng đếm trên tất cả user eligible, kể cả user bị loại vì support. Không cộng trùng counts từ các mức common vốn dùng cùng pool/query. Missing-query và support rejection làm kết quả lệch về item có trong train.

## Quan sát và phân tích lỗi ban đầu

- Most Popular tốt hơn hai baseline cá nhân hóa ở mọi mức common trong run này. Không tuyên bố content/CF cải thiện chất lượng. Khi tăng support, Popular cũng có thể tăng điểm do loại thêm support khỏi candidates, không phải học sở thích.
- Content dùng tags/genres, chưa có mô tả; không thể suy ra nguyên nhân thất bại chỉ từ một run. ItemCF dùng lịch sử rất thưa; giả thuyết tác động của sparsity cần thử nghiệm tiếp, không được khẳng định như quan hệ nhân quả.
- popular, support 5: 72/123 user không có hit trong Top-10; fallback: không có.
- content, support 5: 109/123 user không có hit trong Top-10; fallback: không có.
- itemcf, support 5: 95/123 user không có hit trong Top-10; fallback: không có.
- 57/258 query occurrences thuộc 10 game phổ biến nhất theo train (đếm trước lọc support riêng từng user). Đây là mô tả bias target, không chứng minh nguyên nhân toàn bộ khoảng cách mô hình.

## Thời gian và RAM

- Toàn pipeline: 19.078 giây (gồm khảo sát, fit/tuning, evaluation, xuất EDA; không download).
- Fit ban đầu tổng: 0.0992 giây; các pha: `{'popular_including_matrix': 0.0346425999996427, 'content': 0.03090249999968364, 'itemcf': 0.033244700000068406, 'itemcf_selected': 0.04225930000029621}`.
- Peak working set toàn process theo Windows: 224.05 MiB. Bao gồm thư viện/EDA; không phải peak riêng từng model.
- API p50/p95, throughput, error rate: chưa đo. Không dùng thời gian CLI làm độ trễ API.

## EDA và artifact

![EDA](../../experiments/m1/20260915T050327853533Z-seed42/eda.png)

Lịch sử tập trung ở 0–1 positives, còn catalog train có đuôi dài nhiều item ít tương tác. Tags phổ biến như Action/Singleplayer xuất hiện rộng nên không nhất thiết phân biệt được sở thích. Hình cohort thể hiện phần bị loại; target histogram cho thấy tập query không phân bố đều theo độ phổ biến.

- [Metrics đầy đủ cả validation/test](../../experiments/m1/20260915T050327853533Z-seed42/metrics.json)
- [Manifest, phiên bản và checksum](../../experiments/m1/20260915T050327853533Z-seed42/manifest.json)
- [Audit độc lập](../../experiments/m1/20260915T050327853533Z-seed42/verification.json)
- Predictions per user, splits, cases, sparse models: `artifacts\m1\20260915T050327853533Z-seed42` (local, gitignore).

BPR, hybrid, reranking, ablation, nhiều seed và confidence intervals: chưa đo. Không có bằng chứng trực tiếp về user ít hoạt động ngoài đời từ việc mô phỏng cắt lịch sử. Source/license và bias khác snapshot vẫn theo data card.
