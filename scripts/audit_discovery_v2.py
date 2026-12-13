"""Repeatable on-host HTTP timing and fixed-profile catalog audit."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations
import json
import math
from pathlib import Path
from statistics import median
from time import perf_counter

import httpx
from sqlalchemy import text
from backend.app.db import connect
from backend.app.discovery import catalog_rows, family, rank


def summary(values):
    return {'p50': round(median(values),2), 'p95': sorted(values)[math.ceil(len(values)*.95)-1], 'ms': values}


def describe(items, lookup, taste, familiar):
    genres = [set(x['game']['genres']) for x in items]
    distances = [1-len(a&b)/max(1,len(a|b)) for a,b in combinations(genres,2)]
    good = 0
    for x in items:
        g = lookup[x['game']['id']]
        r = x['reason']
        features = set(g['genres']+g['tags'])
        kind = r['kind']
        if kind=='outside':
            valid=r['bridge'] in features & taste and r['different'] in set(g['genres'])-familiar
        elif kind=='shared':
            valid=bool(r['labels']) and set(r['labels'])<=features & taste
        elif kind=='reviews':
            valid=all((g['store_record'] or {}).get(k)==r[v] for k,v in [('positive_percent','percent'),('review_count','count')])
        elif kind=='historical':
            valid=g['train_popularity']>0
        else:
            valid=bool(r.get('labels')) and set(r['labels'])<=features
        good+=int(valid)
    return dict(n=len(items), repeated_family=len(items)-len({family(lookup[x['game']['id']]) for x in items}),
                genre_distance=round(sum(distances)/len(distances),3) if distances else None,verified=good,
                items=[{'appid':x['game']['source_id'],'title':x['game']['title'],'reason':x['reason']} for x in items])


def main():
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--filtered-timing', action='store_true',
                   help='Also time the fixed QA profile with an active genre filter.')
    a=p.parse_args()
    if a.output.exists(): raise FileExistsError(a.output)
    result={'at':datetime.now(timezone.utc).isoformat(),'base':'http://127.0.0.1:8010','profiles':{}}
    with connect()[1]() as db:
        rows=catalog_rows(db)
        lookup={g['id']:g for g in rows}
        by_app={g['source_id']:g for g in rows}
        portal=by_app['400']['id']
        result.update(migration=db.scalar(text('select version_num from alembic_version')),games=len(rows),
                      review_coverage=sum((g['store_record'] or {}).get('review_count') is not None for g in rows),
                      versions=dict(Counter((g['store_record'] or {}).get('batch','legacy') for g in rows)))
        queries=['shelf=main','shelf=recent','shelf=notable',f'shelf=outside&guest_like={portal}']
        profiles=json.loads(Path('configs/discovery/qa-profiles-v2.json').read_text())
        raw={q:[] for q in queries}
        with httpx.Client(base_url=result['base'],trust_env=False,timeout=30) as client:
            for cycle in range(14):
                for q in queries:
                    start=perf_counter(); response=client.get('/api/discovery?'+q); response.raise_for_status()
                    ms=round((perf_counter()-start)*1000,2)
                    if cycle>=2: raw[q].append(ms)
                    result.setdefault('shelves',{})[q]=response.json()['eligible']
            if a.filtered_timing:
                result['filtered_http']={}
                for profile in profiles:
                    if not profile.get('genre') or profile['tags']:
                        continue
                    params=[('shelf','outside'),('genre',profile['genre']),('limit',10)]
                    params.extend(('guest_like',by_app[i]['id']) for i in profile['ids'])
                    samples=[]
                    for cycle in range(52):
                        start=perf_counter()
                        response=client.get('/api/discovery',params=params)
                        response.raise_for_status()
                        if cycle>=2:
                            samples.append(round((perf_counter()-start)*1000,2))
                    result['filtered_http'][profile['name']]={'query':str(response.request.url.query.decode()),**summary(samples)}
        result['http']={q:summary(v) for q,v in raw.items()}
        result['http_all']=summary([ms for v in raw.values() for ms in v])
        read=[]; ranking=[]
        for _ in range(12):
            start=perf_counter(); sample=catalog_rows(db); read.append(round((perf_counter()-start)*1000,2))
            start=perf_counter(); rank(sample,set(),[],[]); ranking.append(round((perf_counter()-start)*1000,2))
        result.update(catalog_read=summary(read),guest_rank=summary(ranking))
        for p in profiles:
            seeds=[by_app[i] for i in p['ids']]; support={g['id'] for g in seeds}; tags=p['tags']
            taste=set(tags).union(*(set(g['tags']+g['genres']) for g in seeds))
            familiar=set(tags).union(*(set(g['genres']) for g in seeds))
            pair={}
            for shelf in ('main','outside'):
                def feed(hidden):
                    return rank(rows,support,tags,hidden,genre=p.get('genre',''),shelf=shelf,k=10)['items']
                items=feed([])
                pair[shelf]=describe(items,lookup,taste,familiar)
                pair[shelf]['hide_verified']=all(x['game']['id']!=items[0]['game']['id'] for x in feed([items[0]['game']['id']])) if items else None
            pair['overlap']=len({x['appid'] for x in pair['main']['items']}&{x['appid'] for x in pair['outside']['items']})
            result['profiles'][p['name']]=pair
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x',encoding='utf8') as f: json.dump(result,f,indent=2,ensure_ascii=False)
    print(result['games'],result['shelves'],result['http_all']['p95'],result['catalog_read']['p50'],result['guest_rank']['p50'])


if __name__=='__main__': main()
