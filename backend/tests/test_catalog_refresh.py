from datetime import datetime,timedelta,timezone

from sqlalchemy import select
import pytest

from backend.app.discovery import family
from backend.app.models import Game
from backend.tests.test_api import app,client,login
from scripts.import_discovery import SCOPE,publish


def test_observations_preserve_identity_relations_and_later_fields(client):
    login(client)
    games=client.get('/api/games?page_size=3').json()['items']
    game,hidden=games[:2]
    identifier=game['id']
    assert client.put('/api/me/preferences',json={'game_ids':[identifier],'tag_ids':[]}).is_success
    assert client.post('/api/me/wishlist',json={'game_id':identifier}).is_success
    import uuid
    assert client.post('/api/me/feedback',json={'game_id':hidden['id'],'type':'dislike','idempotency_key':str(uuid.uuid4())}).is_success
    stamp=datetime.now(timezone.utc)-timedelta(days=5)
    def row(days,**fields):
        return {'source_id':game['source_id'],'type':'game','url':'https://store.steampowered.com/app/'+game['source_id']+'/',
                'observed_at':(stamp+timedelta(days=days)).isoformat(),**fields}
    def batch(name,record):return {'schema':2,'version':name,'records':[record]}
    first=batch('qa-first',row(2,genres=['Strategy'],released='2000-01-01',review_count=50,positive_percent=90,review_scope=SCOPE))
    later=batch('qa-later',row(3,genres=[],tags=[],released=None,review_count=150,positive_percent=95,review_scope=SCOPE))
    stale=batch('qa-stale',row(1,review_count=20,positive_percent=50,review_scope=SCOPE))
    for manifest in (first,later,stale):
        with client.app.state.sessions.begin() as db: publish(db,manifest)
    def detail():return client.get('/api/games/'+str(identifier)).json()
    assert detail()['genres']==['Strategy'] and detail()['store']['released']=='2000-01-01'
    assert detail()['store']['review_count']==150
    with client.app.state.sessions.begin() as db:
        assert publish(db,later)['unchanged']==1
        assert publish(db,first,True)['updated']==1
    assert detail()['genres']==game['genres'] and detail()['store']['review_count']==150
    assert detail()['id']==identifier and detail()['source_id']==game['source_id']
    prefs=client.get('/api/me/preferences').json()
    assert identifier in prefs['game_ids'] and hidden['id'] in prefs['hidden_ids']
    assert identifier in [g['id'] for g in client.get('/api/me/wishlist').json()['items']]
    with client.app.state.sessions.begin() as db:
        publish(db,stale,True);publish(db,later,True)
    assert detail()['store'] is None


def test_preview_invalid_skipped_and_no_side_effects(client):
    g=client.get('/api/games?page_size=1').json()['items'][0]
    r={'source_id':g['source_id'],'title':'Changed','type':'game','observed_at':'2026-01-01T00:00:00Z',
       'url':'https://store.steampowered.com/app/'+g['source_id']+'/'}
    manifest={'schema':2,'version':'qa-preview','records':[r,dict(r,source_id='991',type='demo'),dict(r,source_id='992')]}
    with client.app.state.sessions.begin() as db:
        preview=publish(db,manifest,preview=True,details=True)
        assert [x['action'] for x in preview['rows']]==['updated','excluded','invalid']
        with pytest.raises(ValueError,match='Invalid batch rows'):publish(db,manifest)
    assert client.get('/api/games/'+str(g['id'])).json()['title']==g['title']


@pytest.mark.parametrize('name',['Saga II','Saga VII','Saga® 4','Saga™—Aftermath','Saga – Finale'])
def test_series_key(name):
    assert family({'title':name,'store_record':None})=='saga'


def test_cache_keeps_only_catalog_and_invalidates_on_committed_change(client):
    from sqlalchemy import event
    statements=[]
    def trace(connection,cursor,statement,parameters,context,executemany):
        statements.append(statement)
    event.listen(client.app.state.engine,'before_cursor_execute',trace)
    try:
        client.app.state.catalog_snapshot.version=None
        first=client.get('/api/discovery').json()
        assert sum('array_agg(' in s for s in statements)==1
        statements.clear()
        second=client.get('/api/discovery').json()
        assert second==first and not any('array_agg(' in s for s in statements)
        game=first['items'][0]['game']
        hidden=client.get('/api/discovery',params={'guest_hide':game['id']}).json()
        assert all(x['game']['id']!=game['id'] for x in hidden['items'])
        assert client.get('/api/discovery').json()==first
        record={'source_id':game['source_id'],'type':'game','title':game['title'],
                'observed_at':datetime.now(timezone.utc).isoformat(),'url':f"https://store.steampowered.com/app/{game['source_id']}/"}
        manifest={'schema':2,'version':'qa-invalidate','records':[record]}
        with client.app.state.sessions.begin() as db:publish(db,manifest)
        statements.clear()
        third=client.get('/api/discovery').json()
        assert third['catalog_version']>first['catalog_version'] and sum('array_agg(' in s for s in statements)==1
        with client.app.state.sessions.begin() as db:publish(db,manifest,True)
    finally:
        event.remove(client.app.state.engine,'before_cursor_execute',trace)
