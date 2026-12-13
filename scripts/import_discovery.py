"""Preview, publish, replay or withdraw a Steam observation batch atomically."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from sqlalchemy import select, text
from backend.app.db import connect
from backend.app.models import DiscoveryBatch, Game, Tag, now

SCOPE = 'steam-store-all-time-all-languages-filtered'
FIELDS = ('title','released','genres','tags','franchise','header','mechanic','reviews')


def source_url(url, appid):
    u=urlsplit(url)
    return u.scheme=='https' and u.netloc=='store.steampowered.com' and u.path.split('/')[:3]==['','app',appid]


def validate(r,legacy=False):
    appid=r['source_id']
    if not isinstance(appid,str) or not re.fullmatch(r'[1-9][0-9]{0,9}',appid) or not source_url(r['url'],appid):
        raise ValueError('Invalid Steam App ID or source URL')
    if r.get('type')!='game': raise ValueError('Only released base games are accepted')
    ts=datetime.fromisoformat(r['observed_at'])
    if ts.utcoffset() is None or ts>now(): raise ValueError('Invalid observation time')
    if r.get('released') and date.fromisoformat(r['released'])>ts.date(): raise ValueError('Future release')
    for k in ('genres','tags'):
        a=r.get(k)
        if a is not None and (not isinstance(a,list) or any(not isinstance(v,str) or not 0<len(v.strip())<=100 for v in a)):
            raise ValueError('Invalid '+k)
    if r.get('title') is not None and (not isinstance(r['title'],str) or not 0<len(r['title'].strip())<=500):raise ValueError('Invalid title')
    n,p=r.get('review_count'),r.get('positive_percent')
    if (n is None)!=(p is None) or n is not None and (type(n)!=int or n<=0 or type(p)!=int or not 0<=p<=100 or not legacy and r.get('review_scope')!=SCOPE):
        raise ValueError('Incomplete or incompatible review evidence')
    if r.get('franchise') and not isinstance(r['franchise'],str): raise ValueError('Invalid franchise')
    if r.get('header') and not re.fullmatch(r'(?:[0-9a-f]{40}/)?header\.jpg',r['header']): raise ValueError('Invalid header')
    m=r.get('mechanic')
    if m and (not all(isinstance(m.get(k),str) and m[k].strip() for k in ('vi','en','url','reviewed_at')) or not source_url(m['url'],appid) or date.fromisoformat(m['reviewed_at'])>ts.date()):
        raise ValueError('Missing bilingual mechanic or dated Steam source')


def values(r):
    fields={k:r[k] for k in FIELDS if k!='reviews' and k in r and r[k] not in (None,[], '')}
    if r.get('review_count') is not None:
        fields['reviews']={k:r[k] for k in ('review_count','positive_percent')}
    return fields


def snapshot(game):
    return {'listed':game.listed,'record':game.store_record,'title':game.title,'genres':game.genres,'tags':sorted(t.name for t in game.tags)}


def resolve(base,layers):
    state=deepcopy(base)
    if not layers:return state
    record=dict(state.get('record') or {})
    stamps={}
    if record.get('observed_at'):
        stamps={k:datetime.fromisoformat(record['observed_at']) for k in values(record)}
    provenance={k:{'observed_at':record['observed_at'],'url':record.get('url'),'batch':record.get('batch')} for k in stamps}
    provenance.update(record.get('provenance',{}))
    for version,r in sorted(layers,key=lambda row:(datetime.fromisoformat(row[1]['observed_at']),row[0])):
        ts=datetime.fromisoformat(r['observed_at'])
        accepted=False
        for field,value in values(r).items():
            if field in stamps and ts<stamps[field]:continue
            stamps[field]=ts
            provenance[field]={'observed_at':r['observed_at'],'url':r['url'],'batch':version}
            if r.get('source_api'):provenance[field]['api']=r['source_api']
            if field=='reviews':
                record.update(value,review_scope=SCOPE)
            elif field in ('title','genres','tags'):
                state[field]=sorted(set(value) | (set(r.get('genres') or []) if version=='steam-20261212' else set())) if field=='tags' else value
                record[field]=state[field]
            else:record[field]=value
            accepted=True
        if accepted:
            record.update(type='game',origin='store',source_id=r['source_id'],batch=version,url=r['url'])
            observed=record.get('observed_at')
            if not observed or ts>=datetime.fromisoformat(observed):record['observed_at']=r['observed_at']
    if provenance:record['provenance']=provenance
    if base.get('added_at'):record['added_at']=base['added_at']
    state.update(listed=True,record=record)
    return state


def display(state):
    record=state.get('record') or {}
    return {**values(record),**{k:state[k] for k in ('title','genres','tags','listed')}}


def publish(db,manifest,withdraw=False,*,preview=False,details=False):
    version,records=manifest['version'],manifest['records']
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,80}',version) or not isinstance(records,list) or not records:raise ValueError('Invalid batch')
    digest=hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()
    db.execute(text('select pg_advisory_xact_lock(71360122)'))
    batch=db.get(DiscoveryBatch,version)
    if batch and batch.digest!=digest:raise ValueError('Published batch differs from manifest')
    if withdraw and not batch:raise ValueError('Unknown batch')
    legacy=manifest.get('schema',1)==1
    if manifest.get('schema',1) not in (1,2):raise ValueError('Unknown manifest schema')
    if legacy and version!='steam-20261212' and not batch:raise ValueError('Use schema 2 and declare review_scope')
    ids=[r['source_id'] for r in records if isinstance(r,dict) and isinstance(r.get('source_id'),str)
         and re.fullmatch(r'[1-9][0-9]{0,9}',r['source_id'])]
    occurrences=Counter(ids)
    existing={g.source_id:g for g in db.scalars(select(Game).where(Game.source_id.in_(ids)))}
    layers=defaultdict(list)
    selected=set(ids)
    for other in db.scalars(select(DiscoveryBatch).where(DiscoveryBatch.active,DiscoveryBatch.version!=version)):
        for r in other.records:
            if r['source_id'] in selected:layers[r['source_id']].append((other.version,r))
    counts=dict(inserted=0,updated=0,unchanged=0,withdrawn=0,activated=0,excluded=0,invalid=0)
    rows=[]; pending=[]; valid=[]
    for index,r in enumerate(records,1):
        i=r.get('source_id') if isinstance(r,dict) else None
        if not isinstance(i,str) or occurrences[i]!=1:
            rows.append({'row':index,'source_id':i,'action':'invalid','reason':'Missing, invalid or duplicate Steam App ID'})
            counts['invalid']+=1
            continue
        game=existing.get(i); row={'source_id':i,'title':r.get('title'),'missing':[k for k in ('released','genres','tags','review_count') if not r.get(k)]}
        row.update(observed_at=r.get('observed_at'),url=r.get('url'),review_scope=r.get('review_scope'))
        rows.append(row)
        if r.get('type') and r['type']!='game':
            row.update(action='excluded',reason='Not a base game');counts['excluded']+=1;continue
        try:
            validate(r,legacy)
            if not game and (not r.get('title') or not (r.get('genres') or r.get('tags'))):
                raise ValueError('New game needs a title and genre or tag evidence')
            if not values(r):raise ValueError('No observed fields')
        except (ValueError,TypeError,KeyError,AttributeError) as exc:
            row.update(action='invalid',reason=str(exc));counts['invalid']+=1;continue
        valid.append(r)
        if batch and batch.active!=withdraw:
            row.update(action='unchanged',changes={});counts['unchanged']+=1;continue
        before=snapshot(game) if game else {'listed':False,'record':None,'title':r['title'],'genres':[],'tags':[]}
        base=game.discovery_base if game and game.discovery_base else deepcopy(before)
        if not game:base['added_at']=now().isoformat()
        active=layers[i]+([] if withdraw else [(version,r)])
        after=resolve(base,active)
        left,right=display(before),display(after)
        changes={k:{'before':left.get(k),'after':right.get(k)} for k in sorted(left.keys()|right.keys()) if left.get(k)!=right.get(k)}
        action='inserted' if not game else 'withdrawn' if before['listed'] and not after['listed'] else 'activated' if not before['listed'] and after['listed'] else 'updated' if changes or before['record']!=after['record'] else 'unchanged'
        row.update(action=action,changes=changes,game_id=game.id if game else None)
        source=(after['record'] or {}).get('provenance',{})
        prior_source=(before['record'] or {}).get('provenance',{})
        row['evidence_updates']={k:{'before':prior_source.get(k),'after':source.get(k)} for k in
                                 prior_source.keys()|source.keys() if prior_source.get(k)!=source.get(k)}
        row['superseded']=[k for k in values(r) if k in source and source[k]['batch']!=version] if not withdraw else []
        counts[action]+=1;pending.append((game,i,base,after))
    if counts['invalid'] and not preview:raise ValueError('Invalid batch rows: '+json.dumps([r for r in rows if r['action']=='invalid'],ensure_ascii=False))
    if not preview and (not batch or batch.active==withdraw):
        if not batch:db.add(DiscoveryBatch(version=version,digest=digest,active=True,records=valid))
        else:batch.active=not withdraw
        tags={t.name:t for t in db.scalars(select(Tag))}
        for game,i,base,state in pending:
            if not game:game=Game(source_id=i);db.add(game)
            game.discovery_base=base
            game.listed,game.store_record,game.title,game.genres=state['listed'],state['record'],state['title'],state['genres']
            names=state['tags']
            for name in names:
                if name not in tags:tags[name]=Tag(name=name)
            game.tags=[tags[n] for n in names]
        db.flush()
    return {**counts,**({'version':version,'rows':rows} if details else {})}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path)
    p.add_argument('--withdraw',action='store_true');p.add_argument('--preview',action='store_true')
    p.add_argument('--report',type=Path);a=p.parse_args()
    if a.report and a.report.exists():raise FileExistsError(a.report)
    with connect()[1].begin() as db:
        result=publish(db,json.loads(a.manifest.read_text(encoding='utf8')),a.withdraw,preview=a.preview,details=True)
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True)
        with a.report.open('x',encoding='utf8') as f:json.dump(result,f,indent=2,ensure_ascii=False)
    print(json.dumps(result if a.preview and not a.report else {k:v for k,v in result.items() if k!='rows'},ensure_ascii=False))
    if result['invalid']:raise SystemExit(2)


if __name__=='__main__':main()
