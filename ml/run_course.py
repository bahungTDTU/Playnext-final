"""Course extension on the immutable M1/M4/semantic contexts; no old run writes."""
import os
for _key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[_key]='1'
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import platform
import shutil
import time
import numpy as np
import psutil
from ml.advanced import Advanced
from ml.evaluation import evaluate
from ml.course_models import apriori, association_rules, Association, catalog_clusters
from ml.course_analysis import eda, uncertainty, error_analysis
from scripts.survey_data import ROOT, digest, write_json


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def jsonl(path):
    with path.open(encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def context(parent, source_run):
    folder=ROOT/'experiments/m4'/parent['m4']
    sem=ROOT/'experiments/semantic'/parent['semantic']
    if digest(folder/'manifest.json')!=parent['m4_manifest_sha256'] or digest(sem/'manifest.json')!=parent['semantic_manifest_sha256']:
        raise ValueError('Pinned parent manifest changed')
    manifest=read(folder/'manifest.json');semantic=read(sem/'manifest.json')
    for path,m in ((folder,manifest),(sem,semantic)):
        audit=read(path/'verification.json')
        if audit['status']!='passed' or audit['manifest_sha256']!=digest(path/'manifest.json'):
            raise ValueError('Parent audit is unavailable or stale')
        artifact=ROOT/m['artifact_path']
        for name,expected in m['artifact_hashes'].items():
            if digest(artifact/name)!=expected:raise ValueError('Parent artifact changed: '+name)
        for name,expected in m['report_hashes'].items():
            if digest(path/name)!=expected:raise ValueError('Parent report changed: '+name)
    if manifest['source_run']!=source_run or semantic['base_run']!=parent['m4']:
        raise ValueError('Incompatible parent context')
    source=ROOT/manifest['processed']
    for name,expected in manifest['input_hashes'].items():
        if digest(source/name)!=expected:raise ValueError('Frozen input changed: '+name)
    artifact=ROOT/manifest['artifact_path']
    model=Advanced.load(artifact/'model')
    split=read(artifact/'splits.json')
    games={g['source_id']:g for g in read(source/'games.json')}
    train={u:[] for u in split['train']}
    for row in jsonl(source/'interactions.jsonl'):
        if row['user_id'] in train:train[row['user_id']].append(row['source_id'])
    # Exact correspondence to the immutable training matrix; no held-out histories returned.
    for u,user in enumerate(sorted(train)):
        actual={model.base.catalog[i] for i in model.base.interactions[u].indices}
        if actual!=set(train[user]):raise ValueError('Training matrix/history mismatch')
    return {'manifest':manifest,'model':model,'train':train,'games':games,'folder':folder,'semantic_folder':sem,
            'artifact':artifact,'semantic_artifact':ROOT/semantic['artifact_path'],'cases':read(artifact/'cases.json')}


def tune(ctx, config, output, artifact):
    base=ctx['model'].base
    baskets=[ctx['train'][u] for u in sorted(ctx['train'])]
    start=time.perf_counter()
    counts,trace=apriori(baskets,min(config['min_count_grid']),config['max_size'],config['max_candidates'])
    fit_seconds=time.perf_counter()-start
    write_json(artifact/'itemsets.json',[{'items':list(items),'count':count} for items,count in sorted(counts.items())])
    trials=[];best=None;selected_rules=None
    for minimum,confidence in itertools.product(config['min_count_grid'],config['min_confidence_grid']):
        rules=association_rules(counts,len(baskets),minimum,confidence,config['min_lift'],config['max_rules'])
        model=Association(base,rules)
        scores=[evaluate(model,'association',ctx['cases']['validation']['common'][str(k)])[0]['ndcg_at_10'] for k in (1,3,5)]
        trial={'min_count':minimum,'min_support':minimum/len(baskets),'min_confidence':confidence,
               'rules':len(rules),'mean_ndcg':float(np.mean(scores)),'ndcg_by_support':scores}
        trials.append(trial)
        if best is None or trial['mean_ndcg']>best['mean_ndcg']:
            best,selected_rules=trial,rules
    selection={**best,'min_lift_strictly_greater_than':config['min_lift'],'max_itemset_size':config['max_size'],
               'transactions':len(baskets),'fit_seconds':fit_seconds,'trace':trace,
               'criterion':'mean common-validation NDCG@10 over 1/3/5; ties first preconfigured grid entry',
               'locked_at_utc':datetime.now(timezone.utc).isoformat()}
    write_json(output/'validation_trials.json',trials)
    write_json(output/'selection.json',selection)
    write_json(artifact/'rules.json',selected_rules)
    return Association(base,selected_rules),selection


def summarize_rows(predictions, base):
    groups=defaultdict(list)
    for row in predictions:groups[row['split'],row['cohort'],row['support_size'],row['model']].append(row)
    result=[]
    for (split,cohort,support,name),rows in sorted(groups.items()):
        recommended={i for row in rows for i in row['ranking']}
        result.append({'split':split,'cohort':cohort,'support':support,'model':name,'users':len(rows),
            'candidates_per_user':len(base.catalog)-support,
            'recall_at_10':float(np.mean([r['recall_at_10'] for r in rows])),
            'ndcg_at_10':float(np.mean([r['ndcg_at_10'] for r in rows])),
            'coverage_at_10':len(recommended)/len(base.catalog),
            'users_with_any_hit':sum(r['recall_at_10']>0 for r in rows),
            'fallback_counts':dict(__import__('collections').Counter(r.get('fallback') or 'none' for r in rows))})
    return result


def figures(summary, output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    first=summary['seed_results'][0]
    d=first['eda']
    fig,axes=plt.subplots(1,3,figsize=(14,4))
    for ax,key,title in zip(axes[:2],('history_histogram','popularity_histogram'),('Train history lengths','Train game popularity')):
        hist=d[key];ax.bar([int(k) for k in hist],list(hist.values()),color='#3b8e68')
        ax.set(xlabel='Positive observations',ylabel='Count (log)',yscale='log',title=title)
    shares=np.sort([int(k) for k,v in d['popularity_histogram'].items() for _ in range(v)])
    axes[2].plot(np.arange(len(shares)+1)/len(shares),np.r_[0,shares.cumsum()/shares.sum()],label='Train game interactions')
    axes[2].plot([0,1],[0,1],'--',color='gray',label='Equal share')
    axes[2].set(xlabel='Cumulative share of train games',ylabel='Cumulative positive-interaction share',title=f"Lorenz curve; Gini {d['popularity_gini']:.3f}")
    axes[2].legend(fontsize=8);fig.suptitle('Frozen M1 context, seed 42; descriptive train-only EDA; no outlier removal')
    fig.tight_layout();fig.savefig(output/'eda.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    trials=first['clustering']['trials']
    axes[0].plot([t['k'] for t in trials],[t['inertia'] for t in trials],marker='o')
    axes[0].set(xlabel='Clusters k',ylabel='Within-cluster SSE',title='Train-catalog elbow diagnostics')
    axes[1].plot([t['k'] for t in trials],[t['silhouette'] for t in trials],marker='o')
    axes[1].set(xlabel='Clusters k',ylabel='Sampled Euclidean silhouette',title='Intrinsic selection; no query labels')
    fig.tight_layout();fig.savefig(output/'clustering.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(11,4.5))
    cis=[r for r in first['intervals'] if r['metric']=='ndcg_at_10']
    y=np.arange(len(cis));ax.hlines(y,[r['lower'] for r in cis],[r['upper'] for r in cis],color='#3b8e68')
    ax.scatter([r['mean_difference'] for r in cis],y,s=18,color='#193e2d');ax.axvline(0,color='gray',linestyle='--')
    ax.set(yticks=y,yticklabels=[f"{r['left']} - {r['right']}; s={r['support']}" for r in cis],xlabel='Difference in macro NDCG@10',title='Seed 42: paired-user 95% percentile bootstrap intervals')
    ax.tick_params(axis='y',labelsize=8);fig.text(.5,.005,'Exploratory, conditional on fixed trained models/cases; no multiplicity adjustment; not pooled across seeds',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.03,1,1));fig.savefig(output/'paired-intervals.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for model in ('popular','content','itemcf','bpr','hybrid_fixed','association'):
        rows=sorted([r for r in summary['aggregate'] if r['model']==model],key=lambda r:r['support'])
        for ax,key in zip(axes,('recall_at_10','ndcg_at_10')):
            ax.errorbar([r['support'] for r in rows],[r[key]['mean'] for r in rows],yerr=[r[key]['sample_std'] for r in rows],marker='o',capsize=3,label=model)
            ax.set(xlabel='Support games',ylabel=key,xticks=[1,3,5]);ax.grid(alpha=.2)
    axes[0].legend(fontsize=8);fig.suptitle('Common development-test; mean +/- sample SD across seeds 42/43/44 (not CI)')
    fig.tight_layout();fig.savefig(output/'comparison.png',dpi=160);plt.close(fig)


def report(summary, output):
    lines=['# Course extension: measured results','',summary['purpose'],'',
        '## Methods and scope','',
        '- Same frozen M1 20,000-user dataset and accepted M4 cases/catalog per seed 42/43/44. Existing models are reused unchanged; no retuning from development-test.',
        '- Bounded Apriori: unique positive game baskets from train users, including empty baskets in the denominator. Level-wise join/prune through size 3; minimum counts 5/10/20, confidence .1/.3/.5, strict lift > 1. Min-count 5 itemsets are filtered for higher thresholds. Singleton/pair/triple counts are saved; this does not exhaust longer itemsets.',
        '- Association ranking: maximum confidence * log2(lift) among matching rules for each unseen consequent. Positive rule utilities rank before Popular backfill (-1/(1+train popularity)); no matching rule or zero known history uses Popular. Full catalog, support/hidden exclusion, deterministic catalog-ID ties. Scores are not preference probabilities; confidence is an empirical conditional frequency in the train baskets.',
        '- Hyperparameters selected by common-validation mean NDCG@10 over 1/3/5; tie first configured trial. All seed selections are persisted before new test scoring.',
        '- KMeans: existing TRAIN-catalog L2 TF-IDF, Euclidean objective, k=4/8/12, n_init=10, seeded Lloyd iterations. Choose maximum sampled Euclidean silhouette, tie smaller k; show SSE elbow and initialization ARI. Clusters describe game metadata, not real-world user types; no candidate filtering or ranking gain is attributed to clusters.',
        '- Paired-user percentile bootstrap: 2,000 resamples, 95% intervals for mean per-user metric differences, separately for each fixed seed/support/common cohort. Same users/support/query in both arms. Conditional on fitted models/dataset/cases, not training variability, population inference or independent multi-seed CI. Exploratory comparisons without multiplicity correction; no p-value/significance claim.',
        '- EDA reports quartiles, IQR flags, mean/sample SD, long-tail/Gini, feature coverage and retention. Flags do not delete users or declare rare tastes invalid. Error analysis uses train-popularity buckets and deterministic low/median/high cases after evaluation; never feeds back into tuning.',
        '- Zero-history fallback tested separately; short-observed support5 unavailable by protocol, not a zero score. No independent onboarding quality or true inactive-user claim. F2 expanded-data context/F3 acceptance and M5/M6 remain outside this extension.','',
        '## Common development-test: mean and sample SD','',
        '| Model | Support | Recall@10 | NDCG@10 | Users per seed |','|---|---:|---:|---:|---|']
    for row in summary['aggregate']:
        lines.append(f"| {row['model']} | {row['support']} | {row['recall_at_10']['mean']:.6f} +/- {row['recall_at_10']['sample_std']:.6f} | {row['ndcg_at_10']['mean']:.6f} +/- {row['ndcg_at_10']['sample_std']:.6f} | {row['users_by_seed']} |")
    lines+=['','![Comparison](comparison.png)','','## Per-seed evidence','']
    for seed in summary['seed_results']:
        s=seed['selection'];c=seed['clustering'];d=seed['eda']
        lines += [f"### Seed {seed['seed']}",'',
            f"Train: {d['train_users']} users / {d['train_items']} games / {d['train_interactions']} pairs. History median {d['history']['median']}, IQR {d['history']['iqr']}; popularity Gini {d['popularity_gini']:.4f}; top 10% of games account for {d['top_10_percent_items_interaction_share']:.2%} of train pairs.",'',
            f"Association: min_count {s['min_count']} (support {s['min_support']:.6f}), confidence {s['min_confidence']}, {s['rules']} rules; validation objective {s['mean_ndcg']:.6f}. See seed folder for every trial, rule and test fallback count.",'',
            f"Clustering: k={c['selected_k']}; {c['items_clustered']} assigned items, {c['empty_feature_items_excluded']} empty vectors excluded; initialization ARI {[(x['initialization_seed'],round(x['adjusted_rand'],4)) for x in c['stability']]}.",'']
    lines+=['## Detailed evidence','',
        '- `seed42/`, `seed43/`, `seed44/`: EDA, clustering, validation trials, selection timestamps, full metrics, intervals, error buckets and low/median/high examples.',
        '- Artifacts under the matching `artifacts/course/<run>/seed*/`: itemsets, selected rules, KMeans centers, assignments and association predictions.',
        '- `summary.json`: web-safe real metrics and catalog examples; no user identifiers or queries exposed.',
        '- `manifest.json` pins inputs, parent acceptances, config, code, outputs. `verification.json` is written only by the independent verifier.','',
        '![EDA](eda.png)','','![Clusters](clustering.png)','','![Intervals](paired-intervals.png)','',
        '## Sources','',
        '- User lecture 7-8: Apriori pp11-19; confidence/lift pp54-56. Lecture 13-14: KMeans pp13-18 and silhouette p67.',
        '- [scikit-learn 1.6.1 KMeans](https://scikit-learn.org/1.6/modules/generated/sklearn.cluster.KMeans.html)',
        '- [scikit-learn silhouette](https://scikit-learn.org/1.6/modules/generated/sklearn.metrics.silhouette_score.html)',
        '- [SciPy bootstrap documentation, paired resampling](https://docs.scipy.org/doc/scipy-1.15.3/reference/generated/scipy.stats.bootstrap.html) (implementation uses bounded NumPy resampling, percentile method).','']
    (output/'report.md').write_text('\n'.join(lines),encoding='utf-8')


def run(config_path, run_id):
    if not run_id or any(ch not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for ch in run_id):
        raise ValueError('Invalid run ID')
    config=read(config_path)
    if config['protocol']!='v1' or config['k']!=10 or config['seeds']!=[42,43,44]:raise ValueError('Unsupported study contract')
    memory=psutil.virtual_memory().available/2**30;disk=shutil.disk_usage(ROOT).free/2**30
    if memory<config['limits']['minimum_available_ram_gib'] or disk<config['limits']['minimum_disk_free_gib']:
        raise RuntimeError('Course study resource gate not met')
    output=ROOT/'experiments/course'/run_id;artifact=ROOT/'artifacts/course'/run_id
    output.mkdir(parents=True,exist_ok=False);artifact.mkdir(parents=True,exist_ok=False)
    started=time.perf_counter();write_json(output/'config.json',config)
    write_json(output/'status.json',{'status':'running','purpose':config['purpose']})
    prepared=[]
    try:
        for parent in config['parents']:
            ctx=context(parent,config['source_run']);seed=ctx['manifest']['seed']
            folder=output/f'seed{seed}';dest=artifact/f'seed{seed}';folder.mkdir();dest.mkdir()
            model,selection=tune(ctx,config['association'],folder,dest)
            clusters,centers=catalog_clusters(ctx['model'].base,ctx['games'],config['clustering'],seed)
            write_json(dest/'clusters.json',clusters);np.savez_compressed(dest/'centers.npz',centers=centers)
            write_json(folder/'clustering.json',{k:v for k,v in clusters.items() if k!='assignments'})
            description=eda(ctx['model'].base,ctx['train'],ctx['games'],read(ctx['folder']/'cohorts.json'))
            write_json(folder/'eda.json',description)
            prepared.append((seed,ctx,folder,dest,model,selection,description,clusters))
            print(f"seed={seed} selected {selection['rules']} association rules; clusters={clusters['selected_k']}",flush=True)
            if psutil.Process().memory_info().rss/2**30>config['limits']['maximum_rss_gib']:
                raise RuntimeError('Course study RSS budget exceeded')
        write_json(output/'evaluation_started.json',{'started_at_utc':datetime.now(timezone.utc).isoformat(),
            'selection_hashes':{str(seed):digest(folder/'selection.json') for seed,_,folder,_,*rest in prepared}})
        seeds=[]
        for seed,ctx,folder,dest,model,selection,description,clusters in prepared:
            predictions=[];rows=[]
            for split in ('validation','test'):
                for cohort,levels in ctx['cases'][split].items():
                    for support,cases in levels.items():
                        summary,detailed=evaluate(model,'association',cases)
                        rows.append({'split':split,'cohort':cohort,'support':int(support),'model':'association',**summary})
                        predictions.extend({**r,'split':split,'cohort':cohort,'support_size':int(support),'model':'association'} for r in detailed)
            with (dest/'predictions.jsonl').open('w',encoding='utf-8') as handle:
                for row in predictions:handle.write(json.dumps(row,sort_keys=True)+'\n')
            existing=jsonl(ctx['artifact']/'predictions.jsonl')+jsonl(ctx['semantic_artifact']/'predictions.jsonl')
            all_predictions=existing+predictions
            combined=summarize_rows(all_predictions,ctx['model'].base)
            write_json(folder/'association-metrics.json',rows);write_json(folder/'metrics.json',combined)
            intervals=uncertainty(all_predictions,config['bootstrap'],seed,ctx['model'].selection['mmr_base'])
            errors=error_analysis(all_predictions,ctx['model'].base,ctx['games'])
            write_json(folder/'intervals.json',intervals);write_json(folder/'errors.json',errors)
            top=sorted(model.rules,key=lambda r:(-r['weight'],r['antecedent'],r['consequent']))[:12]
            display_rules=[{**r,'antecedent_titles':[ctx['games'][i].get('title') or i for i in r['antecedent']],
                            'consequent_title':ctx['games'][r['consequent']].get('title') or r['consequent']} for r in top]
            seeds.append({'seed':seed,'selection':selection,'eda':description,
                'clustering':{k:v for k,v in clusters.items() if k!='assignments'},'rules':display_rules,
                'metrics':[r for r in combined if r['split']=='test'], 'intervals':intervals,
                'error_segments':[r for r in errors['segments'] if r['model'] in ('association','popular','hybrid_fixed')]})
            print(f'seed={seed} scored {len(predictions)} new predictions, {len(intervals)} paired intervals',flush=True)
        aggregate=[]
        groups=defaultdict(list)
        for seed in seeds:
            for row in seed['metrics']:
                if row['cohort']=='common':groups[row['model'],row['support']].append(row)
        for (model,support),rows in sorted(groups.items()):
            aggregate.append({'model':model,'support':support,'users_by_seed':[r['users'] for r in rows],
                **{key:{'mean':float(np.mean([r[key] for r in rows])),
                        'sample_std':float(np.std([r[key] for r in rows],ddof=1))} for key in ('recall_at_10','ndcg_at_10','coverage_at_10')}})
        summary={'schema':'course-summary.1','run_id':run_id,'purpose':config['purpose'],
            'protocol':'v1','source_run':config['source_run'],'seeds':config['seeds'],'seed_results':seeds,'aggregate':aggregate,
            'limits':['Exploratory development evaluation; not untouched final test',
                      'Clusters do not change recommendations or candidates',
                      'Paired intervals conditional on fitted models, unadjusted for multiple comparisons',
                      'F2 expanded-data context/F3/M5/M6 not completed by this extension']}
        write_json(output/'summary.json',summary);figures(summary,output);report(summary,output)
        write_json(output/'status.json',{'status':'completed_pending_audit','elapsed_seconds':time.perf_counter()-started})
        reports={p.relative_to(output).as_posix():digest(p) for p in output.rglob('*') if p.is_file()}
        artifacts={p.relative_to(artifact).as_posix():digest(p) for p in artifact.rglob('*') if p.is_file()}
        code=['ml/course_models.py','ml/course_analysis.py','ml/run_course.py']
        write_json(output/'manifest.json',{'schema':'course-run.1','run_id':run_id,'config_sha256':digest(output/'config.json'),
            'purpose':config['purpose'],'source_run':config['source_run'],'parents':config['parents'],'seeds':config['seeds'],
            'artifact_path':artifact.relative_to(ROOT).as_posix(),'report_hashes':reports,'artifact_hashes':artifacts,
            'code_hashes':{name:digest(ROOT/name) for name in code},'python':platform.python_version(),
            'elapsed_seconds':time.perf_counter()-started,'process_peak_rss_bytes':psutil.Process().memory_info().peak_wset,
            'memory_scope':'whole course pipeline process high-water working set, not per model or API'})
        print('Completed pending independent audit: '+str(output),flush=True)
        return output
    except Exception as exc:
        write_json(output/'status.json',{'status':'failed','error_type':type(exc).__name__,'error':str(exc)})
        raise


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,default=ROOT/'configs/course-study.json')
    parser.add_argument('--run-id',required=True)
    args=parser.parse_args();run(args.config,args.run_id)
