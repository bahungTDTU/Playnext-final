# M4 — BPR và hybrid đã đo

**Rà soát 21/10/2026:** [kiểm lý thuyết/thuật toán](theory-algorithm-audit-20261021.md) và [QA mới](../testing/project-audit-20261021.md). Ba seed đã replay khớp; không đổi thuật toán, protocol, tuning hoặc kết quả cũ. Các mô tả kết quả dưới đây là phạm vi M4 tháng 9; course extension ngày15/10 bổ sung paired CI có điều kiện, không phải significance test.

## Phạm vi và nguồn

M4 dùng lại sample20k đóng băng của M1. Seed42 khớp toàn bộ splits/cases và36rows baseline M1; seeds43/44 chỉ đổi split/support/training randomness. Không đổi raw, sampling dataset, candidate protocol hoặc điểm M1. Mỗi mô hình trong một seed dùng cùng catalog và cases. Ba seed không phải ba dataset độc lập.

- Code: `ml/advanced.py`, `ml/run_m4.py`; config: `configs/m4.json`.
- Kết quả: `experiments/m4/latest.json`, `report-latest.json`, từng run có manifest, trials, selection, metrics, benchmark, verification.
- Bảng/biểu đồ: [report](../../experiments/m4/summary-20260929T024732960433Z-seed44/report.md), [phân tích](../../experiments/m4/summary-20260929T024732960433Z-seed44/findings.md).

## BPR và new-user fold-in

Tối đa hóa `sum_triples [log sigmoid(p_u · (q_i-q_j)) - λ/2 (||p_u||²+||q_i||²+||q_j||²)]` trên triple train. Penalty nằm trong mỗi triple, đúng với gradient đã kiểm; đây là làm rõ công thức, không đổi implementation. Positive pair được bootstrap đều; negative đều trong catalog trừ positive train của user đó. Các update trong batch256 dùng factor snapshot và cộng gradient theo index; learning rate0.03 áp dụng SUM gradient, không mean batch. Đây là biến thể optimizer mini-batch, không tuyên bố tái tạo chính xác SGD từng triple của bài gốc [Rendle et al.](https://arxiv.org/abs/1205.2618).

Lưu item factors32 chiều ở NPZ, không pickle; bỏ train-user factors. Khi dự đoán, khởi tạo user vector0;40bước mean-gradient từ support với16negative/support/bước và lr0.1, regularization từ cấu hình đã chọn. Seed fold-in phụ thuộc sorted unique support và seed run; không nhận historical userID/query. Item factors read-only. Negative fold-in chỉ trừ support; query không được dùng để loại negative. Vì vậy một query chưa quan sát có thể bị lấy như negative, đúng giới hạn implicit feedback đã nêu.

Grid trước chạy: dimensions16/32, reg.01/.1, epochs20/40. Cả3seed chọn32/.01/20 bằng common-validation mean NDCG@10 tại1/3/5. Fold epochs/lr/sampling là hằng số chốt trước, chưa có ablation riêng. Loss history là sampled pair log-loss trước update mỗi batch; không gồm L2, không phải validation metric.

## Hybrid và MMR

- Chuẩn hóa content và BPR về[0,1] trên candidate hợp lệ sau loại support/hidden; thang phẳng→0. Không sử dụng label/query để chuẩn hóa. Score là ranking utility, không phải xác suất.
- Fixed: `alpha*content+(1-alpha)*bpr`, alpha từ0/.25/.5/.75/1.
- Adaptive: `alpha=a/(a+n)`, a từ.5/1/3/5/10; n là số known unique support.
- MMR: lấyTop50 từ hybrid base chọn bằng validation; greedy `lambda*relevance-(1-lambda)*max_content_similarity_to_selected`, lambda.5/.75/1. Exclusions áp dụng trước shortlist; tie theo sorted catalog.
- Đối chiếu Content/BPR/fixed/adaptive/before-afterMMR tạo ablation. Không bỏ kết quả endpoint alpha0/1.

Validation chọn alpha.25/.25/0 cho seeds42/43/44, adaptive a.5. BaseMMR là fixed/adaptive/fixed. Mọi seed chọn lambda1: không có tác động diversity penalty tại cấu hình phục vụ. Chênh lệch aggregate fixed vàMMR đến từ baseadaptive ởseed43, không phải lợi ích reranking. Tradeoff validation giữ cảlambda nhỏ hơn.

## Kết quả và giới hạn

Support5 mean NDCG: Popular .155481; fixed hybrid .147046; BPR .140432; adaptive .141400; ItemCF .079613; Content .032885. Popular dẫn đầu mean Recall/NDCG1/3/5 trong các mô hình M4. Tại mốc M4 chưa có CI; course extension15/10 đã bổ sung paired CI có điều kiện cho các so sánh, vẫn chưa có kiểm định significance, cold-item, độc lập onboarding-tags hoặc user study. Cohortcommon test123/122/128; short_observed báo riêng, support5 null vì thiếu điều kiện. Zero-history chỉ fallback test.

M4 local inference xóa score cache trước mỗi call; 30validationusers/support/model/seed, one pass, numeric thread1. Ví dụseed42 support5 BPRp95≈3.83ms, fixedhybrid≈3.32ms; không phải API latency. Peakprocess tính toàn pipeline chạy tuần tự, không RAM từngmodel. Training times mọitrial trong validation_trials. Không gọi thí nghiệm này là final untouched test.

## Website và explanation contract

`backend.seed_m4 --enable-demo` chỉ import run có audit và hash đúng. Demo cố địnhseed42 (không chọn seed theo test), catalog phải khớp M1. Startup kiểm registry manifest. Default website vẫn Content/Popular/tags; người dùng mở “So sánh cách gợi ý” để chọn BPR/hybrid. Admin dashboard đọc metrics thật từ DB.

Online dùng đúng fold-in offline, request-local cache; không reuse historical user vectors. Explanation trả content_weight/content/collaborative/base_relevance, với tổng hai contribution bằng base score. MMR có lambda riêng; khilambda<1 văn bản nói rõ điều chỉnh thứ tự; khilambda1 không tuyên bố tăngđa dạng. 0support của experimental models dùngPopular, không tags. Các vector ngữ nghĩa, PySpark chưa tham gia model này.

## Tái lập

```powershell
.venv/Scripts/python.exe -m ml.run_m4
.venv/Scripts/python.exe -m scripts.verify_m4 --record
.venv/Scripts/python.exe -m scripts.report_m4
.venv/Scripts/python.exe -m backend.seed_m4 --enable-demo
```

Chuỗi trên chỉ cho run mới: `--record` tạo acceptance một lần và từ chối file đã có. Kiểm lại run cũ bằng `-m scripts.verify_m4` (chỉ đọc), hoặc `--output-dir output/<thu-muc-qa-moi>/m4` để lưu evidence riêng. Khởi động lại backend sau enable. `configs/m4-serving.json` là pointer local, không đóng gói; để vô hiệu hóa demo, đổi tên pointer rồi restart. Các run/schema DB cũ và artifacts M1 giữ nguyên. Máy nhận source cần tái tạo M1 rồi cập nhật `source_run` trong configM4 cho run thật của máy đó.
