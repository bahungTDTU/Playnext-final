"""Render the handoff results directly from measured JSON; does not train models."""
import json
from collections import Counter
import numpy as np
from ml.models import Baselines
from scripts.survey_data import ROOT


def main():
    run_id = json.loads((ROOT/'experiments/m1/latest.json').read_text())['run_id']
    folder = ROOT/'experiments/m1'/run_id
    read = lambda name: json.loads((folder/name).read_text(encoding='utf-8'))
    rows, manifest, audit = read('metrics.json'), read('manifest.json'), read('cohorts.json')
    data = read('data_summary.json')
    selected = read('selection.json')['selected_neighbors']
    common_count = audit['test']['common/5']['included_users']
    artifact = ROOT / manifest['artifact_path']
    predictions = [json.loads(line) for line in (artifact/'predictions.jsonl').read_text().splitlines()]
    model = Baselines.load(artifact/'model')
    lines = [f"# Kết quả M1 — đo thực tế, seed {manifest['config']['seed']}", '', f'Run: `{run_id}`. Đây là test phát triển M1, không phải test cuối M6. Chưa có nhiều seed/CI hoặc chứng minh thống kê.', '',
             f"Mẫu {data['users']} user; {data['interactions']} positive pairs; train/validation/test = {data['split_users']['train']}/{data['split_users']['validation']}/{data['split_users']['test']}. Catalog chung {data['catalog_size']} item, toàn bộ candidate catalog; loại đúng support đang cung cấp. Model chỉ fit train. ItemCF N={selected} được chọn từ {manifest['config']['neighbors_grid']} bằng validation; khóa trước tính test.", '',
             f'## Cohort chung (cùng {common_count} test users và query ở mọi mức)', '',
             '| Model | Support | Users | Recall@10 | NDCG@10 | Coverage@10 | ILD | Avg train popularity |',
             '|---|---:|---:|---:|---:|---:|---:|---:|']
    for row in rows:
        if row['split']=='test' and row['cohort']=='common':
            lines.append(f"| {row['model']} | {row['support']} | {row['users']} | {row['recall_at_10']:.6f} | {row['ndcg_at_10']:.6f} | {row['coverage_at_10']:.6f} | {row['ild']:.6f} | {row['average_recommendation_popularity']:.3f} |")
    lines += ['', '## Cohort lịch sử ngắn quan sát được (tách riêng)', '',
              'k=1 dùng user có 2–5 positives; k=3 dùng 4–5. Thành phần user khác nhau, không dùng chênh lệch trung bình để quy kết tác động tăng support. k=5 không có user phù hợp trong nhóm này: metrics null, không ghi 0.', '',
              '| Model | Support | Users | Recall@10 | NDCG@10 |', '|---|---:|---:|---:|---:|']
    for row in rows:
        if row['split']=='test' and row['cohort']=='short_observed' and row['users']:
            lines.append(f"| {row['model']} | {row['support']} | {row['users']} | {row['recall_at_10']:.6f} | {row['ndcg_at_10']:.6f} |")
    lines += ['', '## Cohort và query bị loại', '', '| Split | Eligible common | Support ngoài catalog | Query rỗng sau lọc (còn lại) | Included | Query ngoài catalog / query trước lọc |', '|---|---:|---:|---:|---:|---|']
    for part in ('validation','test'):
        a = audit[part]['common/5']
        lines.append(f"| {part} | {a['eligible_history']} | {a['support_outside_users']} | {a['empty_query_users']} | {a['included_users']} | {a['query_items_outside']} / {a['query_items_total']} |")
    lines += ['', 'Query ngoài catalog ở bảng đếm trên tất cả user eligible, kể cả user bị loại vì support. Không cộng trùng counts từ các mức common vốn dùng cùng pool/query. Missing-query và support rejection làm kết quả lệch về item có trong train.', '', '## Quan sát và phân tích lỗi ban đầu', '',
              '- Most Popular tốt hơn hai baseline cá nhân hóa ở mọi mức common trong run này. Không tuyên bố content/CF cải thiện chất lượng. Khi tăng support, Popular cũng có thể tăng điểm do loại thêm support khỏi candidates, không phải học sở thích.',
              '- Content dùng tags/genres, chưa có mô tả; không thể suy ra nguyên nhân thất bại chỉ từ một run. ItemCF dùng lịch sử rất thưa; giả thuyết tác động của sparsity cần thử nghiệm tiếp, không được khẳng định như quan hệ nhân quả.']
    for name in ('popular','content','itemcf'):
        subset = [r for r in predictions if r['split']=='test' and r['cohort']=='common' and len(r['support'])==5 and r['model']==name]
        misses = sum(r['recall_at_10']==0 for r in subset)
        lines.append(f'- {name}, support 5: {misses}/{len(subset)} user không có hit trong Top-10; fallback: {dict(Counter(r["fallback"] for r in subset if r["fallback"])) or "không có"}.')
    common = [r for r in predictions if r['split']=='test' and r['cohort']=='common' and len(r['support'])==5 and r['model']=='popular']
    targets = [item for row in common for item in row['query']]
    head10 = set(model.catalog[i] for i in np.lexsort((np.arange(len(model.catalog)), -model.popularity))[:10])
    head_hits = sum(item in head10 for item in targets)
    lines += [f'- {head_hits}/{len(targets)} query occurrences thuộc 10 game phổ biến nhất theo train (đếm trước lọc support riêng từng user). Đây là mô tả bias target, không chứng minh nguyên nhân toàn bộ khoảng cách mô hình.', '',
              '## Thời gian và RAM', '', f"- Toàn pipeline: {manifest['elapsed_seconds']:.3f} giây (gồm khảo sát, fit/tuning, evaluation, xuất EDA; không download).",
              f"- Fit ban đầu tổng: {manifest['initial_fit_seconds']:.4f} giây; các pha: `{manifest.get('fit_seconds')}`.",
              f"- Peak working set toàn process theo Windows: {manifest['process_peak_working_set_bytes']/1024**2:.2f} MiB. Bao gồm thư viện/EDA; không phải peak riêng từng model.",
              '- API p50/p95, throughput, error rate: chưa đo. Không dùng thời gian CLI làm độ trễ API.', '',
              '## EDA và artifact', '', f'![EDA](../../experiments/m1/{run_id}/eda.png)', '',
              'Lịch sử tập trung ở 0–1 positives, còn catalog train có đuôi dài nhiều item ít tương tác. Tags phổ biến như Action/Singleplayer xuất hiện rộng nên không nhất thiết phân biệt được sở thích. Hình cohort thể hiện phần bị loại; target histogram cho thấy tập query không phân bố đều theo độ phổ biến.', '',
              f'- [Metrics đầy đủ cả validation/test](../../experiments/m1/{run_id}/metrics.json)',
              f'- [Manifest, phiên bản và checksum](../../experiments/m1/{run_id}/manifest.json)',
              f'- [Audit độc lập](../../experiments/m1/{run_id}/verification.json)',
              f'- Predictions per user, splits, cases, sparse models: `{manifest["artifact_path"]}` (local, gitignore).', '',
              'BPR, hybrid, reranking, ablation, nhiều seed và confidence intervals: chưa đo. Không có bằng chứng trực tiếp về user ít hoạt động ngoài đời từ việc mô phỏng cắt lịch sử. Source/license và bias khác snapshot vẫn theo data card.']
    (ROOT/'docs/research/results.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print('Updated docs/research/results.md from measured run',run_id)


if __name__ == '__main__':
    main()
