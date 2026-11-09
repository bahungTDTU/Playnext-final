"""Independently audit saved course runs; optional audited-demo publication."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import combinations
import math
from pathlib import Path
import numpy as np
from sklearn.metrics import silhouette_score
from threadpoolctl import threadpool_limits
from ml.run_course import context, read, jsonl
from scripts.survey_data import ROOT, digest, write_json


def metrics(ranking, query):
    relevant=set(query)
    hits=[item in relevant for item in ranking[:10]]
    dcg=sum(1/math.log2(i+2) for i,hit in enumerate(hits) if hit)
    ideal=sum(1/math.log2(i+2) for i in range(min(10,len(relevant))))
    return sum(hits)/len(relevant),dcg/ideal


def independent_ranking(base, rules, support, hidden=(), k=10):
    allowed=[i for i in base.catalog if i not in set(support)|set(hidden)]
    best={}
    for rule in rules:
        if set(rule['antecedent'])<=set(support) and rule['consequent'] in allowed:
            item=rule['consequent']
            best[item]=max(best.get(item,0),rule['confidence']*math.log2(rule['lift']))
    if not best:
        return sorted(allowed,key=lambda i:(-base.popularity[base.index[i]],base.index[i]))[:k]
    scores={i:best.get(i,-1/(1+base.popularity[base.index[i]])) for i in allowed}
    return sorted(allowed,key=lambda i:(-scores[i],base.index[i]))[:k]


def verify(run_id, publish=False, preserve=None, record=False, output=None):
    if not run_id or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in run_id):
        raise ValueError('Invalid run ID')
    out=ROOT/'experiments/course'/run_id
    manifest=read(out/'manifest.json');config=read(out/'config.json')
    art=(ROOT/manifest['artifact_path']).resolve()
    assert art==ROOT/'artifacts/course'/run_id
    assert manifest['run_id']==run_id
    for name,expected in manifest['report_hashes'].items():assert digest(out/name)==expected,name
    for name,expected in manifest['artifact_hashes'].items():assert digest(art/name)==expected,name
    for name,expected in manifest['code_hashes'].items():assert digest(ROOT/name)==expected,name
    assert digest(out/'config.json')==manifest['config_sha256']
    started=read(out/'evaluation_started.json')
    cases_checked=0;predictions_checked=0;intervals_checked=0;items_checked=0
    for parent in config['parents']:
        ctx=context(parent,config['source_run']);base=ctx['model'].base;seed=ctx['manifest']['seed']
        folder=out/f'seed{seed}';artifact=art/f'seed{seed}'
        selected=read(folder/'selection.json');rules=read(artifact/'rules.json')
        assert selected['locked_at_utc']<started['started_at_utc']
        assert digest(folder/'selection.json')==started['selection_hashes'][str(seed)]
        split=read(ctx['artifact']/'splits.json')
        sets=[set(split[x]) for x in ('train','validation','test')]
        assert all(sets[i].isdisjoint(sets[j]) for i in range(3) for j in range(i+1,3))
        train=ctx['train'];n=len(train)
        counts=Counter()
        for basket in train.values():
            for size in (1,2,3):counts.update(combinations(sorted(set(basket)),size))
        saved={tuple(r['items']):r['count'] for r in read(artifact/'itemsets.json')}
        assert saved=={items:count for items,count in counts.items() if count>=min(config['association']['min_count_grid'])}

        def expected_rules(minimum,confidence):
            result=[]
            for items,count in sorted(counts.items()):
                if len(items)<2 or count<minimum:continue
                for consequent in items:
                    antecedent=tuple(i for i in items if i!=consequent)
                    c=count/counts[antecedent];lift=c*n/counts[(consequent,)]
                    if c>=confidence and lift>config['association']['min_lift']:
                        result.append({'antecedent':list(antecedent),'consequent':consequent,'count':count,
                            'antecedent_count':counts[antecedent],'consequent_count':counts[(consequent,)],
                            'confidence':c,'lift':lift,'support':count/n,'weight':c*math.log2(lift)})
            return result

        expected=expected_rules(selected['min_count'],selected['min_confidence'])
        assert len(expected)==len(rules)==selected['rules']
        for a,b in zip(expected,rules):
            for key in a:
                if isinstance(a[key],float):assert math.isclose(a[key],b[key],abs_tol=1e-12)
                else:assert a[key]==b[key]
        trials=read(folder/'validation_trials.json')
        assert len(trials)==len(config['association']['min_count_grid'])*len(config['association']['min_confidence_grid'])
        for trial in trials:
            candidate=expected_rules(trial['min_count'],trial['min_confidence'])
            values=[]
            for support in ('1','3','5'):
                cases=ctx['cases']['validation']['common'][support]
                values.append(np.mean([metrics(independent_ranking(base,candidate,c['support']),c['query'])[1] for c in cases]))
            assert np.allclose(values,trial['ndcg_by_support'],rtol=0,atol=1e-12)
            assert math.isclose(np.mean(values),trial['mean_ndcg'],abs_tol=1e-12)
        best=max(trials,key=lambda r:r['mean_ndcg'])
        assert (best['min_count'],best['min_confidence'])==(selected['min_count'],selected['min_confidence'])
        records=jsonl(artifact/'predictions.jsonl');groups=defaultdict(list)
        lookup={}
        for split_name,cohorts in ctx['cases'].items():
            for cohort,levels in cohorts.items():
                for support,cases in levels.items():
                    for c in cases:lookup[split_name,cohort,int(support),c['user_id']]=c
        assert len(records)==len(lookup)
        seen=set()
        for record in records:
            key=record['split'],record['cohort'],record['support_size'],record['user_id']
            assert key not in seen;seen.add(key)
            c=lookup[key]
            assert c['support']==record['support'] and c['query']==record['query']
            assert set(c['support']).isdisjoint(c['query'])
            assert set(c['support'])|set(c['query'])<=set(base.catalog)
            assert len(record['ranking'])==10 and len(set(record['ranking']))==10
            assert set(record['ranking']).isdisjoint(c['support'])
            assert independent_ranking(base,rules,c['support'])==record['ranking']
            recall,ndcg=metrics(record['ranking'],record['query'])
            assert math.isclose(recall,record['recall_at_10'],abs_tol=1e-12)
            assert math.isclose(ndcg,record['ndcg_at_10'],abs_tol=1e-12)
            groups[record['split'],record['cohort'],record['support_size']].append(record)
        for row in read(folder/'association-metrics.json'):
            rs=groups[row['split'],row['cohort'],row['support']]
            assert row['users']==len(rs)
            if not rs:
                assert row['recall_at_10'] is None and row['ndcg_at_10'] is None
            else:
                for key in ('recall_at_10','ndcg_at_10'):assert math.isclose(row[key],np.mean([r[key] for r in rs]),abs_tol=1e-12)
                coverage=len({i for r in rs for i in r['ranking']})/len(base.catalog)
                assert math.isclose(row['coverage_at_10'],coverage,abs_tol=1e-12)
        # Conditional CI independently reconstructed from the saved paired rows.
        all_predictions=jsonl(ctx['artifact']/'predictions.jsonl')+jsonl(ctx['semantic_artifact']/'predictions.jsonl')+records
        grouped=defaultdict(dict)
        for r in all_predictions:
            if r['split']=='test' and r['cohort']=='common':
                key=r['model'],r['support_size']
                assert r['user_id'] not in grouped[key]
                grouped[key][r['user_id']]=r
        for row in read(folder/'intervals.json'):
            a,b=grouped[row['left'],row['support']],grouped[row['right'],row['support']]
            assert set(a)==set(b);users=sorted(a)
            assert all(a[u]['query']==b[u]['query'] and a[u]['support']==b[u]['support'] for u in users)
            delta=np.array([a[u][row['metric']]-b[u][row['metric']] for u in users])
            rng=np.random.default_rng(config['bootstrap']['seed']+seed+row['support'])
            sample=rng.integers(len(delta),size=(config['bootstrap']['resamples'],len(delta)))
            limits=np.quantile(delta[sample].mean(axis=1),[.025,.975])
            assert np.allclose(limits,[row['lower'],row['upper']],rtol=0,atol=1e-12)
            assert math.isclose(delta.mean(),row['mean_difference'],abs_tol=1e-12)
            intervals_checked+=1
        # Cluster assignments, SSE, centroid means and intrinsic selection.
        clusters=read(artifact/'clusters.json')
        with np.load(artifact/'centers.npz',allow_pickle=False) as arrays:centers=arrays['centers']
        valid=np.flatnonzero(base.features.getnnz(axis=1));x=base.features[valid]
        labels=np.array([clusters['assignments'][base.catalog[i]] for i in valid])
        distances=np.asarray(x.multiply(x).sum(axis=1))-2*x@centers.T+np.square(centers).sum(axis=1)
        assert np.array_equal(np.asarray(distances).argmin(axis=1),labels)
        for label in set(labels):assert np.allclose(np.asarray(x[labels==label].mean(axis=0)).ravel(),centers[label],atol=1e-6)
        chosen=max(clusters['trials'],key=lambda r:(r['silhouette'],-r['k']))
        assert chosen['k']==clusters['selected_k']
        assert math.isclose(np.asarray(distances)[np.arange(len(labels)),labels].sum(),chosen['inertia'],abs_tol=1e-5)
        with threadpool_limits(limits=1):
            silhouette=silhouette_score(x,labels,metric='euclidean',sample_size=min(len(labels),config['clustering']['silhouette_sample']),random_state=seed)
        assert math.isclose(silhouette,chosen['silhouette'],abs_tol=1e-8)
        assert sum(c['size'] for c in clusters['clusters'])==len(valid)
        items_checked+=len(valid);cases_checked+=len(lookup);predictions_checked+=len(records)
        print(f'PASS seed={seed}: counts/rules, validation lock, all new rankings, paired intervals, clusters',flush=True)
    preserved=0
    if preserve:
        for name,expected in read(preserve).items():assert digest(ROOT/name)==expected,'Protected file changed: '+name
        preserved=len(read(preserve))
    verification={'status':'passed','checked_at_utc':datetime.now(timezone.utc).isoformat(),'run_id':run_id,
        'manifest_sha256':digest(out/'manifest.json'),'cases_checked':cases_checked,'predictions_checked':predictions_checked,
        'intervals_checked':intervals_checked,'cluster_items_checked':items_checked,'protected_files':preserved,
        'checks':['parent/config/code/output hashes','train-only exact itemset/rule recount including empty baskets',
                  'validation-only argmax and selection-before-test','all association rankings independently replayed',
                  'same cases/full-catalog exclusions and independent Recall/NDCG/coverage',
                  'paired-user percentile CI independently recomputed per fixed seed',
                  'cluster nearest-centroid/SSE/means/silhouette and intrinsic selection'],
        'limits':['No new baseline training or expanded F2/F3 context','Conditional exploratory CIs, not independent cross-seed or population inference','Offline audit, browser/API checks recorded separately']}
    destination=Path(output) if output else out/'verification.json' if record else None
    if destination:
        if destination.exists():raise FileExistsError('Do not overwrite accepted evidence; use a new --output path')
        write_json(destination,verification)
    if publish:
        if config['demo_seed']!=42:raise ValueError('Demo seed must be the predeclared seed42')
        accepted=read(out/'verification.json')
        if accepted['status']!='passed' or accepted['manifest_sha256']!=verification['manifest_sha256']:
            raise ValueError('Record canonical acceptance before publication')
        write_json(ROOT/'configs/course-serving.json',{'run_id':run_id,'manifest_sha256':verification['manifest_sha256'],
            'verification_sha256':digest(out/'verification.json'),'seed':42})
        print('Enabled audited course demo pointer; restart API to load.',flush=True)
    return verification


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id',required=True);parser.add_argument('--publish',action='store_true')
    parser.add_argument('--preserve',type=Path)
    parser.add_argument('--record',action='store_true',help='Record canonical acceptance once; refuses existing evidence')
    parser.add_argument('--output',type=Path,help='Write fresh audit evidence separately; refuses overwrite')
    args=parser.parse_args();verify(args.run_id,args.publish,args.preserve,args.record,args.output)
