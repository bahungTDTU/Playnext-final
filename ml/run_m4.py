"""Run M4 against the frozen M1 sample without modifying M1 files/pointers."""
import os
for _name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_name] = '1'
import argparse
from datetime import datetime, timezone
import itertools
import json
import platform
import time
import numpy as np
import psutil
from ml.advanced import BPR, Advanced
from ml.data import split_users, make_cases
from ml.models import Baselines
from ml.metrics import ranking_metrics
from ml.evaluation import evaluate
from scripts.survey_data import ROOT, digest, write_json

NAMES = ('popular', 'content', 'itemcf', 'bpr', 'hybrid_fixed', 'hybrid_adaptive', 'hybrid_mmr')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def validation_score(model, name, levels):
    values = []
    for k in ('1', '3', '5'):
        if not levels[k]:
            raise ValueError('Empty validation common cohort')
        values.append(float(np.mean([ranking_metrics([i for i, _ in model.recommend(name, c['support'])[0]], c['query'])['ndcg_at_10'] for c in levels[k]])))
    return {'mean_ndcg': float(np.mean(values)), 'ndcg_by_support': values}


def load_source(config):
    source_output = ROOT/'experiments/m1'/config['source_run']
    manifest = read(source_output/'manifest.json')
    source = ROOT/manifest['data_config']['processed']
    for filename, expected in manifest['input_hashes'].items():
        if digest(source/filename) != expected:
            raise ValueError(f'Frozen input changed: {filename}')
    for key, expected in manifest['raw_hashes'].items():
        if digest(ROOT/manifest['data_config'][key]) != expected:
            raise ValueError(f'Raw changed: {key}')
    users = read(source/'users.json')
    games = {g['source_id']:g for g in read(source/'games.json')}
    history = {u:[] for u in users}
    for line in (source/'interactions.jsonl').read_text(encoding='utf-8').splitlines():
        r = json.loads(line)
        history[r['user_id']].append(r['source_id'])
    return manifest, users, games, history


def run_seed(config, seed, source_manifest, users, games, history):
    started = time.perf_counter()
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+f'-seed{seed}'
    output, artifact = ROOT/'experiments/m4'/run_id, ROOT/'artifacts/m4'/run_id
    output.mkdir(parents=True); artifact.mkdir(parents=True)
    write_json(output/'config.json', {**config, 'seed':seed})
    split = split_users(users, seed)
    base = Baselines().fit({u:history[u] for u in split['train']}, games, config['neighbors_grid'][0])
    cases, audits = {}, {}
    for part in ('validation', 'test'):
        cases[part], audits[part] = make_cases(split[part], history, base.catalog, seed)
    write_json(artifact/'splits.json', split); write_json(artifact/'cases.json', cases)
    write_json(output/'cohorts.json', audits)
    if seed == 42:
        old = ROOT/source_manifest['artifact_path']
        assert read(old/'splits.json') == split
        assert read(old/'cases.json') == cases
    levels = cases['validation']['common']
    trials = []
    def record(row):
        trials.append(row)
        write_json(output/'validation_trials.json', trials)
        print(f'seed={seed} {row["family"]} {row.get("parameters",{})} NDCG={row["mean_ndcg"]:.6f}', flush=True)
    best_cf = None
    for n in config['neighbors_grid']:
        base.cf = base.build_cf(n)
        row = {'family':'itemcf','parameters':{'neighbors':n}, **validation_score(base,'itemcf',levels)}
        record(row)
        if best_cf is None or row['mean_ndcg'] > best_cf['mean_ndcg']:
            best_cf = row
    base.neighbors = best_cf['parameters']['neighbors']; base.cf = base.build_cf(base.neighbors)
    best_bpr, best_score = None, -1.
    options = config['bpr']
    for dimension, reg, epochs in itertools.product(options['dimensions'], options['regularizations'], options['epochs']):
        params = {k:v for k,v in options.items() if k not in ('dimensions','regularizations','epochs')}
        params.update(dimension=dimension,regularization=reg,epochs=epochs)
        fit_start = time.perf_counter()
        bpr = BPR().fit(base.interactions, params, seed)
        fit_seconds = time.perf_counter()-fit_start
        model = Advanced(base,bpr)
        row = {'family':'bpr','parameters':params,'fit_seconds':fit_seconds,
               'loss_history':bpr.loss_history, **validation_score(model,'bpr',levels)}
        record(row)
        if row['mean_ndcg'] > best_score:
            best_score, best_bpr = row['mean_ndcg'], bpr
    model = Advanced(base,best_bpr)
    for family, key, grid in [('hybrid_fixed','alpha',config['alpha_grid']),('hybrid_adaptive','a',config['adaptive_a_grid'])]:
        best_value, best_score = None, -1.
        for value in grid:
            model.selection[key] = value
            row = {'family':family,'parameters':{key:value},**validation_score(model,family,levels)}
            record(row)
            if row['mean_ndcg'] > best_score:
                best_score, best_value = row['mean_ndcg'], value
        model.selection[key] = best_value
    family_best = {n:validation_score(model,n,levels)['mean_ndcg'] for n in ('hybrid_fixed','hybrid_adaptive')}
    model.selection['mmr_base'] = max(family_best, key=family_best.get)
    model.selection['mmr_pool_size'] = config['mmr_pool_size']
    best_lambda, best_score = None, -1.
    for value in config['mmr_lambda_grid']:
        model.selection['mmr_lambda'] = value
        row = {'family':'hybrid_mmr','parameters':{'lambda':value,'base':model.selection['mmr_base']},
               **validation_score(model,'hybrid_mmr',levels)}
        record(row)
        if row['mean_ndcg'] > best_score:
            best_score, best_lambda = row['mean_ndcg'], value
    model.selection['mmr_lambda'] = best_lambda
    selection = {'neighbors':base.neighbors,'bpr':best_bpr.config,**model.selection,
        'criterion':'macro validation common NDCG@10 over support 1/3/5; ties first configured grid entry',
        'locked_at_utc':datetime.now(timezone.utc).isoformat(),'config_sha256':digest(output/'config.json'),
        'trials_sha256':digest(output/'validation_trials.json'),
        'purpose':config['purpose']}
    write_json(output/'selection.json',selection)
    model.save(artifact/'model')
    # This timestamp and file are created AFTER immutable selection/artifacts, BEFORE test scoring.
    write_json(output/'evaluation_started.json',{'at_utc':datetime.now(timezone.utc).isoformat(),
        'selection_sha256':digest(output/'selection.json')})
    rows = []
    with (artifact/'predictions.jsonl').open('w',encoding='utf-8') as out:
        for part in ('validation','test'):
            for cohort, levels in cases[part].items():
                for support, user_cases in levels.items():
                    for name in NAMES:
                        summary, detailed = evaluate(model, name, user_cases)
                        meta = {'split':part,'cohort':cohort,'support':int(support),'model':name}
                        rows.append({**meta,**summary})
                        for r in detailed:
                            out.write(json.dumps({**meta,**r,'support_size':int(support)},sort_keys=True)+'\n')
            print(f'seed={seed} evaluated {part}',flush=True)
    write_json(output/'metrics.json',rows)
    # Local inference only, cache cleared every call so timings include fold-in.
    benchmark=[]
    for name in NAMES:
        for support in ('1','3','5'):
            timings=[]
            workload=cases['validation']['common'][support][:30]
            for case in workload:
                model._cache.clear()
                t=time.perf_counter(); model.recommend(name,case['support']); timings.append((time.perf_counter()-t)*1000)
            benchmark.append({'model':name,'support':int(support),'calls':len(timings),
                'latency_ms':timings,'p50_ms':float(np.percentile(timings,50)), 'p95_ms':float(np.percentile(timings,95))})
    write_json(output/'benchmark.json',{'scope':'local single-thread inference including fold-in, no cross-request score cache; not API; first 30 validation common users per support, one pass','results':benchmark})
    # Keep all tested MMR tradeoffs on validation, never choose using test diversity.
    tradeoffs=[]
    for lam in config['mmr_lambda_grid']:
        model.selection['mmr_lambda']=lam
        for support in ('1','3','5'):
            summary,_=evaluate(model,'hybrid_mmr',cases['validation']['common'][support])
            tradeoffs.append({'lambda':lam,'support':int(support),**summary})
    model.selection['mmr_lambda']=best_lambda
    write_json(output/'mmr_tradeoffs.json',tradeoffs)
    if seed==42:
        old_rows=read(ROOT/'experiments/m1'/config['source_run']/'metrics.json')
        for old in old_rows:
            new=next(r for r in rows if all(r[k]==old[k] for k in ('split','cohort','support','model')))
            assert old==new, 'M1 baseline regression'
    memory=psutil.Process().memory_info()
    manifest={'schema':'m4.1','run_id':run_id,'seed':seed,'purpose':config['purpose'],'protocol_version':'v1',
        'source_run':config['source_run'],'source_manifest_sha256':digest(ROOT/'experiments/m1'/config['source_run']/'manifest.json'),
        'input_hashes':source_manifest['input_hashes'],'processed':source_manifest['data_config']['processed'],
        'artifact_path':str(artifact.relative_to(ROOT)),'elapsed_seconds':time.perf_counter()-started,
        'process_peak_bytes':getattr(memory,'peak_wset',None),'memory_scope':'whole sequential pipeline process high-water mark, not isolated model RAM',
        'python':platform.python_version(),'platform':platform.platform(),
        'code_hashes':{str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/'ml').glob('*.py'))},
        'lock_sha256':digest(ROOT/'requirements.lock'),
        'artifact_hashes':{str(p.relative_to(artifact)):digest(p) for p in sorted(artifact.rglob('*')) if p.is_file()},
        'report_hashes':{p.name:digest(p) for p in sorted(output.iterdir()) if p.is_file()}}
    write_json(output/'manifest.json',manifest)
    print(f'M4 seed {seed} completed: {run_id}',flush=True)
    return run_id


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--config',default='configs/m4.json');parser.add_argument('--seed',type=int)
    args=parser.parse_args(); config=read(ROOT/args.config)
    if config['k']!=10 or config['protocol_version']!='v1':raise ValueError('Only v1/K10 supported')
    manifest,users,games,history=load_source(config)
    seeds=[args.seed] if args.seed is not None else config['seeds']
    runs=[run_seed(config,seed,manifest,users,games,history) for seed in seeds]
    batch=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    write_json(ROOT/'experiments/m4'/f'batch-{batch}.json',{'runs':runs,'seeds':seeds})
    write_json(ROOT/'experiments/m4/latest.json',{'runs':runs,'seeds':seeds})


if __name__=='__main__':main()
