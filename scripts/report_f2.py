"""Plot measured F2 history, retention and training metadata; no ranking metrics."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from scripts.f1_common import ROOT, sha, save
from ml.final_context import read


def report(run_id, destination):
    source = ROOT / 'experiments/final' / run_id
    manifest = read(source / 'manifest.json')
    assert manifest['status'] == 'completed'
    data = read(source / 'data-summary.json')
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    histogram = data['history_histogram']
    axes[0, 0].bar([int(n) for n in histogram], list(histogram.values()))
    axes[0, 0].set(xlabel='Joined positive items per user', ylabel='Users (log)', yscale='log',
                   title=f'Full V1: {data["users"]:,} users, no k-core filtering')
    labels, before, after = [], [], []
    for seed, s in data['seeds'].items():
        for part in ('validation', 'test'):
            audit = s['cohort_audits'][part]['common/5']
            labels.append(f'{seed}/{part[:3]}')
            before.append(audit['eligible_history'])
            after.append(audit['included_users'])
    x = np.arange(len(labels))
    axes[0, 1].bar(x - .2, before, .4, label='History >=6 before catalog filter')
    axes[0, 1].bar(x + .2, after, .4, label='Admitted common 1/3/5')
    axes[0, 1].set(xticks=x, xticklabels=labels, xlabel='Split seed / partition', ylabel='Users',
                   title='Common-cohort retention; same cases at 1/3/5')
    axes[0, 1].legend(fontsize=8)
    seeds = list(data['seeds'])
    xs = np.arange(len(seeds))
    for offset, field, name in ((-.2, 'tags', 'tags'), (.2, 'genres', 'genres')):
        axes[1, 0].bar(xs + offset, [data['seeds'][s]['metadata_coverage'][field] / data['seeds'][s]['train_catalog_items'] * 100 for s in seeds], .4, label=name)
    axes[1, 0].set(xticks=xs, xticklabels=seeds, xlabel='Split seed', ylabel='Train catalog items with field (%)',
                   ylim=(0, 105), title='Train-only metadata coverage')
    axes[1, 0].legend()
    for offset, k in ((-.2, '1'), (.2, '3')):
        axes[1, 1].bar(xs + offset, [data['seeds'][s]['cohort_audits']['test'][f'short_observed/{k}']['included_users'] for s in seeds], .4, label=f'provided support {k}')
    axes[1, 1].set(xticks=xs, xticklabels=seeds, xlabel='Split seed', ylabel='Test-development users',
                   title='Short-observed histories 2-5; support5 unavailable')
    axes[1, 1].legend()
    fig.suptitle(f'F2 | {manifest["dataset_id"]} | protocol v1 | {run_id}', fontsize=11)
    fig.tight_layout(rect=(0, .045, 1, .96))
    fig.text(.5, .015, 'Source: accepted F1 L Parquet compact bridge + frozen user splits. Historical review bias; no model results.', ha='center', fontsize=9)
    fig.savefig(destination / 'context-eda.png', dpi=160)
    plt.close(fig)
    save(destination / 'manifest.json', {'source_run_manifest_sha256': sha(source / 'manifest.json'),
                                        'source_summary_sha256': sha(source / 'data-summary.json'),
                                        'files': {'context-eda.png': sha(destination / 'context-eda.png')},
                                        'scope': 'Measured data/cohort counts only; no ranking evaluation'})


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-id', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    report(a.run_id, ROOT / a.output)
