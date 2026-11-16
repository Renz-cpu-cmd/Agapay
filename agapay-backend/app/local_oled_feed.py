"""Local display-only bridge; no ingestion, model approval or operational downlink.

Consumes the SAME authenticated forecast endpoint as Defense v7. Its separate v2
format has point predictions only, explicit local scope and bounded expiry.
"""
from datetime import datetime, timezone
import json
import re
import sqlite3
from contextlib import closing

import httpx
from app.prediction_schemas import PredictionResponse

STATION='STATION_001'
ORIGIN='http://127.0.0.1:8127'
TOPIC='agapay/stations/STATION_001/forecast'
STATUSES={'available','not_trained','unavailable','insufficient_data','stale_data','invalid_data','service_error'}


def require_installed_firmware(database, configuration_hash, now=None):
    now=now or datetime.now(timezone.utc)
    with closing(sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True,timeout=3)) as db:
        row=db.execute('''SELECT t.firmware_version,t.applied_config_hash,t.received_at
            FROM telemetry t JOIN telemetry_provenance p ON p.telemetry_id=t.id
            JOIN station_identities i ON i.station_id=t.station_id
            WHERE t.station_id=? AND t.eligible_for_current=1 AND p.source_class='physical_device'
            AND p.stream='operational' AND i.state='commissioned' AND i.device_id=p.ingress_identity
            AND i.version=t.config_version ORDER BY t.id DESC LIMIT 1''',(STATION,)).fetchone()
    if not row or row[0]!='0.4.1' or row[1]!=configuration_hash:raise ValueError('OLED candidate is not the active commissioned firmware')
    at=datetime.fromisoformat(row[2].replace('Z','+00:00'))
    if at.tzinfo is None:at=at.replace(tzinfo=timezone.utc)
    if not 0<=(now-at).total_seconds()<=30:raise ValueError('A fresh post-update firmware receipt is required')
    return row


def unavailable(configuration_hash, status='service_error', now=None):
    if status not in STATUSES-{'available'}:raise ValueError('Invalid unavailable state')
    if not re.fullmatch('[a-f0-9]{64}',configuration_hash):raise ValueError('Invalid configuration identity')
    now=now or datetime.now(timezone.utc)
    if now.tzinfo is None:raise ValueError('An aware UTC clock is required')
    return dict(v=2,scope='local_defense',station_id=STATION,source_class='physical_bench',
                status=status,advisory_only=True,publication_eligible=False,station1_qualified=False,
                config=configuration_hash,published_at=int(now.timestamp()))


def message(raw, configuration_hash, allowed_models, now=None, maximum_depth_cm=65):
    now=now or datetime.now(timezone.utc)
    if now.tzinfo is None:raise ValueError('An aware UTC clock is required')
    if (raw.get('kind')!='local_depth_forecast' or raw.get('scope')!='local_defense'
        or raw.get('station_id')!=STATION or raw.get('source_class')!='physical_bench'
        or raw.get('publication_eligible') is not False or raw.get('station1_qualified') is not False
        or raw.get('configuration_hash')!=configuration_hash):raise ValueError('Unexpected local forecast scope')
    prediction=PredictionResponse.model_validate(raw['prediction'])
    if prediction.station_id!=STATION or prediction.preview_allowed or prediction.forecast_id or prediction.deployment_version:
        raise ValueError('Local forecast cannot impersonate a preview or a published product')
    result=unavailable(configuration_hash,'unavailable' if prediction.status=='available' else prediction.status,now)
    if prediction.status!='available':return result
    if (prediction.source!='model' or prediction.timestamp_basis!='device_measured'
        or prediction.input_status!='usable' or prediction.model_version not in allowed_models
        or not re.fullmatch('[a-f0-9]{64}',prediction.model_version or '')
        or not prediction.input_last_recorded_at<=prediction.generated_at<=prediction.checked_at<=now
        or (now-prediction.input_last_recorded_at).total_seconds()>120
        or (prediction.valid_until-prediction.generated_at).total_seconds()>60
        or (prediction.valid_until-prediction.input_last_recorded_at).total_seconds()>120):
        raise ValueError('Local input identity or causal time checks failed')
    from datetime import timedelta
    points=[]
    for point in prediction.forecasts:
        if point.target_at!=prediction.input_last_recorded_at+timedelta(minutes=point.horizon_minutes):
            raise ValueError('Horizon target does not follow the actual measured cutoff')
        if not 0<=point.water_depth_cm<=maximum_depth_cm:raise ValueError('Depth exceeds the installation range')
        points.append([point.horizon_minutes,round(point.water_depth_cm,1),int(point.target_at.timestamp())])
    published=int(now.timestamp());until=int(prediction.valid_until.timestamp())
    if until<=published:return unavailable(configuration_hash,'stale_data',now)
    result.update(status='available',generated_at=int(prediction.generated_at.timestamp()),
                  input_at=int(prediction.input_last_recorded_at.timestamp()),valid_until=until,
                  ttl_s=min(60,until-published),model=prediction.model_version,points=points)
    return result


def payload(value):
    data=json.dumps(value,separators=(',',':'),allow_nan=False).encode('utf-8')
    if len(data)>1024:raise ValueError('OLED message size budget exceeded')
    return data


class ForecastReader:
    """Existing rehearsal resident authority; credentials/tokens stay in memory.

    Authentication writes only its own session. GET failures never substitute a
    cached numeric result. Redirects/environment proxies are disabled by caller.
    """
    def __init__(self,client,account):
        if str(client.base_url).rstrip('/')!=ORIGIN:raise ValueError('Credentials must stay on the reviewed loopback origin')
        self.client=client;self.account=account;self.token=None

    def login(self):
        r=self.client.post('/api/auth/login',json={k:self.account[k] for k in ('email','password')}|{'audience':'mobile'})
        r.raise_for_status();self.token=r.json()['access_token']

    def read(self):
        if self.token is None:self.login()
        r=self.client.get('/api/defense-depth-forecasts/'+STATION,headers={'Authorization':'Bearer '+self.token})
        if r.status_code==401:
            self.token=None;self.login()
            r=self.client.get('/api/defense-depth-forecasts/'+STATION,headers={'Authorization':'Bearer '+self.token})
        r.raise_for_status();return r.json()

    def close(self):
        if self.token:
            try:self.client.post('/api/auth/logout',headers={'Authorization':'Bearer '+self.token})
            except httpx.HTTPError:pass
            self.token=None


def publish_once(mqtt_client,value):
    # No subscription calls, retained messages, alerts or arbitrary topic input.
    if not mqtt_client.is_connected():return False
    data=payload(value)
    try:
        result=mqtt_client.publish(TOPIC,data,qos=1,retain=False)
        result.wait_for_publish(timeout=2)
        return result.is_published()
    except RuntimeError:return False
