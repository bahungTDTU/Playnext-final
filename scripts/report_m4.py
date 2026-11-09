"""Generate tables and charts only from completed, audited M4 runs."""
from collections import defaultdict
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ml.run_m4 import NAMES, read
from scripts.survey_data import ROOT,digest,write_json


def main():
    latest=read(ROOT/'experiments/m4/latest.json')
    runs=latest['runs'];grouped=defaultdict(list);selections=[]
    for run in runs:
        folder=ROOT/'experiments/m4'/run
        audit=read(folder/'verification.json')
        assert audit['status']=='passed' and audit['manifest_sha256']==digest(folder/'manifest.json')
        selections.append({'run':run,**read(folder/'selection.json')})
        for r in read(folder/'metrics.json'):
            if r['split']=='test':grouped[(r['cohort'],r['model'],r['support'])].append(r)
    summary=[]
    for (cohort,model,support),rows in grouped.items():
        entry={'cohort':cohort,'model':model,'support':support,'seeds':latest['seeds'],'users_by_seed':[r['users'] for r in rows]}
        for metric in ('recall_at_10','ndcg_at_10','coverage_at_10','ild','average_recommendation_popularity'):
            values=[r[metric] for r in rows if r[metric] is not None]
            entry[metric]={'mean':float(np.mean(values)) if values else None,'std':float(np.std(values,ddof=1)) if len(values)>1 else None}
        summary.append(entry)
    out=ROOT/'experiments/m4'/('summary-'+runs[-1]);out.mkdir(exist_ok=True)
    write_json(out/'summary.json',{'runs':runs,'aggregation':'unweighted mean/sample std across seeds on the same frozen sample; not confidence intervals','rows':summary})
    colors=['#444444','#0072B2','#D55E00','#009E73','#CC79A7','#7A54A2','#887722']
    fig,axs=plt.subplots(1,2,figsize=(12,4.5))
    for name,color in zip(NAMES,colors):
        rs=sorted([r for r in summary if r['cohort']=='common' and r['model']==name],key=lambda r:r['support'])
        for ax,metric in zip(axs,['ndcg_at_10','coverage_at_10']):
            ax.errorbar([r['support'] for r in rs],[r[metric]['mean'] for r in rs],
                yerr=[r[metric]['std'] or 0 for r in rs],marker='o',capsize=3,label=name,color=color)
            ax.set(xlabel='Support games',ylabel=metric,xticks=[1,3,5]);ax.grid(alpha=.2)
    axs[0].legend(fontsize=8);fig.suptitle('M4 common development-test: mean ± sample SD, seeds 42/43/44')
    fig.tight_layout();fig.savefig(out/'comparison.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4))
    for run in runs:
        rs=read(ROOT/'experiments/m4'/run/'mmr_tradeoffs.json')
        values=[]
        for lam in sorted({r['lambda'] for r in rs}):
            subset=[r for r in rs if r['lambda']==lam]
            values.append((lam,np.mean([r['ild'] for r in subset]),np.mean([r['ndcg_at_10'] for r in subset])))
        ax.plot([v[1] for v in values],[v[2] for v in values],marker='o',label=run.split('-')[-1])
        for lam,x,y in values:ax.annotate(str(lam),(x,y),fontsize=8)
    ax.set(xlabel='Mean tag/genre ILD',ylabel='Mean NDCG@10',title='Validation-only MMR tradeoff (labels = relevance weight λ)')
    ax.legend();ax.grid(alpha=.2);fig.tight_layout();fig.savefig(out/'mmr-tradeoff.png',dpi=180);plt.close(fig)
    lines=['# M4 — BPR, hybrid and reranking','',
        'Measured on the frozen 20,000-user M1 sample. Seeds change user splits and support sampling, not the dataset sample. Same full candidates and cases per model within each seed. All results are development evaluation, not an untouched final test.','',
        '## Common cohort: mean ± sample standard deviation','',
        '| Model | Support | Recall@10 | NDCG@10 | Coverage@10 | ILD | Users by seed |','|---|---:|---:|---:|---:|---:|---|']
    for r in summary:
        if r['cohort']!='common':continue
        values=[f"{r[k]['mean']:.6f} ± {r[k]['std']:.6f}" if r[k]['std'] is not None else str(r[k]['mean']) for k in ('recall_at_10','ndcg_at_10','coverage_at_10','ild')]
        lines.append('| '+ ' | '.join([r['model'],str(r['support']),*values,str(r['users_by_seed'])])+' |')
    lines+=['','## Short-observed cohort','', '| Model | Support | Recall mean | NDCG mean | Users by seed |','|---|---:|---:|---:|---|']
    for r in summary:
        if r['cohort']=='short_observed':
            lines.append(f"| {r['model']} | {r['support']} | {r['recall_at_10']['mean']} | {r['ndcg_at_10']['mean']} | {r['users_by_seed']} |")
    lines+=['','Support 5 in short-observed is structurally unavailable, not zero quality. Zero-history is a tested Popular fallback, not offline onboarding quality.','',
        '## Validation selections','', '```json',json.dumps(selections,indent=2),'```','',
        '## Ablation and interpretation','',
        '- Content removes the collaborative branch; BPR removes content; fixed vs adaptive isolates history weighting. Compare selected base to hybrid_mmr for reranking. Alpha endpoint trials and every MMR lambda remain available in validation_trials.json/mmr_tradeoffs.json.',
        '- If λ=1 is selected, reranking is the identity and has no measured diversity effect; do not claim an improvement. The tradeoff plot shows the unselected alternatives on validation only.',
        '- Mean/std over three overlapping data splits is sensitivity evidence, not statistical significance or an independent-user study. No model is required to outperform Popular.',
        '- Local benchmark includes fold-in but excludes HTTP/database. Process peak RAM includes the whole sequential pipeline, not isolated model memory.',
        '- A pretrained semantic encoder and PySpark expansion are subsequent work; they are not part of these scores.','',
        '## Reproduction','', '```powershell','.venv/Scripts/python.exe -m pytest tests/test_m4.py -q','.venv/Scripts/python.exe -m ml.run_m4','.venv/Scripts/python.exe -m scripts.verify_m4 --record','.venv/Scripts/python.exe -m scripts.report_m4','```','',
        'M1 remains immutable. Per-run manifests hash input/model/report files; verification fully replays train-only BPR and every saved ranking, then recomputes metrics independently. Source: BPR, Rendle et al. https://arxiv.org/abs/1205.2618 .']
    (out/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    write_json(ROOT/'experiments/m4/report-latest.json',{'path':str(out.relative_to(ROOT))})
    print(out)


if __name__=='__main__':main()
