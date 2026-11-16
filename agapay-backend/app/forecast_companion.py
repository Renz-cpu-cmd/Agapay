"""Loopback defense gateway: same authoritative API, read-only forecast additions.

Never starts MQTT, migrates a database, approves a model or sends a notification.
Existing endpoints are forwarded once, with no redirect or retry of mutations.
"""
import json
import os
import sqlite3
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response, JSONResponse
from starlette.concurrency import run_in_threadpool
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.ml.water_depth import JsonDepthPredictor, digest, validate_bundle
from app.services.ml_predictor import predict_bench_research
from app.services.rain_forecast import RainForecastClient

ROOT = Path('C:/Users/Asus/AGAPAY-Defense/station1-20261115')
UPSTREAM = 'http://127.0.0.1:8126'
READ_HEADERS = {'authorization', 'content-type', 'accept', 'x-agapay-require-staff', 'origin', 'user-agent',
                'x-agapay-client-ip', 'x-agapay-client-time', 'x-agapay-client-signature', 'x-request-id'}


def read_only_engine(database):
    # sqlite:// would otherwise select SingletonThreadPool. Its bounded thread
    # map can close another request's active file connection under concurrency.
    return create_engine('sqlite://', poolclass=NullPool,
                         creator=lambda: sqlite3.connect(database.as_uri() + '?mode=ro', uri=True, check_same_thread=False))


def build(database=None, candidate=None, upstream=None, weather=None, allow_local_view=None, inference=None):
    database = Path(database or ROOT / 'runtime/database.sqlite3').resolve()
    candidate = Path(candidate or ROOT / 'private/local-forecast-research-20261115/long-horizon-evaluation/candidate.json')
    api = upstream or httpx.Client(base_url=UPSTREAM, timeout=20, follow_redirects=False, trust_env=False)
    rain = weather or RainForecastClient()
    local_view = (os.environ.get('AGAPAY_DEFENSE_DEPTH_VIEW_ENABLED') == 'true') if allow_local_view is None else allow_local_view
    app = FastAPI(title='AGAPAY defense forecast gateway', docs_url=None, redoc_url=None, openapi_url=None)
    engine = read_only_engine(database)

    @app.middleware('http')
    async def loopback(request, call_next):
        if request.url.hostname not in ('127.0.0.1', 'localhost'):
            return JSONResponse({'detail': 'Loopback gateway only'}, status_code=403)
        response = await call_next(request)
        response.headers['Cache-Control'] = 'no-store'
        return response

    def verified_user(request, staff=False):
        token = request.headers.get('authorization', '')
        if not token.startswith('Bearer ') or len(token) > 300:
            raise HTTPException(401, 'Sign in required')
        try:
            response = api.get('/api/auth/me', headers={'Authorization': token, 'X-Agapay-Require-Staff': '1' if staff else '0'})
        except httpx.HTTPError:
            raise HTTPException(503, 'Authoritative API unavailable') from None
        if response.status_code != 200:
            raise HTTPException(response.status_code if response.status_code in (401, 403) else 503, 'Session verification unavailable')
        user = response.json()
        if staff and user.get('role') not in ('admin', 'officer'):
            raise HTTPException(403, 'Staff research workspace only')
        return user

    def station(db, station_id):
        from sqlalchemy import text
        row = db.execute(text('SELECT latitude,longitude FROM stations WHERE station_id=:station'), {'station': station_id}).first()
        if not row:
            raise HTTPException(404, 'Unknown station')
        return row

    @app.get('/api/rain-forecasts/{station_id}')
    def rain_outlook(station_id: str, request: Request):
        verified_user(request)
        with Session(engine) as db:
            row = station(db, station_id)
        return rain.outlook(station_id, row[0], row[1])

    def read_bench(station_id):
        if station_id != 'STATION_001':
            raise HTTPException(404, 'No local research candidate')
        if not candidate.is_file() or candidate.stat().st_size > 4 * 1024 * 1024:
            raise HTTPException(503, 'Candidate size invalid')
        bundle = json.loads(candidate.read_text())
        card, evaluation = validate_bundle(bundle)
        if card.station_id != station_id or card.source_class != 'physical_bench':
            raise HTTPException(503, 'Candidate source mismatch')
        from app.device_config import current_configuration
        with Session(engine) as db:
            station(db, station_id)
            configuration = current_configuration(db, station_id)
            if not configuration or configuration.validation_status != 'prototype' or configuration.config_hash != card.configuration_hash:
                raise HTTPException(409, 'Research configuration changed')
            prediction = predict_bench_research(db, station_id, JsonDepthPredictor(bundle, digest(bundle)))
            method = 'depth_rate'
            if prediction.status == 'insufficient_data':
                fallback = candidate.with_name('depth-only-candidate.json')
                if fallback.is_file() and fallback.stat().st_size <= 1024 * 1024:
                    from app.ml.current_depth import predict_current_depth
                    current_bundle = json.loads(fallback.read_text(encoding='utf-8'))
                    prediction = predict_current_depth(db, station_id, current_bundle)
                    evaluation = current_bundle['evaluation']
                    method = 'current_depth'
        return dict(kind='experimental_bench_depth_forecast', prediction=prediction.model_dump(mode='json'),
                    evaluation=evaluation, training_cutoff=card.training_cutoff.isoformat(),
                    configuration_hash=card.configuration_hash,
                    publication_eligible=False, station1_qualified=False,
                    input_method=method, input_history_minutes=35 if method == 'depth_rate' else 0,
                    feature_history_minutes=30 if method == 'depth_rate' else 0,
                    notice='Experimental bench forecast. Not validated for floods or resident decisions.')

    read_forecast = inference or read_bench

    @app.get('/api/bench-forecasts/{station_id}')
    def bench_outlook(station_id: str, request: Request):
        verified_user(request, staff=True)
        return read_forecast(station_id)

    @app.get('/api/defense-depth-forecasts/{station_id}')
    def local_depth_outlook(station_id: str, request: Request):
        verified_user(request)
        if not local_view:
            raise HTTPException(403, 'Local depth view is disabled')
        if station_id != 'STATION_001':
            raise HTTPException(404, 'No local depth model for this station')
        result = read_forecast(station_id)
        # Deliberately not an operational published forecast. Expose no model
        # weights, training rows or private evaluation to the resident account.
        if result.get('publication_eligible') is not False or result.get('station1_qualified') is not False:
            raise HTTPException(503, 'Local model scope mismatch')
        return dict(schema_version='1.0', kind='local_depth_forecast', scope='local_defense',
                    station_id=station_id, source_class='physical_bench',
                    configuration_hash=result['configuration_hash'],
                    input_method=result.get('input_method', 'depth_rate'),
                    publication_eligible=False, station1_qualified=False,
                    prediction=result['prediction'])

    @app.api_route('/{path:path}', methods=['GET', 'POST', 'PATCH', 'PUT', 'DELETE', 'OPTIONS'])
    async def forward(path: str, request: Request):
        if path not in ('health', 'ready') and not path.startswith('api/'):
            raise HTTPException(404, 'Not found')
        body = bytearray()
        async for chunk in request.stream():
            body.extend(chunk)
            if len(body) > 4 * 1024 * 1024:
                raise HTTPException(413, 'Request too large')
        headers = {k: v for k, v in request.headers.items() if k.lower() in READ_HEADERS}
        try:
            # Exactly one upstream attempt. No retry after an ambiguous mutation.
            response = await run_in_threadpool(api.request, request.method, '/' + path, params=list(request.query_params.multi_items()), content=bytes(body), headers=headers)
        except httpx.HTTPError:
            return JSONResponse({'detail': 'Authoritative API unavailable; verify current state before retrying changes.'}, status_code=503)
        return Response(content=response.content, status_code=response.status_code,
                        headers={k: v for k, v in response.headers.items() if k.lower() in ('content-type', 'retry-after', 'www-authenticate')})

    return app
