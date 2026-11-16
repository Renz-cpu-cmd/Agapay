import hashlib
import sqlite3
import httpx
from fastapi.testclient import TestClient
from app.forecast_companion import build, read_only_engine


def test_read_only_connections_survive_more_than_five_concurrent_threads(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from sqlalchemy import text
    from sqlalchemy.orm import Session
    path=tmp_path/'concurrent.sqlite3'
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE sample(value INTEGER)')
        db.execute('INSERT INTO sample VALUES(42)')
    engine=read_only_engine(path)
    barrier=Barrier(12)
    def read(_):
        with Session(engine) as db:
            assert db.scalar(text('SELECT value FROM sample'))==42
            barrier.wait(timeout=10)
            # All twelve sessions stay alive until every thread owns a
            # connection; the prior SingletonThreadPool closed some here.
            return db.scalar(text('SELECT value FROM sample'))
    try:
        with ThreadPoolExecutor(max_workers=12) as workers:
            assert list(workers.map(read,range(12)))==[42]*12
        from sqlalchemy.exc import OperationalError
        import pytest
        with engine.connect() as connection:
            with pytest.raises(OperationalError,match='readonly'):
                connection.execute(text('INSERT INTO sample VALUES(99)'))
    finally: engine.dispose()


def setup(tmp_path, handler):
    path = tmp_path / 'database.sqlite3'
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE stations(station_id TEXT, latitude REAL, longitude REAL)')
        db.execute("INSERT INTO stations VALUES ('STATION_001', 15.98, 120.56)")
    upstream = httpx.Client(base_url='http://127.0.0.1:8126', transport=httpx.MockTransport(handler))
    return TestClient(build(database=path, upstream=upstream), base_url='http://127.0.0.1'), path


def test_rain_requires_existing_session_and_research_rejects_resident(tmp_path):
    client, path = setup(tmp_path, lambda r: httpx.Response(200, json={'role': 'resident'}))
    assert client.get('/api/rain-forecasts/STATION_001').status_code == 401
    assert client.get('/api/bench-forecasts/STATION_001', headers={'Authorization': 'Bearer test'}).status_code == 403


def test_expired_upstream_session_cannot_read_rain(tmp_path):
    client, _ = setup(tmp_path, lambda r: httpx.Response(401))
    assert client.get('/api/rain-forecasts/STATION_001', headers={'Authorization': 'Bearer test'}).status_code == 401


def test_proxy_mutation_has_exactly_one_attempt_and_forwards_authorization(tmp_path):
    calls = []
    def handler(request):
        calls.append(request)
        raise httpx.ReadTimeout('ambiguous request')
    client, _ = setup(tmp_path, handler)
    result = client.post('/api/sos', json={'example': True}, headers={'Authorization': 'Bearer test'})
    assert result.status_code == 503 and len(calls) == 1
    assert calls[0].headers['authorization'] == 'Bearer test'
    assert b'example' in calls[0].content


def test_resident_rain_read_returns_only_provider_data_and_never_writes_db(tmp_path):
    class Weather:
        def outlook(self, station, lat, lon):
            assert (station, lat, lon) == ('STATION_001', 15.98, 120.56)
            return {'station_id': station, 'status': 'unavailable', 'windows': []}
    client, path = setup(tmp_path, lambda r: httpx.Response(200, json={'role': 'resident', 'email': 'private@example.test'}))
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    upstream = httpx.Client(base_url='http://127.0.0.1:8126', transport=httpx.MockTransport(lambda r: httpx.Response(200, json={'role': 'resident'})))
    client = TestClient(build(database=path, upstream=upstream, weather=Weather()), base_url='http://127.0.0.1')
    response = client.get('/api/rain-forecasts/STATION_001', headers={'Authorization': 'Bearer test'})
    assert response.status_code == 200 and response.json()['windows'] == []
    assert 'email' not in response.text
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before
    assert response.headers['cache-control'] == 'no-store'
    assert client.get('/api/rain-forecasts/UNKNOWN', headers={'Authorization': 'Bearer test'}).status_code == 404


def test_gateway_does_not_accept_non_loopback_host(tmp_path):
    client, _ = setup(tmp_path, lambda r: httpx.Response(200))
    assert client.get('/ready', headers={'Host': 'other.example'}).status_code == 403


def test_local_depth_view_is_opt_in_and_does_not_expose_private_evaluation(tmp_path):
    result = {'configuration_hash':'a'*64,'publication_eligible':False,'station1_qualified':False,
              'prediction':{'station_id':'STATION_001','status':'available','source':'model'},
              'evaluation':{'private':'do not expose'},'weights':[1,2,3]}
    upstream = httpx.Client(base_url='http://127.0.0.1:8126',transport=httpx.MockTransport(lambda r:httpx.Response(200,json={'role':'resident'})))
    client = TestClient(build(database=tmp_path/'unused.sqlite3',upstream=upstream,inference=lambda _:result,allow_local_view=False),base_url='http://127.0.0.1')
    headers={'Authorization':'Bearer fixture'}
    assert client.get('/api/defense-depth-forecasts/STATION_001',headers=headers).status_code == 403
    client = TestClient(build(database=tmp_path/'unused.sqlite3',upstream=upstream,inference=lambda _:result,allow_local_view=True),base_url='http://127.0.0.1')
    assert client.get('/api/defense-depth-forecasts/STATION_001').status_code == 401
    response=client.get('/api/defense-depth-forecasts/STATION_001',headers=headers)
    assert response.status_code==200
    value=response.json()
    assert value['scope']=='local_defense' and value['source_class']=='physical_bench'
    assert value['publication_eligible'] is False and value['station1_qualified'] is False
    assert 'evaluation' not in value and 'weights' not in value
    assert client.get('/api/bench-forecasts/STATION_001',headers=headers).status_code==403
    assert client.get('/api/defense-depth-forecasts/OTHER',headers=headers).status_code==404


def test_local_depth_view_rejects_scope_promotion(tmp_path):
    upstream=httpx.Client(base_url='http://127.0.0.1:8126',transport=httpx.MockTransport(lambda r:httpx.Response(200,json={'role':'resident'})))
    client=TestClient(build(database=tmp_path/'unused.sqlite3',upstream=upstream,allow_local_view=True,
                          inference=lambda _:{'publication_eligible':True,'station1_qualified':True}),base_url='http://127.0.0.1')
    assert client.get('/api/defense-depth-forecasts/STATION_001',headers={'Authorization':'Bearer fixture'}).status_code==503
