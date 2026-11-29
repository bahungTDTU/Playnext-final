# Đối chiếu Playnext với 7 bộ slide Data Mining

**Lưu ý cập nhật21/10:** bảng này ghi trạng thái trước course extension15/10. Apriori và K-means đã được bổ sung sau lần khảo sát này; xem [model card](course-extension-model-card.md) và [rà soát lý thuyết hiện tại](theory-algorithm-audit-20261021.md). Các nhận định “chưa có” bên dưới là lịch sử, không phải trạng thái cuối kì hiện tại. Không sửa phạm vi giữa kì.

**Ngày kiểm: 15/10/2026. Phạm vi: đọc slide, kiểm code/artifacts và đánh giá mức áp dụng; không bổ sung thuật toán.**

## 1. Kết luận

Playnext **có áp dụng kiến thức data mining thực chất**, mạnh nhất ở quy trình KDD, khảo sát dữ liệu thưa, làm sạch/tích hợp/lấy mẫu, biểu diễn đặc trưng, cosine similarity và thiết kế đánh giá. Tuy nhiên, **chưa bao gồm toàn bộ nội dung môn học**: ba khoảng trống chính là frequent-itemset/association-rule mining, supervised classification và clustering.

Bản giữa kì M0-M3 có Popular, Content TF-IDF và ItemCF. Bản cuối kì có thêm BPR/fold-in, hybrid/MMR, pretrained semantic embeddings và ETL PySpark F1. Những nâng cấp này mở rộng ML/AI/data engineering nhưng **không tự thay thế các thuật toán còn thiếu trong slide**. F2 context trên dữ liệu mở rộng vẫn NOT RUN; chưa nghiệm thu M5/M6.

Đây là **bảng bao phủ kiến thức**, không phải điểm môn học, phần trăm hoàn thành đồ án hay kết luận đáp ứng rubric của giảng viên. Slide Intro p2 nói hiểu bài toán, solution/algorithm và demo; không yêu cầu phải cài toàn bộ thuật toán trong 7 chương. Không dùng một slide lịch đánh giá để thay thế đề giao đồ án riêng của nhóm.

## 2. Cách kiểm và ranh giới bằng chứng

- Đã đọc text của **513/513 trang**, gồm cả phụ lục, references và surplus slides. Đã render và xem trực tiếp **50 trang ít text** để đọc biểu đồ/công thức/ảnh. Không tuyên bố đã kiểm layout hình ảnh của toàn bộ 513 trang.
- Số trang bên dưới là **trang vật lý của PDF, bắt đầu từ 1**. Một dòng gộp một họ kiến thức; không tính số dòng thành tỷ lệ phủ chương hoặc tỷ lệ điểm.
- Midterm: [snapshot reviewed 04/10, M0-M3](<D:/Data mining/submissions/midterm-20261004/project/README.md>). Final: [workspace cuoi-ki](<D:/Data mining/cuoi-ki/STATUS.md>). Không sửa snapshot, ZIP, báo cáo nộp hoặc dữ liệu/model.
- Đã đọc implementation, tests và recorded manifests/metrics; dùng AST inventory trên ml/scripts/tests/backend để hỗ trợ xác định họ thuật toán còn thiếu. Scan tên không phải bằng chứng phủ mọi code ngoài phạm vi này.
- **Kiểm mới trong lượt này:** audit M1 đã lưu, không train: 3.138 cases, 9.414 predictions, 36 aggregate rows PASS; kiểm hash inputs/artifacts/reports, splits, train-only catalog, support/query, candidates, metrics và validation selection. Output mới tách riêng, không ghi đè run cũ.
- M4/semantic/F1: đối chiếu code và acceptance đã lưu; không replay/train lại hoặc chạy Spark trong lượt audit. Các con số của chúng là kết quả đã ghi trước đây, không phải phép đo mới hôm nay. Không chạy app/browser/database tests trong lượt này.

**Nhãn:** Đã áp dụng = có phương pháp/khái niệm thực sự trong pipeline; Một phần = chỉ các mục nêu rõ đã có; Chỉ liên hệ = giống một ý tưởng nhưng khác thuật toán/tác vụ; Chưa triển khai = không thấy implementation/output trong phạm vi đã kiểm. “Chưa” không có nghĩa phải thêm mới đạt yêu cầu đề tài.

## 3. Tổng quan theo bài

| Bài | Trang | Mức liên hệ với dự án | Nhận xét |
|---|---:|---|---|
| Lec. 1-2: Introduction to Data Mining | 56 | Khớp rõ về quy trình | KDD, dữ liệu -> baseline -> đánh giá -> website; chưa phủ mọi loại tác vụ. |
| Lec. 3-4: Getting to Know Your Data | 62 | Khớp rõ, còn thiếu phương pháp | Kiểu dữ liệu, sparsity, histogram và cosine; chưa có Q-Q/correlation/Jaccard/mixed distances. |
| Lec. 5-6: Data Preprocessing | 60 | Khớp rõ với pipeline thực tế | Cleaning/integration/dedup/sampling/feature creation; final thêm min-max score và Spark; chưa PCA/ChiMerge/outlier models. |
| Lec. 7-8: Pattern Mining | 73 | Một độ đo đã áp dụng; miners chưa có | ItemCF binary cosine liên hệ đúng p62; chưa Apriori/FP-Growth/ECLAT, luật support-confidence-lift. |
| Lec. 9-10: Classification | 81 | Khớp phương pháp đánh giá, chưa classifier | Holdout/validation/model selection; chưa trees/Naive Bayes/rule classifiers/ensembles/confusion metrics. |
| Lec. 11-12: Classification Advanced | 78 | Ít trùng trực tiếp | Final dùng pretrained neural representation; chưa SVM/ANN classifier/kNN classifier/associative classification. |
| Lec. 13-14: Clustering | 103 | Chưa triển khai | Có vector đầu vào tiềm năng nhưng chưa cluster assignments, K-means/DBSCAN/hierarchy hoặc cluster metrics. |

## 4. Ma trận chi tiết

Dẫn chứng là code/số liệu hiện có; với thuật toán chưa có, xem thêm inventory ở mục 8. Nhãn “Đã áp dụng” ở một dòng không có nghĩa áp dụng mọi phương pháp trong cả chương.

### 4.1. Lec. 1-2: Introduction to Data Mining

| ID / trang PDF | Kiến thức | Giữa kì | Cuối kì | Đối chiếu và bằng chứng |
|---|---|---|---|---|
| T01 / 17-22 | Data mining/KDD: cleaning -> selection -> mining -> evaluation | Đã áp dụng | Đã áp dụng | Có pipeline và kết quả thật; ứng dụng xếp hạng gợi ý game là một ứng dụng data mining. Website chỉ là lớp trình diễn.<br>[midterm/scripts/survey_data.py:75](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:75>); [midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [midterm/ml/evaluation.py:6](<D:/Data mining/submissions/midterm-20261004/project/ml/evaluation.py:6>); [final/output/course-audit/20261015/m1-readonly-verification.json:1](<D:/Data mining/cuoi-ki/output/course-audit/20261015/m1-readonly-verification.json:1>) |
| T02 / 20,47,53-54 | Kiến trúc dữ liệu, đánh giá, tương tác, hiệu năng và riêng tư | Một phần | Một phần | Có tách offline/API, manifest, pseudonym và benchmark; chưa suy ra đạt toàn bộ scalability, privacy hoặc user study. Hash user ID không phải bảo đảm ẩn danh không thể đảo ngược.<br>[final/docs/research/protocol.md:1](<D:/Data mining/cuoi-ki/docs/research/protocol.md:1>); [final/output/course-audit/20261015/m1-readonly-verification.json:1](<D:/Data mining/cuoi-ki/output/course-audit/20261015/m1-readonly-verification.json:1>); [final/docs/research/m4-model-card.md:29](<D:/Data mining/cuoi-ki/docs/research/m4-model-card.md:29>); [final/output/final/f1-scale/20261004T145500Z/verification.json:1](<D:/Data mining/cuoi-ki/output/final/f1-scale/20261004T145500Z/verification.json:1>) |
| T03 / 27-29,38-46 | Phạm vi tác vụ: association/classification/regression/clustering/anomaly/sequence | Một phần | Một phần | Đã làm recommendation/ranking, chưa triển khai đầy đủ các họ tác vụ được giới thiệu. Các chương sau ghi khoảng trống cụ thể.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [final/ml/advanced.py:98](<D:/Data mining/cuoi-ki/ml/advanced.py:98>); [final/ml/semantic.py:38](<D:/Data mining/cuoi-ki/ml/semantic.py:38>) |
| T04 / 47,53-54 | Patternevaluation/interestingness/validity trên dữ liệu mới | Một phần | Một phần | Có validation và development-test, coverage/ILD và giữ kết quả âm. Chưa có subjective interestingness/user utility hoặc final untouched test.<br>[midterm/ml/data.py:7](<D:/Data mining/submissions/midterm-20261004/project/ml/data.py:7>); [midterm/ml/run.py:75](<D:/Data mining/submissions/midterm-20261004/project/ml/run.py:75>); [midterm/ml/evaluation.py:6](<D:/Data mining/submissions/midterm-20261004/project/ml/evaluation.py:6>); [final/docs/research/m4-model-card.md:29](<D:/Data mining/cuoi-ki/docs/research/m4-model-card.md:29>) |

### 4.2. Lec. 3-4: Getting to Know Your Data

| ID / trang PDF | Kiến thức | Giữa kì | Cuối kì | Đối chiếu và bằng chứng |
|---|---|---|---|---|
| T05 / 3-9 | Data objects/attributes: record, transaction, binary, nominal, numeric | Đã áp dụng | Đã áp dụng | Có review records, user-item positive baskets, nhãn recommend bool, tags/genres nominal và count numeric; không lấy title/ID làm đại lượng liên tục.<br>[midterm/scripts/survey_data.py:41](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:41>); [midterm/experiments/m1-data/survey.json:1](<D:/Data mining/submissions/midterm-20261004/project/experiments/m1-data/survey.json:1>); [midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [midterm/ml/models.py:14](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:14>) |
| T06 / 4,48 | Data matrix, dimensionality và sparsity | Đã áp dụng | Đã áp dụng | CSR user-item và item-feature; M1 train 14.000 x 2.235 với 26.174 nonzero, sparsity ~99,916%.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [midterm/experiments/m1/20260915T050327853533Z-seed42/data_summary.json:1](<D:/Data mining/submissions/midterm-20261004/project/experiments/m1/20260915T050327853533Z-seed42/data_summary.json:1>) |
| T07 / 10-16 | Thống kê mô tả: count/min/max/mean so với median/quartiles/variance | Một phần | Một phần | Survey ghi count/min/max/mean/histogram; M4 thêm mean/sample SD theo seed. Không coi đã có bộ median/IQR/boxplot/normality cho mọi thuộc tính.<br>[midterm/scripts/survey_data.py:57](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:57>); [midterm/experiments/m1-data/survey.json:1](<D:/Data mining/submissions/midterm-20261004/project/experiments/m1-data/survey.json:1>); [final/scripts/report_m4.py:30](<D:/Data mining/cuoi-ki/scripts/report_m4.py:30>) |
| T08 / 17-24 | Histogram, bar chart; quantile/Q-Q/scatter/correlation | Một phần | Một phần | Có histogram popularity, history bars, top tags, retention và feature coverage. Chưa có Q-Q/quantile/correlation/scatter analysis thành một pipeline kiểm chứng.<br>[midterm/ml/plots.py:9](<D:/Data mining/submissions/midterm-20261004/project/ml/plots.py:9>) |
| T09 / 25-46 | Pixel/projection/icon/hierarchical/complex-data visualization | Chưa triển khai | Chưa triển khai | Chưa có parallel coordinates, Chernoff faces, treemap, cone tree hoặc graph-mining visualization. Không bắt buộc thêm chỉ để phủ hết ví dụ.<br>[midterm/ml/plots.py:9](<D:/Data mining/submissions/midterm-20261004/project/ml/plots.py:9>) |
| T10 / 47-48,59-60 | Similarity/dissimilarity và cosine vector | Đã áp dụng | Đã áp dụng | TF-IDF profile và ItemCF dùng L2 + dot product; semantic tiếp tục cosine trên embedding. Có dùng similarity thực tế để ranking.<br>[midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>); [midterm/ml/models.py:74](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:74>); [final/ml/semantic.py:38](<D:/Data mining/cuoi-ki/ml/semantic.py:38>) |
| T11 / 49-51,53-58 | Nominal/binary Jaccard, Minkowski/Euclidean/Manhattan, ordinal/mixed distances | Chưa triển khai | Chưa triển khai | Không thấy triển khai các độ đo này trong pipeline. Popularity count không phải Jaccard; dot product latent BPR không tự là Euclidean distance.<br>[midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |
| T12 / 52 | Z-score/mean absolute deviation standardization | Chưa triển khai | Chưa triển khai | L2 vector normalization và candidate-wise min-max score là hai phép khác z-score; không có standardization theo mean/std trong pipeline hiện tại.<br>[midterm/ml/models.py:39](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:39>); [final/ml/advanced.py:88](<D:/Data mining/cuoi-ki/ml/advanced.py:88>) |

### 4.3. Lec. 5-6: Data Preprocessing

| ID / trang PDF | Kiến thức | Giữa kì | Cuối kì | Đối chiếu và bằng chứng |
|---|---|---|---|---|
| T13 / 3-6,11 | Data quality: missing/inconsistent/duplicate/schema checks | Đã áp dụng | Đã áp dụng | Kiểm ID, bool, duplicate pairs, label conflicts, ngày không đủ năm, metadata coverage; Spark có typed schema và audit. Không suy ra đã giải quyết mọi dạng noisy data.<br>[midterm/scripts/survey_data.py:75](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:75>); [midterm/scripts/survey_data.py:48](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:48>); [midterm/experiments/m1-data/survey.json:1](<D:/Data mining/submissions/midterm-20261004/project/experiments/m1-data/survey.json:1>); [final/scripts/spark_f1.py:14](<D:/Data mining/cuoi-ki/scripts/spark_f1.py:14>) |
| T14 / 7-8 | Missing data: loại/giữ null so với mean/class/predictive imputation | Một phần | Một phần | Thiếu ID/metadata xử lý bằng exclusion có thống kê; ngày thiếu năm giữ null, metadata rỗng có fallback. Không mean/Bayes imputation. Không điền 0 cho unknown interaction rồi gọi đó là dislike thật.<br>[midterm/scripts/survey_data.py:41](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:41>); [midterm/scripts/survey_data.py:48](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:48>); [midterm/scripts/survey_data.py:143](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:143>); [midterm/ml/models.py:74](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:74>) |
| T15 / 9-10 | Noise smoothing, binning, regression/clustering outlier detection | Chưa triển khai | Chưa triển khai | Đã kiểm dữ liệu sai kiểu/không nhất quán, nhưng chưa có smoothing bằng bins/regression hoặc phát hiện outlier bằng clustering. Histogram để EDA không phải smoothing dữ liệu.<br>[midterm/scripts/survey_data.py:75](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:75>); [midterm/ml/plots.py:9](<D:/Data mining/submissions/midterm-20261004/project/ml/plots.py:9>) |
| T16 / 12-13 | Data integration, entity identification, redundancy/deduplication | Đã áp dụng | Đã áp dụng | Join reviews với metadata bằng source_id; first valid metadata row, user-item dedup và conflict exclusion; có kiểm counts/parity.<br>[midterm/scripts/survey_data.py:143](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:143>); [midterm/scripts/survey_data.py:75](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:75>); [final/scripts/spark_f1.py:14](<D:/Data mining/cuoi-ki/scripts/spark_f1.py:14>) |
| T17 / 14-20 | Chi-square, Pearson correlation, covariance để phân tích redundancy | Chưa triển khai | Chưa triển khai | ItemCF cosine không phải Pearson, covariance hay chi-square. Chưa thấy kiểm định tương quan và p-value tương ứng.<br>[midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |
| T18 / 21-22,32-34 | Reduction, feature selection/creation, curse of dimensionality | Một phần | Một phần | Chọn tags/genres, tạo namespace, vector thưa, giới hạn top neighbors; final có latent/semantic representations. Chưa có sequential feature selection; không gọi factorization/embedding là PCA.<br>[midterm/ml/models.py:14](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:14>); [midterm/ml/models.py:39](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:39>); [final/docs/research/semantic-model-card.md:9](<D:/Data mining/cuoi-ki/docs/research/semantic-model-card.md:9>) |
| T19 / 23-31 | Wavelet/Haar/DWT và PCA | Chưa triển khai | Chưa triển khai | Không có PCA hoặc wavelet fit/transform/artifact; MiniLM và BPR là những kỹ thuật khác.<br>[final/docs/research/semantic-model-card.md:9](<D:/Data mining/cuoi-ki/docs/research/semantic-model-card.md:9>); [final/ml/advanced.py:20](<D:/Data mining/cuoi-ki/ml/advanced.py:20>) |
| T20 / 35-40 | Numerosity reduction: regression/log-linear/histogram/clustering | Chỉ liên hệ | Chỉ liên hệ | Có histogram để mô tả phân phối, không dùng nó thay dữ liệu hoặc tạo mô hình regression/clustering để nén dữ liệu.<br>[midterm/ml/plots.py:9](<D:/Data mining/submissions/midterm-20261004/project/ml/plots.py:9>); [midterm/scripts/survey_data.py:57](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:57>) |
| T21 / 41-44 | Sampling: random without replacement; stratified/cluster sampling | Đã áp dụng | Đã áp dụng | Đã dùng uniform random sample không hoàn lại trên unique users, giữ trọn lịch sử positive đã clean của selected users. Không phải stratified/cluster sampling, không k-core ép bỏ user ít lịch sử.<br>[midterm/scripts/survey_data.py:148](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:148>) |
| T22 / 45-47 | Data cube aggregation và lossy/lossless compression | Chỉ liên hệ | Chỉ liên hệ | Có aggregate count, NPZ/Parquet cho lưu trữ; không có OLAP cube hay thí nghiệm compression/accuracy như một phương pháp data reduction.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [final/scripts/spark_f1.py:14](<D:/Data mining/cuoi-ki/scripts/spark_f1.py:14>) |
| T23 / 48-49 | Data transformation và normalization | Một phần | Đã áp dụng | Giữa kì có casefold/dedup tags và L2, khác các công thức z-score/min-max trong slide. Cuối kì dùng trực tiếp min-max để trộn ranking scores trên candidate hợp lệ, không phải chuẩn hóa raw numeric attributes.<br>[midterm/ml/models.py:14](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:14>); [midterm/ml/models.py:39](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:39>); [final/ml/advanced.py:88](<D:/Data mining/cuoi-ki/ml/advanced.py:88>) |
| T24 / 50-58 | Discretization/ChiMerge/concept hierarchy | Chưa triển khai | Chưa triển khai | Nhóm support 1/3/5 là protocol đặt trước, không phải học discretization; tags và genres nguồn chưa được xây concept hierarchy.<br>[midterm/ml/data.py:16](<D:/Data mining/submissions/midterm-20261004/project/ml/data.py:16>); [midterm/ml/models.py:14](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:14>) |

### 4.4. Lec. 7-8: Pattern Mining

| ID / trang PDF | Kiến thức | Giữa kì | Cuối kì | Đối chiếu và bằng chứng |
|---|---|---|---|---|
| T25 / 3-6 | Transactions/itemsets và support/confidence của association rules | Chỉ liên hệ | Chỉ liên hệ | Có positive game baskets/counts/co-occurrence. Chưa sinh frequent itemsets hoặc rules, chưa có minsupport/minconfidence. Support user 1/3/5 là một khái niệm khác support(itemset).<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |
| T26 / 7-8,45-48 | Closed/maximal frequent patterns, CLOSET/CHARM/MaxMiner | Chưa triển khai | Chưa triển khai | Chưa có miners, closed/maximal sets hoặc output kiểm chứng.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T27 / 11-19 | Apriori: downward closure, join/prune, candidate counting | Chưa triển khai | Chưa triển khai | Không có Apriori candidate generation/pruning hoặc min-support search. Chọn top-N similarity không phải Apriori pruning.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T28 / 20-25 | Hash/partition/sampling/DIC cải tiến Apriori | Chưa triển khai | Chưa triển khai | Có random sample dữ liệu nhưng không nằm trong một Apriori algorithm; không tính là đã triển khai Apriori sampling/DIC.<br>[midterm/scripts/survey_data.py:148](<D:/Data mining/submissions/midterm-20261004/project/scripts/survey_data.py:148>) |
| T29 / 27-40 | FP-tree/FP-Growth, conditional pattern bases/trees | Chưa triển khai | Chưa triển khai | Không có FP-tree hoặc FPGrowth. Dùng PySpark ETL không có nghĩa đã dùng pyspark.ml.fpm.FPGrowth.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [final/scripts/spark_f1.py:14](<D:/Data mining/cuoi-ki/scripts/spark_f1.py:14>) |
| T30 / 43 | ECLAT/vertical TID-set intersections | Chưa triển khai | Chưa triển khai | Sparse matrix multiplication tạo pair cosine khác với ECLAT mở rộng frequent itemsets.<br>[midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |
| T31 / 49-59,65-66 | Rule visualization, support-confidence pitfalls, lift/chi-square/imbalance | Chưa triển khai | Chưa triển khai | Chưa có rule artifacts, rule network hoặc lift/chi-square/IR/Kulczynski để chấm luật. Coverage/ILD không thay được các độ đo đó.<br>[midterm/ml/evaluation.py:6](<D:/Data mining/submissions/midterm-20261004/project/ml/evaluation.py:6>) |
| T32 / 60-64 | Cosine co-occurrence/null-invariant measure | Đã áp dụng | Đã áp dụng | Với binary X: cosine(A,B)=n(A∩B)/sqrt(n(A)n(B))=support(A∪B)/sqrt(support(A)support(B)), đúng liên hệ p62. Đây là độ đo đã dùng, không phải đầy đủ frequent-pattern mining; chưa có thí nghiệm null-invariance riêng.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |

### 4.5. Lec. 9-10: Classification

| ID / trang PDF | Kiến thức | Giữa kì | Cuối kì | Đối chiếu và bằng chứng |
|---|---|---|---|---|
| T33 / 4-8 | Supervised classification và numeric prediction vs ranking | Chỉ liên hệ | Chỉ liên hệ | Có học tín hiệu từ dữ liệu và holdout nhưng output là thứ tự game; chưa định nghĩa classifier dự đoán class hoặc regressor dự đoán rating số.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [final/ml/advanced.py:20](<D:/Data mining/cuoi-ki/ml/advanced.py:20>); [midterm/ml/metrics.py:5](<D:/Data mining/submissions/midterm-20261004/project/ml/metrics.py:5>) |
| T34 / 10-20,23-29,80-81 | Decision trees, entropy/IG/gain ratio/Gini, CHAID/SLIQ/RainForest/BOAT | Chưa triển khai | Chưa triển khai | Chưa có tree induction, impurity split, pruning hoặc tree model artifact.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T35 / 21-22 | Overfitting, pruning và model selection | Một phần | Một phần | Có validation chọn neighbors; final thêm L2 regularization và grids. Đã áp dụng nguyên tắc kiểm soát fit, chưa có tree pre/post-pruning.<br>[midterm/ml/run.py:75](<D:/Data mining/submissions/midterm-20261004/project/ml/run.py:75>); [final/docs/research/m4-model-card.md:29](<D:/Data mining/cuoi-ki/docs/research/m4-model-card.md:29>) |
| T36 / 31-39 | Bayes theorem/MAP/Naive Bayes/Laplace smoothing | Chưa triển khai | Chưa triển khai | Không có Naive Bayes classifier/Laplace class likelihoods; tên Bayesian Personalized Ranking không biến BPR thành Naive Bayes.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [final/ml/advanced.py:20](<D:/Data mining/cuoi-ki/ml/advanced.py:20>) |
| T37 / 41-46 | Rule-based classification/sequential covering | Chưa triển khai | Chưa triển khai | Chưa có học IF-THEN classification rules; fallback if trong code không phải rule induction.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T38 / 48-52,60,78-79 | Confusion matrix/Accuracy/Precision/Recall/F1/ROC; numeric MAE/MSE | Chỉ liên hệ | Chỉ liên hệ | Có Recall@10 và NDCG@10 dành cho ranking, không có confusion matrix/Accuracy/F1/ROC-AUC hoặc rating MAE/RMSE. Recall cùng ý tưởng tìm relevant positives nhưng khác experimental task và denominator/context.<br>[midterm/ml/metrics.py:5](<D:/Data mining/submissions/midterm-20261004/project/ml/metrics.py:5>); [midterm/ml/evaluation.py:6](<D:/Data mining/submissions/midterm-20261004/project/ml/evaluation.py:6>) |
| T39 / 53 | Holdout/train-test và repeated evaluation | Đã áp dụng | Đã áp dụng | User-disjoint 70/15/15 và validation trước development-test. Final 3 seed là repeated split sensitivity; không phải k-fold CV có các test folds loại trừ lẫn nhau.<br>[midterm/ml/data.py:7](<D:/Data mining/submissions/midterm-20261004/project/ml/data.py:7>); [midterm/ml/run.py:75](<D:/Data mining/submissions/midterm-20261004/project/ml/run.py:75>); [final/scripts/report_m4.py:30](<D:/Data mining/cuoi-ki/scripts/report_m4.py:30>) |
| T40 / 54-59 | Bootstrap accuracy/CI/t-tests/statistical significance | Chưa triển khai | Chưa triển khai | Chưa có bootstrap evaluation/95% CI/t-test; mean ± sample SD ba seed không phải CI. BPR resample positive pairs trong optimizer không phải bootstrap đánh giá accuracy.<br>[final/scripts/report_m4.py:30](<D:/Data mining/cuoi-ki/scripts/report_m4.py:30>); [final/docs/research/m4-model-card.md:29](<D:/Data mining/cuoi-ki/docs/research/m4-model-card.md:29>) |
| T41 / 61 | Accuracy/speed/robustness/scalability/interpretability | Một phần | Một phần | Có ranking quality, explanations, local inference benchmark và F1 ETL resource logs. Chưa đo đầy đủ API load, robustness, user utility hoặc mọi mục tiêu hệ thống.<br>[midterm/ml/evaluation.py:6](<D:/Data mining/submissions/midterm-20261004/project/ml/evaluation.py:6>); [final/docs/research/m4-model-card.md:29](<D:/Data mining/cuoi-ki/docs/research/m4-model-card.md:29>); [final/output/final/f1-scale/20261004T145500Z/verification.json:1](<D:/Data mining/cuoi-ki/output/final/f1-scale/20261004T145500Z/verification.json:1>) |
| T42 / 63-68 | Ensemble bagging/boosting/AdaBoost/RandomForest/class imbalance | Chưa triển khai | Chưa triển khai | Hybrid là trộn ranking scores, không phải bagging/boosting/RandomForest; popularity bias và positive-only implicit data không tự là classifier class-imbalance treatment.<br>[final/ml/advanced.py:98](<D:/Data mining/cuoi-ki/ml/advanced.py:98>) |

### 4.6. Lec. 11-12: Classification Advanced

| ID / trang PDF | Kiến thức | Giữa kì | Cuối kì | Đối chiếu và bằng chứng |
|---|---|---|---|---|
| T43 / 3-5 | Bayesian belief networks | Chưa triển khai | Chưa triển khai | Không có graphical probabilistic classifier hoặc conditional probability tables; BPR là pairwise ranking khác tác vụ này.<br>[final/ml/advanced.py:20](<D:/Data mining/cuoi-ki/ml/advanced.py:20>) |
| T44 / 7-14,78 | ANN/perceptron/backpropagation classifier | Chưa triển khai | Chỉ liên hệ | Final dùng inference của pretrained Transformer, không huấn luyện ANN classifier hoặc báo cáo backprop classification. BPR tính gradient nhưng không phải mạng ANN trong slide.<br>[final/ml/semantic.py:16](<D:/Data mining/cuoi-ki/ml/semantic.py:16>); [final/ml/advanced.py:14](<D:/Data mining/cuoi-ki/ml/advanced.py:14>); [final/docs/research/semantic-model-card.md:9](<D:/Data mining/cuoi-ki/docs/research/semantic-model-card.md:9>) |
| T45 / 18-33,74-75 | SVM/max-margin/kernels/CB-SVM | Chưa triển khai | Chưa triển khai | Không có SVM/kernel classifier. Pairwise margin của BPR không phải SVM maximum-margin objective.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [final/ml/advanced.py:20](<D:/Data mining/cuoi-ki/ml/advanced.py:20>) |
| T46 / 35-44,76-77 | Associative classification CBA/CMAR/CPAR/DDPMine | Chưa triển khai | Chưa triển khai | Không sinh class association rules hoặc frequent-pattern classifier; ItemCF cosine không đáp ứng nội dung này.<br>[midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |
| T47 / 46-50 | Lazy learning/kNN classifier/case-based reasoning | Chỉ liên hệ | Chỉ liên hệ | Có top-N item neighbors và score theo support; không có labeled training instances, majority vote hoặc kNN classification/regression task.<br>[midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>); [midterm/ml/models.py:74](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:74>) |
| T48 / 52-54 | Genetic algorithms/rough sets/fuzzy sets | Chưa triển khai | Chưa triển khai | Chưa có optimization/classifier thuộc các họ này; adaptive alpha là công thức cố định, không phải genetic/fuzzy learning.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T49 / 56-57 | Multiclass OVA/error-correcting output codes | Chưa triển khai | Chưa triển khai | Không có multiclass classifier hoặc decomposition/binary models.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T50 / 58-59 | Semi-supervised/self-training/co-training/active learning | Chưa triển khai | Chưa triển khai | Chưa có pseudo-label/cotraining hoặc query strategy chọn mẫu hỏi oracle. UI nhận likes không đủ để gọi là active learning.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>); [final/ml/semantic.py:38](<D:/Data mining/cuoi-ki/ml/semantic.py:38>) |
| T51 / 60-61 | Transfer learning/reuse pretrained representations | Chưa triển khai | Chỉ liên hệ | Có tái sử dụng encoder MiniLM đã pretrained, nên liên hệ representation transfer là hợp lý. Chưa có supervised transfer-classification experiment, domain adaptation hoặc fine-tuning.<br>[final/ml/semantic.py:16](<D:/Data mining/cuoi-ki/ml/semantic.py:16>); [final/docs/research/semantic-model-card.md:9](<D:/Data mining/cuoi-ki/docs/research/semantic-model-card.md:9>) |
| T52 / 65-73 | Surplus: regression/polynomial/GLM/model trees/predictive GUI | Chưa triển khai | Chưa triển khai | Slide đánh dấu surplus ở p65; chưa có numeric-rating regression pipeline. Website ranking không phải classifier/regressor chỉ vì có GUI.<br>[midterm/ml/metrics.py:5](<D:/Data mining/submissions/midterm-20261004/project/ml/metrics.py:5>) |

### 4.7. Lec. 13-14: Clustering

| ID / trang PDF | Kiến thức | Giữa kì | Cuối kì | Đối chiếu và bằng chứng |
|---|---|---|---|---|
| T53 / 3-11 | Cluster analysis: learned unsupervised groups, compactness/separation | Chưa triển khai | Chưa triển khai | Không có learned cluster assignments/centroids/dendrogram. Cohorts 0/1/3/5 và genre filters do người thiết kế đặt trước, không phải clustering.<br>[midterm/ml/data.py:16](<D:/Data mining/submissions/midterm-20261004/project/ml/data.py:16>); [midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |
| T54 / 13-18 | K-means/SSE/initialization/outlier sensitivity | Chưa triển khai | Chưa triển khai | Vector features/embeddings đã có nhưng chưa chạy K-means. Feature-space tồn tại không chứng minh cluster model đã tồn tại.<br>[midterm/ml/models.py:39](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:39>); [final/docs/research/semantic-model-card.md:9](<D:/Data mining/cuoi-ki/docs/research/semantic-model-card.md:9>) |
| T55 / 19-20,76-82 | K-medoids/PAM/CLARA/CLARANS | Chưa triển khai | Chưa triển khai | Không có medoid objective/optimization; p76 trở đi là slides unused in class theo p75.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T56 / 22-28,37-39 | AGNES/DIANA/linkages/dendrogram/probabilistic hierarchy | Chưa triển khai | Chưa triển khai | Chưa có hierarchical cluster construction hoặc likelihood model cho clusters.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T57 / 29-36 | BIRCH/CF-tree và CHAMELEON | Chưa triển khai | Chưa triển khai | CF của BIRCH là Clustering Feature (N,LS,SS), khác Collaborative Filtering. Chưa có CF-tree/graph partition-merge.<br>[midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |
| T58 / 41-54 | Density: DBSCAN/OPTICS/DENCLUE | Chưa triển khai | Chưa triển khai | Chưa có epsilon/minPts/core/reachability/density function hoặc noise labels.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T59 / 56-63,101-103 | Grid/subspace: STING/CLIQUE/WaveCluster | Chưa triển khai | Chưa triển khai | Chưa có grid/subspace/wavelet clustering; WaveCluster nằm phần surplus/unused.<br>[midterm/ml/models.py:20](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:20>) |
| T60 / 65-68 | Hopkins, elbow/CV chọn k, silhouette và extrinsic cluster evaluation | Chưa triển khai | Chưa triển khai | Chưa có clustering tendency/selection/quality metrics. ILD trên danh sách gợi ý khác silhouette trên cluster assignments.<br>[midterm/ml/evaluation.py:6](<D:/Data mining/submissions/midterm-20261004/project/ml/evaluation.py:6>) |
| T61 / 83-100 | Unused: ROCK, aggregation, SimRank/LinkClus/SimTree | Chưa triển khai | Chưa triển khai | Không có link-based clustering; co-occurrence item similarity không tự là SimRank/LinkClus.<br>[midterm/ml/models.py:54](<D:/Data mining/submissions/midterm-20261004/project/ml/models.py:54>) |

## 5. Những liên hệ nên giải thích trong báo cáo/thuyết trình

### 5.1. KDD và tiền xử lý là phần mạnh, có số liệu thật

Đường đi dữ liệu là raw review + metadata -> kiểm schema/ID/nhãn -> dedup/conflicts -> join -> sample users -> user-disjoint split -> train-only catalog/features -> validation tuning -> support-only inference -> development-test metrics -> website. M0 ban đầu dùng sample 5.000 user; thí nghiệm M1 dùng sample 20.000 user. Không trộn các mẫu này khi trích số liệu.

M1 seed42 có 20.000 user, 37.391 cleaned positive interactions và 2.614 game trong sample. Sau split: 14.000/3.000/3.000 user; train catalog 2.235 game, 26.174 pairs. Sparsity train = 1 - 26.174/(14.000 x 2.235) = khoảng 99,916%. Có 1.855 user 0 positive trong sample; họ không đồng nghĩa với nhóm 1/3/5-support được đánh giá ranking. Nguồn: [midterm/experiments/m1/20260915T050327853533Z-seed42/data_summary.json:1](<D:/Data mining/submissions/midterm-20261004/project/experiments/m1/20260915T050327853533Z-seed42/data_summary.json:1>).

Missing interaction chỉ là chưa quan sát, không tự chứng minh người dùng ghét game. Pipeline giữ positive observations để làm implicit recommendation; recommend=False được đếm khi audit nguồn nhưng không được dùng như một binary-classification task đã huấn luyện. Không điền nhãn test hoặc suy sở thích onboarding từ query.

### 5.2. Cosine nối hai bài học nhưng không biến ItemCF thành rule miner

Content tạo TF-IDF trên tags/genres và chuẩn hóa L2; profile là normalized sum của các game support. ItemCF dùng ma trận nhị phân X (user x item), chuẩn hóa cột và nhân để tìm similarity. Trước top-N pruning:

```text
cos(A,B) = X[:,A]^T X[:,B] / (||X[:,A]||2 ||X[:,B]||2)
         = n(users with A and B) / sqrt(n(A) n(B))
         = support({A,B}) / sqrt(support({A}) support({B}))
```

Công thức vector khớp Lec.3-4 p59-60; dạng support khớp Lec.7-8 p62. Thêm giao dịch rỗng không đổi các counts trong dạng thứ hai nên phù hợp ý tưởng null-invariant. Đây là liên hệ toán học từ implementation, **không phải kết quả thực nghiệm null-invariance đã chạy**. Sau top-N pruning theo từng hàng, neighbor graph có thể bất đối xứng dù full cosine đối xứng.

Để thành association-rule mining còn cần frequent-itemset search, ngưỡng min-support/min-confidence, sinh luật và đánh giá lift/interestingness. Repo hiện chưa có các phần đó.

### 5.3. Đánh giá có nguyên tắc chung, metric phải đúng tác vụ

Áp dụng được bài Classification ở nguyên tắc holdout, tách validation, chọn hyperparameter và kiểm dữ liệu chưa dùng fit. Dự án dùng user-disjoint split và support/query disjoint, nested 1/3/5, cùng candidates giữa các model. Đây là mô phỏng lịch sử ít, không là bằng chứng trực tiếp về người dùng ít hoạt động ngoài đời.

Recall@10 đo tỷ lệ query positives được tìm trong top10; NDCG@10 có xét vị trí. Không báo Accuracy/F1/ROC-AUC khi chưa có classification task và nhãn negatives hợp lệ. M1 development-test đã xem; không gọi là final untouched test. Ba seed M4/semantic và error bars sample SD không phải k-fold hoặc 95% confidence intervals.

### 5.4. Các mở rộng cuối kì bổ sung kiến thức nào?

- **BPR:** pairwise learning-to-rank, latent factors, regularization, negative sampling và gradient updates; user mới fold-in bằng support, item factors cố định. Không phải Naive Bayes hoặc Bayesian network dù có chữ Bayesian.
- **Hybrid/MMR:** score fusion, candidate-wise min-max, điều chỉnh theo history, relevance/diversity tradeoff và ablation. Không phải bagging/AdaBoost/RandomForest. Validation chọn MMR lambda=1 cả ba seed, nên chưa có tác dụng diversity penalty ở cấu hình được chọn.
- **MiniLM semantic:** pretrained Transformer inference, masked mean pooling, 384D/L2 và cosine profile. Có liên hệ reuse/transfer of representation, nhưng không có ANN classifier hoặc fine-tuning. Nguồn metadata không có descriptions; input là tags/genres, không được viết rằng mô hình đã hiểu review text.
- **PySpark F1:** typed ETL, SQL/window/dedup/join/aggregation, Parquet, parity/restart và tài nguyên. Đã chạy local S/M/L; L là 25.485 user, 47.492 cleaned positive pairs, 2.869 game từ 59.305 review observations, chưa phải million-row hoặc multi-node benchmark. Có PySpark không đồng nghĩa đã chạy Spark ML/FPGrowth/KMeans.

Các model cards có mốc ngày riêng; câu “PySpark chưa triển khai” trong semantic card 30/09 là lịch sử của mốc đó. Trạng thái F1 sau 04/10 lấy từ acceptance F1, không suy theo một câu cũ. F2 context trên tập mở rộng vẫn chưa chạy; chưa gắn các metric M1/M4/semantic với tập L.

Kết quả đã lưu không chứng minh model mới thắng Popular: M4 common support5 mean NDCG@10: Popular 0,155481, fixed hybrid 0,147046, BPR 0,140432. Semantic chỉ nhỉnh hơn TF-IDF ở support3 theo các mean đã ghi, không thắng toàn diện; chưa có kiểm định significance. Giữ kết quả âm. Nguồn: [final/docs/research/m4-model-card.md:29](<D:/Data mining/cuoi-ki/docs/research/m4-model-card.md:29>); [final/docs/research/semantic-model-card.md:9](<D:/Data mining/cuoi-ki/docs/research/semantic-model-card.md:9>).

## 6. Những cách diễn đạt cần tránh

| Không nên viết | Cách nói đúng với hiện trạng |
|---|---|
| “Dự án đã áp dụng Apriori/association mining vì có ItemCF.” | Đã dùng cosine đồng xuất hiện; chưa frequent-itemset/rule mining. |
| “Support 1/3/5 chính là minsupport.” | Support ở protocol là số game người dùng cung cấp; minsupport là tần suất itemset trong transactions. |
| “ItemCF là kNN classification hoặc clustering.” | ItemCF là neighborhood collaborative ranking; chưa dự đoán class hoặc học clusters. |
| “BPR là Naive Bayes; hybrid là boosting.” | BPR là pairwise ranker; hybrid hiện là weighted score fusion. |
| “Embeddings/factorization chính là PCA.” | Chúng là representation techniques khác, chưa PCA fit/transform. |
| “Đã chuẩn hóa z-score.” | Hiện có L2 vectors; final thêm min-max candidate scores. |
| “Có Recall là đã làm classifier Accuracy/F1/ROC.” | Có ranking Recall@10/NDCG@10; chưa confusion matrix classification. |
| “Ba seed là 3-fold CV; error bars là CI.” | Ba repeated split runs; báo mean/sample SD, chưa CI/significance. |
| “Cohort 0/1/3/5 hoặc nhóm genre là clusters.” | Đó là nhóm theo protocol/metadata, chưa có learned clusters. |
| “CF-tree trong BIRCH là ItemCF của dự án.” | Clustering Feature và Collaborative Filtering là hai nghĩa khác nhau. |
| “Thu thập feedback là active learning; dùng MiniLM là đã train neural classifier.” | Chưa có oracle query strategy hoặc supervised classifier training. |

## 7. Nếu muốn bám sát môn hơn: ưu tiên có mục đích

**Giữa kì:** giữ nguyên ứng dụng và kết quả M0-M3 đã đóng băng. Có thể giải thích rõ KDD/cleaning/sparsity/TF-IDF/cosine/holdout và các giới hạn trên khi thuyết trình. Không tự thêm claim thuật toán vào slide/report hoặc đổi ZIP chỉ vì một chương chưa có trong code. Lượt này không sửa các tệp nộp.

**Cuối kì, ưu tiên 1 - association-rule baseline:** phù hợp nhất với positive game baskets. Chọn một trong Apriori (dễ giải thích) hoặc FP-Growth (phù hợp mở rộng), học frequent itemsets/rules chỉ trên train users. Lưu min-support, support/confidence/lift và số rule; chọn ngưỡng bằng validation, không xem query/test để mine/tune. Gợi ý từ support dùng cùng catalog/candidates và 1/3/5 protocol với baselines, nêu fallback/no-rule coverage. Mọi run vào namespace mới; không retune các run đã xem test. Chỉ gọi hoàn thành sau có implementation, rule artifacts, leakage tests và kết quả thật; chưa thực hiện trong lượt này.

**Ưu tiên 2 - clustering phục vụ một câu hỏi cụ thể:** ví dụ nhóm game theo TF-IDF/embedding để khảo sát catalog/discovery. Chốt không gian đặc trưng và khoảng cách, chạy K-means hoặc phương pháp phù hợp; lưu cluster assignments/centroids/config, kiểm elbow/silhouette, tính ổn định và khả năng diễn giải. Nếu clusters tham gia ranking hoặc hyperparameter selection, fit và chọn tham số theo train/validation; không chọn cluster đẹp dựa trên query/test. Genre labels chỉ để diễn giải, không thay cluster evaluation. Chưa thực hiện/chưa đo.

**Ưu tiên 3 - statistical evidence và EDA khi cần:** thêm median/IQR, phân tích long tail/missingness/outlier để trả lời câu hỏi dữ liệu; nếu so sánh model cần CI/paired uncertainty analysis, phải chốt unit resampling và protocol mới trước khi chạy. Không đổi mean ± SD cũ thành CI hoặc hứa model phải thắng.

**Classification chỉ bổ sung khi có câu hỏi/rubric phù hợp:** cần một prediction target riêng, ví dụ recommend=True/False từ observations có nhãn hợp lệ; pipeline positive-only hiện tại không đủ. Không gán tất cả unobserved game thành nhãn âm thật. User-disjoint split, train-only features, confusion matrix/Precision/Recall/F1 và ROC-AUC khi nhãn/score phù hợp; version dataset/protocol riêng vì đây không phải cùng bài toán ranking. Không cần cài toàn bộ cây/NB/SVM/ANN chỉ để đếm thuật toán.

Các đề xuất này **chưa phải thay đổi kế hoạch/protocol đã phê duyệt**. Nếu triển khai trên dữ liệu L, phải hoàn tất F2 context/audit theo gate tài nguyên hiện hành, rồi mới so sánh model tại F3; không launch công việc đó trong lượt audit.

## 8. Nguồn và khả năng kiểm tra lại

| PDF người dùng cung cấp | Số trang | Trang ít text đã xem hình |
|---|---:|---:|
| [Lec. 1-2 Introduction to Data Mining.pdf](<C:/Users/LENOVO/Downloads/Lec. 1-2 Introduction to Data Mining.pdf>) | 56 | 0 |
| [Lec. 3-4 Getting to know your data.pdf](<C:/Users/LENOVO/Downloads/Lec. 3-4 Getting to know your data.pdf>) | 62 | 4 |
| [Lec. 5-6 Data preprocessing.pdf](<C:/Users/LENOVO/Downloads/Lec. 5-6 Data preprocessing.pdf>) | 60 | 16 |
| [Lec. 7-8 Pattern mining.pdf](<C:/Users/LENOVO/Downloads/Lec. 7-8 Pattern mining.pdf>) | 73 | 12 |
| [Lec. 9-10 Classification.pdf](<C:/Users/LENOVO/Downloads/Lec. 9-10 Classification.pdf>) | 81 | 3 |
| [Lec. 11-12 Classification advanced.pdf](<C:/Users/LENOVO/Downloads/Lec. 11-12 Classification advanced.pdf>) | 78 | 7 |
| [Lec. 13-14 Clustering.pdf](<C:/Users/LENOVO/Downloads/Lec. 13-14 Clustering.pdf>) | 103 | 8 |

SHA-256 của PDF và chỉ mục text từng trang: [source-manifest.json](<D:/Data mining/cuoi-ki/output/course-audit/20261015/source-manifest.json>). Bản text/render là tài liệu audit local, không phải bộ slide do dự án tự biên soạn hoặc gói public để phát lại.

- [Ma trận CSV 61 dòng](<D:/Data mining/cuoi-ki/output/course-audit/20261015/alignment.csv>) / [JSON](<D:/Data mining/cuoi-ki/output/course-audit/20261015/alignment.json>): có thể lọc theo chương/trạng thái.
- [Evidence index](<D:/Data mining/cuoi-ki/output/course-audit/20261015/evidence-index.json>): file, dòng, anchor và hash của dẫn chứng.
- [AST inventory](<D:/Data mining/cuoi-ki/output/course-audit/20261015/code-inventory.json>): hữu hạn trong source trees đã nêu, không quét tên trong prose/plans để nhận là implementation.
- [Audit M1 mới, đọc run đã lưu](<D:/Data mining/cuoi-ki/output/course-audit/20261015/m1-readonly-verification.json>).
- [Kiểm tra audit](<D:/Data mining/cuoi-ki/output/course-audit/20261015/verification.json>): coverage PDF/trang, trang ảnh đã xem, links/anchors, dữ liệu bảng và preservation.

Lệnh kiểm M1 đã chạy từ project root cuối kì (output riêng, không fit):

```powershell
.venv/Scripts/python.exe -m scripts.verify_m1 --output output/course-audit/20261015/m1-readonly-verification.json
```

**Kết quả kiểm tra tài liệu/code không phải nghiệm thu toàn bộ đề tài.** Chưa chạy thêm thuật toán, thí nghiệm final, app/browser hoặc thay đổi báo cáo/slide hiện có. Bước tiếp theo là dùng bảng này xác nhận mức liên hệ với đề giao/rubric; nếu được giao bổ sung, chốt một bài toán nhỏ, giữ protocol và tạo evidence mới.
