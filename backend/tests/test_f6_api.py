"""Regression for independent context readiness and safe request diagnostics."""
import json
import logging
import uuid
from backend.tests.test_api import grant_research_access

from fastapi.testclient import TestClient

from backend.app.main import create_app
from backend.tests.test_f4_api import context


def test_registration_confirmation_readiness_and_safe_ranking_log(context, caplog):
    url, pointer, _ = context
    origin = {'Origin': 'http://localhost:5173'}
    with TestClient(create_app(url, final_pointer=False), headers=origin) as client:
        assert client.get('/api/ready').status_code == 200
        readiness = client.get('/api/ready?context=f3')
        assert readiness.status_code == 503 and readiness.json()['database_ready']

    credentials = {'email': uuid.uuid4().hex+'@example.com', 'password': 'private-f6-qa-password'}
    with TestClient(create_app(url, final_pointer=pointer), headers=origin) as client:
        assert client.get('/api/ready?context=f3').status_code == 200
        mismatch = client.post('/api/auth/register', json={**credentials, 'password_confirmation': 'different-password'})
        assert mismatch.status_code == 422 and credentials['password'] not in mismatch.text
        correct = client.post('/api/auth/register', json={**credentials, 'password_confirmation': credentials['password']})
        assert correct.status_code == 201
        login = client.post('/api/auth/login', json=credentials)
        assert login.status_code == 200
        grant_research_access(client)
        with caplog.at_level(logging.INFO, logger='uvicorn.error.playnext.request'):
            ranking = client.get('/api/me/recommendations?context=f3&model=popular')
        assert ranking.status_code == 200
        entry = json.loads(caplog.records[-1].message)
        assert entry['request_id'] == ranking.headers['x-request-id']
        assert entry['dataset_version'] == ranking.json()['dataset_version']
        assert entry['catalog_version'] == ranking.json()['catalog_version']
        assert entry['model_version'] == pointer['model_version']
        assert entry['duration_ms'] >= 0 and entry['route'] == '/api/me/recommendations'
        assert credentials['email'] not in caplog.text and login.json()['csrf_token'] not in caplog.text
