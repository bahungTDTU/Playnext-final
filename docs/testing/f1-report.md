# F1 — nghiệm thu pilot S5k, 04/10/2026

**Đạt phạm vi pilot F1 đã khóa tại F0:** PySpark thật, Parquet, schema/quality, parity, plan/events, time/RSS/I/O, conversion resume và Spark restart. **M20k/L25.485 chưa chạy**; S nhỏ hơn sample20k của M1, không tuyên bố đã mở rộng quy mô cuối kì hay hoàn thành M5/M6. Evidence chính: `output/final/f1/20261004T133500Z/verification.json`. Tên folder là nhãn run; timestamps thực nằm trong JSON.

## Đầu vào và semantics

- Raw V1 giữ nguyên: reviews SHA `a934bf74d8579bb25bc7bf24e652a87e2ccc91064e429a4cb4af5809178687a8`; metadata SHA `717f4653a26585fec8f463f59311a654127c2ed66b07b9f78b4c0ce64961c740`. Không tải V2 và không suy nhãn từ text/hours.
- Sample user seed104: chọn uniform từ sorted unique valid raw users, giữ toàn bộ review của user được chọn, gồm nhãn âm/dòng trùng. Không k-core, không cắt prefix lịch sử. Label phải là boolean; loại cả pair nếu true/false xung đột. Metadata first valid source row theo row index, join numeric ASCII ID, title fallback app_name, features chỉ tags/genres. Ngày thiếu năm/không hợp lệ giữ null; duplicate pair lấy ngày đầy đủ sớm nhất.
- `configs/final/f1-pilot.json` giữ nguyên bản F0; namespace mới, không training/split/tuning/test hay DB import/serving activation. Pseudonym SHA256 vẫn là pseudonym, không gọi là ẩn danh không thể đảo.

## Thực thi và sự cố đã giữ

`convert_f1` dùng `ast.literal_eval`, bound expanded line1MiB, chunk≤10k rows/16MiB. Projection giữ kiểu/null và bỏ review text. Streaming đến EOF/CRC, không giữ toàn raw reviews trong RAM. Có4 loại JSONL: metadata32.135 rows, raw-user25.799, reviews59.305, selected-user5.000; tổng14 chunks/15.112.902bytes. Tập ID inventory có ceiling100k; không collect raw vào Python qua Spark.

Ngắt chủ động sau2 metadata chunks; manifest interrupted được lưu. Resume kiểm input/config/code fingerprint và hash/size/count từng chunk trước tái sử dụng:2 reused/12 new,5,34s; sự kiện ngắt1,16s. Lần gọi sau completed-reuse14chunks/0new mất0,27s. Chỉ các chunk commit được dùng, partial không append; orphan giữ tên abandoned. Unit tests kiểm hostile literal, line budget, conflict, invalid bool/ASCII ID, missing/impossible date, empty user, tamper/config mismatch và parity sai một label/traversal.

Dependencies pin PySpark4.0.4/Py4J0.10.9.9/wheel0.45.1/setuptools80.9.0; SHA từ PyPI chính thức. Tổng435.789.218bytes; range downloader32 I/O slots,≤32MiB buffers, hoàn tất28,61s/peak process89,08MiB. Cộng48.247.712bytes layer Python official vẫn dưới ceiling1GiB. `.venv-bigdata` riêng cài offline/no-index/require-hashes/no-build-isolation; pip check đạt. [Spark4.0.4 installation](https://spark.apache.org/docs/4.0.4/api/python/getting_started/install.html) hỗ trợ Python3.9+ và Java17+.

Các lỗi không bị xóa:

| Lượt | Kết quả | Xử lý/bằng chứng |
|---|---|---|
| install/runtime | pip download treo, dừng đúng owned pip; exit15 | monitor/stdout/stderr ở output F1; retry offline sau tải/hash đạt |
| dependencies, dependencies-curl | request lớn treo; partial giữ nguyên | download-interrupted.json và probes; không đổi pin/budget |
| f1-fixture-20261004-a | khởi chạy trước build wheel hoàn tất, thiếu module | manifest/failure giữ; đợi install completed rồi run mới |
| f1-fixture-20261004-b | Windows Hadoop filesystem thiếu HADOOP_HOME/winutils | full stderr/failure; không tải binary ngoài; chuyển fallback đã chốt |
| f1-fixture-20261004-linux-a | RAM gate1,93GiB chặn trước launch | không publish, không chạy job vượt gate |

Hadoop Windows cần native filesystem support ([Apache guidance](https://cwiki.apache.org/confluence/spaces/HADOOP2/pages/120730292/WindowsProblems)). Docker fallback dùng Python3.11.17 official digest, JDK17.0.15 từ image Maven cached, lock Spark giữ nguyên. Pin/provenance: `configs/final/f1-docker.json`, `docker-context-manifest.json`, `environment.json`. Cached JDK ID là local image ID, chưa là portable registry digest.

Build khiến Docker VM giữ3.419.052KiB clean cache (Dirty0); host available giảm còn1,90GiB. Đã đọc `/proc/meminfo`, sync + drop_caches=1 để giải phóng clean file cache; không restart apps/DB/volume. WSL trả RAM dần; launcher chỉ chạy khi phép đo mới≥4GiB. Thao tác này áp dụng chuẩn bị runtime; **không gọi các timing bên dưới là cold-cache benchmark được kiểm soát**.

## Spark/Parquet và parity

Runtime `local[2]`, driver1g, shuffle4, AQE bật/UI tắt. Container network none,2CPU/memory2g/swap2g, inputs mount read-only; chỉ mount typed inputs và reports/output riêng, không root/env/raw/DB. Native SQL xử lý schema/null/ID filters, broadcast selected-user join, deterministic Window metadata, min/max label + counts/date aggregation, conflict removal trước positive selection, metadata join, histories/tag/genre aggregation. Không Python UDF/Pandas wrapper hay whole-raw collect/toPandas. Chỉ cleaned compact output gated≤100k rows/table mới `toLocalIterator()` cho audit.

Ba run completed:

| Run | Users/items/pairs | Parity | Completed stages |
|---|---:|---|---:|
| f1-fixture-20261004-linux-b (synthetic, tách riêng) | 3/2/2 | 8/8 exact | 104 |
| f1-s-20261004-a (real) | 5.000/1.390/9.296 | 8/8 exact + F0 sample keys/pairs/metadata exact | 98 |
| f1-s-20261004-restart (fresh JVM/container) | 5.000/1.390/9.296 | 8/8 exact + canonical giống runS đầu | 98 |

8 nhóm: users, games/title/tags/genres, interactions/labels/dates, quality, eligibility, history histogram, tag counts, genre counts. Fixture kiểm first-row duplicate, true/false conflict, null/non-ASCII/bool IDs, label số1 không phải true, missing/impossible year/date, duplicate user và giữ user rỗng.

Sample thực:11.631 review rows selected,10.253 positive/1.378 negative,150 duplicate pair surplus,0 conflict quan sát,821 positive pairs thiếu metadata,1.364 negative pairs bỏ;9.664 complete dates/1.967 incomplete. Giữ499 user zero-positive trong5.000 users. Eligibility **trước split**, cần k+1:1→1.959,3→700,5→263; không là số test cases sau F2.

Parquet đọc lại bằng Spark: interactions9.296, games1.390, users5.000, tag_stats323, genre_stats20. Tối đa2 parts/table, thực7parts; không partition theo user tạo tiny directories. Tổng854.844bytes gồm marker/CRC. Schema positive:boolean/posted_date:date; header/footer PAR1/hash kiểm. Ghi `.incomplete`, chỉ rename publish sau parity; failed namespace không ghi đè. Plans `spark/plans.json`; event logs zstd và `event-summary.json` giải nén bằng codec JVM đã khóa, không rerun ETL.

## Số đo thật và giới hạn

| Số đo | S đầu | S restart |
|---|---:|---:|
| Reference cleaning + chunk verify + canonical JSON (Windows stdlib) | 0,745s | 0,716s |
| JVM startup | 3,811s | 3,907s |
| Spark ETL gồm quality/write/readback Parquet | 18,611s | 18,371s |
| Trong ETL: write/readback5 tables | 6,521s | 6,548s |
| Compact canonical audit sau ETL | 2,473s | 2,424s |
| Peak summed RSS Python+JVM (0,5s sample) | 969,72MiB | 902,59MiB |
| Peak Python / JVM riêng (có thể không cùng thời điểm) | 43,89 / 925,83MiB | 46,02 / 855,67MiB |
| RAM host thấp nhất trong job | 3,776GiB | 3,641GiB |

ETL input projection122.239rows/15.112.902bytes; S đầu khoảng6.568 projected input rows/s với nhiều action/audit, không là single-pass ingestion hay throughput API. Event task I/O của cả2 S runs: input61.476.739bytes/195.436records, output848.112bytes/16.029records, local shuffle-read7.302.140bytes/shuffle-write7.331.938bytes. Đây là counter tổng các task/action, gồm reread/shuffle, không physical disk bytes hoặc unique source bytes. Raw source nén9.676.438bytes; literal conversion tách thời gian như trên.

Spark có chi phí JVM/quality/Parquet lớn ở sample này. Reference và Spark cùng semantics/input nhưng khác output/audit costs và OS runtime; **không suy speedup hoặc so sánh tốc độ công bằng từ tỷ số timing này**. Chưa đo M/L, multi-node scaling hay isolated cache policy. RSS cộng có thể double-count shared pages và miss spikes; driver/local executors chung một JVM. Cgroup peak unavailable trong mount này (`0` raw sentinel được verifier chuyển null), không phải peak0. Docker hard memory/CPU limits có trong command; RSS Python/JVM thực được đo. Workspace evidence/dependency context khoảng1,51GiB trước freeze, ETL temp/output riêng nhỏ; không gộp venv/Docker persistent layers/cache thành claim total footprint2GiB.

## Regression, nghiệm thu và bước tiếp

`check_m2 --output .../runtime-final.json`: **51 tests PASS**, pip/Alembic/frontend build/M1 audit PASS; một deprecation warning Starlette/AnyIO cũ. Probe before/after API health/catalog/static/cwd/venv/model loading đạt; DB vẫn4users/2.235games/7modelversions/7experimentruns, schema49656c99f9e2. Không browser QA mới vì không sửa UX/serving.196 historical protected files và frozen F0 evidence/plan giữ hashes; source cha/giữa kì/ZIP không động tới.

Verifier F1 freeze evidence riêng; docs/source đang sống chỉ lưu provenance, có thể tiến lên F2. F0 verifier cũ khóa cả docs hiện hành nên không dùng để kiểm working tree sau cập nhật F1; F1 verifier kiểm lại immutable F0 evidence/plan và protected models. Không sửa/ghi đè verifier hay report F0.

Tiếp theo: M20k/L25.485 nếu resource gate đạt, namespace/config riêng và cùng parity/measurements; sau đó **F2** freeze dataset/card/train-only catalog/splits/candidates/protocol mới trước F3 rerun toàn model family. Không đi thẳng training hoặc dùng metricsV1 điền cho context mới. V2 recommend gate vẫn blocked; source thay thế hiện tại là V1 đủ lịch sử. F4–F7, CI/load/restore/rollback/fullaccessibility/fresh-machine/final reports vẫn mở. Packaging F7 cần đưa Dockerfile/evidence mới vào allowlist đúng phạm vi; lượt này không tạo ZIP hay remote.
