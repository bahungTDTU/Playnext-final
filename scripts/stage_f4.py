"""Build a minimal, inactive seed42 serving bundle from accepted F3; no DB/pointers."""
import argparse
import json
from pathlib import Path
import re
import shutil
from scripts.f1_common import ROOT, sha, now
from scripts.prepare_f3 import read, write_new, checked
from scripts.verify_f3 import verify


def stage(run, stage_id):
    if not re.fullmatch(r'f4-[a-z0-9-]{3,80}', stage_id):
        raise ValueError('Invalid stage ID')
    audit = verify(run)
    plan = read(run / 'plan.json')
    source = run / 'seed42/train'
    output = ROOT / 'output/final/f4' / stage_id
    output.mkdir(parents=True, exist_ok=False)
    bundle = output / 'bundle'
    bundle.mkdir()
    names = ['model/advanced.json', 'model/bpr.npz', 'model/base/model.json', 'model/base/features.npz',
             'model/base/cf.npz', 'model/base/arrays.npz', 'embeddings.npy', 'rules.json', 'selection.json']
    for name in names:
        target = bundle / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, target)
    dataset = ROOT / plan['source']['dataset']
    manifest = read(checked(ROOT, plan['source']['dataset']+'/manifest.json', plan['pins'][plan['source']['dataset']+'/manifest.json']))
    metadata = read(checked(dataset, 'games.json', manifest['files']['games.json']))
    games = {g['source_id']: g for g in metadata}
    catalog = read(source / 'model/base/model.json')['catalog']
    write_new(bundle / 'catalog.json', [{k: games[i][k] for k in ('source_id', 'title', 'tags', 'genres')} for i in catalog])
    from backend.app.final_recommender import METHODS
    code = ['backend/app/final_recommender.py', 'backend/app/recommender.py', 'backend/app/advanced_recommender.py',
            'backend/app/semantic_recommender.py', 'backend/app/course_service.py',
            'ml/models.py', 'ml/advanced.py', 'ml/semantic.py', 'ml/course_models.py']
    m = {'schema': 'f4-serving.1', 'created_at_utc': now(), 'context_id': stage_id,
         'model_version': audit['run_id']+'-seed42', 'seed': 42, 'seed_policy': 'Fixed demonstration seed42, not selected by quality',
         'dataset_id': plan['source']['dataset_id'], 'protocol_version': plan['protocol_version'],
         'source_run': run.relative_to(ROOT).as_posix(), 'source_acceptance_sha256': sha(run/'acceptance.json'),
         'source_global_lock_sha256': sha(run/'all-seeds-lock.json'),
         'catalog_items': len(catalog), 'catalog_sha256': sha(bundle/'catalog.json'), 'methods': list(METHODS),
         'default_policy': 'Preserve product policy: known support -> Content, declared tags -> tag profile, otherwise Popular; not chosen on test',
         'files': {p.relative_to(bundle).as_posix(): sha(p) for p in sorted(bundle.rglob('*')) if p.is_file()},
         'code_pins': {name: sha(ROOT/name) for name in code}}
    write_new(bundle / 'manifest.json', m)
    descriptor = {'status': 'staged_not_active', 'bundle': bundle.relative_to(ROOT).as_posix(),
                  'manifest_sha256': sha(bundle/'manifest.json'), 'model_version': m['model_version'],
                  'context_id': stage_id, 'database_import': 'NOT RUN', 'activation': False,
                  'excluded': ['historical user IDs', 'support/query cases', 'predictions', 'train interaction matrix', 'encoder runtime files']}
    write_new(output / 'stage.json', descriptor)
    print(json.dumps(descriptor, indent=2))
    return output


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run', type=Path, default=Path('output/final/f3/f3-20261023-b'))
    p.add_argument('--stage-id', required=True)
    a = p.parse_args()
    stage((ROOT/a.run).resolve(), a.stage_id)
