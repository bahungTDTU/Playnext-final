"""Render midterm evidence from frozen quality results and measured benchmark."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    rel = json.loads((ROOT/'experiments/m3/latest.json').read_text())['path']
    benchmark = json.loads((ROOT/rel/'benchmark.json').read_text())
    run = benchmark['run_id']
    metrics = json.loads((ROOT/f'experiments/m1/{run}/metrics.json').read_text())
    env = benchmark['environment']
    lines = ['# Báo cáo giữa kì — M3', '',
        '## Bài toán và phạm vi', '',
        'Hệ thống gợi ý game cho người dùng ít lịch sử: website full-stack chạy thật và thí nghiệm tái lập. M0–M3 hoàn thành phần giữa kì; BPR/hybrid, nhiều seed và vận hành production thuộc cuối kì.', '',
        '## Dữ liệu, EDA và protocol', '',
        f'Run nghiên cứu giữ nguyên `{run}`, protocol v1, seed42. UCSD reviews V1 nối metadata V2 bằng Steam app ID. Mẫu20.000 user, 37.391 positives, chia user70/15/15; train14.000 user/26.174 positives, catalog2.235 items. Không k-core; loại trùng/mâu thuẫn/missing metadata có ghi nhận.', '',
        '- 1.855/20.000 user không có positive (9,275%); 10.229 có một positive (51,145%). Nhóm này không đủ support và query độc lập. Không nhầm eligibility trước split với cohort đánh giá.',
        '- Train matrix thưa 99,9164%; catalog có đuôi dài. Tags phổ biến xuất hiện ở nhiều game nên không mặc định có khả năng phân biệt sở thích.',
        '- Common cohort sau catalog filter: validation125/167 eligible; test123/159. Query ngoài catalog và user bị loại gây selection bias; xem bảng đầy đủ trong results.',
        '- Common user có nested support1/3/5 và query cố định. Vocabulary/IDF, popularity, CF chỉ fit train; hyperparameter CF N100 chọn validation trước development-test. Cùng catalog, loại đúng support đã cung cấp.',
        '- Cohort lịch sử ngắn quan sát được báo riêng: test k1=986, k3=212; k5 không đủ, metric null. User0 dùng fallback; không tạo tags onboarding từ query.', '',
        f'![EDA thật](../../experiments/m1/{run}/eda.png)', '',
        'EDA đã được xem trực quan: trục/nguồn/phạm vi rõ; hình log-scale không thể suy quan hệ nhân quả. Dữ liệu review lịch sử, snapshot nguồn khác nhau, không đại diện toàn bộ Steam. Protocol.md giữ văn bản chốt tại M0 để truy vết; trạng thái thực thi hiện tại theo báo cáo này và STATUS.', '',
        '## Kết quả chất lượng giữ nguyên', '',
        '| Model | Support | Users | Recall@10 | NDCG@10 | Coverage@10 |',
        '|---|---:|---:|---:|---:|---:|']
    for row in metrics:
        if row['split'] == 'test' and row['cohort'] == 'common':
            lines.append(f"| {row['model']} | {row['support']} | {row['users']} | {row['recall_at_10']:.6f} | {row['ndcg_at_10']:.6f} | {row['coverage_at_10']:.6f} |")
    lines += ['', 'Popular tốt hơn hai baseline cá nhân hóa trong run này, nhưng coverage thấp. Content/CF chưa cải thiện chất lượng; giữ kết quả và phân tích thay vì chọn lại theo test. Popular tăng điểm khi thêm support có thể do loại thêm support khỏi candidates, không phải học sở thích. Chi tiết ILD, no-hit và bias query trong [results](results.md). Chỉ một seed; chưa chứng minh khác biệt thống kê hoặc tính hiệu quả với user ít hoạt động ngoài đời.', '',
        '## Benchmark máy mục tiêu', '',
        f"Máy: {env['cpu']}; {env['physical_cores']} cores/{env['logical_cores']} threads; RAM {env['ram_bytes']/2**30:.2f} GiB; {env['os']}; Python {env['python']}. Giới hạn thư viện tính toán 1 thread; máy làm việc dùng chung, không kiểm soát thermal/background tasks.", '',
        'Mỗi model chạy trong subprocess mới, load bundle M1; mỗi mức có125 validation common supports, warmup cả125 rồi lặp5 lần (625 calls/mức/model). Query không truyền vào inference. Candidate toàn catalog trừ support, Top10; cùng thứ tự workload. Kiểm output lặp bằng nhau và không chứa support. Không dùng benchmark để tune chất lượng.', '',
        '| Model | Support | Calls | p50 (ms) | p95 (ms) |', '|---|---:|---:|---:|---:|']
    for model in benchmark['results']:
        for row in model['rows']:
            lines.append(f"| {model['model']} | {row['support']} | {row['calls']} | {row['p50_ms']:.4f} | {row['p95_ms']:.4f} |")
    lines += ['', 'Đo toàn hàm recommend gồm scoring/filter/sort, không HTTP, SQL, auth, explanation hay serialization. Đây không phải API p95/throughput hoặc CI thống kê. Mỗi model có1 subprocess, 5 lượt cùng process; chưa đo biến thiên giữa nhiều lần khởi động máy.', '',
        '| Model | Numeric arrays (KiB) | Peak process working set (MiB) | Load bundle (s) |', '|---|---:|---:|---:|']
    for model in benchmark['results']:
        peak = model['peak_process_working_set_bytes']
        lines.append(f"| {model['model']} | {model['model_numeric_arrays_bytes']/1024:.2f} | {peak/2**20:.2f} | {model['load_bundle_seconds']:.4f} |")
    lines += ['', '**Không gọi bảng này là peak RAM riêng từng model.** Mỗi process chứa Python, thư viện, workload và toàn bộ bundle3baseline. Numeric arrays là dung lượng buffer chính (content gồm IDF; CF gồm CSR), loại Python objects/catalog và shared popularity fallback; không là tổng bộ nhớ phục vụ. Thời gian fit và peak toàn pipeline M1 đã có ở results; chưa đo isolated fit peak mỗi model.', '',
        f'[Raw samples, cấu hình máy và hashes](../../{rel}/benchmark.json). Tái chạy: `.venv\\Scripts\\python.exe -m scripts.benchmark_m3`, rồi `-m scripts.report_m3`; mỗi lần benchmark sinh thư mục riêng, không ghi đè đo cũ.', '',
        '## Sản phẩm và bằng chứng', '',
        '- React/Vite → FastAPI → PostgreSQL. Model preload từ artifacts kiểm hash; auth/session/CSRF, catalog, onboarding, recommendations, explanations, wishlist, feedback và admin metrics hoạt động.',
        '- [M2 report](../testing/m2-report.md): 27 tests, real DB migrations, browser hành trình0/1/3/5 và reload/relogin. Không coi fixture user QA là user nghiên cứu.',
        '- [README](../../README.md) và [demo script](../demo-script.md) là điểm vào cho người chạy. Fresh-install M3 được ghi riêng trong experiments/m3; môi trường mới trên cùng máy không thay thế kiểm chứng một máy khác.',
        '- Bản chụp source/evidence tạo bằng scripts/snapshot_midterm.py, SHA-256 từng file và archive trong releases/. Không có Git nên không gọi là tag; không chứa .env/raw/models/DB volume. Cần tái tạo artifacts theo README hoặc giữ bản local đã audit để chạy demo.', '',
        '## Giới hạn và hướng cuối kì', '',
        'Chưa đo multi-seed/CI, BPR fold-in, hybrid, reranking, API load; chưa kiểm độc lập bởi người khác, production rate limit, backup/restore và rollback. Kế hoạch có phụ thuộc và ma trận từng khía cạnh tại [backlog](../backlog.md). Không mở rộng dữ liệu hay đổi protocol trong M3; không cần chạy lại quality experiments chỉ vì thêm benchmark/report.']
    (ROOT/'docs/research/midterm-report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
