import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from database import Base, get_db
from main import app

@pytest.fixture
def client():
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    def session():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db] = session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    engine.dispose()

def test_crud(client):
    response = client.post('/api/items', json={'name': ' First '})
    assert response.status_code == 201
    item = response.json()
    assert item['name'] == 'First'
    item_id = item['id']
    assert client.get('/api/items').json() == [item]
    assert client.get(f'/api/items/{item_id}').json() == item
    assert client.put(f'/api/items/{item_id}', json={'name': 'Updated'}).json()['name'] == 'Updated'
    assert client.delete(f'/api/items/{item_id}').status_code == 204
    assert client.get(f'/api/items/{item_id}').status_code == 404
    assert client.get('/api/items').json() == []

@pytest.mark.parametrize('name', ['', '   ', 'x' * 201])
def test_validation(client, name):
    assert client.post('/api/items', json={'name': name}).status_code == 422

def test_pagination_and_health(client):
    assert client.get('/api/items?limit=101').status_code == 422
    assert client.get('/api/items?offset=-1').status_code == 422
    assert client.get('/api/health').status_code == 200
    assert client.get('/api/ready').status_code == 200
