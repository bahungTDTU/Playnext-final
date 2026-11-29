# Tổng hợp Data Mining — Playnext

Ngày đối chiếu: **25/09/2026**. Tài liệu tổng hợp từ code, cấu hình và evidence trong repository; không phải một thí nghiệm mới. M0–M3 đã hoàn thành; BPR/hybrid/reranking thuộc M4, **chưa triển khai và chưa đo**. Các thay đổi ảnh game, UI/UX và song ngữ không thay kết quả nghiên cứu.

## 1. Bài toán và đóng góp hiện có

**Tên đề tài:** Hệ thống gợi ý game cá nhân hóa bằng khai phá dữ liệu, tập trung vào người dùng ít lịch sử tương tác.

Đầu vào suy luận là một vài game yêu thích do người dùng cung cấp; đầu ra là danh sách Top-10 game chưa nằm trong support, kèm điểm xếp hạng và giải thích. Đây là bài toán recommendation/ranking với phản hồi dương, không phải phân loại game hoặc dự đoán xác suất mua. Điểm cosine, số lượt đánh giá dương và điểm CF không phải “phần trăm phù hợp”.

Phần khai phá dữ liệu nằm ở việc biến reviews và metadata thành ma trận tương tác, đặc trưng nội dung, thống kê phổ biến và quan hệ tương đồng item; sau đó kiểm tra khả năng xếp hạng trên user không xuất hiện trong training. Website là nơi phục vụ mô hình và thu nhận sở thích, không thay thế thực nghiệm offline.

Đóng góp đã có: pipeline có thể tái lập, kiểm soát leakage, ba baseline, đánh giá tách mức support, kiểm toán predictions/metrics và kết nối mô hình với sản phẩm. Chưa có bằng chứng về thuật toán mới hoặc mô hình cá nhân hóa vượt Popular.

| Câu hỏi nghiên cứu | Trạng thái thực tế |
|---|---|
| RQ1: phương pháp nào tốt hơn khi có 1/3/5 support? | Đã so sánh ba baseline, một seed; chưa có BPR/hybrid |
| RQ2: hybrid theo độ dài lịch sử tốt hơn trọng số cố định? | Chưa đo |
| RQ3: reranking đánh đổi NDCG, coverage, diversity thế nào? | Chưa đo |
| RQ4: chi phí tính toán phù hợp máy triển khai không? | Có timing pipeline và benchmark inference local; chưa có API load test |

## 2. Phân biệt các loại người dùng

| Nhóm | Cách vận hành/đánh giá |
|---|---|
| 0 game support | Popular hoặc tags người dùng tự khai báo; offline chỉ kiểm fallback, không có bảng chất lượng tags |
| 1/3/5 support | Ba mức thông tin mô hình được phép biết; báo kết quả riêng |
| Common cohort | User có ít nhất 6 positive, mô phỏng cung cấp ít lịch sử; cùng user và query ở cả ba mức |
| Short-observed cohort | User có tổng 2–5 positive quan sát được; đánh giá riêng theo mức đủ điều kiện |

User có một positive không thể vừa dùng positive đó làm support vừa làm query độc lập. User không có positive trong file không đồng nghĩa chưa từng chơi game. Common cohort không chứng minh người dùng ngoài đời ít hoạt động; short-observed cũng chỉ phản ánh độ dài lịch sử quan sát được từ nguồn review.

## 3. Dữ liệu, nhãn và giới hạn nguồn

Nguồn đã tải: UCSD Steam **reviews V1** (`australian_user_reviews.json.gz`, 6.935.922 bytes) và **metadata V2** (`steam_games.json.gz`, 2.740.516 bytes). Nối bằng Steam app ID, không nối tên. Hai nguồn khác snapshot; không dùng thống kê reviews V2 để mô tả file reviews V1.

URL, SHA-256, schema và điều kiện dùng được lưu tại [data card](data-card.md), [manifest M0](../../experiments/m0/manifest.json). Chưa xác định license phân phối lại rõ ràng; gói source không chứa raw reviews, handles hay model artifacts.

Các file gzip chứa Python dict literals từng dòng, đọc bằng `ast.literal_eval`, không dùng `eval`. Một dòng reviews chứa một user và danh sách reviews. Positive được định nghĩa duy nhất bởi **`recommend is True`** sau dedup và join; không đồng nhất với sở hữu, giờ chơi, click hay wishlist. Item chưa quan sát không phải negative được xác nhận.

| Thống kê toàn nguồn khảo sát M0 | Giá trị |
|---|---:|
| Dòng user / user duy nhất | 25.799 / 25.485 |
| Reviews / item xuất hiện trong reviews | 59.305 / 3.682 |
| Recommend True / False trước dedup | 52.473 / 6.832 |
| Dòng metadata / ID metadata duy nhất | 32.135 / 32.132 |
| Review dư theo cặp user–item | 874 |
| Reviews không nối metadata | 5.317 (8,97%) |
| Positive unique trước join / không nối được | 51.692 / 4.200 |
| Positive sau join / item | 47.492 / 2.869 |
| User còn 0 / 1 positive | 2.358 / 13.104 |
| Lịch sử min / mean / max sau clean | 0 / 1,864 / 10 |
| Độ thưa ma trận toàn nguồn sau clean | 99,935% |

`posted` là ngày đăng review, không phải thời điểm chơi. Có 49.186 ngày parse đủ năm và 10.119 dòng không đủ ngày hợp lệ; không suy năm hoặc dùng `last_edited` thay thế. Do đó protocol dùng random holdout, không khẳng định dự đoán tương lai.

Không dùng review text, sentiment/metascore, helpful, tiêu đề game hay ảnh Steam làm feature trong baseline hiện tại. Features nội dung chỉ có **tags và genres**. Ảnh UI lấy từ nguồn hiện tại để trình bày, có thể khác tên game trong snapshot lịch sử.

## 4. Tiền xử lý, lấy mẫu và EDA

Luồng thực tế:

```text
raw + checksum → parse/validate → metadata dedup → flatten reviews
→ dedup user–item, loại nhãn mâu thuẫn → giữ positive → join app ID
→ sample users → split users → train catalog/features
→ validation tuning → khóa config → development-test → artifacts/metrics/EDA
```

Metadata thiếu ID bị loại; ID trùng giữ dòng đầu; tên dùng title rồi app_name. Cặp nhãn mâu thuẫn bị loại theo quy tắc nhưng lần khảo sát thật không quan sát cặp như vậy. Thiếu metadata bị loại khỏi positive catalog và được đếm. Không dùng k-core để loại hết user ít lịch sử. IDs user trong processed được băm có namespace; không coi đây là bảo đảm ẩn danh.

M0 thử 5.000 user; sau split/catalog filter chỉ còn common validation 14 và test 23. M1 mở rộng lên **20.000 user trước khi xem điểm model**, seed 42, giữ mẫu M0 riêng. Mỗi user được chọn giữ toàn bộ positive đã làm sạch của họ.

| Phạm vi M1 | Giá trị |
|---|---:|
| Sample users / positive pairs / items | 20.000 / 37.391 / 2.614 |
| Train / validation / test users | 14.000 / 3.000 / 3.000 |
| Train positive pairs / catalog | 26.174 / 2.235 |
| Ma trận train | CSR nhị phân 14.000 × 2.235 |
| Độ thưa train | Khoảng 99,916% |
| Sample user có 0 / 1 positive | 1.855 / 10.229 |

Độ thưa = `1 − số positive pairs / (số users × số items)`. EDA có phân bố lịch sử user, popularity item, tags/genres, sparsity, cohort và target popularity. Code: `ml/plots.py`; hình đã lưu tại [EDA M1](../../experiments/m1/20260915T050327853533Z-seed42/eda.png). Không suy nguyên nhân nhân quả từ các phân bố này. Max history 10 có thể liên quan cách thu thập, chưa xác minh.

## 5. Protocol chống rò rỉ dữ liệu

Thiết kế chuẩn: [protocol v1](protocol.md). Câu “chưa chạy” đầu tài liệu đó phản ánh thời điểm chốt M0; trạng thái thực thi hiện tại xem STATUS và results.

1. Chia user riêng biệt train/validation/test 70/15/15, thứ tự ID ổn định và seed 42; không chuyển user vì điểm thấp.
2. Chỉ train users tạo popularity, ma trận CF và các tham số huấn luyện. Catalog chỉ gồm item có positive train và metadata.
3. TF-IDF vocabulary/IDF chỉ fit metadata trong catalog train. Support của user mới chỉ tạo profile lúc suy luận; query chỉ được dùng chấm điểm.
4. Common cohort: xáo trộn lịch sử theo seed + hash user; 5 item đầu là support pool, phần còn lại là query chung. Support 1/3/5 là các prefix lồng nhau. Item trong pool chưa cung cấp không được chuyển sang query.
5. Common cohort yêu cầu đủ cả 5 support trong catalog; query lọc theo catalog và phải còn ít nhất một item. Short cohort yêu cầu đủ k support, query hợp lệ riêng.
6. Mọi model chấm cùng toàn bộ catalog trừ support thực sự cung cấp. Không sampled negatives. Candidate size lần lượt 2.234 / 2.232 / 2.230. Tie-break source ID theo thứ tự chuỗi ổn định.
7. Tuning bằng mean validation common NDCG@10 qua ba mức; lưu trials và khóa config trước development-test. Không dùng test chọn tham số/seed.

| Common cohort | Đủ lịch sử | Bị loại vì support ngoài catalog | Bị loại tiếp vì query rỗng | Được đánh giá |
|---|---:|---:|---:|---:|
| Validation | 167 | 40 | 2 | 125 |
| Test phát triển | 159 | 35 | 1 | 123 |

Query ngoài catalog: validation 11/334, test 10/333, đếm trên tất cả user eligible kể cả user bị loại vì support. Lọc catalog gây selection bias về item đã thấy trong train; không giấu phần bị loại.

## 6. Ba thuật toán đã triển khai

### Most Popular

`score(i) = số train users có positive với i`.

Đây là baseline không học sở thích cá nhân. Khi tăng support, điểm đánh giá vẫn có thể tăng vì loại thêm game đã biết khỏi candidates. Không diễn giải sự tăng đó thành khả năng học profile.

### Content-based TF-IDF + cosine

Tags/genres được casefold, loại trùng và giữ nguyên cụm nhiều từ thành một token. Có namespace nên `tags:action` khác `genres:action`. Smooth IDF: `idf(t) = log((1+n)/(1+df(t))) + 1`, với n là số item trong catalog train; vector item chuẩn hóa L2.

Với support S, `p = normalize(Σ x_j, j∈S)` và `score(i) = x_i · p`. Vì vector đã chuẩn hóa, đây là cosine; tổng chuẩn hóa tương đương trung bình chuẩn hóa. Không dùng query tạo profile. Không có mô tả văn bản trong feature hiện tại.

### Item-based Collaborative Filtering

Từ ma trận binary user–item, chuẩn hóa vector item–user rồi tính cosine giữa items. Tính sparse theo block 128 items, bỏ self/zero similarity, giữ Top-N neighbors từng hàng. Sau cắt Top-N, ma trận có thể không đối xứng.

`score(i) = Σ similarity(j,i), j∈S`. Code không chia tổng này theo số neighbors hoặc candidate. Lưới N = 20/50/100; validation chọn **N=100**, tie chọn N nhỏ hơn. Không có embedding được huấn luyện sẵn cho test user.

### Fallback và artifact

Content/CF dùng popularity nếu không còn support khả dụng hoặc không có tín hiệu trên toàn vector điểm. Nếu chỉ một phần candidates có score 0, các item đó vẫn có thể lấp Top-K theo tie-break; không giải thích là tương đồng rõ.

`Baselines.recommend(model, support, k=10, hidden=())` không nhận query; loại support và hidden. Artifacts gồm `features.npz`, `cf.npz`, `interactions.npz`, `arrays.npz`, `model.json`; dùng `allow_pickle=False`, kiểm schema/shape/finite và manifest SHA-256. Offline training và online inference tách biệt.

## 7. Metrics và cách hiểu

Gọi Q là query hợp lệ và R là danh sách gợi ý:

- **Recall@10:** `|R[:10] ∩ Q| / |Q|`, đo tỷ lệ target được tìm thấy.
- **NDCG@10:** `DCG / IDCG`, với `DCG = Σ rel_r/log2(r+1)` và IDCG đặt `min(10, |Q|)` positive lên đầu; relevance nhị phân, rank bắt đầu 1.
- Recall/NDCG tính từng user rồi macro mean, không cộng gộp hits toàn cohort.
- **Coverage@10:** số item khác nhau được gợi ý / 2.235 item catalog chung.
- **ILD:** trung bình khoảng cách `1 − cosine` giữa các cặp vectors nội dung khác 0 trong danh sách; dưới 2 vectors hợp lệ thì loại và đếm số user bị loại.
- **Average recommendation popularity:** trung bình train positive-user counts của item được gợi ý; không phải popularity ngoài Steam hiện tại.

Empty cohort là `null`, không phải 0. Coverage/diversity cao không tự chứng minh gợi ý phù hợp hơn. Độ đa dạng ở đây phụ thuộc biểu diễn tags/genres, chưa là độ đa dạng được người dùng xác nhận.

## 8. Kết quả chất lượng đã đo

Run giữ nguyên: **`20260915T050327853533Z-seed42`**. Nguồn: [metrics JSON](../../experiments/m1/20260915T050327853533Z-seed42/metrics.json), [results](results.md). Đây là **development-test đã xem**, không phải final untouched test; chưa có multi-seed hoặc khoảng tin cậy.

### Common cohort: cùng 123 test users và cùng query

| Model | Support | Recall@10 | NDCG@10 | Coverage@10 | ILD | Avg train popularity |
|---|---:|---:|---:|---:|---:|---:|
| Popular | 1 | 0.215176 | 0.146111 | 0.004922 | 0.738018 | 787.611 |
| Content | 1 | 0.038889 | 0.034630 | 0.255481 | 0.536848 | 34.149 |
| ItemCF | 1 | 0.036450 | 0.023343 | 0.285906 | 0.849660 | 143.164 |
| Popular | 3 | 0.220596 | 0.156797 | 0.005817 | 0.736127 | 749.888 |
| Content | 3 | 0.046341 | 0.024265 | 0.219687 | 0.556010 | 38.413 |
| ItemCF | 3 | 0.089566 | 0.054812 | 0.302013 | 0.862635 | 193.069 |
| Popular | 5 | 0.224661 | 0.161285 | 0.006711 | 0.737230 | 719.221 |
| Content | 5 | 0.064905 | 0.042373 | 0.187919 | 0.538722 | 36.271 |
| ItemCF | 5 | 0.122358 | 0.084229 | 0.283221 | 0.865081 | 240.493 |

### Lịch sử ngắn quan sát được: báo riêng

| Model | Support | Users | Recall@10 | NDCG@10 |
|---|---:|---:|---:|---:|
| Popular | 1 | 986 | 0.322262 | 0.212619 |
| Content | 1 | 986 | 0.045892 | 0.034621 |
| ItemCF | 1 | 986 | 0.108942 | 0.068714 |
| Popular | 3 | 212 | 0.283019 | 0.186630 |
| Content | 3 | 212 | 0.084906 | 0.044075 |
| ItemCF | 3 | 212 | 0.143868 | 0.081467 |

k=1 dùng lịch sử 2–5 positive; k=3 dùng 4–5. Không so hai trung bình như thể cùng user. k=5 không tồn tại trong cohort tổng lịch sử tối đa 5; metrics null.

**Kết luận được dữ liệu hỗ trợ:** Popular tốt hơn hai baseline cá nhân hóa về Recall/NDCG ở các mức đã đo. Content/CF phủ catalog rộng hơn; ItemCF có Recall/NDCG tăng trên common cohort khi tăng support. Content NDCG không tăng đơn điệu: k3 thấp hơn k1. Chưa đủ bằng chứng để kết luận metadata không hữu ích nói chung hoặc xác định nguyên nhân thất bại; độ thưa, bias phổ biến và biểu diễn nội dung là các hướng cần kiểm nghiệm.

## 9. Hiệu năng và kiểm chứng

Benchmark M3: Core i7-11800H, 8 cores/16 threads, RAM 15,79 GiB, Python 3.11.5. Mỗi model subprocess riêng; 125 validation common users × 3 support × 5 repeats, tổng 5.625 measured calls, warm-up riêng.

| Model | Local inference p95 tại support 5 |
|---|---:|
| Popular | 0,2667 ms |
| Content | 1,4266 ms |
| ItemCF | 0,5376 ms |

Nguồn: [benchmark M3](../../experiments/m3/20260918T065012656328Z/benchmark.json). Không tính HTTP, auth, database, mạng, trình duyệt hoặc tải đồng thời. Peak memory bao gồm bundle/thư viện/process, không phải isolated per-model peak RAM. Pipeline M1 đã ghi 19,078 giây và peak working set toàn process 224,05 MiB trong run lịch sử; chưa chạy lại benchmark trong lượt tổng hợp này.

Audit **chạy lại ngày 25/09/2026** bằng `python -m scripts.verify_m1`: PASS, **3.138 cases, 9.414 predictions, 36 aggregate rows**. Audit kiểm hashes, train-only statistics, split, candidates, predictions và tính lại metrics. Đây là kiểm lại run đã có, không train ra kết quả mới. Các tests M0/M1 đã có: metric tính tay, split disjoint, nested support/query, leakage boundary, support/hidden exclusion, fallback và artifact roundtrip. Không suy audit offline thành kiểm chứng website hôm nay.

## 10. Kết nối data mining với website

Model được fit offline, backend kiểm artifact/report hashes và model registry khi tải, không huấn luyện lại mỗi request. Historical users không trở thành tài khoản đăng nhập; database chỉ cần catalog phục vụ và dữ liệu app, không nhập toàn bộ raw reviews.

| Hành vi app | Tác động đến mô hình/profile |
|---|---|
| Chọn game onboarding / like | Tạo hoặc bổ sung support |
| Dislike / ẩn | Loại khỏi support và candidates theo chính sách |
| Wishlist | Lưu riêng, không tự biến thành positive |
| Click | Ghi sự kiện, không tự biến thành positive |
| 0 support, không tags | Popular |
| Có support | Content TF-IDF theo profile |
| 0 support, tags tự chọn | Chuyển tags bằng vocabulary/IDF train, chấm nội dung; chưa được đánh giá chất lượng offline |

API hiện phục vụ Content/Popular/tags; việc ItemCF có kết quả offline không có nghĩa API đang tự chọn model thắng validation. Chưa có BPR/hybrid online. Khi artifact lỗi có chế độ fallback được ghi nhận; không coi fallback là suy luận cùng model ban đầu.

Giải thích content lấy các feature có đóng góp `x_i[t] × p[t]` lớn và game support tương đồng; score 0 báo thiếu tín hiệu. Dashboard admin đọc 36 metric rows thật, không dùng số minh họa. UI tiếng Anh chỉ dịch giải thích, không thay scoring.

## 11. Nâng cấp nghiên cứu còn thiếu — M4/M6

Đây là kế hoạch, không phải code/kết quả đã hoàn thành:

1. **BPR-MF:** học user/item factors trên train bằng objective xếp hạng cặp positive so với item chưa quan sát; ghi sampling, dimension, regularization, epochs/dừng. Item chưa quan sát vẫn không là negative chắc chắn.
2. **New-user fold-in:** giữ item factors cố định, chỉ tối ưu vector user từ support; không lấy embedding test user đã được fit hoặc dùng query.
3. **Hybrid cố định:** `score = α × content_scaled + (1−α) × collaborative_scaled`. Chốt quy tắc scale và chọn α bằng validation.
4. **Hybrid theo lịch sử:** thử `α(n)=a/(a+n)`, a chọn bằng validation; n=0 fallback riêng. Không gọi công thức này là thuật toán mới.
5. **Reranking:** Top-M rồi MMR/phạt similarity nội dung để chọn Top-K; hệ số chọn trên validation. Kiểm game hidden/support không quay lại.
6. **Ablation:** tách đóng góp content/collaborative, fixed/adaptive weight, có/không reranking; giữ protocol/catalog/common cases để so sánh công bằng.
7. **Seeds 42/43/44:** lưu từng run, mean/std, phân tích cohort và failure cases; không chọn seed đẹp hoặc loại kết quả giảm chất lượng.
8. **Final evaluation:** xác định và khóa protocol/config cho M6, công khai việc M1 test đã xem. Đổi dataset/catalog phải version và chạy lại mọi baseline, không ghép bảng khác độ khó thành so sánh trực tiếp.

Chưa đo: chất lượng BPR/hybrid/MMR, lợi ích tags onboarding, cold-item, multi-seed/uncertainty, đánh giá người dùng thật, API p50/p95/throughput/error rate, isolated per-model RAM. Chưa có cơ sở tuyên bố hiệu quả kinh doanh, A/B test hoặc cải thiện so với baseline.

## 12. Bản đồ code, dữ liệu và evidence

| Thành phần | File/thư mục |
|---|---|
| Khảo sát, validate, cleaning, sample | `scripts/survey_data.py`, `configs/m0.json`, `configs/m1-data.json` |
| Split, nested support/query, cohort audit | `ml/data.py` |
| Popular, TF-IDF, ItemCF, save/load | `ml/models.py` |
| Recall/NDCG, aggregation, coverage/ILD | `ml/metrics.py`, `ml/evaluation.py` |
| Điều phối pipeline, tuning/config lock | `ml/run.py`, `configs/m1.json` |
| EDA | `ml/plots.py` |
| Audit và tests | `scripts/verify_m1.py`, `scripts/check_m1.py`, `tests/test_m1.py` |
| Benchmark | `scripts/benchmark_m3.py`, `scripts/report_m3.py` |
| Online adapter / import catalog và metrics | `backend/app/recommender.py`, `backend/seed.py` |
| Raw và processed local | `data/raw`, `data/processed/m1` |
| Model/splits/cases/per-user predictions | `artifacts/m1/20260915T050327853533Z-seed42` |
| Config/trials/selection/metrics/cohorts/manifests | `experiments/m1/20260915T050327853533Z-seed42` |
| Phương pháp và giới hạn chi tiết | `docs/research/{protocol,data-card,model-card,results,midterm-report}.md` |

NPZ/JSON artifacts và raw không nằm trong gói source. `experiments/m1/latest.json` là pointer có thể đổi; khi viết báo cáo cần ghi run ID cụ thể. Hai run M1 cùng config đã được đối chiếu metrics/cohorts/splits/features/CF, không coi đó là multi-seed.

## 13. Lệnh tái lập

Chạy từ project root, Python 3.11, dependencies pin trong lockfile. Chỉ cần ML thì không cần Docker/GPU:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.lock
powershell -ExecutionPolicy Bypass -File scripts/download_data.ps1
.venv\Scripts\python.exe -m ml.run
.venv\Scripts\python.exe -m scripts.verify_m1
.venv\Scripts\python.exe -m pytest tests/test_m1.py -q
```

Pipeline tạo run mới; không đổi tên thành run giữa kì cũ. Trên máy nhận source, tái tạo artifacts trước, lấy run ID mới và dùng `scripts.benchmark_m3 --run <run_id>` nếu benchmark. Cài toàn website theo [BAN_GIAO](../../BAN_GIAO.md), dùng `backend/requirements.lock` và cấu hình MODEL_RUN_ID. Không gửi `.env` hoặc DB accounts cùng source.

## 14. Dàn ý trình bày học thuật

1. Vấn đề ít lịch sử; phân biệt user mới, lịch sử ngắn quan sát và mô phỏng cắt lịch sử.
2. Nguồn dữ liệu thật, nhãn positive, cleaning/join, EDA và sparsity.
3. Ba baseline và cách xây profile từ support.
4. Protocol user-disjoint, nested support/query, common catalog và validation tuning.
5. Recall/NDCG, coverage/ILD, bảng kết quả thật và kết quả không cải thiện.
6. Kiến trúc offline → artifacts → API → UI và explanation từ feature contributions.
7. Benchmark với phạm vi đo; giới hạn bias, một seed, dữ liệu lịch sử, thiếu đánh giá người dùng thật.
8. M4/M6: BPR fold-in, hybrid, reranking, ablation, multi-seed và final protocol.

Khi bảo vệ, có thể khẳng định đã xây và kiểm chứng pipeline nghiên cứu cùng sản phẩm phục vụ gợi ý. Không khẳng định mô hình cá nhân hóa tốt hơn Popular, score là xác suất, dataset đại diện mọi người chơi, hoặc toàn bộ đồ án cuối kì đã hoàn thành.
