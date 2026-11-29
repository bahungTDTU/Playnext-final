# F5 — Cache ảnh nổi bật và kiểm chứng, 31/10/2026

## Thay đổi đã triển khai

`backend/app/artwork.py` cung cấp cache RAM theo process cho thumbnail; `main.py` phục vụ GET `/api/artwork/{source_id}`. Chỉ chấp nhận 1–10 chữ số và gọi hostname/path Steam cố định, không redirect, không dùng proxy môi trường. Kiểm content type JPEG, dấu đầu/cuối và tối đa 512 KiB mỗi ảnh; không phải bộ giải mã ảnh đầy đủ. Tối đa 32 entries (payload khoảng 16 MiB), 4 fetch đồng thời; gộp request cùng ID. TTL ảnh 1 giờ, lỗi 30 giây. Request chờ tối đa 600 ms, fetch nền có timeout tổng 4 giây. Khi đầy hoặc chậm/lỗi trả 404 no-store, client giữ fallback. Cache không bền qua restart, không chia sẻ giữa worker.

`GameArtwork.tsx` dùng cùng origin cho ảnh eager, giữ lazy images trực tiếp từ Steam. Ảnh ưu tiên cao, kích thước giữ nguyên; key theo sourceId/eager reset trạng thái lỗi khi đổi game. Fallback chỉ có chữ đầu tên game và giữ tên game/click target bên dưới. Sau lỗi, ảnh không tự thay giữa lượt xem; lần mount/reload sau có thể nhận ảnh đã tải nền. Ảnh chỉ để trình bày, không đổi dữ liệu/model/ranking. Không thêm phụ thuộc.

## Bằng chứng

- Gate ngày 28/10: **189 tests PASS**, pip check/Alembic/frontend build/M1 audit PASS, i18n PASS. `output/final/f5/20261028-cache/runtime-02.json`. Lượt đầu giữ nguyên 6 lỗi PermissionError ở temp sandbox; chạy lại với `PYTEST_ADDOPTS=--basetemp=output/final/f5/20261028-cache/tests-02` đạt. Ngày 31/10 không thay application source và không chạy lại toàn bộ gate.
- 5 test mới kiểm cache miss/hit/expiry, ID/path invalid, negative cache, response sai/redirect/quá lớn, gộp request, giới hạn pending, shutdown và HTTP headers. HTTP QA ngày 28/10: slow fallback ~616 ms, hit sau tải nền ~1,97 ms; lỗi/negative hit ~1 ms. Đây là kiểm chức năng local có fault injection, không benchmark production. Một script ban đầu kỳ vọng mọi real cache miss phải 200 đã thất bại với 404; kỳ vọng đó sai với chính sách bounded-wait, không sửa app để ép kết quả.
- Ngày 31/10, Chrome desktop 1440×900: upstream giả lập chậm 2 giây trả fallback ở ~625 ms; lần tiếp theo ảnh hit 200 ở 2 ms; upstream 503 giữ fallback, response ~2,1 ms. Screenshot đã kiểm: bố cục ổn định, tên game và nút chi tiết vẫn hiện. `scenarios.json` và `output/playwright/f5-cache31-*.png`.
- Các mẫu controlled LCP tương ứng 56/112/56 ms; không dùng fallback thay ảnh để tuyên bố cải thiện LCP nội dung tương đương. Mẫu normal vẫn **4020 ms** dù request ảnh 168 ms. Giữ nguyên mẫu 4028 ms ngày 28/10 (loadTime khoảng 325 ms), cũng như mẫu 3428 ms trước đó.
- Thêm chẩn đoán rAF: 3 mẫu 128/72/80 ms, focus=true, không longtask, opacity=1, không animation; vòng rAF thêm vào có thể thay đổi scheduling. Không coi đây là sửa lỗi hay bằng chứng toàn F5 đạt. Cần trace thụ động khi tái hiện mẫu chậm, không kết luận chắc do CDN/RAM/React.
- Resource preflight mới đạt; monitor 55 mẫu khi QA ghi min available **1,453 GiB**, không chạm floor 1,25 GiB trong khoảng đo. Lượt 28/10 từng xuống 1,179 GiB khi chạy test cùng Chrome và đã đóng Chrome; không dùng lượt đó để nghiệm thu tài nguyên. Monitor 31/10 không đại diện toàn thời gian hoặc per-model RSS.
- Dọn schema cũ ngày 28/10 và schema mới ngày 31/10, public fingerprint không đổi; API/Chrome dừng, port 8002 đóng, DB dừng, volume giữ.

## Trạng thái và bước tiếp theo

Cache/fallback: **PASS trong phạm vi unit + HTTP + desktop browser vừa kiểm**. Full F5: **CHƯA NGHIỆM THU**. Browser controlled mobile, VI/EN draft/reload trên revision này, independent-machine và LCP ổn định còn thiếu; không suy từ build/i18n. Không chạy lại workload 28.160 requests trong lượt này.

Tiếp theo chạy browser trace thụ động (LCP element, load/decode/paint, longtasks, focus/occlusion) khi đủ RAM, không chạy gate nặng đồng thời. Hoàn tất mobile/VI–EN/fallback runtime; giữ protocol/samples, không xóa outlier. Không nhảy F6. Lệnh prepare/run dùng receipt mới `output/final/f5/20261028-cache/source-revision.json`. F4 snapshot/receipt và accepted research artifacts giữ nguyên; GameArtwork không nằm trong 41 pins F4 nên được pin riêng ở acceptance mới.
