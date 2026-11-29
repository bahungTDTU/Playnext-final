# F3 preparation — 23/10/2026

## Kết luận

**PASS phần chuẩn bị; BLOCKED_RESOURCES đối với huấn luyện. F3 chưa nghiệm thu.**
Không có model fit, validation selection, development-test, activation hay metrics F3 mới.

## Công việc đã thực hiện

- Xác nhận F2 primary `f2-l-20261021-a` là nguồn tiếp theo. Streaming SHA-256 khớp **145 tệp evidence accepted**, **37 payload files** và **31 pins** (ML source, configs, locks, protocol, encoder, serving pointers). Đây là kiểm toàn vẹn evidence đã nghiệm thu, không phải chạy lại audit ngữ nghĩa/replay F2.
- Tạo `configs/final/f3.json`: seeds42/43/44, cùng context/candidates v1, K10, tags/genres, train-only fit và support-only fold-in. Lưới kế thừa configs M4/semantic/course; không chọn lại sau xem test. 38 trials/seed, **114 trials dự kiến**: ItemCF3, BPR8, fixed5, adaptive5, MMR3, semantic hybrid5, association9. Popular/Content/semantic thuần không có grid selection riêng. 114 là ngân sách, **không phải số lượt đã chạy**.
- Khóa quy tắc ghi trials/selections/model hashes cho **tất cả ba seed trước mọi development-test scoring**. CI paired-user trong từng seed, không gộp seed; ILD cùng không gian TF-IDF. Không bật models mới lên website.
- `scripts.prepare_f3` kiểm provenance/hash/grid/encoder và lấy ba mẫu tài nguyên mới. Receipt mới mỗi lần; từ chối overwrite hoặc đường dẫn ngoài `output/final/f3`. CLI này **chỉ chuẩn bị**, chưa phải training runner.
- Sửa `scripts.resource_preflight.swap_observation`: Windows PDH lỗi thì swap=`null` và lý do cụ thể; không giả swap=0, không hạ ngưỡng RAM và không sửa cấu hình Windows.

## Lệnh và evidence thật

Tất cả lệnh từ root `cuoi-ki`:

```powershell
.venv/Scripts/python.exe -m scripts.resource_preflight --output output/final/f3/20261023/preflight.json
.venv/Scripts/python.exe -m scripts.prepare_f3 --output output/final/f3/20261023/attempt-01
.venv/Scripts/python.exe -m pytest -q --basetemp=output/final/f3/20261023/pytest-tmp-02 tests/test_f3_preparation.py tests/test_f2.py tests/test_m4.py tests/test_semantic.py tests/test_course.py
```

- Preflight ban đầu crash `PdhAddEnglishCounterW failed`; sau sửa đã lưu inventory thật. RAMmin **1,085 GiB**, disk **45,728 GiB**; swap không khả dụng, Java probe timeout; semantic venv có ONNX/tokenizers. Không download/cài dependencies.
- `attempt-01/preparation.json`: input audit PASS; RAM ba mẫu **1,411 / 1,405 / 1,428 GiB**, disk **45,728 GiB**. **FAIL launch gate >=2 GiB RAM**, nên trạng thái `blocked_resources`; CLI định nghĩa exit2 cho trường hợp này. Ngưỡng launch2GiB/disk8GiB/hostfloor1,25GiB giữ theo gate F2; F3 dự kiến cap process-tree1GiB/output2GiB/3600s mỗi stage, sequential. Các cap là ràng buộc kế hoạch, chưa đo hay triển khai monitor cho worker F3.
- Lượt regression đầu `tests.json`: **46 PASS/1 FAIL**, do `WinError5` khi rename file tạm của fixture F2 trong sandbox Temp. Giữ log thất bại; không sửa code F2 hoặc bỏ test.
- Lượt sau thêm6 test provenance và dùng temp workspace mới: **53 PASS/0 FAIL** trong `tests-workspace-temp.json`; gồm18 preparation tests mới và35 tests F2/M4/semantic/course. Kiểm PDH missing, low/stale/invalid RAM, hash tamper/path escape, immutable receipts, rejected acceptance/replay/payload/grid/budget; kế thừa tests gradient/fold-in/frozen factors/leakage/ablation/paired CI. Đây là synthetic regression, không phải model-quality metrics.

## Phạm vi bảo toàn và giới hạn

Accepted F2 evidence/payloads, ML core/configs cũ, encoder và serving pointers khớp pins. Không thay data split/protocol hoặc parse held-out query cases để chuẩn bị. Không sửa source cha, snapshot/ZIP giữa kì, DB, app UI hay báo cáo đã nộp. Docker/API không được bật; không kill ứng dụng người dùng để giải phóng RAM.

**NOT RUN:** train/evaluate F3, full API/DB `check_m2` (DB không sẵn sàng), browser/build, Spark, benchmark hoặc independent-machine acceptance. F3 staged train/evaluate/audit runner **chưa triển khai**. `prepare_f3` trả prepared cũng không chứng nhận model acceptance hay đảm bảo RAM cho lần chạy sau. Không gọi phần chuẩn bị này là hoàn thành toàn F3/F4–F7/M5/M6.

## Bước tiếp theo

Giải phóng RAM rồi kiểm lại với namespace mới, ví dụ:

```powershell
.venv/Scripts/python.exe -m scripts.prepare_f3 --output output/final/f3/20261023/attempt-02
```

Không dùng lại attempt01 hoặc pytest-tmp02. Triển khai/test runner F3 theo frozen config: các worker riêng với fresh gate/monitor → train/validation từng seed → global lock → development-test → independent ranking/metric replay/CI/error/ablation. Cần freeze bổ sung hash runner mới trước thực thi; giữ config/search/source đã khóa, không chỉnh theo test outcomes. Không chép metrics M1/M4 vào bảng F2.
