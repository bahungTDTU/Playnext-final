# Kế hoạch: Hệ thống gợi ý game cá nhân hóa bằng khai phá dữ liệu

**Trọng tâm nghiên cứu:** người dùng ít lịch sử tương tác.  
**Tên tiếng Anh:** Personalized Game Recommendation for Users with Sparse Interaction Histories.  
**Phiên bản kế hoạch:** 1.0 — 12/09/2026.  
**Mục đích:** đặc tả sản phẩm, kế hoạch nghiên cứu và hợp đồng triển khai cho coding agent; không phải báo cáo kết quả đã thực nghiệm.

## 1. Cách sử dụng tài liệu

1. Đọc toàn bộ kế hoạch trước khi triển khai; dùng `PROMPT_CHO_AGENT.md` làm lời giao việc.
2. Mặc định bắt đầu với milestone M0 rồi triển khai tuần tự. Không xây toàn bộ bản cuối kì trong một lần.
3. Khi tiếp quản, kiểm tra repository và tài liệu tiến độ trước; giữ nguyên công việc đang có, không khởi tạo đè.
4. Mỗi milestone phải có sản phẩm chạy được, kiểm chứng phù hợp và ghi nhận giới hạn.
5. Nếu chưa có rubric, dùng phạm vi mặc định trong tài liệu này. Khi rubric xuất hiện, lập bảng đối chiếu và điều chỉnh phạm vi; không làm lại vô ích.
6. Khi giảng viên chỉ định thuật toán hoặc ngôn ngữ, ưu tiên yêu cầu môn học và ghi quyết định thay đổi.

## 2. Giả định và giới hạn

- Kế hoạch mẫu cho nhóm 3–4 sinh viên, 12 tuần; giữa kì cuối tuần 6, cuối kì cuối tuần 12. Đây là giả định cần điều chỉnh, không phải lịch đã xác nhận.
- Môi trường phát triển hiện tại: Windows; thiết kế để chạy local bằng một quy trình có tài liệu rõ ràng.
- Cấu hình mục tiêu ban đầu: máy khoảng 16 GB RAM, CPU phổ thông, không yêu cầu GPU. Đo thực tế rồi điều chỉnh kích thước dữ liệu.
- Ngân sách mặc định: không sử dụng dịch vụ trả phí; huấn luyện offline; demo không phụ thuộc Steam API trực tiếp.
- Website có frontend, backend, database và pipeline data mining thật. Dữ liệu giả chỉ dùng cho kiểm thử và phải ghi nhãn.
- Không dùng LLM API để thay thế hệ gợi ý. Chatbot, deep learning phức tạp, Kubernetes, microservices và đồng bộ Steam trực tiếp không nằm trong phạm vi bắt buộc.
- “Nâng cấp toàn diện” nghĩa là mọi lớp cốt lõi đều có tiến bộ có thể kiểm chứng; không có nghĩa là thêm mọi tính năng có thể nghĩ ra.

## 3. Mục tiêu và câu hỏi nghiên cứu

### 3.1 Mục tiêu sản phẩm

Giúp người dùng tìm game phù hợp khi mới cung cấp một vài game yêu thích. Người dùng có thể khám phá danh mục, thiết lập sở thích, nhận gợi ý, hiểu lý do, phản hồi và quản lý danh sách game quan tâm.

### 3.2 Mục tiêu học thuật

- Xây dựng pipeline dữ liệu tái lập được.
- So sánh các thuật toán dưới cùng một protocol đánh giá.
- Phân tích mức suy giảm chất lượng khi lịch sử người dùng ít đi.
- Kiểm nghiệm liệu kết hợp metadata và tín hiệu cộng tác có hỗ trợ nhóm ít lịch sử hay không.
- Phân tích đánh đổi giữa chất lượng xếp hạng, độ đa dạng, khả năng khám phá game ít phổ biến và chi phí phục vụ.

### 3.3 Câu hỏi nghiên cứu

- **RQ1:** Khi chỉ có 1, 3 hoặc 5 tương tác hỗ trợ, phương pháp nào đạt Recall@10 và NDCG@10 tốt hơn: phổ biến, nội dung, cộng tác hay mô hình lai?
- **RQ2:** Trọng số lai phụ thuộc độ dài lịch sử có tốt hơn trọng số cố định không?
- **RQ3:** Bước sắp xếp lại để tăng đa dạng thay đổi NDCG@10, catalog coverage và mức phổ biến trung bình của game được gợi ý như thế nào?
- **RQ4:** Chi phí huấn luyện, RAM và độ trễ suy luận có phù hợp cấu hình triển khai của nhóm không?

### 3.4 Giả thuyết, không phải kết luận

- Metadata có thể hỗ trợ nhóm ít lịch sử khi tín hiệu cộng tác yếu.
- Trọng số kết hợp theo số tương tác có thể tốt hơn một trọng số chung.
- Tăng đa dạng có thể làm giảm một phần chất lượng xếp hạng; cần đo đường đánh đổi.
- Nếu giả thuyết không được dữ liệu ủng hộ, báo cáo trung thực và phân tích nguyên nhân. Không sửa protocol để tạo kết quả thuận lợi.

## 4. Định nghĩa người dùng ít lịch sử

Phân biệt ba trường hợp:

| Trường hợp | Định nghĩa vận hành | Cách xử lý |
|---|---|---|
| Không có lịch sử | 0 tương tác game khả dụng | Onboarding tags hoặc danh sách phổ biến; chưa tuyên bố cá nhân hóa theo hành vi |
| Ít lịch sử | 1–5 tương tác khả dụng trong tập hỗ trợ | Trọng tâm nghiên cứu; báo cáo riêng tại 1, 3, 5 |
| Có nhiều lịch sử hơn | Trên 5 tương tác khả dụng | Nhóm đối chiếu; chia 6–20 và trên 20 nếu đủ mẫu |

Một “tương tác” phải có định nghĩa rõ theo nguồn: ví dụ đánh giá tích cực hoặc bản ghi chơi đáp ứng quy tắc tiền xử lý. Không đồng nhất sở hữu, số giờ chơi, đánh giá tích cực, click và wishlist.

Onboarding chọn game được xem là lịch sử hỗ trợ do người dùng khai báo. Người dùng đã chọn 3 game không còn thuộc nhóm 0 tương tác trong đánh giá hành vi.

## 5. Phạm vi sản phẩm và hành trình người dùng

### 5.1 Các trang bắt buộc

1. Trang giới thiệu ngắn và khám phá danh mục.
2. Đăng ký, đăng nhập, đăng xuất.
3. Onboarding: tìm và chọn game yêu thích; tùy chọn tags nếu chưa biết chọn game.
4. Trang gợi ý: Top-K, giải thích, phản hồi, lưu game.
5. Trang chi tiết game: metadata có sẵn, tags, game tương tự.
6. Wishlist và quản lý sở thích.
7. Dashboard nghiên cứu dành cho quản trị viên: dữ liệu, mô hình, chỉ số, phiên bản.
8. Trang trạng thái lỗi/rỗng và hướng dẫn khi thiếu dữ liệu.

### 5.2 Kịch bản demo chuẩn

- Tạo tài khoản mới, chưa chọn gì: hệ thống trả danh sách khởi đầu và ghi rõ cơ sở gợi ý.
- Chọn 1 game: hiển thị gợi ý theo nội dung và lý do.
- Bổ sung thành 3 rồi 5 game: hồ sơ và thứ hạng được tính lại; không ép danh sách phải thay đổi nếu điểm chưa thay đổi đủ.
- Đánh dấu không quan tâm: game bị loại khỏi lần gợi ý kế tiếp theo chính sách đã công bố.
- Lưu wishlist, tải lại trang và đăng nhập lại: dữ liệu vẫn tồn tại.
- Quản trị viên mở dashboard để so sánh kết quả đã đo của các mô hình.

### 5.3 Nguyên tắc trải nghiệm

- Giao diện tiếng Việt, responsive, có loading, empty state và lỗi có hướng xử lý.
- Cho phép sửa onboarding và xóa sở thích.
- Lý do gợi ý xuất phát từ đóng góp thật của mô hình, ví dụ tags trùng hoặc game tham chiếu; không sinh giải thích tùy ý.
- Không biến điểm xếp hạng thành “phần trăm phù hợp” nếu chưa hiệu chỉnh và kiểm chứng.
- Không hiển thị ID thí nghiệm, công thức hoặc hyperparameter trong luồng người dùng phổ thông. Đưa vào dashboard nghiên cứu.

## 6. Dữ liệu và quy trình xử lý

### 6.1 Nguồn dự kiến

Ưu tiên khảo sát bộ Steam từ UCSD: https://cseweb.ucsd.edu/~jmcauley/datasets.html#steam_data

Đây là nguồn ứng viên, không giả định mọi file có chung schema hay đầy đủ timestamp. Trước khi chốt, kiểm tra truy cập, điều kiện sử dụng, dung lượng, trường dữ liệu, độ phủ metadata và tỷ lệ nối ID.

Không trộn các bộ Steam từ nhiều nguồn chỉ dựa trên tên game. Nếu đổi nguồn, cập nhật data card và protocol.

### 6.2 Data gate trước khi xây mô hình

Phải có báo cáo khảo sát với:

- URL, ngày truy cập, điều kiện sử dụng và checksum file.
- Số user, game, tương tác; tỷ lệ trùng, thiếu, không nối được metadata.
- Phân bố số tương tác/user, tương tác/game; số user thực sự có thể đánh giá tại 1, 3, 5.
- Timestamp nào là thời điểm tương tác, thời điểm thu thập hay cập nhật.
- Ý nghĩa chính xác của từng tín hiệu và quy tắc tạo nhãn dương.
- Quyết định nguồn chính, trường được dùng và các giới hạn.

Nếu nguồn không tải được, thử cách truy cập hợp lệ hoặc nguồn thay thế được mô tả rõ. Không tạo dữ liệu giả rồi gọi đó là thực nghiệm Steam.

### 6.3 Pipeline

`raw → validate → clean/deduplicate → join metadata → construct interactions → split → fit features on training data → save processed artifacts`

- Giữ raw bất biến; không commit dữ liệu lớn vào Git.
- Không dùng `eval` để đọc file. Nếu định dạng không phải JSON chuẩn, dùng parser an toàn phù hợp và kiểm tra lỗi.
- Chuẩn hóa IDs; ghi log số bản ghi bị loại ở từng bước.
- Không loại hết user ít lịch sử bằng k-core filtering rồi tuyên bố đã đánh giá nhóm ít lịch sử tự nhiên.
- Khởi đầu bằng tập con khoảng 5.000–20.000 user và tối đa vài trăm nghìn tương tác, tùy benchmark thực tế. Giữ đầy đủ tương tác liên quan của user được chọn và metadata tương ứng.
- Nếu giảm catalog, báo cáo quy tắc lấy mẫu và ảnh hưởng đến độ khó bài toán.
- Lưu seed, manifest, mapping IDs và phiên bản schema.
- Data card phải nêu dữ liệu lịch sử, selection bias và mức đại diện hạn chế của người viết review.

### 6.4 Phân tích khám phá bắt buộc

- Histogram lịch sử user và độ phổ biến game; dùng thang log khi cần.
- Độ thưa ma trận tương tác.
- Phân bố tags/thể loại và độ phủ metadata.
- Số mẫu trong từng nhóm lịch sử sau split.
- Phân bố target giữa game phổ biến và ít phổ biến.
- Trực quan hóa phải có nhãn trục, đơn vị, nguồn và mô tả điều rút ra; không chỉ tạo biểu đồ trang trí.

## 7. Protocol thực nghiệm để tránh rò rỉ dữ liệu

### 7.1 Thiết lập chính: mô phỏng lịch sử hạn chế cho user chưa xuất hiện trong huấn luyện

1. Chia user thành train/validation/test với seed cố định, tỉ lệ khởi đầu 70/15/15.
2. Huấn luyện thống kê phổ biến, ma trận item và tham số mô hình chỉ từ train users.
3. Với validation/test users, tách tương tác thành support và query. Support là dữ liệu hệ thống được phép biết; query là đích đánh giá.
4. Tạo support lồng nhau có kích thước 1, 3, 5. Cố định một query set chung khi so sánh các mức lịch sử trên cùng cohort.
5. Nếu có timestamp tương tác đáng tin, support phải đứng trước query; nếu không, dùng holdout ngẫu nhiên lặp nhiều seed và ghi rõ không phải đánh giá dự đoán tương lai.
6. User thiếu đủ tương tác để tạo support 5 và query phải được thống kê; báo cáo riêng cohort chung đủ điều kiện và cohort theo từng mức, tránh so sánh sai do đổi thành phần user.
7. Tinh chỉnh bằng validation users; khóa cấu hình trước khi chạy test cuối.

Đây là mô phỏng cung cấp ít thông tin cho mô hình; không chứng minh user đó ngoài đời là người mới hoặc ít hoạt động.

### 7.2 Thiết lập bổ sung: nhóm ít lịch sử tự nhiên

- Nếu đủ dữ liệu, giữ lại tương tác query của user có lịch sử ngắn và đánh giá với support còn lại.
- Công bố ngưỡng, số mẫu, quy tắc đủ điều kiện và ảnh hưởng loại mẫu.
- User chỉ có 1 tương tác không thể vừa cung cấp 1 support vừa có một target độc lập; không dùng lại cùng tương tác cho cả hai.
- Trường hợp 0 lịch sử có thể kiểm tra fallback; đánh giá tags onboarding chỉ khi có dữ liệu sở thích độc lập. Không lấy tags từ query để giả lập sở thích.

### 7.3 Catalog, đặc trưng và candidate set

- Fit TF-IDF/vocabulary trên metadata thuộc catalog huấn luyện đã định nghĩa; metadata game query chỉ được transform bằng bộ đã fit.
- Với thí nghiệm so sánh chính, dùng một candidate catalog chung các mô hình đều chấm điểm được. Báo cáo tỷ lệ query nằm ngoài catalog và không tính chúng âm thầm vào một mô hình duy nhất.
- Đánh giá cold-item ngoài catalog cộng tác là thí nghiệm riêng nếu có thời gian.
- Loại support, game ẩn và game đã sở hữu nếu chính sách yêu cầu; mô tả rõ chính sách ở cả offline và online.
- Ưu tiên đánh giá trên toàn bộ candidate catalog. Nếu phải lấy mẫu negatives, giữ cùng mẫu giữa mô hình, ghi seed và báo cáo đó là sampled-candidate evaluation.
- Game chưa tương tác chỉ là chưa quan sát; hạn chế này phải xuất hiện trong phần bàn luận kết quả.

## 8. Thuật toán và hướng nâng cấp

### 8.1 Giữa kì: baseline có thể giải thích

**Most Popular:** xếp hạng theo số tương tác dương trong train, sau khi áp dụng bộ lọc.

**Content-based:** TF-IDF tags/thể loại và mô tả nếu có chất lượng đủ tốt; user vector là tổng/trung bình vector các game support; cosine similarity để xếp hạng. Quy định rõ chuẩn hóa và cách xử lý thiếu nội dung.

**Item-based CF:** ma trận tương tác sparse, tương đồng item theo cosine hoặc Jaccard; giữ Top-N neighbors và tùy chọn shrinkage. Điểm ứng viên tổng hợp từ các game support. Không xây ma trận dense user × item quy mô lớn.

### 8.2 Cuối kì: mô hình cộng tác và lai

**BPR-MF:** học item/user factors trên train users bằng objective xếp hạng cặp. Ghi rõ sampling, regularization, số chiều và tiêu chí dừng.

Với user validation/test chưa xuất hiện trong train: cố định item factors và fold-in user factor chỉ từ support; không huấn luyện bằng query. Dùng cùng thủ tục trong API cho user mới. Nếu fold-in quá đắt, benchmark phương án cache; không truy cập user embedding không tồn tại.

**Hybrid cố định:**

`score(u,i) = alpha × score_content(u,i) + (1-alpha) × score_collaborative(u,i)`

Chuẩn hóa hai thang điểm bằng quy tắc nhất quán trước khi trộn. Chọn alpha bằng validation.

**Hybrid theo độ dài lịch sử:** thử quy tắc đơn giản như `alpha(n) = a / (a+n)`, trong đó alpha là trọng số nội dung và a chọn bằng validation. Khi n=0 dùng fallback. So sánh với hybrid cố định; không gọi đây là thuật toán mới nếu chưa có chứng cứ về tính mới.

### 8.3 Sắp xếp lại để tăng đa dạng

- Lấy Top-M từ mô hình chính, dùng MMR hoặc quy tắc phạt tương đồng nội dung để chọn Top-K.
- Thử một lưới nhỏ hệ số cân bằng; vẽ quan hệ NDCG–diversity/coverage.
- Đánh giá riêng bước reranking để biết lợi ích không đến từ việc thay đổi mô hình nền.
- Bộ lọc sở thích/không quan tâm phải hoạt động trước hoặc trong bước chọn kết quả, không để game bị ẩn quay lại vì reranking.

### 8.4 Phần sinh viên cần hiểu và tự giải thích

- Vector hóa và similarity; ma trận tương tác sparse.
- Objective của BPR và ý nghĩa positive/negative sampling.
- Công thức hybrid, lựa chọn trọng số và giới hạn.
- Cách tính Recall/NDCG, cách chia dữ liệu và nguồn rò rỉ.
- Có thể dùng thư viện nhưng phải giải thích phần mình sử dụng. Không cần tự viết lại toàn bộ optimizer để tạo cảm giác học thuật.

## 9. Chỉ số và bảng kết quả

### 9.1 Chỉ số bắt buộc

- **Recall@10:** tỷ lệ target liên quan được tìm thấy trong Top-10, tính theo user rồi lấy trung bình.
- **NDCG@10:** chất lượng thứ tự xếp hạng, với relevance nhị phân và quy tắc xử lý query rỗng đã nêu.
- **Catalog coverage@10:** số game khác nhau được gợi ý / số game hợp lệ trong catalog đánh giá.
- **Intra-list diversity:** khoảng cách nội dung trung bình giữa các cặp game trong một danh sách; nêu cách xử lý vector thiếu.
- **Average recommendation popularity:** độ phổ biến theo train của game được gợi ý; dùng để mô tả thiên lệch, không tự gọi là fairness.
- Thời gian huấn luyện, RAM cực đại nếu đo được, p50/p95 độ trễ API gợi ý, tỷ lệ lỗi.

### 9.2 Ma trận thực nghiệm tối thiểu

| Model | Support 1 | Support 3 | Support 5 | Thời gian/RAM |
|---|---|---|---|---|
| Most Popular | Đo | Đo | Đo | Đo |
| Content-based | Đo | Đo | Đo | Đo |
| Item-based CF | Đo | Đo | Đo | Đo |
| BPR-MF + fold-in | Đo | Đo | Đo | Đo |
| Hybrid cố định | Đo | Đo | Đo | Đo |
| Hybrid theo lịch sử | Đo | Đo | Đo | Đo |

- Giữa kì hoàn thành ba dòng đầu; cuối kì hoàn thành tất cả.
- Sau khi chọn mô hình bằng validation, so sánh thêm trước/sau reranking.
- Ablation: bỏ nhánh nội dung, bỏ nhánh cộng tác, thay alpha thích ứng bằng alpha cố định, bỏ reranking.
- Báo cáo số user và candidate size bên cạnh kết quả. Không chỉ đưa một điểm trung bình chung.
- Cuối kì dùng ít nhất 3 seed khi đủ tài nguyên; lưu từng kết quả và báo cáo mean/std. Có thể thêm paired bootstrap confidence interval theo user với cùng cohort.
- Không đặt tiêu chí bắt buộc “cải thiện X%” trước thực nghiệm. Tiêu chí thành công là nghiên cứu đúng, tái lập được và kết luận được bằng chứng hỗ trợ.

## 10. Kiến trúc kỹ thuật

### 10.1 Stack mặc định

- Frontend: React + TypeScript + Vite; thư viện UI nhẹ, một hệ thống style thống nhất.
- Backend: Python + FastAPI; validation đầu vào; SQLAlchemy + migration.
- Database: PostgreSQL cho dữ liệu ứng dụng và catalog.
- Data/ML: pandas, NumPy, SciPy sparse, scikit-learn; thư viện BPR chỉ chọn sau khi kiểm tra hỗ trợ môi trường và fold-in.
- Kiểm thử: pytest cho backend/ML; công cụ frontend phù hợp; E2E cho hành trình chính.
- Đóng gói: Docker Compose và cách chạy local không Docker nếu máy chưa hỗ trợ.
- Không mặc định thêm Redis hoặc queue server. Cuối kì bổ sung khi benchmark hoặc chức năng thật sự cần.
- Agent xác minh phiên bản tương thích lúc triển khai, pin dependencies và tạo lockfile phù hợp.

### 10.2 Luồng xử lý

`Dataset → pipeline offline → artifacts + metrics → backend RecommendationService → API → frontend`

`User feedback → PostgreSQL → cập nhật support/cache → gợi ý tiếp theo`

Huấn luyện toàn cục chạy qua CLI/job quản trị; không chạy trong request người dùng. Nhấn thích chỉ cập nhật hồ sơ và tính lại gợi ý/fold-in cần thiết, không đồng nghĩa retrain toàn bộ mô hình.

### 10.3 Cấu trúc repository đề xuất

```text
frontend/
backend/app/{api,services,models,schemas,core}/
backend/tests/
ml/{data,features,models,evaluation}/
configs/
scripts/
data/{raw,processed}/          # gitignored
artifacts/                    # gitignored nếu lớn
experiments/                  # config, metrics, manifests nhỏ
docs/{research,architecture,testing}/
docker-compose.yml
.env.example
README.md
STATUS.md
DECISIONS.md
```

### 10.4 Schema logic tối thiểu

- `users`: tài khoản, password hash, role, timestamps.
- `games`: ID nội bộ, source ID, tên, mô tả và metadata có nguồn.
- `tags`, `game_tags`: đặc trưng nội dung.
- `user_preferences`: game/tags được khai báo và thời điểm.
- `interaction_events`: user, game, loại sự kiện, timestamp; tách rõ like/dislike/click.
- `wishlist`: cặp user–game duy nhất.
- `model_versions`: phiên bản, artifact path, data/config hash, trạng thái.
- `experiment_runs`: model, seed, protocol, metrics, trạng thái chạy.
- Cuối kì: `recommendation_impressions` nếu cần nghiên cứu hành vi demo; gắn request/model version. Không tuyên bố đây là A/B test có ý nghĩa với lượng mẫu nhỏ.

Historical users từ dataset thuộc pipeline nghiên cứu, không tự động trở thành tài khoản đăng nhập. Không nhét toàn bộ raw dataset vào database giao dịch nếu không cần.

### 10.5 API dự kiến

| API | Chức năng |
|---|---|
| `POST /api/auth/register`, `/login`, `/logout` | Xác thực |
| `GET /api/games` | Tìm kiếm, filter, pagination |
| `GET /api/games/{id}` | Chi tiết game |
| `GET/PUT /api/me/preferences` | Đọc và cập nhật onboarding |
| `GET /api/me/recommendations?k=10` | Gợi ý có explanation và model version |
| `POST /api/me/feedback` | Phản hồi có kiểm tra loại sự kiện |
| `GET/POST /api/me/wishlist` | Xem và thêm wishlist |
| `DELETE /api/me/wishlist/{game_id}` | Xóa game đã lưu |
| `GET /api/admin/experiments` | Kết quả thực nghiệm có thật |
| `GET /api/health` | Trạng thái dịch vụ |

Không nhận user ID tùy ý để truy cập dữ liệu cá nhân; suy ra từ phiên xác thực. Mọi endpoint admin phải kiểm tra role tại backend.

## 11. Ma trận nâng cấp toàn diện

| Khía cạnh | Giữa kì | Cuối kì | Bằng chứng nghiệm thu |
|---|---|---|---|
| Dữ liệu | Tập con, làm sạch, data card cơ bản | Manifest, quality checks tự động, thử quy mô lớn hơn nếu máy cho phép | Báo cáo chất lượng và lệnh tái lập |
| EDA | Phân bố tổng quan | So sánh cohort và phân tích bias | Hình có nguồn và diễn giải |
| Thuật toán | 3 baseline | BPR, hybrid, reranking | Config và bảng so sánh |
| Nghiên cứu | Protocol và kết quả bước đầu | Ablation, nhiều seed, phân tích lỗi | Báo cáo với giới hạn |
| Onboarding | Chọn game/tags | Sửa dễ dàng, hướng dẫn khi chưa có lịch sử, kiểm thử usability | Kịch bản 0/1/3/5 support |
| Giao diện | Responsive, trang chính đủ luồng | Thiết kế nhất quán, keyboard, loading/error states hoàn thiện | Kiểm tra desktop/mobile và bàn phím |
| Cá nhân hóa | Từ lựa chọn onboarding | Phản hồi cập nhật hồ sơ, cơ chế ẩn game và kiểm soát khám phá | E2E thay đổi sở thích |
| Giải thích | Tags/game tham chiếu | Giải thích nhất quán với hybrid và reranking | Kiểm tra explanation theo score components |
| Backend | API có validation và auth | Dịch vụ module hóa, pagination/index, cache có invalidation nếu cần | API tests và benchmark |
| Database | Schema và migration đầu | Constraints, indexes, migration nâng cấp, backup/restore | Khôi phục DB thử nghiệm thành công |
| Bảo mật | Hash mật khẩu, phân quyền, secrets ngoài Git | Kiểm thử truy cập chéo user, giới hạn đăng nhập, cookie/CORS đúng cách triển khai | Negative tests và cấu hình |
| Kiểm thử | Unit phần quan trọng, API smoke | Integration + E2E + regression ranking/data checks | Test report và hành trình demo |
| Hiệu năng | Ghi baseline | Tối ưu theo đo đạc, load test có cấu hình | p50/p95, throughput, error rate |
| Vận hành | Chạy local có README | Compose, CI, healthcheck, model rollback | Fresh-start và rollback drill |
| Quan sát | Log lỗi cơ bản | Request ID, timing, model version, theo dõi fallback | Log không chứa mật khẩu/token |
| Tài liệu | README, đề cương, kiến trúc | Hướng dẫn tái lập, model/data cards, báo cáo, kịch bản demo | Người khác chạy theo tài liệu |

## 12. Milestones và tiêu chí hoàn thành

### M0 — Khảo sát và chốt thiết kế (tuần 1)

- Kiểm tra môi trường/repo, ghi giả định, lập backlog và quyết định kiến trúc.
- Khảo sát dữ liệu thật, hoàn thành data gate; làm prototype nhỏ để chứng minh đọc/nối dữ liệu được.
- Tạo research protocol, data card bản đầu, schema và API contract.
- **Done:** có nguồn khả dụng, pipeline đọc mẫu chạy được và kế hoạch khả thi; không chỉ có scaffold.

### M1 — Dữ liệu và baseline (tuần 2–3)

- Pipeline xử lý, split support/query và feature artifacts.
- Most Popular, Content-based, ItemCF; script đánh giá ba mức support.
- Test metric trên ví dụ nhỏ có đáp án biết trước; test split không giao nhau; lưu metrics thật.
- **Done:** một lệnh tái tạo thí nghiệm nhỏ; có bảng Recall/NDCG, số mẫu và metadata phiên bản.

### M2 — Full-stack giữa kì (tuần 4–5)

- Database, auth, onboarding, catalog, recommendations, wishlist, feedback.
- Backend tải artifacts và trả gợi ý thật; frontend dùng API thật.
- Dashboard đọc kết quả từ artifacts/database, không hard-code số đo.
- **Done:** hành trình đăng ký → onboarding → gợi ý → lưu/phản hồi → tải lại chạy xuyên suốt.

### M3 — Chốt giữa kì (tuần 6)

- Hoàn thiện EDA, báo cáo bước đầu, hướng dẫn chạy, demo script và kiểm thử cần thiết.
- Benchmark baseline trên máy mục tiêu; ghi cấu hình máy.
- Tạo mốc phiên bản giữa kì nếu repo đã dùng Git; giữ khả năng quay lại so sánh cuối kì.
- **Done:** người khác có thể chạy demo và đọc bằng chứng thuật toán; có danh sách giới hạn và backlog cuối kì.

### M4 — Nâng cấp nghiên cứu (tuần 7–8)

- BPR-MF với fold-in, hybrid cố định và theo lịch sử.
- Reranking, ablation, validation và khóa cấu hình test.
- **Done:** cùng protocol/candidate set; công bố cả kết quả không cải thiện; có phân tích cohort.

### M5 — Nâng cấp sản phẩm và kỹ thuật (tuần 9–10)

- Hoàn thiện onboarding, explanations, feedback, khám phá, mobile/accessibility.
- Tối ưu backend/database dựa trên profiling; bảo đảm cache không trả hồ sơ cũ.
- CI, integration/E2E, logs, healthcheck, backup/restore, model version/rollback.
- **Done:** từng hàng trong ma trận nâng cấp có bằng chứng hoặc lý do điều chỉnh được ghi nhận.

### M6 — Đóng gói cuối kì (tuần 11–12)

- Chạy test cuối với cấu hình đã khóa; tổng hợp nhiều seed, biểu đồ và failure cases.
- Kiểm tra cài mới, demo, nâng cấp database và phục hồi phiên bản mô hình.
- Báo cáo, slide outline, video/demo script, tài liệu tái lập.
- **Done:** hệ thống chạy được, thí nghiệm truy vết được, các hạn chế được công bố; không còn tính năng cốt lõi chỉ là mock.

## 13. Ngân sách thực thi và ưu tiên

- Ước lượng phân bổ công sức: dữ liệu/thuật toán/thực nghiệm 45%; backend/database 20%; frontend/UX 20%; kiểm thử/vận hành/tài liệu 15%. Điều chỉnh theo rubric.
- Mỗi lần mở rộng dataset phải đo thời gian và RAM trên mẫu nhỏ trước.
- Mục tiêu hiệu năng ban đầu để kiểm chứng, không phải kết quả cam kết: p95 gợi ý dưới 1 giây sau warm-up với 10 client đồng thời trên máy mục tiêu; báo cáo cả cache miss và cache hit, cold start riêng.
- Nếu chưa đạt, ưu tiên sparse operations, preload artifacts, giới hạn candidate hợp lý và cache có version; công bố mọi thay đổi ảnh hưởng chất lượng ranking.
- Nếu trễ tiến độ: bỏ tính năng tùy chọn trước; giảm quy mô dữ liệu có mô tả; giữ đánh giá 1/3/5, baseline, hybrid và full-stack core.
- Không hy sinh split đúng, kết quả thật, auth hoặc tài liệu chạy để thêm chatbot/animation.

## 14. Kiểm thử và chất lượng

### Data/ML

- Không trùng user giữa train/validation/test theo protocol chính.
- Support/query không giao nhau; query không lọt vào feature/profile training.
- Metric đúng với ví dụ xếp hạng nhỏ được tính tay.
- Không trả game support/ẩn nếu chính sách loại trừ; không có ID lạ hoặc điểm NaN.
- Xử lý support rỗng, thiếu tags, user mới và thiếu artifact bằng fallback có log.
- Tránh test yêu cầu mô hình phải vượt baseline; chất lượng là kết quả thực nghiệm.

### Backend/database

- Validation; đăng nhập sai; truy cập admin trái phép; truy cập wishlist của user khác.
- Migration trên DB sạch và DB phiên bản giữa kì.
- Constraint wishlist không trùng; phản hồi lặp có chính sách rõ.
- Artifact lỗi/không tương thích không làm hỏng toàn ứng dụng; không âm thầm đổi model mà không ghi nhận.

### Frontend/E2E

- Luồng chính trên desktop/mobile; thao tác bàn phím và label form.
- Loading, request lỗi, danh sách rỗng, session hết hạn.
- Phản hồi thay đổi dữ liệu thật, không chỉ thay màu nút trên UI.
- Hạn chế snapshot test trang trí; ưu tiên hành vi người dùng và regression quan trọng.

### Vận hành

- Fresh install theo README, khởi động dịch vụ, chạy smoke test.
- Backup/restore database thử nghiệm; rollback model về bản tương thích.
- Không commit password/token/raw data lớn; cung cấp `.env.example` không có secret thật.

## 15. Tài liệu bàn giao

- `README.md`: mục tiêu, setup, lệnh chạy, demo và cấu trúc repo.
- `STATUS.md`: milestone hiện tại, việc xong, lệnh đã chạy, việc tiếp theo, blockers thật.
- `DECISIONS.md`: lựa chọn quan trọng và lý do, kể cả thay đổi nguồn dữ liệu.
- `docs/research/protocol.md`: split, cohorts, candidates, metrics, tuning.
- `docs/research/data-card.md`: nguồn, schema, license/điều kiện, bias, preprocessing.
- `docs/research/model-card.md`: model, training config, đánh giá và giới hạn.
- `docs/research/results.md`: kết quả thật, đường dẫn run và phân tích.
- `docs/architecture/overview.md`: sơ đồ thành phần, ERD, API và luồng inference.
- `docs/testing/acceptance.md`: tiêu chí và bằng chứng từng milestone.
- `docs/demo-script.md`: demo 0/1/3/5 support và so sánh giữa/cuối kì.
- `docs/final-report-outline.md`: cấu trúc báo cáo, bảng và hình cần dùng.

Mọi bảng kết quả chưa chạy phải ghi “chưa đo”; không điền số minh họa dễ bị nhầm thành kết quả thật.

## 16. Cấu trúc báo cáo học thuật

1. Đặt vấn đề và phạm vi sparse-history recommendation.
2. Cơ sở lý thuyết và công trình liên quan.
3. Dữ liệu, tiền xử lý, bias và định nghĩa tương tác.
4. Phương pháp baseline, BPR, hybrid, reranking.
5. Thiết kế thực nghiệm: split, support/query, candidates, metrics, tuning.
6. Kết quả theo cohort, ablation và độ bất định.
7. Thiết kế và triển khai website; kết nối thuật toán với sản phẩm.
8. Đánh giá hiệu năng, chất lượng phần mềm và trải nghiệm.
9. Hạn chế, thất bại, khả năng tái lập và hướng phát triển.

Một khảo sát usability nhỏ với người tham gia tự nguyện có thể bổ sung bằng chứng về độ dễ dùng. Không suy rộng thành kiểm chứng hiệu quả recommendation hay A/B test quy mô thực tế.

## 17. Tài liệu khởi đầu để agent xác minh và đọc

- UCSD Steam dataset: https://cseweb.ucsd.edu/~jmcauley/datasets.html#steam_data
- BPR — Bayesian Personalized Ranking from Implicit Feedback: https://arxiv.org/abs/1205.2618
- The Unfairness of Popularity Bias in Recommendation: https://arxiv.org/abs/1907.13286

Đây là điểm xuất phát, chưa phải literature review đầy đủ. Tìm thêm nguồn gốc về content-based recommendation, cold-start/sparse-history, hybrid và evaluation; xác minh nội dung trước khi trích. Không gán tính mới hoặc mức cải thiện cho dự án khi chưa có bằng chứng.

## 18. Quy tắc cho agent

- Bám milestone được giao và đọc trạng thái trước mỗi lượt; triển khai thực tế, không dừng ở đề xuất.
- Chủ động xử lý quyết định kỹ thuật có thể đảo ngược; ghi giả định nếu thiếu thông tin không thiết yếu.
- Chỉ hỏi khi thiếu dữ liệu/credential thiết yếu, có yêu cầu xung đột thật hoặc hành động vượt phạm vi được giao.
- Không tự mua dịch vụ, công khai dữ liệu, gửi thông điệp hay triển khai lên tài khoản bên ngoài khi chưa được yêu cầu.
- Không xóa/ghi đè công việc sẵn có để “làm sạch”; bảo toàn thay đổi của người dùng.
- Không tạo metric, benchmark, citation hay trạng thái test giả. Báo rõ test chưa chạy và vì sao.
- Mỗi milestone kết thúc với: đã thay đổi gì, kiểm chứng gì, bằng chứng ở đâu, giới hạn nào còn lại và bước tiếp theo.
- Khi gần hết ngữ cảnh, cập nhật `STATUS.md` đủ để lượt sau tiếp tục; không đánh dấu xong phần chưa đạt tiêu chí.

