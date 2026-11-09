"""Encode train catalogs and evaluate against immutable audited M4 cases."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from datetime import datetime,timezone
import json
import hashlib
import time
import numpy as np
import psutil
from ml.advanced import Advanced
from ml.semantic import Semantic,item_text,encode
from ml.run_m4 import read,validation_score
from ml.evaluation import evaluate
from scripts.survey_data import ROOT,digest,write_json
from scripts.download_encoder import main as check_encoder


def main():
    check_encoder();config=read(ROOT/'configs/semantic.json');runs=[]
    for parent in config['base_runs']:
        started=time.perf_counter();base_folder=ROOT/'experiments/m4'/parent
        manifest=read(base_folder/'manifest.json');audit=read(base_folder/'verification.json')
        assert audit['status']=='passed' and audit['manifest_sha256']==digest(base_folder/'manifest.json')
        base_artifact=ROOT/manifest['artifact_path']
        for name,expected in manifest['artifact_hashes'].items():assert digest(base_artifact/name)==expected
        for name,expected in manifest['report_hashes'].items():assert digest(base_folder/name)==expected
        source=ROOT/manifest['processed']
        for name,expected in manifest['input_hashes'].items():assert digest(source/name)==expected
        games={g['source_id']:g for g in read(source/'games.json')}
        advanced=Advanced.load(base_artifact/'model');cases=read(base_artifact/'cases.json')
        run=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+f"-seed{manifest['seed']}"
        output=ROOT/'experiments/semantic'/run;artifact=ROOT/'artifacts/semantic'/run
        output.mkdir(parents=True);artifact.mkdir(parents=True)
        write_json(output/'config.json',config)
        texts=[item_text(games[i]) for i in advanced.catalog]
        encode_start=time.perf_counter();vectors,encoding=encode(texts,ROOT/'artifacts/encoders/all-MiniLM-L6-v2',config)
        encoding['seconds']=time.perf_counter()-encode_start
        encoding['texts_sha256']=hashlib.sha256(json.dumps(texts,ensure_ascii=False).encode()).hexdigest()
        encoding['embedding_bytes']=vectors.nbytes
        np.save(artifact/'embeddings.npy',vectors,allow_pickle=False)
        write_json(artifact/'catalog.json',advanced.catalog)
        model=Semantic(advanced,vectors)
        trials=[]
        for alpha in config['alpha_grid']:
            model.alpha=alpha
            trials.append({'alpha':alpha,**validation_score(model,'semantic_hybrid',cases['validation']['common'])})
        model.alpha=max(trials,key=lambda r:r['mean_ndcg'])['alpha']
        write_json(output/'validation_trials.json',trials)
        write_json(output/'selection.json',{'alpha':model.alpha,'criterion':'validation common mean NDCG1/3/5; tie first alpha',
            'locked_at_utc':datetime.now(timezone.utc).isoformat(),'trials_sha256':digest(output/'validation_trials.json')})
        write_json(output/'evaluation_started.json',{'at_utc':datetime.now(timezone.utc).isoformat(),'selection_sha256':digest(output/'selection.json')})
        rows=[]
        with (artifact/'predictions.jsonl').open('w',encoding='utf-8') as handle:
            for part,cohorts in cases.items():
                for cohort,levels in cohorts.items():
                    for support,user_cases in levels.items():
                        for name in ('semantic','semantic_hybrid'):
                            summary,details=evaluate(model,name,user_cases)
                            meta={'split':part,'cohort':cohort,'support':int(support),'model':name}
                            rows.append({**meta,**summary})
                            for r in details:handle.write(json.dumps({**meta,**r,'support_size':int(support)},sort_keys=True)+'\n')
        write_json(output/'metrics.json',rows)
        write_json(output/'comparison.json',read(base_folder/'metrics.json')+rows)
        meta={'schema':'semantic.1','run_id':run,'base_run':parent,'seed':manifest['seed'],
            'base_manifest_sha256':digest(base_folder/'manifest.json'),'artifact_path':str(artifact.relative_to(ROOT)),
            'encoding':encoding,'elapsed_seconds':time.perf_counter()-started,
            'peak_process_bytes':getattr(psutil.Process().memory_info(),'peak_wset',None),
            'memory_scope':'whole sequential pipeline high-water mark, not isolated encoder RAM',
            'code_hashes':{str(p.relative_to(ROOT)):digest(p) for p in (ROOT/'ml/semantic.py',ROOT/'ml/run_semantic.py')},
            'lock_sha256':digest(ROOT/'requirements-semantic.lock'),
            'artifact_hashes':{p.name:digest(p) for p in artifact.iterdir()},
            'report_hashes':{p.name:digest(p) for p in output.iterdir()}}
        write_json(output/'manifest.json',meta);runs.append(run)
        print(f"Completed {run}: alpha={model.alpha}, encoding={encoding['seconds']:.2f}s",flush=True)
    batch=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    write_json(ROOT/'experiments/semantic'/f'batch-{batch}.json',{'runs':runs})
    write_json(ROOT/'experiments/semantic/latest.json',{'runs':runs})


if __name__=='__main__':main()
