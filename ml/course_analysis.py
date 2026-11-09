"""Descriptive EDA and paired uncertainty; no tuning or label-dependent fitting."""
from collections import Counter, defaultdict
import hashlib
import numpy as np
from ml.metrics import ranking_metrics


def describe(values):
    x = np.asarray(values, dtype=float)
    if not len(x):
        return {'count': 0}
    if not np.isfinite(x).all():
        raise ValueError('Nonfinite descriptive input')
    q1, median, q3 = np.quantile(x, [.25, .5, .75])
    iqr = q3-q1
    lo, hi = q1-1.5*iqr, q3+1.5*iqr
    return {'count': len(x), 'min': float(x.min()), 'q1': float(q1), 'median': float(median), 'q3': float(q3),
            'max': float(x.max()), 'mean': float(x.mean()), 'sample_std': float(x.std(ddof=1)) if len(x)>1 else None,
            'p90': float(np.quantile(x,.9)), 'p95': float(np.quantile(x,.95)), 'p99': float(np.quantile(x,.99)),
            'iqr': float(iqr), 'iqr_lower_fence': float(lo), 'iqr_upper_fence': float(hi),
            'outside_iqr_fences': int(((x<lo)|(x>hi)).sum()),
            'outlier_policy': 'Descriptive flags only; no observations removed'}


def eda(base, train_histories, games, cohorts):
    sizes = [len(set(items)) for items in train_histories.values()]
    popularity = np.sort(base.popularity)
    total = popularity.sum()
    n = len(popularity)
    gini = float((2*np.dot(np.arange(1,n+1), popularity)/(n*total))-(n+1)/n) if total and n else None
    top_count = max(1,int(np.ceil(n*.1)))
    return {'scope': 'TRAIN users and TRAIN catalog only; cohort retention is descriptive and never used to tune',
        'train_users': len(train_histories), 'train_items': n, 'train_interactions': int(total),
        'sparsity': float(1-total/(len(train_histories)*n)), 'history': describe(sizes),
        'history_histogram': dict(sorted(Counter(sizes).items())), 'popularity': describe(popularity),
        'popularity_histogram': dict(sorted(Counter(map(int,popularity)).items())),
        'popularity_gini': gini, 'top_10_percent_items_interaction_share': float(popularity[-top_count:].sum()/total),
        'missing_metadata': {field: sum(not games[item].get(field) for item in base.catalog) for field in ('title','tags','genres')},
        'top_tags': dict(Counter(tag for item in base.catalog for tag in games[item].get('tags',[])).most_common(15)),
        'feature_dimensions': base.features.shape[1], 'cohort_retention': cohorts,
        'zero_history_train_users': sum(v==0 for v in sizes)}


def paired_interval(a, b, *, resamples=2000, confidence=.95, seed=20261015):
    """Percentile bootstrap of paired per-user differences, conditional on a fit."""
    a,b = np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    if a.shape != b.shape or a.ndim != 1 or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError('Invalid paired inputs')
    if resamples < 100 or not 0 < confidence < 1:
        raise ValueError('Invalid bootstrap configuration')
    if len(a)<2:
        return {'users':len(a),'mean_difference': float((a-b).mean()) if len(a) else None,'lower':None,'upper':None}
    delta = a-b
    rng = np.random.default_rng(seed)
    # Bound allocation; each resample keeps A/B indices paired.
    means = []
    for start in range(0,resamples,100):
        indices = rng.integers(len(delta),size=(min(100,resamples-start),len(delta)))
        means.extend(delta[indices].mean(axis=1))
    lower, upper = np.quantile(means,[(1-confidence)/2,(1+confidence)/2])
    return {'users':len(a),'mean_difference':float(delta.mean()),'lower':float(lower),'upper':float(upper)}


def uncertainty(predictions, config, seed, mmr_base):
    grouped = defaultdict(dict)
    for row in predictions:
        if row['split']=='test' and row['cohort']=='common':
            key=(row['model'],row['support_size'])
            if row['user_id'] in grouped[key]:
                raise ValueError('Duplicate prediction for a user/model/support')
            grouped[key][row['user_id']]=row
    results=[]
    for left,right in config['comparisons']:
        right=mmr_base if right=='selected_mmr_base' else right
        for support in (1,3,5):
            a,b=grouped[left,support],grouped[right,support]
            if set(a)!=set(b):
                raise ValueError('Paired cohorts differ')
            users=sorted(a)
            for user in users:
                if any(a[user][field]!=b[user][field] for field in ('query','support')):
                    raise ValueError('Paired support/query differ')
            for metric in ('recall_at_10','ndcg_at_10'):
                result=paired_interval([a[u][metric] for u in users],[b[u][metric] for u in users],
                    resamples=config['resamples'], confidence=config['confidence'], seed=config['seed']+seed+support)
                results.append({'seed':seed,'cohort':'common','support':support,'left':left,'right':right,'metric':metric,
                    **result,'confidence':config['confidence'],'resamples':config['resamples'],
                    'method':'paired-user percentile bootstrap; fixed fitted models and fixed seed cases',
                    'limits':'Exploratory conditional intervals; no multiple-comparison adjustment, no p-values, no cross-seed pooling or population/causal claim'})
    return results


def error_analysis(predictions, base, games):
    boundaries=np.quantile(base.popularity,[.5,.9]).tolist()
    groups=defaultdict(list)
    for row in predictions:
        if row['split']=='test':
            groups[row['cohort'],row['support_size'],row['model']].append(row)
    segments=[]
    examples=[]
    for (cohort,support,model),rows in sorted(groups.items()):
        for bucket in ('tail','middle','head'):
            recalls=[]
            for row in rows:
                targets=[item for item in row['query'] if
                    ('tail' if base.popularity[base.index[item]]<=boundaries[0] else
                     'head' if base.popularity[base.index[item]]>=boundaries[1] else 'middle')==bucket]
                if targets:
                    recalls.append(len(set(row['ranking'])&set(targets))/len(set(targets)))
            segments.append({'cohort':cohort,'support':support,'model':model,'query_popularity_bucket':bucket,
                             'users_with_targets':len(recalls),'macro_target_recall_at_10':float(np.mean(recalls)) if recalls else None})
        if cohort=='common' and model in ('association','popular','hybrid_fixed','semantic'):
            ordered=sorted(rows,key=lambda r:(r['ndcg_at_10'],r['user_id']))
            for kind,position in [('low',0),('median',len(ordered)//2),('high',len(ordered)-1)]:
                row=ordered[position]
                def titles(items):
                    return [{'source_id':item,'title':games[item].get('title') or item} for item in items]
                examples.append({'case_id':hashlib.sha256(row['user_id'].encode()).hexdigest()[:12],
                    'selection':kind,'support_size':support,'model':model,'ndcg_at_10':row['ndcg_at_10'],
                    'fallback':row.get('fallback'),'support':titles(row['support']),'query':titles(row['query']),
                    'ranking':titles(row['ranking'])})
    return {'bucket_thresholds_from_train_popularity':{'median':boundaries[0],'p90':boundaries[1]},
            'bucket_policy':'tail <= train median; head >= train p90 after tail; middle otherwise',
            'segments':segments,'examples':examples,
            'limits':'Post-evaluation descriptive error analysis; never fed back into configuration selection. Empty buckets are null; examples include low/median/high outcomes.'}
