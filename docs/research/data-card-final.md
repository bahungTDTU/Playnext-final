# Data card F2 — context đã đo/nghiệmthu, 21/10/2026

Dataset logical ID `ucsd-steam-v1-full-f2-20261004` giữ theo frozenplan; execution21/10. Primary `f2-l-20261021-a`, replay `f2-l-20261021-replay`, acceptedmanifest trong `output/final/f2/20261021-context/verification.json`. [Report đầy đủ](../testing/f2-context-20261021.md), [bản đồ liên môn](final-interdisciplinary-map.md).

Actual fullV1: **25.485users/2.869joineditems/47.492positivepairs**, giữ user0/no k-core; accepted F1Parquet compact projection, không source/download/Spark mới. Perseed train17.839/validation3.822/test3.824 users. Protocolv1/nested support1/3/5/samequery/fullcandidates trừprovidedsupport; train metadata chỉtags/genres, khôngtitle/review/query. F3 trainingloader chỉtrainfiles/CSR với acceptedmanifesthash.

| Seed | Train users | Catalog | Train pairs | CSR bytes | Common validation | Common test |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 17839 | 2434 | 33215 | 469940 | 166 | 175 |
| 43 | 17839 | 2443 | 33023 | 467636 | 182 | 161 |
| 44 | 17839 | 2483 | 33569 | 474188 | 139 | 174 |

Counts là post-split/post-catalog thật, không lấy boundsF1 làm sốcases. Common test từ historyeligible219/200/197 bị loại support-outside41/36/22 và empty-query3/3/1, còn175/161/174. Short-observed test support1:1239/1280/1195; support3:294/325/280; support5 unavailable. Zero-history fallback riêng, không query-derivedtags hoặc rankingtargets giả. Chi tiết36rows ở `output/final/f2/20261021-context/retention.json`.

37payloadhashes exact giữa primary/replay,12.098candidate descriptors audited/run;11F2/98regressiontests PASS vàresourcegates đạt. Datasetprimary36.341.723bytes; CSR chỉ469.940/467.636/474.188bytes. Train sparsity khoảng99,924%, tagcoverage2433/2434,2443/2443,2483/2483; genrecoverage2362/2434,2369/2443,2406/2483. Raw cleaning/date/label/source policy ở archive bên dưới vẫn giữ.

**F3 modelquality/encoding/training/evaluation chưa đo trên context này.** New split/source đã explored không là untouchedfinaltest; history truncation không chứng minh userinactive ngoàiđời. Static review positives khác ownedgames/realpreferences; catalogfiltering cóselectionbias. Không compare oldM1metrics với F2 như algorithmgain, không claim millionrow/multinode hoặc per-modelRAM/APIlatency. Website vẫn dùng acceptedoldcatalog/models. WholeM5/M6/F3–F7 cònmở.

## Archive: bản thiết kế05/10, các mục CHƯA CHẠY dưới đây là lịch sử

# Data card F2 — DRAFT, context CHƯA CHẠY, 05/10/2026

Dataset ID dự kiến `ucsd-steam-v1-full-f2-20261004`, frozen plan `configs/final/f2-l.json`. **Chưa có dataset manifest/CSR/splits/cases/candidates F2 published**, chưa model fit/evaluation. [Bàn giao F2](../testing/f2-report.md) và `output/final/f2/20261004-context/preparation-check.json` ghi giới hạn. Tên card "final" mô tả phạm vi cuối kì, không tuyên bố nghiệm thu final test.

## Nguồn đã kiểm ở F0/F1

UCSD Steam reviews V1 + metadata V2 theo Steam app ID, hashes giữ nguyên:

| Input | Bytes | SHA-256 |
|---|---:|---|
| australian_user_reviews.json.gz | 6.935.922 | a934bf74d8579bb25bc7bf24e652a87e2ccc91064e429a4cb4af5809178687a8 |
| steam_games.json.gz | 2.740.516 | 717f4653a26585fec8f463f59311a654127c2ed66b07b9f78b4c0ce64961c740 |

Trang nguồn có links V1/V2 và yêu cầu cite nghiên cứu tương ứng; không lấy thống kê tổng V2 trên trang làm counts V1 local. [UCSD Steam source](https://cseweb.ucsd.edu/~jmcauley/datasets.html#steam_data) được đọc lại trong lượt này. Chưa xác minh quyền phân phối lại raw; không gọi public-domain/open-license, không export raw reviews/handles trong gói.

Reviews source:25.799 raw-user rows/25.485 unique valid users,59.305 observations,52.473 true/6.832 false; duplicate-pair surplus874, observed conflicts0. Metadata32.135 rows/2 invalid IDs/1 duplicate. Joined positives47.492/2.869 items;2.358 users zero-positive,13.104 users one-positive. 49.186 dates đầy đủ/10.119 incomplete; không suy năm. **Các số này là F0/F1 measured toàn nguồn**, không phải F2 train counts hoặc test cases.

Positive `recommend is True`, loại whole pair khi nhãn mâu thuẫn; dedup/join deterministic, first valid metadata source row. Features chỉ tags/genres; no descriptions đã được audit, không review/query/title/sentiment/hours như feature mô hình. Full-user sampling L giữ mọi observation trước clean, không k-core/prefix. Bridge F2 dự kiến từ canonical đọc lại Parquet F1; byte32MiB/rows100k gates, không raw collection.

## Protocol dự kiến, giữ v1

- Seeds42/43/44, user-disjoint70/15/15, floor train/validation, remainder test; không đổi users/seed vì kết quả xấu. User0 giữ trong inventory và empty train rows.
- Catalog chỉ joined items có positive train; TF-IDF/vocabulary/IDF/popularity/item similarity/BPR phải fit train-only ở F3. Training adapter chỉ metadata tags/genres của train catalog và CSR train users; không held-out cases.
- Common≥6 histories:5-item support pool, query phần còn lại, prefixes1/3/5, same query/users; lọc toàn5 support pool theo train catalog, query ngoài catalog báo rõ. Short-observed2–5 positive tách riêng theo k+1..5; không support5.
- Full common catalog candidates trừ provided support only, lexical source_id tie-break; candidates policy/hashes chung cho mọi family. Không query-derived onboarding tags hoặc query để lọc fold-in negatives. Zero-history fallback riêng, không ranking target giả.
- Random review holdout là static historical development evaluation, không dự báo tương lai. M1/M4/semantic test đã xem; sample/split mới không tạo untouched final test.

## Số liệu F2 còn thiếu

Train/validation/test user IDs và counts thực; catalog/pairs/CSR bytes/sparsity mỗi seed; metadata feature coverage; common/short retention, support/query out-of-catalog và query-empty reasons; candidates hashes; time/RSS; replay; leakage tests; model metrics đều **chưa đo**. Không dùng F1 eligibility10.023/3.584/1.365 làm số final test cases. Card sẽ cập nhật từ manifests/audit/figures khi gate đạt.

Giới hạn: lịch sử review khác snapshot catalog, selection bias về người viết review; max history10 có thể do thu thập, chưa xác minh nguyên nhân. Pseudonym SHA256 không là chứng nhận ẩn danh. Unobserved items không phải negatives thật. L chỉ59.305 raw observations, không million-row/multi-node dataset; ba seeds không là ba dataset độc lập. Model quality/AI benefit chưa có kết quả trên context này.
