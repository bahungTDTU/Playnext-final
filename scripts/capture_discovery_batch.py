"""Capture Steam StoreBrowse observations into a reproducible, resumable manifest."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import time

import httpx
from sqlalchemy import select
from backend.app.db import connect
from backend.app.models import Game

API='https://api.steampowered.com/'
ITEMS='IStoreBrowseService/GetItems/v1/'
SCOPE='steam-store-all-time-all-languages-filtered'
CONTEXT={'language':'english','country_code':'US'}
FIELDS={'include_release':True,'include_reviews':True,'include_assets':True,'include_basic_info':True,
        'include_extra_details':True,'include_tag_count':20}
GENRES={1:'Action',2:'Strategy',3:'RPG',4:'Casual',9:'Racing',18:'Sports',23:'Indie',25:'Adventure',
        28:'Simulation',29:'Massively Multiplayer',37:'Free to Play',70:'Early Access'}
EDITORIAL={
    '5575420':('Khai thác băng rồi xây băng chuyền để cả đội dập tắt một ngôi sao.','Mine ice and build conveyor belts together to extinguish a star.'),
    '400':('Đặt hai cổng nối các bề mặt để đưa bản thân và đồ vật qua phòng thử nghiệm.','Connect two surfaces with portals to move yourself and objects through test chambers.'),
    '239030':('Đối chiếu giấy tờ với quy định biên giới thay đổi từng ngày trước khi đóng dấu.','Cross-check documents against changing border rules before stamping each passport.'),
    '247080':('Di chuyển và tấn công theo nhịp nhạc trong hầm ngục.','Move and attack to the beat as you explore a dungeon.')}


def save(path,value):
    temp=path.with_suffix('.partial')
    temp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    temp.replace(path)


def request(client,route,params):
    response=client.get(API+route,params=params)
    if response.status_code==429:
        raise RuntimeError('Steam rate limit. Resume after Retry-After: '+response.headers.get('Retry-After','60 seconds'))
    response.raise_for_status()
    return response.json()['response']


def call(client,route,payload):
    return request(client,route,{'input_json':json.dumps(payload,separators=(',',':'))})


def cached(path,fetch):
    if not path.exists():
        save(path,fetch())
        time.sleep(.6)
    return json.loads(path.read_text(encoding='utf8'))


def normalize(g,names,observed):
    if g.get('success')!=1 or not g.get('visible') or g.get('item_type')!=0 or g.get('type')!=0:
        return None
    stamp=g.get('release',{}).get('steam_release_date')
    if not stamp or g['release'].get('is_coming_soon') or stamp>datetime.fromisoformat(observed).timestamp():
        return None
    appid=str(g['appid'])
    if g.get('id')!=int(appid): raise ValueError('Store App ID mismatch')
    date=datetime.fromtimestamp(stamp,timezone.utc).date().isoformat()
    data=g.get('extra_details',{}).get('links_and_info',{})
    reviews=g.get('reviews',{}).get('summary_filtered',{})
    count,pct=reviews.get('review_count'),reviews.get('percent_positive')
    if not count or pct is None: count=pct=None
    header=g.get('assets',{}).get('header','')
    franchises=g.get('basic_info',{}).get('franchises',[])
    return dict(source_id=appid,type='game',title=g['name'],released=date,
        genres=[GENRES[i] for i in data.get('genreids',[]) if i in GENRES],
        tags=[names[i] for i in g.get('tagids',[]) if i in names],
        review_count=count,positive_percent=pct,review_scope=SCOPE if count else None,
        franchise=franchises[0]['name'] if franchises else None,
        header=header if re.fullmatch(r'(?:[0-9a-f]{40}/)?header\.jpg',header) else None,
        observed_at=observed,url=f'https://store.steampowered.com/app/{appid}/',source_api=API+ITEMS)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('staging',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--version',required=True);p.add_argument('--new',type=int,default=50)
    p.add_argument('--existing',type=int,default=100);p.add_argument('--ids',nargs='+',type=int)
    a=p.parse_args()
    if a.output.exists(): raise FileExistsError(a.output)
    a.staging.mkdir(parents=True,exist_ok=True)
    signature={'version':a.version,'new':a.new,'existing':a.existing,'ids':a.ids}
    if cached(a.staging/'request.json',lambda:signature)!=signature:
        raise ValueError('Staging belongs to another request; use its original parameters or a new directory')
    with httpx.Client(timeout=30) as client, connect()[1]() as db:
        catalog=list(db.execute(select(Game.source_id,Game.train_popularity).where(Game.listed).order_by(Game.train_popularity.desc(),Game.id)))
        known={i for i,_ in catalog}; today=datetime.now(timezone.utc)
        def plan():
            if a.ids:return {'ids':list(dict.fromkeys(map(str,a.ids))),'known':list(sorted(known))}
            recent=[]
            for tag in [701,699,492,None]:  # Sports, Racing, Indie, all games
                filters={'released_only':True,'type_filters':{'include_games':True},
                         'release_date_filter':{'release_date_type':1,'start_date':int((today-timedelta(days=88)).timestamp()),'end_date':int(today.timestamp())}}
                if tag:filters['tagids_must_match']=[{'tagids':[tag]}]
                query=call(client,'IStoreQueryService/Query/v1/',{'context':CONTEXT,'query':{'count':60,'filters':filters}})
                recent.append([str(x['appid']) for x in query['ids'] if x.get('appid')])
                time.sleep(.6)
            import itertools
            ids=list(dict.fromkeys([*EDITORIAL,*[i for i,_ in catalog[:a.existing+20]],*[i for group in itertools.zip_longest(*recent) for i in group if i]]))
            return {'ids':ids,'known':sorted(known)}
        targets=cached(a.staging/'plan.json',plan)
        ids=targets['ids']; known=set(targets['known'])
        names={x['tagid']:x['name'] for x in cached(a.staging/'tags.json',lambda:request(client,'IStoreService/GetTagList/v1/',{'language':'english'})['tags'])}
        records=[]; skipped=[]; got_new=got_old=0
        for start in range(0,len(ids),20):
            group=ids[start:start+20]
            def collect():
                res=call(client,ITEMS,{'context':CONTEXT,'ids':[{'appid':int(i)} for i in group],'data_request':FIELDS})
                return {'observed':datetime.now(timezone.utc).isoformat(),'items':res['store_items']}
            data=cached(a.staging/f'items-{start}.json',collect)
            indexed={str(g.get('appid',g.get('id'))):g for g in data['items']}
            for i in group:
                g=normalize(indexed.get(i,{}),names,data['observed'])
                if not g: skipped.append([i,'unavailable or not a released base game']);continue
                is_new=i not in known
                if not a.ids:
                    if is_new:
                        if got_new>=a.new or g['released']<(today-timedelta(days=89)).date().isoformat() or not g['genres']:continue
                    elif i not in EDITORIAL and (got_old>=a.existing or not g['review_count']):continue
                if i in EDITORIAL:
                    vi,en=EDITORIAL[i]
                    g['mechanic']={'vi':vi,'en':en,'url':g['url'],'reviewed_at':'2026-12-12'}
                records.append(g)
                got_new+=int(is_new);got_old+=int(not is_new and bool(g['review_count']) and i!='5575420')
            if not a.ids and got_new>=a.new and got_old>=a.existing:break
        a.output.parent.mkdir(parents=True,exist_ok=True)
        save(a.output,{'schema':2,'version':a.version,'records':records})
        save(a.staging/'capture.json',{'selected':len(records),'attempted_ids':start+len(group),'rejected':skipped,'new':got_new,'historical_reviews':got_old})
        print(len(records),got_new,got_old,len(skipped))


if __name__=='__main__':main()
