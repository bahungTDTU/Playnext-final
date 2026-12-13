"""Course endpoints in an isolated migrated schema, never public user records."""
import copy
import json
import uuid
from backend.tests.test_api import grant_research_access
import pytest
from sqlalchemy import select
from backend.tests.test_api import app, client, login
from backend.app.models import User
from backend.app.config import ROOT
from backend.app.course_service import CourseService


def test_course_access_control_and_real_metrics(client):
    assert client.get('/api/admin/course-study').status_code==401
    credentials,_=login(client)
    assert client.get('/api/admin/course-study').status_code==403
    with client.app.state.sessions() as db:
        user=db.scalar(select(User).where(User.email==credentials['email']));user.role='admin';db.commit()
    if not client.app.state.course:
        pytest.skip('Enable a verified course run before exercising real course API')
    response=client.get('/api/admin/course-study')
    assert response.status_code==200
    assert response.headers['Cache-Control']=='no-store'
    data=response.json()
    assert data['seeds']==[42,43,44]
    assert len(data['seed_results'])==3
    assert all(len(row['intervals'])==42 for row in data['seed_results'])
    assert all(sum(c['size'] for c in row['clustering']['clusters'])==row['eda']['train_items'] for row in data['seed_results'])
    assert 'user_id' not in json.dumps(data)
    assert 'password' not in json.dumps(data).lower()
    service=client.app.state.course;client.app.state.course=None
    assert client.get('/api/admin/course-study').status_code==503
    assert client.get('/api/me/recommendations?model=association').status_code==503
    client.app.state.course=service


def test_association_online_uses_saved_rules_and_exclusions(client):
    login(client)
    grant_research_access(client)
    service=client.app.state.course
    if not service:pytest.skip('Enable an audited course run')
    cold=client.get('/api/me/recommendations?model=association').json()
    assert cold['method']=='popular' and cold['fallback_reason']=='no_known_support'
    assert 'association' in cold['available_models']
    rule=sorted(service.model.rules,key=lambda r:-r['weight'])[0]
    from backend.app.models import Game
    with client.app.state.sessions() as db:
        games=list(db.scalars(select(Game).where(Game.source_id.in_(rule['antecedent']))))
        ids=[g.id for g in games]
        target=db.scalar(select(Game).where(Game.source_id==rule['consequent'])).id
    assert client.put('/api/me/preferences',json={'game_ids':ids,'tag_ids':[]}).status_code==200
    response=client.get('/api/me/recommendations?model=association').json()
    expected,_=service.model.recommend('association',rule['antecedent'],10)
    assert [row['game']['source_id'] for row in response['items']]==[item for item,_ in expected]
    for row in response['items']:
        if row['explanation']['type']=='association':
            evidence=row['explanation']['rule']
            assert set(evidence['antecedent'])<=set(rule['antecedent'])
            assert row['score']==evidence['weight'] and row['explanation']['score_is_probability'] is False
    assert client.post('/api/me/feedback',json={'game_id':target,'type':'dislike','idempotency_key':str(uuid.uuid4())}).status_code==201
    hidden=client.get('/api/me/recommendations?model=association').json()
    assert target not in {row['game']['id'] for row in hidden['items']}
    assert not set(ids)&{row['game']['id'] for row in hidden['items']}


def test_course_serving_rejects_invalid_acceptance_pointer(client):
    if not (ROOT/'configs/course-serving.json').exists():pytest.skip('No course pointer')
    pointer=json.loads((ROOT/'configs/course-serving.json').read_text(encoding='utf-8'))
    invalid=copy.deepcopy(pointer);invalid['manifest_sha256']='0'*64
    with pytest.raises(ValueError,match='mismatch'):
        CourseService(invalid,client.app.state.recommender.model)
    invalid=copy.deepcopy(pointer);invalid['run_id']='../m1'
    with pytest.raises(ValueError,match='pointer'):
        CourseService(invalid,client.app.state.recommender.model)
