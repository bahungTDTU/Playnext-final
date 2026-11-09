"""Measured semantic comparison report; no synthetic metrics."""
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ml.run_m4 import read
from scripts.survey_data import ROOT,digest,write_json


def main():
    runs=read(ROOT/'experiments/semantic/latest.json')['runs'];groups=defaultdict(list)
    info=[]
    for run in runs:
        folder=ROOT/'experiments/semantic'/run;meta=read(folder/'manifest.json');audit=read(folder/'verification.json')
        assert audit['status']=='passed' and audit['manifest_sha256']==digest(folder/'manifest.json')
        for name,expected in meta['report_hashes'].items():assert digest(folder/name)==expected
        info.append({'run':run,'seed':meta['seed'],'alpha':read(folder/'selection.json')['alpha'],**meta['encoding']})
        for row in read(folder/'comparison.json'):
            if row['split']=='test':groups[(row['cohort'],row['model'],row['support'])].append(row)
    summary=[]
    for (cohort,name,support),rows in groups.items():
        result={'cohort':cohort,'model':name,'support':support,'users':[r['users'] for r in rows]}
        for key in ('recall_at_10','ndcg_at_10','coverage_at_10','ild','average_recommendation_popularity'):
            vals=[r[key] for r in rows if r[key] is not None]
            result[key]={'mean':float(np.mean(vals)) if vals else None,'std':float(np.std(vals,ddof=1)) if len(vals)>1 else None}
        summary.append(result)
    folder=ROOT/'experiments/semantic'/('summary-'+runs[-1]);folder.mkdir(exist_ok=True)
    write_json(folder/'summary.json',{'runs':runs,'aggregation':'mean/sample std across seeds 42/43/44; not CI','encoding':info,'rows':summary})
    fig,axes=plt.subplots(1,2,figsize=(12,5))
    for name in ('popular','content','hybrid_fixed','semantic','semantic_hybrid'):
        rows=sorted([r for r in summary if r['cohort']=='common' and r['model']==name],key=lambda r:r['support'])
        for ax,key in zip(axes,['ndcg_at_10','coverage_at_10']):
            ax.errorbar([r['support'] for r in rows],[r[key]['mean'] for r in rows],yerr=[r[key]['std'] for r in rows],marker='o',capsize=3,label=name)
            ax.set(xlabel='Support games',ylabel=key,xticks=[1,3,5]);ax.grid(alpha=.2)
    handles,labels=axes[0].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',ncol=5,fontsize=9)
    fig.suptitle('Frozen M4 cases: pretrained semantic tags/genres vs baselines\nCommon development-test; mean ± sample SD over 3 seeds')
    fig.tight_layout(rect=(0,.08,1,.94));fig.savefig(folder/'comparison.png',dpi=180);plt.close(fig)
    lines=['# Semantic embeddings — measured comparison','',
        'Frozen all-MiniLM-L6-v2 revision1110a243fdf4706b3f48f1d95db1a4f5529b4d41; ONNX CPU, 384 dimensions. Input is sorted unique tags and genres. No review text, user queries or invented descriptions. Source metadata has no description fields. TF-IDF and semantic models therefore use the same metadata fields. Encoder pretraining is external and not fully auditable for overlap with game-related text.','',
        '## Common cohort: mean ± sample SD','', '| Model | Support | Recall@10 | NDCG@10 | Coverage@10 | ILD | Users |','|---|---:|---:|---:|---:|---:|---|']
    for r in summary:
        if r['cohort']=='common':
            vals=[f"{r[k]['mean']:.6f} ± {r[k]['std']:.6f}" for k in ('recall_at_10','ndcg_at_10','coverage_at_10','ild')]
            lines.append('| '+' | '.join([r['model'],str(r['support']),*vals,str(r['users'])])+' |')
    lines+=['','## Short-observed histories','', '| Model | Support | Recall mean | NDCG mean | Users |','|---|---:|---:|---:|---|']
    for r in summary:
        if r['cohort']=='short_observed':lines.append(f"| {r['model']} | {r['support']} | {r['recall_at_10']['mean']} | {r['ndcg_at_10']['mean']} | {r['users']} |")
    lines+=['','Null support5 in short-observed is structural, not zero performance. Zero-history uses tested Popular fallback; no offline onboarding quality claim.','',
        '## Encoding and selection','', '```json',__import__('json').dumps(info,indent=2),'```','',
        'The encoder is not fine-tuned. Mean pooling uses attention masks followed by L2 normalization; user profiles normalize the sum of support item vectors. Hybrid uses candidate-wise min-max normalization and the M4 BPR branch with frozen factors and identical fold-in. Alpha is selected on common validation mean NDCG1/3/5 from [0,.25,.5,.75,1], ties first; selection is persisted before development-test evaluation.','',
        'All baseline comparator rows come unchanged from audited M4 runs; no dataset expansion. Every run records parent hashes and case provenance. ILD remains the original TF-IDF tag/genre distance for every model, avoiding a change of diversity definition.','',
        '## Limits','',
        '- Three seeds of one historical sample are not independent experiments or confidence intervals. Development-test is already observed.',
        '- Model-card language coverage is English; no automatic language classifier or multilingual quality claim. Tags are predominantly English labels; borrowed words and unusual labels are retained.',
        '- A pretrained encoder over short tag lists is a representation experiment, not deep-learning training by this project. It may underperform lexical TF-IDF and Popular.',
        '- Encoding seconds are offline CPU wall time. Whole-process peak memory is not isolated encoder RAM. API load and real-user utility remain unmeasured.',
        '- Large-data/PySpark work is still the next stage; this report contains no Spark results.','',
        '## Reproduce','', '```powershell','py -3.11 -m venv .venv-semantic','.venv-semantic/Scripts/python.exe -m pip install -r requirements-semantic.lock','.venv-semantic/Scripts/python.exe -m scripts.download_encoder','.venv-semantic/Scripts/python.exe -m ml.run_semantic','.venv-semantic/Scripts/python.exe -m scripts.verify_semantic --record','.venv-semantic/Scripts/python.exe -m scripts.report_semantic','```','',
        'Use locally recreated and audited M4 IDs in configs/semantic.json on another machine. Encoder file hashes/revision remain pinned. Reference: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 .']
    (folder/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    write_json(ROOT/'experiments/semantic/report-latest.json',{'path':str(folder.relative_to(ROOT))})
    print(folder)


if __name__=='__main__':main()
