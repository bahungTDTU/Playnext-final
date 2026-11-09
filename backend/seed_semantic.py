"""Import audited semantic results and optionally enable the seed42 demo."""
import argparse
import json
from backend.app.config import ROOT
from backend.app.db import connect
from backend.app.models import ModelVersion,ExperimentRun
from backend.app.recommender import RecommendationService,sha
from backend.app.semantic_recommender import verified_semantic,SemanticService


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--enable-demo',action='store_true');args=parser.parse_args()
    runs=json.loads((ROOT/'experiments/semantic/latest.json').read_text())['runs']
    engine,factory=connect();demo=None
    try:
        with factory() as db:
            for run in runs:
                folder,meta,_=verified_semantic(run)
                read=lambda name:json.loads((folder/name).read_text(encoding='utf-8'))
                base=ROOT/'experiments/m4'/meta['base_run']
                db.merge(ModelVersion(id=run,artifact_path=meta['artifact_path'],manifest_hash=sha(folder/'manifest.json'),status='ready'))
                db.flush()
                db.merge(ExperimentRun(id=run,model_version=run,seed=meta['seed'],protocol='v1',
                    metrics=read('comparison.json'),cohorts=json.loads((base/'cohorts.json').read_text()),config=read('config.json')))
                if meta['seed']==42:demo=run
            db.commit()
        if args.enable_demo:
            SemanticService(demo,RecommendationService().model.catalog)
            (ROOT/'configs/semantic-serving.json').write_text(json.dumps({'run_id':demo},indent=2)+'\n')
        print(f'Imported {len(runs)} semantic runs; demo enabled={args.enable_demo}')
    finally:engine.dispose()


if __name__=='__main__':main()
