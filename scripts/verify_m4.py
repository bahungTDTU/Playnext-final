"""Independent saved-run audit: provenance, train-only reconstruction and metrics."""
import os
for _key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[_key]='1'
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import numpy as np
from ml.advanced import Advanced, BPR
from ml.data import split_users, make_cases
from ml.run_m4 import load_source, read
from scripts.survey_data import ROOT, digest
from scripts.audit_output import audit_destination, write_audit


def verify(run_id, *, record=False, output=None):
    if not run_id or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in run_id):
        raise ValueError('Invalid run ID')
    destination=audit_destination(ROOT/'experiments/m4'/run_id,record=record,output=output)
    output=ROOT/'experiments/m4'/run_id
    manifest=read(output/'manifest.json');artifact=ROOT/manifest['artifact_path']
    for section,base in [('artifact_hashes',artifact),('report_hashes',output)]:
        for name,expected in manifest[section].items():assert digest(base/name)==expected,name
    config=read(output/'config.json');selection=read(output/'selection.json')
    marker=read(output/'evaluation_started.json')
    assert selection['locked_at_utc'] < marker['at_utc']
    assert marker['selection_sha256']==digest(output/'selection.json')
    assert selection['config_sha256']==digest(output/'config.json')
    assert selection['trials_sha256']==digest(output/'validation_trials.json')
    source,users,games,history=load_source(config)
    assert digest(ROOT/'experiments/m1'/config['source_run']/'manifest.json')==manifest['source_manifest_sha256']
    split=read(artifact/'splits.json');cases=read(artifact/'cases.json')
    assert split==split_users(users,config['seed'])
    model=Advanced.load(artifact/'model')
    assert len(model.catalog)==len(set(model.catalog))
    counts=Counter(i for u in split['train'] for i in history[u])
    assert model.catalog==sorted(counts)
    np.testing.assert_array_equal(model.popularity,[counts[i] for i in model.catalog])
    matrix=model.base.interactions
    assert matrix.shape==(len(split['train']),len(model.catalog))
    for n,u in enumerate(sorted(split['train'])):
        assert {model.catalog[i] for i in matrix[n].indices}==set(history[u])
        np.testing.assert_array_equal(matrix[n].data,np.ones(matrix[n].nnz))
    for part in ('validation','test'):
        expected,_=make_cases(split[part],history,model.catalog,config['seed'])
        assert cases[part]==expected
    # A full deterministic retrain from the verified TRAIN matrix must reproduce items.
    replay=BPR().fit(matrix,selection['bpr'],config['seed'])
    np.testing.assert_array_equal(replay.items,model.bpr.items)
    assert model.selection=={k:selection[k] for k in model.selection}
    assert model.bpr.config==selection['bpr'] and model.bpr.seed==config['seed']
    assert model.base.neighbors==selection['neighbors']
    trials=read(output/'validation_trials.json')
    for family,key,value in [('itemcf','neighbors',selection['neighbors']),('hybrid_fixed','alpha',selection['alpha']),
                             ('hybrid_adaptive','a',selection['a']),('hybrid_mmr','lambda',selection['mmr_lambda'])]:
        best=max([t for t in trials if t['family']==family],key=lambda t:t['mean_ndcg'])
        assert best['parameters'][key]==value
    assert max([t for t in trials if t['family']=='bpr'],key=lambda t:t['mean_ndcg'])['parameters']==selection['bpr']
    grouped=defaultdict(list);seen=set()
    lookup={(part,cohort,int(k),c['user_id']):c for part,cohorts in cases.items() for cohort,levels in cohorts.items() for k,cs in levels.items() for c in cs}
    for line in (artifact/'predictions.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(line);key=(r['split'],r['cohort'],r['support_size'],r['model'])
        identity=(*key,r['user_id']);assert identity not in seen;seen.add(identity)
        c=lookup[(r['split'],r['cohort'],r['support_size'],r['user_id'])]
        assert r['support']==c['support'] and r['query']==c['query']
        ids=r['ranking'];query=set(c['query'])
        assert len(ids)==10 and len(set(ids))==10
        assert not set(ids)&set(c['support']) and set(ids)<=set(model.catalog)
        ranking,reason=model.recommend(r['model'],c['support'])
        assert ids==[i for i,_ in ranking] and r['fallback']==reason
        recall=len(set(ids)&query)/len(query)
        ideal=sum(1/math.log2(j+2) for j in range(min(10,len(query))))
        ndcg=sum(1/math.log2(j+2) for j,i in enumerate(ids) if i in query)/ideal
        assert math.isclose(recall,r['recall_at_10'],abs_tol=1e-12)
        assert math.isclose(ndcg,r['ndcg_at_10'],abs_tol=1e-12)
        ix=[model.index[i] for i in ids];features=model.features[ix]
        features=features[np.asarray(features.getnnz(axis=1))>0]
        sim=(features@features.T).toarray()
        ild=float(np.mean(1-sim[np.triu_indices(len(sim),1)])) if len(sim)>1 else None
        grouped[key].append((recall,ndcg,ids,ild,float(model.popularity[ix].mean()),reason))
    metrics=read(output/'metrics.json')
    assert len(metrics)==84
    for r in metrics:
        key=(r['split'],r['cohort'],r['support'],r['model']);rows=grouped[key]
        assert r['users']==len(rows)==len(cases[r['split']][r['cohort']][str(r['support'])])
        if not rows:
            assert all(r[k] is None for k in ('recall_at_10','ndcg_at_10','coverage_at_10','ild'))
            continue
        vals={'recall_at_10':np.mean([a[0] for a in rows]),'ndcg_at_10':np.mean([a[1] for a in rows]),
              'coverage_at_10':len({i for a in rows for i in a[2]})/len(model.catalog),
              'ild':np.mean([a[3] for a in rows if a[3] is not None]),
              'average_recommendation_popularity':np.mean([a[4] for a in rows])}
        for name,value in vals.items():assert math.isclose(r[name],value,abs_tol=1e-12),(key,name)
        assert r['fallback_counts']==dict(Counter(a[5] for a in rows if a[5]))
        assert r['candidates_per_user']==len(model.catalog)-r['support']
    result={'status':'passed','run_id':run_id,'checked_at_utc':datetime.now(timezone.utc).isoformat(),
        'predictions':len(seen),'metric_rows':len(metrics),'train_only_bpr_replay':'exact',
        'checks':['hashes','selection-before-test','validation argmax','train-only factors','split/cases','every ranking replay','independent ranking metrics/coverage/ILD/popularity'],
        'manifest_sha256':digest(output/'manifest.json')}
    write_audit(destination,result)
    print(json.dumps(result),flush=True)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description='Replay saved M4 evidence; read-only unless output is explicitly selected')
    p.add_argument('--run')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--record',action='store_true',help='Create canonical acceptance once; refuse overwrite')
    mode.add_argument('--output-dir',type=Path,help='Save one fresh JSON per run outside immutable runs')
    args=p.parse_args()
    for run in ([args.run] if args.run else read(ROOT/'experiments/m4/latest.json')['runs']):
        verify(run,record=args.record,output=args.output_dir/(run+'.json') if args.output_dir else None)
