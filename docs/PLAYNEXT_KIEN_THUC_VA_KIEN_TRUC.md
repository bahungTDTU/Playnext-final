# Playnext cuối kì · Cẩm nang kiến thức và kiến trúc

Phiên bản học theo source và kết quả local ngày 10/11/2026. Các lệnh trong tài liệu chạy từ thư mục `cuoi-ki`. Tên game trong ví dụ có ký hiệu A, B, C là dữ liệu minh họa. Những con số thực nghiệm được dẫn về báo cáo hoặc biên bản kiểm chứng.

## 1. Cách học tài liệu

| Lượt học | Việc cần làm | Tự kiểm tra |
| --- | --- | --- |
| 1 · 60–90 phút | Chạy app theo mục 2, tự chọn game, đổi bộ gợi ý, lưu một game và tải lại trang. Đọc sơ đồ và lần theo một request ở mục 3–4. | Vẽ được đường từ nút bấm đến PostgreSQL và từ model đến thẻ game. |
| 2 · 2–3 giờ | Đọc mục 5–8. Tự tính cosine, một rule Apriori, Recall và NDCG trên giấy. Giải thích split và BPR fold-in. | Nêu được tập nào quyết định hyperparameter, model nào có thể chạy khi support rỗng và vì sao. |
| 3 · 60–90 phút | Làm bài thực hành ở mục 9, mở tab Network, đọc JSON evidence, tập trả lời câu hỏi ở mục 10. | Phân biệt được chất lượng model offline, độ trễ API và kiểm chứng giao diện. |

**Bài toán.** Playnext xếp hạng game Steam cho người mới có ít game yêu thích. Người dùng có thể chọn game hoặc tag, duyệt danh mục, lưu game và ẩn đề xuất. Nghiên cứu hỏi xếp hạng thay đổi ra sao khi chỉ cấp 1, 3 hoặc 5 tương tác dương đã biết. Sản phẩm dùng model đã huấn luyện để tạo đề xuất cho tài khoản web mới.

## 2. Khởi động và đọc tín hiệu local

Cần Python 3.11, Node.js/npm, Docker Desktop chạy Linux containers và các artifact đã kiểm trong workspace. Nếu `.venv` đã sẵn sàng, dùng lệnh PowerShell cuối cùng.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend/requirements.lock
powershell -ExecutionPolicy Bypass -File scripts/start_local.ps1
```

Mở `http://127.0.0.1:8000`, đăng ký và làm onboarding. OpenAPI nằm ở `/docs`. Kiểm tra cả hai context từ terminal khác.

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/ready?context=legacy'
Invoke-RestMethod 'http://127.0.0.1:8000/api/ready?context=f3'
```

| Thành phần | Vai trò lúc khởi động |
| --- | --- |
| `setup_local.py`, Compose | Tạo `.env` nếu thiếu. Compose chạy PostgreSQL 17.5 trên loopback, dữ liệu ở named volume. Cấu hình ví dụ dùng cổng 55432. Workspace có thể có cổng khác trong `.env`. |
| Alembic | Áp migration tới `head`, tức revision schema mới nhất mà source biết. |
| `npm ci`, Vite | Cài từ lockfile, biên dịch React/TypeScript thành tệp tĩnh trong `frontend/dist`. FastAPI phục vụ web và API cùng origin. |
| `serve_local.py` | Seed baseline, import registry của M4 và Semantic đang bật, seed catalog và registry F4 theo con trỏ hiện hành. Course Lab tự kiểm artifact và catalog khi app nạp. Seed dùng lại artifact sẵn có. |
| Uvicorn | Chạy ASGI app trên `127.0.0.1`. FastAPI nạp model ở lifespan và kiểm manifest với registry trước khi báo sẵn sàng. |

Lệnh nhận `-Port 8011` để chọn cổng web khác và tự thêm origin loopback tương ứng trong tiến trình. Nếu dùng PostgreSQL đã chuẩn bị, cấu hình `DATABASE_URL` rồi thêm `-LocalPostgres`. Ctrl+C dừng web/API. `docker compose stop db` dừng PostgreSQL Compose và giữ volume. Lưu ý cổng web và cổng PostgreSQL là hai cấu hình riêng. [README](../README.md) · [Launcher](../scripts/start_local.ps1) · [Bootstrap Python](../scripts/serve_local.py)

## 3. Hai luồng dữ liệu và ranh giới giữa chúng

```mermaid
flowchart LR
    subgraph Offline["Offline · thí nghiệm"]
        A["Steam reviews + metadata JSON.gz"] --> B["F1 Spark · schema, join, Parquet"]
        B --> C["F2 · CSR, split, support/query"]
        C --> D["F3 · fit train, chọn bằng validation"]
        D --> E["Chấm development-test và lưu báo cáo"]
        D --> F["F4 · đóng bundle serving seed 42"]
    end
    subgraph Online["Online · chạy local"]
        F --> G["Con trỏ + registry model"]
        H["Trình duyệt · React"] <-->|HTTP JSON| I["FastAPI"]
        I <-->|SQLAlchemy| J["PostgreSQL · catalog và tài khoản"]
        G --> K["Adapter nạp model trong bộ nhớ"]
        I <-->|"support, hidden, k và kết quả top-k"| K
    end
```

- **Offline** đọc lịch sử review nguồn, fit và đo model. Mỗi run lưu cấu hình, phiên bản dữ liệu, artifact và kết quả. Sau khi chọn hyperparameter, development-test tạo số liệu để đọc, còn bundle serving dùng thông số đã chọn và artifact train.
- **Online** lưu tài khoản, phiên đăng nhập và sở thích đang dùng. API chuyển game yêu thích sang ID Steam, lọc game đã chọn hoặc ẩn và dùng model sẵn có. Thêm một like có thể đổi hồ sơ ngay. Item factors của BPR vẫn giữ nguyên.
- **Hợp đồng giữa hai luồng** gồm catalog có thứ tự, đúng phiên bản và khớp theo `source_id`. Bảng catalog trong PostgreSQL chứa cả game Gốc và Mở rộng. Tập ứng viên xếp hạng vẫn lấy theo catalog của context đã chọn.

| Khái niệm | Ví dụ và nơi sử dụng |
| --- | --- |
| ID tài khoản web | `users.id` khóa trạng thái của một tài khoản online. Định danh review trong tập lịch sử chỉ dùng ở pipeline offline. |
| ID game trong app | `games.id` được gửi khi thêm wishlist, sửa sở thích hoặc gửi feedback. |
| ID game nguồn | `games.source_id` nối metadata với review và vector model. Ví dụ `"730"` là chuỗi, thứ tự hòa điểm của catalog là thứ tự từ điển. |
| `model_version` | Run đang phục vụ, ví dụ `f3-20261023-b-seed42`. Hai request cùng phiên bản vẫn có thể khác top-k do hồ sơ hoặc model selector khác. |
| `dataset_version`, `catalog_version` | Định danh context F2 và dấu vết catalog ứng viên F4. Cùng dataset có thể sinh catalog khác theo seed. |
| `profile_version` | Phiên bản hồ sơ online, tăng sau cập nhật sở thích hoặc phản hồi like/dislike. Dùng để theo dõi cập nhật giữa UI và API. |

Kiến trúc này dùng React cho UI, FastAPI/Pydantic cho HTTP và schema, SQLAlchemy cho thao tác DB, Alembic cho tiến hóa schema, NumPy/SciPy/scikit-learn cho tính toán model và PySpark cho ETL. Docker chạy DB của website. Runtime Spark phục vụ nghiên cứu offline. [Sơ đồ kiến trúc](architecture/overview.md) · [Schema DB](../backend/app/models.py) · [Adapter F4](../backend/app/final_recommender.py)

## 4. Lần theo một thao tác từ React đến model

Giả sử Mai chọn hai game A, B trong onboarding, sau đó mở bộ Mở rộng, chọn BPR và lưu đề xuất C.

1. **Lấy phiên và danh mục.** React gọi `GET /api/auth/me` để lấy tài khoản hiện hành nếu có cookie hợp lệ. `GET /api/games` và `GET /api/tags` cung cấp danh mục, bộ lọc và ID. `App.tsx` điều phối màn hình và trạng thái người dùng. Các màn hình dùng điều hướng hash trong SPA.
2. **Ghi hồ sơ.** UI gửi `PUT /api/me/preferences` với `game_ids` và `tag_ids`. FastAPI xác thực phiên và CSRF, khóa hàng user trong transaction, kiểm ID, thay bộ sở thích, bỏ ẩn game được chọn rõ ràng rồi tăng `profile_version`. Sau commit, reload có thể lấy hồ sơ từ DB.
3. **Đọc đề xuất.** UI yêu cầu `GET /api/me/recommendations?context=f3&model=bpr&k=10`. API đọc support và hidden, chuyển ID nội bộ sang ID nguồn, rồi gọi adapter. Nếu A và B đều có trong catalog, số support hữu hiệu bằng 2. Nếu B nằm ngoài catalog, adapter chỉ dùng A và báo một support ngoài catalog. Các game đã chọn và ẩn bị loại trước khi lấy top-k.
4. **Trả dữ liệu để render.** Adapter trả game theo thứ hạng, score, explanation và version. API ghép `source_id` với bản ghi `games`, giữ thứ tự adapter. React hiển thị thẻ và lời giải thích. Score phụ thuộc thuật toán, chẳng hạn điểm tích vô hướng, độ tương đồng hoặc trọng số rule, nên so sánh theo thứ hạng trong cùng request.
5. **Lưu C.** `POST /api/me/wishlist` lưu C cho Mai. Nguồn support của lần gợi ý tiếp theo vẫn là A và B. Khi Mai nhấn **Thích** C, `POST /api/me/feedback` mới đưa C vào sở thích. **Không thích** bỏ C khỏi sở thích và thêm vào danh sách ẩn. **Bỏ ẩn** làm C đủ điều kiện xuất hiện trở lại theo bộ lọc. Sự kiện click ghi nhận thao tác, còn support giữ nguyên.

### Bảng DB và lý do tách

| Bảng | Dữ liệu và ràng buộc |
| --- | --- |
| `users`, `sessions` | Tài khoản và các phiên có hạn. Mật khẩu hash bằng Argon2. Cookie phiên là chuỗi ngẫu nhiên, DB tra hash token để xác thực. |
| `games`, `tags`, `game_tags` | Quan hệ nhiều–nhiều giữa game và tag. Lấy dữ liệu hiển thị, tìm kiếm và đổi ID. |
| `user_preferences`, `user_tag_preferences` | Game đã thích và tag đã chọn. API đọc hai nhóm tín hiệu khi gợi ý. |
| `hidden_games`, `wishlist` | Danh sách loại khỏi gợi ý và danh sách người dùng lưu để xem sau. Khóa ghép user/game giữ mỗi quan hệ duy nhất. |
| `interaction_events` | Nhật ký click/like/dislike. Cùng user và idempotency key trả lại kết quả đã ghi khi nội dung khớp. Đổi nội dung trên cùng key trả 409. |
| `model_versions`, `experiment_runs` | Registry phục vụ có trạng thái và hash manifest. Bản ghi thí nghiệm phục vụ trang quản trị và truy vết metrics. |
| `alembic_version` | Revision hiện tại của DB. Tính bảng này, diễn tập backup/restore đối chiếu 13 bảng. |

**Bảo mật đường đi.** Browser giữ cookie phiên HttpOnly. Request ghi cần origin đã cho phép và endpoint ghi theo phiên cần `X-CSRF-Token`. `Origin` biểu diễn scheme, host và port, nên hai cổng khác nhau là hai origin. Hàng theo user ID giúp tài khoản B chỉ đọc và ghi dữ liệu của B. Research Explorer và Course Lab yêu cầu role admin. Khi logout, server xóa phiên và UI xóa trạng thái phiên trước đó. Những request wishlist đang chờ cần bị bỏ qua khi tài khoản đã đổi, tránh làm thẻ của B nhận trạng thái của A. [Endpoint và middleware](../backend/app/main.py) · [Luồng React](../frontend/src/App.tsx) · [Hợp đồng API](architecture/api-contract.md)

**Giao diện.** Bộ Gốc mang nhãn API `legacy`. Bộ Mở rộng mang nhãn `f3` vì dùng model từ run F3, được F4 đóng gói và đưa lên API. UI lấy bộ và model khả dụng từ API. `t()` và `en.json` quản lý nhãn VI/EN. Tên game và tag giữ theo nguồn. `GameArtwork.tsx` xử lý ảnh thẻ và trạng thái fallback. Khung nổi bật trang Khám phá dùng SVG nội bộ. [Context UI](../frontend/src/RecommendationContext.tsx) · [Thư viện](../frontend/src/LibraryTools.tsx) · [Dịch giao diện](../frontend/src/i18n.tsx) · [Artwork](../frontend/src/GameArtwork.tsx)

## 5. Từ review thô đến ma trận train

### 5.1 F0–F1 · Đầu vào, chất lượng dữ liệu và Spark

Nguồn là UCSD Steam reviews V1 và metadata V2. Review cho biết một người từng đánh giá một game và gắn cờ recommend. Playnext coi `recommend == True` là phản hồi dương nhị phân. Với một cặp user–game, lặp cùng nhãn được gộp và cặp nhãn mâu thuẫn bị loại. Review âm quan sát được và game chưa quan sát là hai trường hợp khác nhau. Dữ liệu dùng để fit ở đây là lịch sử dương. Metadata ghép theo Steam app ID, lấy bản ghi metadata hợp lệ đầu tiên theo quy tắc dữ liệu.

F1 dùng PySpark DataFrame có schema để đọc, chuẩn hóa, join và kiểm chất lượng. Parquet lưu theo cột, giúp đọc theo trường và tiết kiệm I/O khi khảo sát. Compact export mang lịch sử và metadata đã kiểm sang bước tạo context. F1 có ba mức quy mô S khoảng 5 nghìn người, M khoảng 20 nghìn và L đầy đủ. Spark đã chạy với engine local. `Spark` ở đây giúp biểu đạt pipeline ETL theo DataFrame và kiểm tính nhất quán theo quy mô. 

| Từ dữ liệu tới F2-L | Số ghi nhận |
| --- | ---: |
| Dòng người dùng trong nguồn review | 25.799 |
| Quan sát review, gồm 52.473 dương và 6.832 âm | 59.305 |
| Quan sát dư do trùng, cặp mâu thuẫn quan sát được bằng 0 | 874 |
| Người dùng trong compact context | 25.485 |
| Game ghép được với metadata | 2.869 |
| Cặp dương user–game duy nhất sau làm sạch và ghép | 47.492 |
| Người dùng có 0 / 1 game dương | 2.358 / 13.104 |

Khi so sánh số liệu, kiểm mẫu số là dòng nguồn, user duy nhất hay cặp sau join. F2 giữ người dùng ít lịch sử và báo phân phối, giúp đánh giá đúng vấn đề cold-start. [Data card](research/data-card-final.md) · [ETL Spark](../scripts/spark_f1.py) · [Cấu hình F2-L](../configs/final/f2-l.json)

### 5.2 F2 · User split, support/query và tập ứng viên

- Tách người dùng thành train, validation và development-test, xấp xỉ 70/15/15. Với mỗi seed 42/43/44 có 17.839 train, 3.822 validation và 3.824 test. Mỗi game trong **train catalog** có ít nhất một tương tác dương ở train của seed đó. Số game lần lượt là 2.434, 2.443 và 2.483.
- Với mỗi user đủ ít nhất 6 lịch sử dương, thứ tự theo seed quyết định 5 game ở support pool. Các tiền tố 1, 3 và 5 nằm lồng nhau. Query là phần giữ lại chung và không thay khi chuyển support size. Nhóm common yêu cầu toàn bộ 5 game trong pool thuộc train catalog và query còn ít nhất một game sau khi lọc catalog. Báo cáo ghi lại các ca bị loại và query ngoài catalog. Với cùng seed và nhóm so sánh, tất cả model dùng cùng user, query và tập ứng viên. Ba seed lần lượt giữ 166/182/139 ca common validation và 175/161/174 ca common development-test.
- **Ví dụ.** Pool là `[A,B,C,D,E]`, query giữ lại là `{F,G}`. Support1 đưa A cho model, support3 đưa A/B/C, support5 đưa A/B/C/D/E. Khi support1, B đến E vẫn có thể là ứng viên nếu thuộc train catalog. Hai phần tử chấm điểm vẫn là F và G. Trong sản phẩm, danh sách hidden của tài khoản cũng bị loại.
- Nhóm **short-observed** có 2–5 lịch sử dương được phân tích riêng. Support5 trong nhóm này không khả dụng vì còn cần query. Nhóm 0 history có kiểm fallback Popular. Điểm chính từ nhóm common chỉ đại diện tập user đủ điều kiện.
- **CSR** lưu tương tác thưa bằng mảng giá trị, chỉ số cột và con trỏ biên hàng. Với seed42, 33.215 giá trị dương trong ma trận 17.839 × 2.434 tương ứng khoảng 99,924% phần tử bằng 0. Các ô 0 biểu diễn thiếu quan sát trong ma trận dương. BPR dùng ô chưa quan sát làm negative mẫu trong mục tiêu xếp hạng.
- **Chống leakage.** Các hàm nạp context train có allowlist artifact và kiểm manifest. Phần query chỉ vào bộ chấm. Không cấp query cho profile, vector người dùng mới, rule mining hay lựa chọn hyperparameter. Validation chọn cấu hình. Tất cả seed ghi cấu hình đã chọn trước khi chấm development-test. Split này là holdout theo user và seed, không phải phép đo dự báo tương tác xảy ra trong tương lai.

[Code tạo split và loader](../ml/final_context.py) · [Data card F2](research/data-card-final.md) · [Giao thức F3](research/f3-model-card.md)

## 6. Mười thuật toán và phần kiến thức cần nhớ

Các biểu thức dưới đây dùng ký hiệu rút gọn. Đọc từng hàng cùng source để thấy chi tiết fallback và tie-break.

| Model | Đại lượng chính | Đổi kết quả khi nào |
| --- | --- | --- |
| Popular | Số user train đã recommend game, tức tổng cột của ma trận nhị phân. | Cùng artifact, thứ tự gốc cố định. Chọn hoặc ẩn game chỉ thay tập ứng viên. |
| Content | TF-IDF trên token có namespace `tags:` và `genres:`. Cộng vector game đã chọn rồi chuẩn hóa L2 thành profile, xếp theo cosine với vector ứng viên. | Game có metadata tương tự support được tăng điểm. Thiếu tín hiệu thì dùng Popular. |
| ItemCF | Cosine giữa hai cột tương tác của user train. Giữ top láng giềng mỗi game, cộng điểm láng giềng theo support. | Game thường được cùng nhóm user train recommend sẽ lên hạng. Thiếu support/láng giềng thì fallback. |
| BPR | Item factors học từ train. Fold-in tối ưu một vector user mới từ support. Điểm game là tích vô hướng với vector này. | Hữu hiệu khi support nằm trong catalog và item factors có tín hiệu. |
| Hybrid fixed | Min-max điểm Content và BPR trên tập ứng viên hợp lệ, trộn `α × content + (1−α) × BPR`. | `α` cố định theo cấu hình chọn trên validation. |
| Hybrid adaptive | Cùng phép trộn, dùng `α = a/(a + số support hữu hiệu)`. | Khi support hữu hiệu tăng, trọng số BPR tăng. |
| Hybrid MMR | Lấy một pool top của hybrid. Chọn lần lượt theo `λ × relevance − (1−λ) × max_similarity_to_selected`. | Giảm ưu tiên game rất giống những game đã chọn. Với `λ = 1`, phần phạt bằng 0. |
| Semantic | Vector dense 384 chiều từ all-MiniLM-L6-v2 ONNX, dùng text tag/genre, mean pooling có attention mask và chuẩn hóa L2. Xếp theo cosine với profile. | Có thể biểu diễn quan hệ gần nghĩa giữa metadata. Vector game được tạo offline, API đọc artifact. |
| Semantic Hybrid | Trộn điểm Semantic và BPR sau chuẩn hóa trên ứng viên. | Kết hợp gần nghĩa metadata với mẫu đồng tương tác. Trọng số chốt qua validation. |
| Association | Apriori tìm itemset phổ biến và rule. Áp rule có antecedent nằm trong support, rồi lấy Popular lấp các vị trí còn lại. | Chỉ phần đầu thay đổi khi có rule áp dụng. Coverage thấp có thể làm ranking gần Popular. |

### Tính tay bốn cơ chế

**TF-IDF và cosine.** TF biểu diễn số lần token xuất hiện. Mỗi tag/genre sau chuẩn hóa chỉ xuất hiện một lần trong mô tả game của baseline này. Với mặc định smoothing của vectorizer, `idf(t) = log((1+n)/(1+df(t))) + 1`. Token có ở ít game được tăng trọng số tương đối. Cosine là tích vô hướng chia tích hai chuẩn L2. Ví dụ profile `(1,0)`, game X `(3,4)` và game Y `(2,0)` cho cosine X bằng 0,6 và Y bằng 1. Cosine so hướng của vector. ItemCF dùng cùng hình học nhưng chiều vector là người dùng train, thay vì token.

**BPR.** Với bộ ba `(u,i,j)`, i là game dương của u, j được lấy từ game u chưa quan sát. Tối ưu `−log σ(u·(qᵢ−qⱼ))` cùng phạt L2 theo bộ ba. Khi điểm i cao hơn điểm j, phần loss xếp hạng giảm. Training cập nhật cả vector user train và item factors. Artifact cần item factors để phục vụ. Fold-in giữ item factors cố định và học vector user tạm từ support của user mới. Chẳng hạn nếu điểm i là 1,2 và j là 0,2, độ chênh bằng 1 và sigmoid khoảng 0,731. Đó là đại lượng trong mục tiêu cặp, không phải xác suất Mai thích i.

**MMR.** Giả sử đã chọn A, điểm liên quan của B/C là 0,90/0,80, cosine với A là 0,95/0,20. Với `λ=0,7`, điểm chọn lần lượt bằng 0,345 và 0,50. C được chọn trước B dù relevance gốc thấp hơn. Model thực hiện bước này trong pool hữu hạn. Score API vẫn có thể là relevance gốc, do đó đọc thứ tự mảng kết quả để biết thứ hạng sau MMR.

**Apriori.** Trong 100 giỏ train, A xuất hiện 20 lần, B 25 lần, cả hai 10 lần. Rule A → B có support 0,10, confidence 0,50 và lift 2. Trọng số `confidence × log₂(lift)` bằng 0,50. Nếu mọi siêu tập của một tập X có support không vượt support X, thì X dưới ngưỡng kéo theo các siêu tập của X cũng dưới ngưỡng. Đó là cơ sở prune khi tạo ứng viên. Project đếm bằng tập transaction IDs, giới hạn itemset tới 3 và chọn một consequent. Điều kiện lift > 1 chỉ biểu diễn đồng xuất hiện vượt mức nền trong train. Khi có nhiều rule cho cùng game, lấy trọng số lớn nhất. 

[Mô hình baseline](../ml/models.py) · [BPR, hybrid và MMR](../ml/advanced.py) · [Semantic](research/semantic-model-card.md) · [Apriori và K-means](research/course-extension-model-card.md)

### Course Lab và K-means

Course Lab là phần khảo sát bổ sung trên bộ Gốc. K-means gom **game** theo vector metadata, lặp gán về tâm gần nhất rồi cập nhật tâm, hướng tới giảm tổng bình phương khoảng cách trong cụm. **Silhouette** so độ gần trong cụm với cụm lân cận. **ARI** so hai cách phân cụm sau hiệu chỉnh mức trùng ngẫu nhiên, hữu ích để đọc ổn định qua seed. Run Course chọn k=12 trong lưới 4/8/12, silhouette khoảng 0,05, cho thấy cụm còn chồng lấn. Course Lab giúp đọc cụm và rule. Top-k F3 được chấm theo giao thức ở mục 7. [Mô hình Course](../ml/course_models.py) · [Phân tích Course](../ml/course_analysis.py) · [UI Course Lab](../frontend/src/CourseLab.tsx)

## 7. Đọc bảng kết quả như một thí nghiệm

**Recall@k** lấy số game đúng trong top-k chia số game liên quan trong query. **NDCG@k** thưởng hit ở đầu danh sách. Với relevance nhị phân, `DCG@k = Σ rel(r)/log₂(r+1)` với r bắt đầu từ 1. `IDCG@k` là DCG khi xếp tối ưu mọi hit có thể, và `NDCG = DCG/IDCG`. 

Ví dụ query `{G2,G4,G7}` và top3 `[G2,G9,G4]` cho Recall@3 bằng 2/3. DCG bằng `1 + 0 + 1/log₂(4) = 1,5`. IDCG bằng `1 + 1/log₂(3) + 1/log₂(4) ≈ 2,13093`. NDCG@3 xấp xỉ 0,704. Đổi G4 lên vị trí 2 làm NDCG tăng, Recall giữ nguyên. [Hàm metrics](../ml/metrics.py)

| F3 development-test, mean qua 3 seed | NDCG@10 support1 | support3 | support5 | Recall@10 support5 |
| --- | ---: | ---: | ---: | ---: |
| Popular | 0,160090 | 0,169126 | 0,177560 | 0,252140 |
| Content | 0,022404 | 0,020765 | 0,029478 | 0,052353 |
| ItemCF | 0,048861 | 0,071942 | 0,102326 | 0,160339 |
| BPR | 0,122780 | 0,139441 | 0,150420 | 0,234933 |
| Hybrid fixed | 0,120338 | 0,142752 | 0,152392 | 0,239314 |
| Hybrid adaptive | 0,103503 | 0,136089 | 0,152079 | 0,243992 |
| Hybrid MMR | 0,120446 | 0,139810 | 0,149278 | 0,232647 |
| Semantic | 0,016407 | 0,023314 | 0,024716 | 0,043360 |
| Semantic Hybrid | 0,118315 | 0,143297 | 0,155306 | 0,240296 |
| Association | 0,155826 | 0,168691 | 0,185439 | 0,258905 |

Đọc bảng theo cột trên cùng nhóm common. F3 chạy 114 trial validation cho 3 seed. Báo cáo dùng macro-average theo case rồi lấy trung bình đều các seed. Popular dẫn ở support1 và support3. Association có điểm support5 cao hơn Popular 0,007879. Các khoảng paired bootstrap ở support5 vẫn chứa 0, nên bằng chứng hiện tại chưa xác lập Association vượt Popular. Khi bootstrap, lấy hiệu metric của hai model trên cùng case rồi lấy mẫu lại các cặp case trong mỗi seed, 2.000 lượt. Khoảng đo có điều kiện theo split và model fit sẵn. Độ lệch chuẩn giữa seed phản ánh một đại lượng khác. Thiết kế này chưa đo hiệu quả trên user thật, A/B test hoặc một holdout cuối hoàn toàn mới. [Bảng thực nghiệm](../output/final/f3/f3-20261023-b/report/report.md) · [Model card F3](research/f3-model-card.md)

## 8. Từ checkpoint nghiên cứu đến hệ thống chạy được

| Mốc | Câu hỏi kỹ thuật được trả lời | Bằng chứng cần mở |
| --- | --- | --- |
| F0 | Baseline và tài nguyên đầu vào đã được khóa thế nào? | Hash, run gốc và baseline trong [README](../README.md). |
| F1 | Pipeline Spark đọc và ghép dữ liệu đúng trên S/M/L ra sao? | Audit schema, count, Parquet và tài nguyên trong [README](../README.md). |
| F2 | Có context chung đủ để so công bằng mười model không? | [Data card](research/data-card-final.md), manifest và các split. |
| F3 | Kết quả offline theo support, seed và model là gì? | [Báo cáo F3](../output/final/f3/f3-20261023-b/report/report.md), artifact và khóa validation. |
| F4 | Model nghiên cứu phục vụ được đúng thứ hạng ở web/API ra sao? | [Runbook F4](operations/f4-serving.md) và 41.020 lượt đối chiếu ranking adapter. |
| F5 | Ngân sách tải API và LCP local có đạt không? | [QA 09/11](testing/final-remediation-20261109.md), có cả giao thức đo và mẫu. |
| F6 | Có thể chạy lại, kiểm rollout/rollback và phục hồi DB local không? | [Runbook](operations/final-verification.md) và [nghiệm thu](testing/acceptance.md). |
| F7 | Có tài liệu để trình bày và bàn giao nghiên cứu chưa? | [Báo cáo và slide hiện có](../output/reports/final-20261109/README.md). |

**Nạp model và rollback.** Bundle F4 chứa các artifact cần phục vụ từ seed 42 và manifest có hash. `seed_final` nối hoặc bổ sung game vào PostgreSQL, đồng thời ghi registry. Catalog Gốc seed42 có 2.235 game, catalog Mở rộng seed42 có 2.434 game và DB sạch sau khi seed hai bộ có 2.685 game. Con trỏ `configs/f4-serving.json` chọn bundle. API đối chiếu manifest, registry và ánh xạ game trước khi mở context. Đặt con trỏ rollback theo runbook và khởi động lại sẽ tắt context `f3`. Health probe báo tình trạng cơ bản của app/DB, còn readiness kiểm khả năng phục vụ của từng context và trả 503 nếu chưa sẵn sàng. [Runbook F4](operations/f4-serving.md) · [Seed F4](../backend/seed_final.py) · [Adapter](../backend/app/final_recommender.py)

**Fallback và cache.** Bộ Gốc có selector mặc định và các demo đăng ký theo từng artifact. Bộ Mở rộng cung cấp mười thuật toán F3 và selector `default`. Với mặc định, tín hiệu game/tag phù hợp có thể tạo gợi ý Content, còn profile trống dùng Popular. Đọc `method`, `fallback_reason` và số support hữu hiệu để giải thích request thực tế. Cache tính thành phần BPR/Content theo support đã chuẩn hóa. Artwork có cache riêng và fallback ảnh. Cache ảnh ảnh hưởng trải nghiệm tải trang. Tín hiệu model đến từ catalog và hồ sơ. [Baseline serving](../backend/app/recommender.py) · [Cache ảnh](../backend/app/artwork.py) · [Advanced models](../ml/advanced.py)

**Ba loại chứng cứ.** Điểm NDCG/Recall đo chất lượng xếp hạng offline. p95 latency đo thời gian phản hồi trong giao thức tải, 95% mẫu không vượt giá trị đó. LCP đo thời điểm phần tử nội dung lớn nhất hiện ra trong viewport. Ở lượt 09/11, 28.160 request local có 0 lỗi, p95 lớn nhất ở 10 client là 264,167 ms. Chrome foreground đạt 20/20 mẫu dưới 2,5 giây, tối đa 264 ms trên revision khung nổi bật SVG. Đây là hai phép đo local riêng. Ở lượt 10/11, launcher đạt readiness hai bộ với cả Compose và PostgreSQL cấp sẵn. Bài kiểm PostgreSQL trống có 44 ca Mở rộng, 9 bước Chrome mobile và hash hàng giống nhau sau seed lặp. Bộ hồi quy đạt 190 test, gồm diễn tập phục hồi 13 bảng và rollback/bật lại F4. [Hiệu năng local](testing/final-remediation-20261109.md) · [Biên bản launcher](../output/final/local-20261110-01/verification.json) · [Compose](../output/final/local-20261110-01/compose-verification.json) · [Hồi quy](../output/final/local-20261110-01/f6-regression/runtime.json)

## 9. Bài thực hành và cách đọc lỗi

1. **Mở DevTools → Network.** Đăng nhập bằng tài khoản thử. Đổi context và đổi model. Tìm request `recommendations`, đối chiếu query string và JSON `model_version`, `method`, `fallback_reason`, `support_count`, `effective_support_count`. Xác nhận ID game đã chọn không xuất hiện trong top-k.
2. **Tách support và wishlist.** Lưu một game đề xuất rồi reload. Đối chiếu wishlist, hồ sơ và số support. Tiếp theo Thích game, quan sát phiên bản hồ sơ và thử load lại gợi ý. Dùng tài khoản thử khác để kiểm dữ liệu tách theo phiên.
3. **Xem Research và Course Lab.** Với tài khoản thử đã đăng ký, cấp admin bằng lệnh dưới, sau đó đăng xuất và đăng nhập lại. Mở thử cùng endpoint khi ở role thường và admin. So một seed ở báo cáo offline với bộ Mở rộng đang phục vụ. UI quản trị đọc kết quả đã tạo, bảng F3 ghi cả ba seed.
4. **Chạy kiểm toàn vẹn.** Lệnh `verify_f3` đọc run hiện có và đối chiếu receipt, không cần train. Gate F6 dùng PostgreSQL tạm, chạy suite, restore rồi dọn môi trường. Chọn đường dẫn evidence mới mỗi lần.
5. **Tự vẽ lại sơ đồ.** Từ một game đề xuất, lần ngược qua score, context, vector, train split, record Steam. Sau đó làm đường thứ hai từ thẻ tới wishlist và tài khoản. Hai đường dùng chung catalog nhưng có nguồn trạng thái khác nhau.

```powershell
.venv\Scripts\python.exe -m backend.admin your-email@example.com
.venv\Scripts\python.exe -m scripts.verify_f3 --run output/final/f3/f3-20261023-b
$qaRun = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
.venv\Scripts\python.exe -m scripts.check_f6 --output "output/final/f6/$qaRun"
```

| Triệu chứng | Chỗ kiểm đầu tiên |
| --- | --- |
| Docker không kết nối | Mở Docker Desktop, kiểm `docker compose ps`. Nếu dùng `-LocalPostgres`, kiểm PostgreSQL và `DATABASE_URL` của môi trường đó. |
| Migration hoặc seed lỗi | Đọc bước lỗi đầu tiên. Xác nhận đang ở `cuoi-ki`, đúng URL DB, migration `head`, baseline run và file manifest có sẵn. |
| Bộ Gốc sẵn sàng, Bộ Mở rộng 503 | Kiểm readiness `f3`, con trỏ F4, cảnh báo nạp bundle và registry/catalog. Khởi động lại sau khi thay cấu hình. |
| GET hoạt động, ghi nhận 403 | Đối chiếu `Origin` thực tế, cổng web và `X-CSRF-Token`. Với admin route, kiểm role hiện tại. |
| API trả `no_known_support` | So số support đã chọn với số support hữu hiệu của context. Đổi catalog có thể đổi giao của hai tập. |
| Hai model có score khác thang | Đọc thứ hạng, giải thích và kiểu score theo model. So chất lượng bằng protocol offline cùng ứng viên và metric. |

[Runbook kiểm chứng](operations/final-verification.md) · [Readiness và rollback](operations/f4-serving.md) · [Nghiệm thu](testing/acceptance.md)

## 10. Câu hỏi tự kiểm tra và vấn đáp

| Câu hỏi | Trả lời ngắn theo Playnext |
| --- | --- |
| Cold-start ở đây là gì? | Tài khoản mới có ít hoặc chưa có game đã thích. Offline mô phỏng bằng 1/3/5 support trên user tách khỏi train. Online cho chọn game/tag hoặc nhận fallback. |
| Vì sao split theo user? | Để đánh giá user chưa từng tham gia fit. Nếu chia tương tác mà giữ cùng user ở train/test, mô hình có thể học hồ sơ user trước khi giả lập cold-start. |
| Query có vai trò gì? | Là phần lịch sử dương giữ lại để chấm. Support là phần nhìn thấy. Candidate là tập game có thể trả về. |
| Vì sao train catalog khác DB catalog? | DB gộp để hiển thị và lưu sở thích. Ranking mỗi context chỉ dùng catalog của model. Giao giữa support và catalog quyết định số support hữu hiệu. |
| Popular mạnh có phải là lỗi? | Popular đo tín hiệu tần suất train và ổn định khi support mỏng. Nó là baseline quan trọng. Giữ nguyên kết quả khi model phức tạp thua. |
| BPR đã học người dùng mới thế nào? | Tạo vector tạm từ support mới, chấm qua item factors cố định. Các cặp query chỉ dùng sau đó để chấm thí nghiệm. |
| MMR tối ưu cái gì? | Trade-off giữa relevance và độ trùng với các lựa chọn trước. Đọc cả chỉ số ranking và chỉ số đa dạng khi phân tích. |
| Tại sao confidence và lift cần cả hai? | Confidence cho biết tần suất B khi có A. Lift đặt tần suất ấy cạnh mức phổ biến của B. Một B rất phổ biến có thể tạo confidence cao và lift gần 1. |
| Vì sao association nhỉnh hơn mà chưa kết luận thắng? | Điểm trung bình support5 chỉ là ước lượng điểm. Khoảng chênh lệch theo từng seed còn chứa 0. |
| Khác nhau giữa like, click và save? | Like đổi sở thích, click ghi sự kiện, save ghi wishlist. Dislike gỡ sở thích và ẩn game. |
| Vì sao cần Alembic, seed và registry riêng? | Migration tạo schema. Seed nhập nội dung và registry. Registry cùng manifest gắn DB với artifact mà API nạp. |
| Tại sao xóa game khỏi wishlist rồi reload vẫn đúng? | API sửa quan hệ user/game trong DB, sau đó UI đọc lại trạng thái của đúng phiên. Kiểm thử hai tài khoản kiểm cả phản hồi cũ đến muộn. |
| Môi trường local đã chứng minh gì? | Có thể chạy trên workspace và artifact hiện có, seed từ DB mới, gợi ý hai bộ, thực hiện hành trình chính, kiểm regression và phục hồi DB theo biên bản. |
| Làm sao kiểm một con số trước khi trình bày? | Mở báo cáo tương ứng, nhìn seed, catalog, model, support size, cutoff, mẫu số và môi trường đo. Nói rõ kết quả thuộc offline, API hay browser. |

Một bài trình bày 3 phút có thể đi theo thứ tự **bài toán ít lịch sử → nguồn Steam → split và metric → kết quả Popular/Association → request thực tế**. Khi demo, dùng một request có support và một request rỗng để cho thấy cách kiểm `method` và fallback. Khi hỏi sâu về triển khai, mở đúng ba tệp `App.tsx`, `main.py` và `final_recommender.py`, sau đó lần xuống một thuật toán ở mục 6.

