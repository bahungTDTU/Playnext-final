"""Transactional, insert-only catalog extension; existing app state stays intact."""
from sqlalchemy import select
from backend.app.models import Game, Tag, ModelVersion, ExperimentRun
from backend.app.final_recommender import FinalRecommendationService
from backend.app.config import ROOT
from scripts.prepare_f3 import read


def seed_final(db, descriptor):
    service = FinalRecommendationService(ROOT/descriptor['bundle'], descriptor['manifest_sha256'])
    games = {g.source_id: g for g in db.scalars(select(Game))}
    tags = {t.name: t for t in db.scalars(select(Tag))}
    inserted = 0
    for record in service.games:
        if record['source_id'] in games:
            continue
        game = Game(source_id=record['source_id'], title=record['title'], genres=record['genres'],
                    train_popularity=int(service.model.popularity[service.model.index[record['source_id']]]))
        attached = []
        for name in sorted(set(record['tags'])):
            if name not in tags:
                tags[name] = Tag(name=name)
                db.add(tags[name])
            attached.append(tags[name])
        game.tags = attached
        db.add(game)
        games[game.source_id] = game
        inserted += 1
    registered = db.get(ModelVersion, service.run_id)
    if registered and registered.manifest_hash != descriptor['manifest_sha256']:
        raise ValueError('Existing F4 version has a different manifest')
    if not registered:
        db.add(ModelVersion(id=service.run_id, artifact_path=descriptor['bundle'],
                            manifest_hash=descriptor['manifest_sha256'], status='ready'))
    db.flush()
    service.bind_catalog({source: game.id for source, game in games.items()})
    if not db.get(ExperimentRun, service.run_id):
        rows = read(ROOT/service.manifest['source_run']/'seed42/evaluation/metrics.json')
        db.add(ExperimentRun(id=service.run_id, model_version=service.run_id, seed=42, protocol='v1',
               metrics=[{**row,'support':row['support_size']} for row in rows],
               cohorts={'dataset_id':service.manifest['dataset_id'],'catalog_items':len(service.model.catalog)},
               config={'context_id':service.manifest['context_id'],'dataset_id':service.manifest['dataset_id'],
                       'purpose':'F3 historical development evaluation; not untouched final test'}))
    db.flush()
    return {'inserted_games':inserted, 'catalog_items':len(service.model.catalog), 'model_version':service.run_id}
