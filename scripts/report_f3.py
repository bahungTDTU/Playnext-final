"""Create F3 aggregate tables and figures from audited measured outputs only."""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scripts.f1_common import ROOT, now
from scripts.prepare_f3 import read, write_new
from scripts.f3_common import execution_plan, require_lock


def report(run):
    plan = execution_plan(run)
    require_lock(run, plan)
    for seed in plan['seeds']:
        assert read(run / f'audit-seed{seed}.json')['status'] == 'passed'
    folder = run / 'report'
    folder.mkdir(exist_ok=False)
    metrics = [r for s in plan['seeds'] for r in read(run / f'seed{s}/evaluation/metrics.json')]
    aggregates = []
    for cohort in ('common', 'short_observed'):
        for support in (1, 3, 5):
            for model in plan['models']:
                rows = [r for r in metrics if r['split']=='test' and r['cohort']==cohort and
                        r['support_size']==support and r['model']==model]
                assert len(rows) == len(plan['seeds'])
                result = {'cohort': cohort, 'support': support, 'model': model,
                          'users_by_seed': {str(r['seed']): r['users'] for r in rows},
                          'candidates_by_seed': {str(r['seed']): r['candidates_per_user'] for r in rows}}
                for field in ('recall_at_10', 'ndcg_at_10', 'coverage_at_10', 'ild', 'average_recommendation_popularity'):
                    values = [r[field] for r in rows if r[field] is not None]
                    result[field] = {'mean': float(np.mean(values)) if len(values)==len(rows) else None,
                                     'sample_std': float(np.std(values, ddof=1)) if len(values)==len(rows) else None}
                aggregates.append(result)
    selections = {str(s): read(run / f'seed{s}/train/selection.json') for s in plan['seeds']}
    write_new(folder / 'summary.json', {'at_utc': now(), 'dataset_id': plan['source']['dataset_id'],
              'purpose': plan['purpose'], 'aggregate_policy': 'Unweighted mean and sample SD across three seeds, not CI or independent population replicates',
              'rows': aggregates, 'selections': selections})
    styles = plt.get_cmap('tab10')
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    for index, model in enumerate(plan['models']):
        rows = [r for r in aggregates if r['cohort']=='common' and r['model']==model]
        for ax, metric, title in zip(axes, ('recall_at_10', 'ndcg_at_10'), ('Recall@10', 'NDCG@10')):
            ax.errorbar([1,3,5], [r[metric]['mean'] for r in rows],
                        yerr=[r[metric]['sample_std'] for r in rows], label=model, color=styles(index), marker='o', capsize=2)
            ax.set(xlabel='Provided support items', ylabel=title, xticks=[1,3,5])
            ax.grid(alpha=.2)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=5, fontsize=8)
    fig.suptitle('F3 full-V1 | common development-test | seeds 42/43/44\nMean ± sample SD (not confidence intervals)')
    fig.tight_layout(rect=(0,.13,1,.91))
    fig.savefig(folder / 'quality.png', dpi=160); plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for index, model in enumerate(plan['models']):
        row = next(r for r in aggregates if r['cohort']=='common' and r['support']==5 and r['model']==model)
        for ax, field, label in zip(axes, ('ild','average_recommendation_popularity'),
                                   ('ILD in shared TF-IDF space','Mean train interaction count of recommended items')):
            ax.scatter(row[field]['mean'], row['ndcg_at_10']['mean'], color=styles(index), s=55, label=model)
            ax.set(xlabel=label, ylabel='NDCG@10'); ax.grid(alpha=.2)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=5, fontsize=8)
    fig.suptitle('F3 common development-test | support 5 | seed means\nQuality, diversity and popularity: same cases and full candidate catalogs')
    fig.tight_layout(rect=(0,.13,1,.90)); fig.savefig(folder / 'tradeoff.png', dpi=160); plt.close(fig)
    benchmarks = [dict(seed=s, **r) for s in plan['seeds'] for r in read(run / f'seed{s}/evaluation/benchmark.json')['rows']]
    fig, ax = plt.subplots(figsize=(11, 5))
    for index, model in enumerate(plan['models']):
        rows = [r for r in benchmarks if r['model']==model and r['support']==5]
        values = [r['p95_ms'] for r in rows]
        ax.bar(index, np.mean(values), color=styles(index))
        ax.scatter([index]*len(values), values, color='black', s=12)
    ax.set_xticks(range(len(plan['models'])), plan['models'], rotation=25, ha='right')
    ax.set(ylabel='Local inference p95 (ms), mean over seeds',
           title='Support 5 | 30 validation users/seed/model | one pass\nDots: per-seed p95; includes fold-in, cache cleared; NOT API latency')
    ax.grid(axis='y', alpha=.2); fig.tight_layout(); fig.savefig(folder / 'inference.png', dpi=160); plt.close(fig)
    lines = ['# F3 full-V1 offline development evaluation', '',
             'Dataset: '+plan['source']['dataset_id']+'. Protocol v1; seeds42/43/44. Historical outcomes explored; not untouched final test.', '',
             'All selections were locked across all seeds before any development-test scoring. Ten comparators share identical support/query/candidates. No serving activation.', '',
             '## Common development-test', '', '| Model | NDCG@10 support1 | support3 | support5 | Recall@10 support5 |',
             '|---|---:|---:|---:|---:|']
    for model in plan['models']:
        rows = [next(r for r in aggregates if r['cohort']=='common' and r['support']==s and r['model']==model) for s in (1,3,5)]
        lines.append('| '+model+' | '+' | '.join(f"{r['ndcg_at_10']['mean']:.6f}" for r in rows)+f" | {rows[-1]['recall_at_10']['mean']:.6f} |")
    lines += ['', 'Means are unweighted across seeds; summary.json includes sample SD and per-seed counts. SD is not a confidence interval.', '',
              'See per-seed evaluation/intervals.json for paired-user conditional bootstrap intervals (2000 resamples, 95%, no multiplicity correction or cross-seed pooling).',
              'See evaluation/errors.json for train-popularity buckets and deterministically selected low/median/high cases. IDs are pseudonymous and local, not app accounts.', '',
              '## Evidence and limitations', '',
              '- audit-seed*.json: train matrix/CF reconstruction, selected BPR deterministic refit, exact encoder replay, Apriori reconstruction, complete prediction replay and independent metric aggregation.',
              '- train/trials.json and mmr-validation-tradeoffs.json preserve all declared trials, endpoints and rejected settings; no test-driven retuning.',
              '- zero-history.json checks Popular fallback separately. No zero-history ranking-quality claim; short-observed support5 remains unavailable.',
              '- F2 accepted retention/history evidence and F1 accepted ETL scale remain separate historical data evidence; no new Spark job.',
              '- Frozen English encoder tags/genres only; no Vietnamese language evaluation. Metadata representation comparison has equal fields, different tokenization.',
              '- inference.png measures local inference only; process monitors cover sampled whole-worker RSS, not isolated per-model RAM or API latency.',
              '- No fresh app/DB/browser, API load, usability, serving activation or independent-machine acceptance. F4-F7/M5/M6 remain open.',
              '- Do not compare old M1 scores with these different cases as an algorithm improvement.', '',
              '![Quality](quality.png)', '', '![Tradeoff](tradeoff.png)', '', '![Inference](inference.png)']
    (folder / 'report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print('F3 report generated from audited metrics')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run', type=Path, required=True)
    report((ROOT / p.parse_args().run).resolve())
