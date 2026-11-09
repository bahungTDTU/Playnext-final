"""Real PostgreSQL security checks, using a disposable F4 schema."""
import uuid
from datetime import timedelta
from fastapi.testclient import TestClient
from sqlalchemy import event
from backend.tests.test_f4_api import context
from backend.app.main import create_app,token_hash
from backend.app.models import LoginSession,now
from backend.app.login_throttle import LoginThrottle

ORIGIN='http://localhost:5173'


def register(client):
    data={'email':uuid.uuid4().hex+'@example.com','password':'f5-test-password-42'}
    assert client.post('/api/auth/register',json=data).status_code==201
    return data


def login(client,data):
    response=client.post('/api/auth/login',json=data)
    assert response.status_code==200
    client.headers['X-CSRF-Token']=response.json()['csrf_token']
    return response


def test_throttle_before_sql_retry_after_and_recovery(context):
    url,pointer,_=context;clock=[100.0]
    with TestClient(create_app(url,final_pointer=pointer),headers={'Origin':ORIGIN}) as client:
        client.app.state.login_throttle=LoginThrottle(clock=lambda:clock[0])
        data=register(client)
        for _ in range(5):assert client.post('/api/auth/login',json={**data,'password':'incorrect-password'}).status_code==401
        statements=[]
        def count(*args):statements.append(1)
        event.listen(client.app.state.engine,'before_cursor_execute',count)
        try:r=client.post('/api/auth/login',json=data,headers={'X-Forwarded-For':'198.51.100.99'})
        finally:event.remove(client.app.state.engine,'before_cursor_execute',count)
        assert r.status_code==429 and r.headers['Retry-After']=='60' and not statements
        assert r.headers['Cache-Control']=='no-store'
        assert data['email'] not in r.text and data['password'] not in r.text
        clock[0]=159.9
        assert client.post('/api/auth/login',json=data).headers['Retry-After']=='1'
        clock[0]=160
        assert login(client,data).status_code==200


def test_csrf_origin_admin_revoked_expired_session(context):
    url,pointer,_=context
    with TestClient(create_app(url,final_pointer=pointer),headers={'Origin':ORIGIN}) as client:
        assert client.get('/api/admin/experiments').status_code==401
        data=register(client);r=login(client,data)
        assert 'httponly' in r.headers['set-cookie'].lower() and 'samesite=lax' in r.headers['set-cookie'].lower()
        assert client.get('/api/admin/experiments').status_code==403
        csrf=client.headers.pop('X-CSRF-Token');payload={'game_ids':[],'tag_ids':[]}
        assert client.put('/api/me/preferences',json=payload).status_code==403
        client.headers['X-CSRF-Token']='wrong'
        assert client.put('/api/me/preferences',json=payload).status_code==403
        client.headers['X-CSRF-Token']=csrf
        assert client.put('/api/me/preferences',json=payload,headers={'Origin':'https://untrusted.example'}).status_code==403
        r=client.options('/api/me/preferences',headers={'Origin':'https://untrusted.example','Access-Control-Request-Method':'PUT'})
        assert 'access-control-allow-origin' not in r.headers
        token=client.cookies.get('game_session')
        assert client.post('/api/auth/logout').status_code==204
        client.cookies.set('game_session',token)
        assert client.get('/api/auth/me').status_code==401
        client.cookies.clear();login(client,data)
        with client.app.state.sessions() as db:
            session=db.get(LoginSession,token_hash(client.cookies.get('game_session')))
            session.expires_at=now()-timedelta(seconds=1);db.commit()
        assert client.get('/api/auth/me').status_code==401


def test_secure_cookie_configuration(context,monkeypatch):
    url,pointer,_=context;monkeypatch.setenv('COOKIE_SECURE','true')
    with TestClient(create_app(url,final_pointer=pointer),headers={'Origin':ORIGIN}) as client:
        assert 'secure' in login(client,register(client)).headers['set-cookie'].lower()
