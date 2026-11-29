# F1 — nghiệm thu scale M/L, 04/10/2026

**Đạt F1 ETL local ở S/M/L:** M có 20.000 users/2.594 items/37.199 pairs; L dùng toàn bộ 25.485 users/2.869 items/47.492 pairs. M, L và L fresh-JVM restart đạt exact parity cả 8 nhóm, có Parquet đọc lại, physical plans, event logs, số đo time/RSS/cgroup/task I/O. Regression đạt 54 tests. Đây là mở rộng từ pilot S tới toàn bộ nguồn V1 hiện có; chưa nghiệm thu F2–F7, M5/M6 hoặc toàn đồ án.

Evidence: [verification](../../output/final/f1-scale/20261004T145500Z/verification.json), [acceptance inputs](../../output/final/f1-scale/20261004T145500Z/acceptance-inputs.json), [frozen plans](../../output/final/f1-scale/20261004T145500Z/frozen-plans.json), [runtime checks](../../output/final/f1-scale/20261004T145500Z/runtime-final.json). Folder `20261004T145500Z` là nhãn run; thời điểm thực nằm trong JSON. [F1 S report](f1-report.md) và evidence S cũ giữ nguyên.

## Đầu vào, sampling và code

`configs/final/f1-m.json`, `f1-l.json` được khóa trước conversion/Spark. Kế thừa nguyên raw hashes, positive policy, features, seed104 và budgets từ plan F0; thêm `active_stage` và dataset ID riêng. Reviews SHA `a934bf74d8579bb25bc7bf24e652a87e2ccc91064e429a4cb4af5809178687a8`, metadata SHA `717f4653a26585fec8f463f59311a654127c2ed66b07b9f78b4c0ce64961c740`. Không tải raw/dependencies mới. V2 prefix thiếu recommend vẫn không đạt label gate.

Chọn uniform bằng `random.Random(104).sample(sorted(unique_raw_users), n)`, giữ mọi observation của selected users trước cleaning, bao gồm nhãn âm và duplicate user rows. S/M được lấy độc lập theo kích thước, **không bảo đảm các mẫu lồng nhau**; L chứa toàn bộ valid raw users. Đây không phải paired cohort comparison hoặc kết quả mô hình. M có cùng số user với historical M1 sample20k nhưng khác seed/context; L tăng 27,425% số raw users so với 20k. Không so điểm số mô hình của hai dataset như bằng chứng cải thiện.

Converter hiện chọn S/M/L theo plan, mặc định vẫn S. Metadata/users/reviews projection của cả M/L khớp từng chunk hash/count/size với conversion S đã nghiệm thu: 32.135 metadata rows, 25.799 raw-user rows, 59.305 review observations. Chỉ selected-user projection khác. Không cắt prefix lịch sử, không k-core, không đưa review text/query/sentiment vào feature. Label phải boolean; loại cả pair có true/false conflict, rồi chọn positive và join numeric ASCII metadata ID. Metadata first valid source row; timestamp thiếu năm giữ null. Các quy tắc của S giữ nguyên.

Đổi code converter làm đổi resume fingerprint: **không resume conversion S cũ bằng converter mới**. Dùng verifier read-only để kiểm S hoặc tạo directory mới. M/L completed reuse chỉ khi input/config/code/chunk hashes khớp; L reuse 16 chunks/0 new, 0,332s, manifest không đổi. S đã có interrupted→resume 2 reused/12 new; evidence này được kiểm lại, không dựng lại hoặc thay thế.

Backups bốn source files trước sửa nằm ở `source-before/`, đối chiếu provenance của S. Code chính: `convert_f1.py`, `f1_linux_monitor.py`, `spark_f1.py`, `run_f1.py`; thêm `check_f1_memory_guard.py`, `verify_f1_scale.py`, `tests/test_f1_scale.py`. Ba tests mới kiểm chọn M/L vẫn giữ nhãn âm/toàn observation, từ chối stage/count sai trước tạo namespace và cgroup v1/v2/unavailable.

## Runtime và giới hạn tài nguyên

Image mới `playnext-f1-scale:20261004`, exact ID `sha256:4c9873db0d421c1571b75d6b1f9c4e487155fdca50bced49189aa6048fce2564`. Rebuild thực bằng `build_f1_docker`, cached layers/dependencies; context allowlist chứa code/lock/JDK, không raw/.env/DB. Hash mọi context file đã kiểm. Image S, plan F0 và `f1-docker.json` không đổi. Python3.11.17/JDK17.0.15/PySpark4.0.4, local[2], driver1g, shuffle4, AQE bật, UI tắt. Native Windows runtime candidate trong plan là provenance kế thừa; runtime thực nằm trong từng manifest và `environment.json`.

Mỗi job dùng container tạm `--rm --network none --cpus 2 --memory 2g --memory-swap 2g`. Typed input mount readonly; chỉ report và output namespace mới có quyền ghi. Trước launch kiểm 3 mẫu RAM≥4GiB và disk≥8GiB; khi chạy kiểm host RAM≥1,25GiB, RSS≤2GiB, output/temp≤2GiB, timeout600s. Không dừng ứng dụng khác/DB, không hạ budgets, không drop cache trong lượt scale này. Có một lượt rebuild; các job kế tiếp hưởng cache trạng thái tự nhiên, không là phép thử cold/warm cache được kiểm soát.

Mount thực dùng **cgroup v1**. Sampler cũ chỉ đọc v2 nên không có cgroup peak ở S; source mới đọc v1 `memory.usage_in_bytes`, `memory.max_usage_in_bytes`, `memory.limit_in_bytes` hoặc v2 equivalents. Missing/unlimited giữ null. Tên counter và giới hạn được đối chiếu [kernel cgroup v1 documentation](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v1/memory.html) và [cgroup v2 documentation](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html), cùng kiểm file thực trong container; unit fixtures không thay cho số đo thực.

Guard smoke chạy container riêng giới hạn128MiB, cố ý đặt RSS budget1 byte: worker exit86, `process tree RSS budget`, status aborted, cgroup peak dương/limit đúng. Đây là kiểm logic tự dừng, **không thử physical OOM**. Sampler failure sẽ exit87; launcher kiểm actual Linux RSS/breach/status trước parity/publish. RSS lấy mẫu0,5s có thể miss spikes hoặc double-count shared pages; cgroup peak bao gồm page cache, khác summed RSS. Docker kernel cap là lớp giới hạn riêng.

## Parity và dữ liệu sạch

| Run | Users / items / positive pairs | Exact groups | Completed stages | Zero-positive users |
|---|---:|---:|---:|---:|
| f1-m-20261004-a | 20.000 / 2.594 / 37.199 | 8/8 | 99 | 1.866 |
| f1-l-20261004-a | 25.485 / 2.869 / 47.492 | 8/8 | 99 | 2.358 |
| f1-l-20261004-restart | 25.485 / 2.869 / 47.492 | 8/8 + canonical identical to L | 99 | 2.358 |

Groups: users, games/title/tags/genres, interactions/labels/dates, quality, eligibility, history histogram, tag counts, genre counts. Oracle dùng stdlib cleaning độc lập; verifier kiểm selected-user seed/count và SHA pseudonyms từ projection, toàn raw projection không thay đổi, Parquet hash/PAR1/schema/rows, physical Join/Aggregate/Window và event stages không failure. L counts khớp full-source survey F0. Fixture adverse cases đã chạy ở S và được verifier kiểm lại.

| Quality check | M | L |
|---|---:|---:|
| Selected review rows | 46.488 | 59.305 |
| Positive / negative raw observations | 41.106 / 5.382 | 52.473 / 6.832 |
| Duplicate-pair surplus | 683 | 874 |
| Conflicting pairs removed | 0 | 0 |
| Positive pairs thiếu metadata | 3.298 | 4.200 |
| Negative pairs removed | 5.308 | 6.739 |
| Complete / incomplete dates | 38.591 / 7.897 | 49.186 / 10.119 |
| Eligibility trước split, cần k+1: k=1 / 3 / 5 | 7.830 / 2.816 / 1.049 | 10.023 / 3.584 / 1.365 |

Metadata toàn nguồn: 2 invalid ID, 1 duplicate ID. Invalid review item ID/label quan sát0; conflict0 ở nguồn thực không thay thế hostile fixture. L giữ 2.358 user zero-positive và 13.104 user chỉ một joined positive. Eligibility trên đây **chưa phải final validation/test cases**: F2 train-only catalog filtering/splits có thể làm giảm số đủ điều kiện. Game set ETL chưa là train-only common catalog.

M/L đều có 5 bảng Parquet, thực8 parts, tối đa2/table. M: interactions37.199, games2.594, users20.000, tag_stats329, genre_stats20. L:47.492/2.869/25.485/331/20. Positive:boolean, posted_date:date. Output gồm markers/CRC: M3.173.202bytes, L4.496.777bytes. `.incomplete` chỉ rename sau resources/parity đạt; không append vào failed stage hoặc ghi đè run cũ.

## Số đo thật

| Số đo | M | L | L restart |
|---|---:|---:|---:|
| Reference chunk verify + clean + canonical JSON, Windows | 1,373s | 1,631s | 1,583s |
| JVM startup | 4,315s | 3,869s | 3,533s |
| Spark ETL gồm quality/write/readback | 20,204s | 19,977s | 21,166s |
| Trong ETL: write/readback 5 bảng | 7,242s | 6,987s | 8,128s |
| Compact canonical audit sau ETL | 3,100s | 3,327s | 3,854s |
| Peak summed Python+JVM RSS, bytes | 1.069.826.048 | 1.208.250.368 | 1.121.783.808 |
| Peak cgroup memory gồm cache, bytes | 1.298.370.560 | 1.233.936.384 | 1.192.992.768 |
| Host RAM available thấp nhất | 3,925GiB | 3,818GiB | 3,707GiB |
| RAM launch gate thấp nhất | 5,187GiB | 4,955GiB | 5,040GiB |

All RSS/cgroup peaks dưới limit2GiB. Python/JVM peaks riêng nằm trong verification/`linux-memory.json`, có thể xảy ra khác thời điểm. Conversion M15 chunks/137.239 projected rows/15.539.801bytes, 5,311s nội bộ/6,116s process; L16 chunks/142.724 rows/15.695.778bytes, 5,341s/6,117s. Conversion process peak RSS khoảng29MiB. Không gọi số projected rows là số raw reviews: projection chứa metadata, user inventory và selected IDs nữa. Qua ETL khoảng6.793 M hoặc7.144 L projected input rows/s, bao gồm nhiều quality/readback actions; không phải single-pass ingestion hay throughput API.

| Logical task I/O | M | L (restart giống L) |
|---|---:|---:|
| Input bytes / task records | 90.535.407 / 417.827 | 103.456.906 / 498.912 |
| Output bytes / task records | 3.148.482 / 60.142 | 4.461.797 / 76.197 |
| Local shuffle read / write bytes | 14.457.300 / 14.489.182 | 17.056.181 / 17.088.142 |

Counter task là tổng qua actions/stages, gồm rereads, không physical disk bytes hoặc unique source input. Canonical restart exact không đòi mọi timing/RSS hoặc Parquet encoding hash phải bằng nhau. Bảng time chưa là benchmark công bằng: reference và Spark khác OS, output/audit costs và cache không kiểm soát; L nhanh hơn M trong một lượt không là scale speedup. L chỉ59.305 review observations của V1 hiện có, không million-row/multi-node scaling. Tổng persistent venv/Docker layers/caches không nằm trong claim output/temp2GiB; context/dependency files local được giữ cho tái lập.

## Nghiệm thu, bảo toàn và bước tiếp theo

`check_m2 --output .../runtime-final.json`: **54 tests PASS**, pip check, Alembic check, frontend build, M1 audit PASS; một warning deprecation Starlette/AnyIO cũ. Probe HTTP health/catalog/static và API PID8592/cwd/venv/model loading đạt. Before/after DB giữ4 users/2.235 games/7 model versions/7 experiment runs, schema49656c99f9e2, M1/M4/semantic run IDs không đổi. Không UX/serving change nên không có browser QA mới.

`verify_f1_scale` kiểm lại S acceptance read-only, 196 historical protected files và393 frozen S/F0/model evidence files. New acceptance manifest khóa M/L/config/conversion/reports/output/guard/context/runtime evidence; source/docs sống chỉ lưu provenance để F2 được tiến tiếp. Verifier có thể chạy lại không ghi đè evidence. Parent source, snapshots/ZIP/remote giữa kì giữ nguyên; không seed/reset/DB import, không model train/tune/activation.

**Bước kế tiếp F2:** chọn L làm nguồn candidate có lineage mới; khóa dataset/card, train-only catalog, splits/candidates/config/protocol và leakage tests, adapter đọc compact Parquet/typed data có giới hạn. Giữ cohort0-history tách1/3/5-support, validation-only selection, BPR fixed-item support-only fold-in; test M1 cũ đã xem. F2 phải đo retention sau catalog filtering và chứng minh reproducibility trước F3 rerun Popular/TF-IDF/ItemKNN/BPR/hybrid/MMR/semantic trên cùng context. Chưa có F2 manifest/splits/model metrics trong lượt này. F4–F7/load/CI/restore/rollback/fresh-machine/final reports vẫn mở; chưa tạo ZIP/remote cuối kì.

Commands reproduce/verify nằm ở đầu README. Luôn dùng run ID/conversion/context/output mới. F7 packaging phải bổ sung Dockerfile/scripts/scale plans và evidence được phép vào allowlist, loại .env/raw reviews/accounts/DB, rồi kiểm gói đã giải nén; không ZIP toàn thư mục.
