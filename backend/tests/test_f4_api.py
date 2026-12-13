"""F4 HTTP/DB tests in an isolated migrated PostgreSQL schema."""
import uuid
from backend.tests.test_api import grant_research_access
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session
from alembic import command
from alembic.config import Config
from backend.app.config import database_url,ROOT
from backend.app.main import create_app
from backend.app.models import Game,ModelVersion
from backend.seed import seed
from backend.seed_final import seed_final
from scripts.prepare_f3 import read
from scripts.f4_database import snapshot,assert_insert_only


@pytest.fixture(scope='module')
def context():
    schema='test_f4_'+uuid.uuid4().hex
    engine=create_engine(database_url())
    with engine.begin() as db:db.execute(text(f'CREATE SCHEMA "{schema}"'))
    url=make_url(database_url()).update_query_dict({'options':f'-csearch_path={schema}'})
    private=create_engine(url)
    pointer=read(ROOT/'output/final/f4/f4-20261024-a/stage.json')
    try:
        config=Config('backend/alembic.ini')
        with private.begin() as db:
            config.attributes['connection']=db;command.upgrade(config,'head')
        with Session(private) as db:
            seed(db)
            before=snapshot(db)
            result=seed_final(db,pointer);db.commit()
            assert result['inserted_games']>0
            after=snapshot(db);assert_insert_only(before,after)
            assert seed_final(db,pointer)['inserted_games']==0;db.commit()
            assert snapshot(db)==after
        yield url,pointer,private
    finally:
        private.dispose()
        with engine.begin() as db:db.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        engine.dispose()


def account(client):
    response=client.post('/api/auth/register',json={'email':uuid.uuid4().hex+'@example.com','password':'f4-test-password-42'})
    assert response.status_code==201
    response=client.post('/api/auth/login',json={'email':response.json()['email'],'password':'f4-test-password-42'})
    assert response.status_code==200
    client.headers['X-CSRF-Token']=response.json()['csrf_token']


def test_f4_end_to_end_contexts_support_and_account_isolation(context):
    url,pointer,_=context
    app=create_app(url,final_pointer=pointer)
    with TestClient(app,headers={'Origin':'http://localhost:5173'}) as client:
        assert client.get('/api/me/recommendations?context=f3').status_code==401
        account(client)
        grant_research_access(client)
        legacy=client.get('/api/me/recommendations').json()
        assert legacy['context']=='legacy' and 'f3' in legacy['available_contexts']
        service=client.app.state.final
        with client.app.state.sessions() as db:
            mapping=dict(db.execute(select(Game.source_id,Game.id)).all())
        ids=[mapping[i] for i in service.model.catalog[:5]]
        for count in (0,1,3,5):
            assert client.put('/api/me/preferences',json={'game_ids':ids[:count],'tag_ids':[]}).status_code==200
            for model in ('default',*service.manifest['methods']):
                response=client.get('/api/me/recommendations',params={'context':'f3','model':model})
                assert response.status_code==200,response.text
                value=response.json()
                assert value['effective_support_count']==count and value['model_version']==service.run_id
                assert value['dataset_version']==service.manifest['dataset_id']
                assert len(value['items'])==10 and not {e['game']['id'] for e in value['items']} & set(ids[:count])
        item=client.get('/api/me/recommendations?context=f3').json()['items'][0]['game']['id']
        assert client.post('/api/me/wishlist',json={'game_id':item}).status_code in (200,201,204)
        assert client.post('/api/me/feedback',json={'game_id':item,'type':'dislike','idempotency_key':str(uuid.uuid4())}).status_code==201
        assert item not in [e['game']['id'] for e in client.get('/api/me/recommendations?context=f3').json()['items']]
        assert item in [g['id'] for g in client.get('/api/me/wishlist').json()['items']]
        assert client.delete('/api/me/hidden/'+str(item)).status_code==204
        assert client.get('/api/me/preferences').json()['game_ids']==sorted(ids)
        assert client.get('/api/me/recommendations?context=bad').status_code==422
        with TestClient(app,headers={'Origin':'http://localhost:5173'}) as other:
            account(other)
            assert other.get('/api/me/preferences').json()['game_ids']==[]
            assert other.get('/api/me/wishlist').json()['items']==[]


def test_bad_pointer_degrades_only_new_context(context):
    url,pointer,_=context
    broken={**pointer,'manifest_sha256':'0'*64}
    with TestClient(create_app(url,final_pointer=broken),headers={'Origin':'http://localhost:5173'}) as client:
        assert client.get('/api/games').status_code==200
        account(client)
        grant_research_access(client)
        assert client.get('/api/me/recommendations').status_code==200
        assert client.get('/api/me/recommendations?context=f3').status_code==503


def test_context_restart_rollback_preserves_rows_and_versions(context):
    url,pointer,engine=context
    with Session(engine) as db:before=snapshot(db)
    versions=[]
    for selected in (False,pointer,False,pointer):
        with TestClient(create_app(url,final_pointer=selected)) as client:
            assert client.get('/api/health').json()['status']=='ok'
            service=client.app.state.final
            versions.append(service.run_id if service else None)
    assert versions==[None,pointer['model_version'],None,pointer['model_version']]
    with Session(engine) as db:assert snapshot(db)==before
