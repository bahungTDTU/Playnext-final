"""Re-encode and independently audit all saved semantic predictions/aggregates."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from collections import defaultdict,Counter
from datetime import datetime,timezone
import hashlib
import json
import math
import numpy as np
from ml.run_m4 import read,validation_score
from ml.advanced import Advanced
from ml.semantic import Semantic,item_text,encode
from scripts.survey_data import ROOT,digest
from scripts.audit_output import audit_destination,write_audit


def verify(run,*,record=False,output=None):
    if not run or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in run):
        raise ValueError('Invalid semantic run ID')
    destination=audit_destination(ROOT/'experiments/semantic'/run,record=record,output=output)
    folder=ROOT/'experiments/semantic'/run;meta=read(folder/'manifest.json');artifact=ROOT/meta['artifact_path']
    for key,base in [('artifact_hashes',artifact),('report_hashes',folder)]:
        for name,expected in meta[key].items():assert digest(base/name)==expected,name
    for name,expected in meta['code_hashes'].items():assert digest(ROOT/name)==expected,name
    base_folder=ROOT/'experiments/m4'/meta['base_run'];base_meta=read(base_folder/'manifest.json')
    assert digest(base_folder/'manifest.json')==meta['base_manifest_sha256']
    base_artifact=ROOT/base_meta['artifact_path']
    for key,base in [('artifact_hashes',base_artifact),('report_hashes',base_folder)]:
        for name,expected in base_meta[key].items():assert digest(base/name)==expected
    assert read(base_folder/'verification.json')['status']=='passed'
    config=read(folder/'config.json');selection=read(folder/'selection.json');marker=read(folder/'evaluation_started.json')
    assert selection['locked_at_utc']<marker['at_utc']
    assert marker['selection_sha256']==digest(folder/'selection.json')
    assert selection['trials_sha256']==digest(folder/'validation_trials.json')
    encoder=ROOT/'artifacts/encoders/all-MiniLM-L6-v2'
    for name,expected in config['files'].items():assert digest(encoder/name)==expected
    source=ROOT/base_meta['processed']
    for name,expected in base_meta['input_hashes'].items():assert digest(source/name)==expected
    games={g['source_id']:g for g in read(source/'games.json')}
    advanced=Advanced.load(base_artifact/'model');catalog=read(artifact/'catalog.json')
    assert catalog==advanced.catalog
    texts=[item_text(games[i]) for i in catalog]
    assert hashlib.sha256(json.dumps(texts,ensure_ascii=False).encode()).hexdigest()==meta['encoding']['texts_sha256']
    vectors=np.load(artifact/'embeddings.npy',allow_pickle=False)
    assert vectors.shape==(len(catalog),384) and np.isfinite(vectors).all()
    np.testing.assert_allclose(np.linalg.norm(vectors,axis=1),1,atol=1e-6)
    encoded,_=encode(texts,encoder,config)
    np.testing.assert_allclose(vectors,encoded,rtol=1e-6,atol=1e-6)
    cases=read(base_artifact/'cases.json');model=Semantic(advanced,vectors,selection['alpha'])
    trials=read(folder/'validation_trials.json')
    assert selection['alpha']==max(trials,key=lambda r:r['mean_ndcg'])['alpha']
    for trial in trials:
        model.alpha=trial['alpha']
        measured=validation_score(model,'semantic_hybrid',cases['validation']['common'])
        assert abs(measured['mean_ndcg']-trial['mean_ndcg'])<1e-10
    model.alpha=selection['alpha']
    lookup={(part,cohort,int(k),c['user_id']):c for part,cohorts in cases.items() for cohort,levels in cohorts.items() for k,cs in levels.items() for c in cs}
    groups=defaultdict(list);seen=set()
    for line in (artifact/'predictions.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(line);key=(r['split'],r['cohort'],r['support_size'],r['model'])
        identity=(*key,r['user_id']);assert identity not in seen;seen.add(identity)
        c=lookup[(r['split'],r['cohort'],r['support_size'],r['user_id'])]
        assert r['support']==c['support'] and r['query']==c['query']
        ranking,reason=model.recommend(r['model'],r['support']);ids=r['ranking']
        assert ids==[i for i,_ in ranking] and reason==r['fallback']
        assert len(ids)==len(set(ids))==10 and not set(ids)&set(c['support'])
        query=set(c['query']);recall=len(set(ids)&query)/len(query)
        ndcg=sum(1/math.log2(j+2) for j,i in enumerate(ids) if i in query)/sum(1/math.log2(j+2) for j in range(min(10,len(query))))
        assert abs(recall-r['recall_at_10'])<1e-12 and abs(ndcg-r['ndcg_at_10'])<1e-12
        ix=[model.index[i] for i in ids];f=model.features[ix];f=f[np.asarray(f.getnnz(axis=1))>0]
        sim=(f@f.T).toarray();ild=float(np.mean(1-sim[np.triu_indices(len(sim),1)])) if len(sim)>1 else None
        groups[key].append((recall,ndcg,ids,ild,float(model.popularity[ix].mean()),reason))
    rows=read(folder/'metrics.json');assert len(rows)==24
    for r in rows:
        group=groups[(r['split'],r['cohort'],r['support'],r['model'])]
        assert r['users']==len(group)==len(cases[r['split']][r['cohort']][str(r['support'])])
        if not group:
            assert r['recall_at_10'] is None and r['ndcg_at_10'] is None;continue
        expected={'recall_at_10':np.mean([a[0] for a in group]),'ndcg_at_10':np.mean([a[1] for a in group]),
                  'coverage_at_10':len({i for a in group for i in a[2]})/len(catalog),
                  'ild':np.mean([a[3] for a in group if a[3] is not None]),
                  'average_recommendation_popularity':np.mean([a[4] for a in group])}
        for key,value in expected.items():assert abs(r[key]-value)<1e-10
        assert r['fallback_counts']==dict(Counter(a[5] for a in group if a[5]))
        assert r['candidates_per_user']==len(catalog)-r['support']
    assert read(folder/'comparison.json')==read(base_folder/'metrics.json')+rows
    result={'status':'passed','checked_at_utc':datetime.now(timezone.utc).isoformat(),'run_id':run,
        'manifest_sha256':digest(folder/'manifest.json'),'predictions':len(seen),'metric_rows':24,
        'checks':['source/model/report hashes','full encoder replay atol/rtol1e-6','validation selection replay','selection before test','all rankings replay','independent metrics','unaltered M4 comparator rows']}
    write_audit(destination,result);print(json.dumps(result),flush=True)
    return result


if __name__=='__main__':
    import argparse
    from pathlib import Path
    parser=argparse.ArgumentParser(description='Replay saved semantic evidence; read-only by default')
    parser.add_argument('--run')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--record',action='store_true',help='Create canonical acceptance once; refuse overwrite')
    mode.add_argument('--output-dir',type=Path,help='Save one fresh JSON per run outside immutable runs')
    args=parser.parse_args()
    for run in ([args.run] if args.run else read(ROOT/'experiments/semantic/latest.json')['runs']):
        verify(run,record=args.record,output=args.output_dir/(run+'.json') if args.output_dir else None)
