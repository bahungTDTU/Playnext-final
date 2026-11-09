"""Read-only staged adapter parity; not API/DB/activation acceptance."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import argparse
import json
from pathlib import Path
import time
from collections import Counter
import numpy as np
from backend.app.final_recommender import FinalRecommendationService, METHODS
from backend.app.recommender import RecommendationService
from scripts.f1_common import ROOT,sha,now
from scripts.prepare_f3 import read,write_new,checked
from scripts.verify_f3 import verify


def verify_stage(stage):
    start=time.perf_counter()
    descriptor=read(stage/'stage.json')
    if descriptor['status']!='staged_not_active' or descriptor['activation'] is not False:
        raise ValueError('Unexpected stage status')
    service=FinalRecommendationService(ROOT/descriptor['bundle'],descriptor['manifest_sha256'])
    parent=ROOT/service.manifest['source_run']
    if sha(parent/'acceptance.json')!=service.manifest['source_acceptance_sha256']:
        raise ValueError('F3 acceptance changed')
    parent_audit=verify(parent)
    counts=Counter()
    for line in (parent/'seed42/evaluation/predictions.jsonl').open(encoding='utf-8'):
        row=json.loads(line)
        result=service.recommend(row['support'],[],method=row['model'])
        if [i['source_id'] for i in result['items']]!=row['ranking'] or result['fallback_reason']!=row['fallback']:
            raise ValueError('Serving/offline ranking or fallback mismatch')
        for item in result['items']:
            components=item['explanation'].get('score_components')
            if components:
                contribution=components.get('content',components.get('semantic',0))+components['collaborative']
                if not np.isclose(contribution,components['base_relevance'],atol=1e-12):
                    raise ValueError('Explanation contribution mismatch')
        counts[row['model']]+=1
    popular=service.recommend([],[],method='popular')['items']
    expected=[e['source_id'] for e in popular]
    for method in METHODS:
        if [e['source_id'] for e in service.recommend([],[],method=method)['items']]!=expected:
            raise ValueError('Zero-support fallback mismatch')
        if service.recommend([],service.model.catalog,method=method)['items']:
            raise ValueError('Hidden catalog leaked')
    old=RecommendationService()
    legacy=set(old.model.catalog); new=set(service.model.catalog)
    return {'status':'passed_staging_only','checked_at_utc':now(),'stage_id':descriptor['context_id'],
            'manifest_sha256':descriptor['manifest_sha256'],'parent_accepted_files':parent_audit['accepted_files'],
            'predictions_replayed':sum(counts.values()),'per_model':dict(counts),'catalog_items':len(new),
            'legacy_artifact_catalog_overlap':len(new&legacy),'new_vs_legacy_artifact':len(new-legacy),
            'legacy_artifact_outside_new':len(legacy-new),'seconds':time.perf_counter()-start,
            'training_interactions_loaded':service.model.interactions is not None,
            'bundle_bytes':sum(p.stat().st_size for p in service.folder.rglob('*') if p.is_file()),
            'limits':['Adapter parity, not HTTP/API/database or browser acceptance.',
                      'Legacy comparison uses verified M1 artifact catalog, not current database contents.',
                      'Fixed seed42 demonstration; default policy retained, no selection using test metrics.',
                      'No active pointer changed; DB registry/catalog/atomic activation/rollback/E2E still required.']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stage',type=Path,required=True)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    stage=(ROOT/a.stage).resolve()
    result=verify_stage(stage)
    if a.output:
        output=(ROOT/a.output).resolve()
        if output.is_relative_to(stage):
            raise ValueError('Verification output must stay outside immutable stage')
        output.parent.mkdir(parents=True,exist_ok=True)
        write_new(output,result)
    print(json.dumps(result,indent=2))
