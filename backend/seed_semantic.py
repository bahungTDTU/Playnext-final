"""Import audited semantic results and optionally enable the seed42 demo."""
import argparse
import json
from backend.app.config import ROOT
from backend.app.db import connect
from backend.app.models import ModelVersion,ExperimentRun
from backend.app.recommender import RecommendationService,sha
from backend.app.semantic_recommender import verified_semantic,SemanticService


def import_runs(db, runs):
    demo = None
    for run in runs:
        folder, meta, _ = verified_semantic(run)
        base = ROOT/'experiments/m4'/meta['base_run']
        db.merge(ModelVersion(id=run, artifact_path=meta['artifact_path'],
                              manifest_hash=sha(folder/'manifest.json'), status='ready'))
        db.flush()
        db.merge(ExperimentRun(
            id=run, model_version=run, seed=meta['seed'], protocol='v1',
            metrics=json.loads((folder/'comparison.json').read_text(encoding='utf-8')),
            cohorts=json.loads((base/'cohorts.json').read_text(encoding='utf-8')),
            config=json.loads((folder/'config.json').read_text(encoding='utf-8')),
        ))
        if meta['seed'] == 42:
            demo = run
    db.commit()
    return demo


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--enable-demo',action='store_true');args=parser.parse_args()
    runs=json.loads((ROOT/'experiments/semantic/latest.json').read_text())['runs']
    engine,factory=connect()
    try:
        with factory() as db:
            demo = import_runs(db, runs)
        if args.enable_demo:
            SemanticService(demo,RecommendationService().model.catalog)
            (ROOT/'configs/semantic-serving.json').write_text(json.dumps({'run_id':demo},indent=2)+'\n')
        print(f'Imported {len(runs)} semantic runs; demo enabled={args.enable_demo}')
    finally:engine.dispose()


if __name__=='__main__':main()
