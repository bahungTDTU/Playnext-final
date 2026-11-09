"""Import audited real M4 metrics. Optional demo uses fixed seed42, not best test seed."""
import argparse
import json
from sqlalchemy import select
from backend.app.config import ROOT
from backend.app.db import connect
from backend.app.models import ModelVersion,ExperimentRun
from backend.app.recommender import RecommendationService,sha
from backend.app.advanced_recommender import verified_run,AdvancedService


def import_runs(db,runs):
    for run in runs:
        folder,manifest,_=verified_run(run)
        db.merge(ModelVersion(id=run,artifact_path=manifest['artifact_path'],manifest_hash=sha(folder/'manifest.json'),status='ready'))
        db.flush()
        read=lambda name:json.loads((folder/name).read_text(encoding='utf-8'))
        db.merge(ExperimentRun(id=run,model_version=run,seed=manifest['seed'],protocol='v1',
            metrics=read('metrics.json'),cohorts=read('cohorts.json'),config=read('config.json')))
    db.commit()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--enable-demo',action='store_true');args=parser.parse_args()
    runs=json.loads((ROOT/'experiments/m4/latest.json').read_text())['runs']
    engine,factory=connect()
    try:
        with factory() as db:import_runs(db,runs)
        if args.enable_demo:
            run=next(r for r in runs if json.loads((ROOT/'experiments/m4'/r/'manifest.json').read_text())['seed']==42)
            AdvancedService(run,RecommendationService().model.catalog)
            (ROOT/'configs/m4-serving.json').write_text(json.dumps({'run_id':run,'purpose':'optional audited demo; M1 default unchanged'},indent=2)+'\n')
        print(f'Imported {len(runs)} audited M4 runs; demo enabled={args.enable_demo}')
    finally:engine.dispose()


if __name__=='__main__':main()
