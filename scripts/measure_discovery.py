"""Compare descriptive top-K catalog metrics for a fixed guest and Portal profile."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

import httpx
from sqlalchemy import func, select
from backend.app.db import connect
from backend.app.discovery import catalog_rows
from backend.app.models import Event
from scripts.import_discovery import publish


def distance(left, right):
    union = left | right
    return 1 - len(left & right) / len(union) if union else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--base',default='http://127.0.0.1:8010')
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    baseline = json.loads(args.baseline.read_text(encoding='utf8'))
    manifest = json.loads(Path('configs/discovery/steam-20261212.json').read_text(encoding='utf8'))
    batch = {r['source_id'] for r in manifest['records']}
    with connect()[1]() as db:
        games = catalog_rows(db)
        lookup = {g['source_id']:g for g in games}
        portal = lookup['400']
        events = db.scalar(select(func.count()).select_from(Event).where(Event.game_id.in_([lookup[i]['id'] for i in batch])))
        def summarize(ids, profile):
            genres = [set(lookup[i]['genres']) for i in ids]
            pairs = list(combinations(genres,2))
            features = [set(lookup[i]['tags'] + lookup[i]['genres']) for i in ids]
            taste = set(portal['tags']+portal['genres'])
            return dict(ids=ids, count=len(ids), unique_genres=len(set().union(*genres)),
                        genre_distance=round(sum(distance(a,b) for a,b in pairs)/len(pairs),4) if pairs else None,
                        feature_similarity=round(sum(1-distance(f,taste) for f in features)/len(ids),4) if profile and ids else None,
                        new_games=len(batch.intersection(ids)))
        releases = [g['store_record']['released'] for g in games if (g['store_record'] or {}).get('released')]
        report = dict(catalog=len(lookup), genres=dict(sorted(Counter(v for g in games for v in g['genres']).items())),
                      missing_genres=sum(not g['genres'] for g in games),missing_tags=sum(not g['tags'] for g in games),
                      latest_release=max(releases),missing_release=len(games)-len(releases),
                      missing_ratings=sum((g['store_record'] or {}).get('positive_percent') is None for g in games),
                      batch_events=events, baseline={},product={})
        with httpx.Client(base_url=args.base,timeout=20) as client:
            def get(path,**params):
                response = client.get(path,params=params)
                response.raise_for_status()
                return response.json()
            for name,ids in baseline['samples'].items():
                report['baseline'][name]=summarize(ids,name=='portal')
            for name,params in [('guest',{}),('portal',{'guest_like':portal['id']}),
                                ('portal_outside',{'guest_like':portal['id'],'shelf':'outside'})]:
                feed = get('/api/discovery',**params)
                report['product'][name] = dict(eligible=feed['eligible'],
                    **summarize([x['game']['source_id'] for x in feed['items'][:10]],name!='guest'))
            report['source_to_ui']=[]
            for entry in get('/api/discovery',sort='newest')['items']:
                game = entry['game']
                if game['source_id'] in batch:
                    detail = get('/api/games/'+str(game['id']))
                    report['source_to_ui'].append(dict(appid=game['source_id'],title=game['title'],
                        release=detail['store']['released'],added=detail['store']['added_at'],source=detail['store']['url']))
            assert {g['appid'] for g in report['source_to_ui']} == batch
        report['idempotent_replay'] = publish(db,manifest)
        report['withdraw_rehearsal'] = publish(db,manifest,True)
        db.flush()
        remaining = {g['source_id'] for g in catalog_rows(db)}
        assert remaining == lookup.keys() - batch
        report['withdraw_rehearsal']['catalog'] = len(remaining)
        db.rollback()
        assert {g['source_id'] for g in catalog_rows(db)} == lookup.keys()
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


if __name__ == '__main__':
    main()
