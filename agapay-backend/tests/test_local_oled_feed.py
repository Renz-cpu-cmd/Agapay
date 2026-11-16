from copy import deepcopy
from datetime import datetime,timedelta,timezone
import json

import httpx
import pytest
from app.local_oled_feed import ForecastReader,ORIGIN,message,payload,publish_once,unavailable

NOW=datetime(2026,11,16,2,tzinfo=timezone.utc)
CONFIG='a'*64
MODELS={'b'*64}

def fixture():
    at=NOW-timedelta(seconds=2)
    return dict(kind='local_depth_forecast',scope='local_defense',station_id='STATION_001',source_class='physical_bench',
                publication_eligible=False,station1_qualified=False,configuration_hash=CONFIG,
                prediction=dict(schema_version='1.0',station_id='STATION_001',status='available',source='model',
                  advisory_only=True,reason='Synthetic unit fixture, not real measurements',checked_at=NOW.isoformat(),
                  generated_at=NOW.isoformat(),valid_until=(NOW+timedelta(seconds=60)).isoformat(),
                  model_version='b'*64,input_status='usable',input_window_start=(at-timedelta(minutes=35)).isoformat(),
                  input_last_recorded_at=at.isoformat(),sample_count=1050,valid_sample_count=1050,
                  timestamp_basis='device_measured',preview_allowed=False,
                  forecasts=[dict(horizon_minutes=h,target_at=(at+timedelta(minutes=h)).isoformat(),water_depth_cm=1.2)
                             for h in [30,60,90]]))

def test_points_have_actual_targets_no_invented_intervals_and_bounded_ttl():
    result=message(fixture(),CONFIG,MODELS,NOW)
    assert result['v']==2 and result['scope']=='local_defense'
    assert result['publication_eligible'] is result['station1_qualified'] is False
    assert result['ttl_s']==60
    assert all(len(p)==3 and p[2]==result['input_at']+p[0]*60 for p in result['points'])
    assert 'lower' not in json.dumps(result) and 'upper' not in json.dumps(result)
    assert len(payload(result))<=1024

@pytest.mark.parametrize('fault',['station','scope','source_class','qualified','published','hash','model','future',
                                  'stale','target','range','preview','deployment','basis','ttl'])
def test_bad_scope_source_and_timing_never_reach_oled_as_numbers(fault):
    raw=fixture();p=raw['prediction']
    if fault=='station':raw['station_id']='OTHER'
    elif fault=='scope':raw['scope']='operational'
    elif fault=='source_class':raw['source_class']='synthetic'
    elif fault=='qualified':raw['station1_qualified']=True
    elif fault=='published':raw['publication_eligible']=True
    elif fault=='hash':raw['configuration_hash']='c'*64
    elif fault=='model':p['model_version']='c'*64
    elif fault=='future':p['generated_at']=(NOW+timedelta(seconds=1)).isoformat()
    elif fault=='stale':p['input_last_recorded_at']=(NOW-timedelta(seconds=121)).isoformat()
    elif fault=='target':p['forecasts'][0]['target_at']=(NOW+timedelta(minutes=33)).isoformat()
    elif fault=='range':p['forecasts'][0]['water_depth_cm']=66
    elif fault=='preview':p['preview_allowed']=True
    elif fault=='deployment':p['deployment_version']=1
    elif fault=='basis':p['timestamp_basis']='synthetic'
    elif fault=='ttl':p['valid_until']=(NOW+timedelta(seconds=61)).isoformat()
    with pytest.raises(ValueError):message(raw,CONFIG,MODELS,NOW)

@pytest.mark.parametrize('status',['invalid_data','stale_data','insufficient_data','not_trained','service_error'])
def test_withheld_status_has_no_numeric_payload(status):
    raw=fixture();p=raw['prediction']
    p.update(status=status,source='none',generated_at=None,valid_until=None,
             forecasts=[dict(horizon_minutes=h,water_depth_cm=None,target_at=None) for h in [30,60,90]])
    result=message(raw,CONFIG,MODELS,NOW)
    assert result['status']==status and 'points' not in result and 'model' not in result

def test_transport_is_one_nonretained_display_topic_and_no_subscription():
    class Receipt:
        def wait_for_publish(self,timeout):assert timeout==2
        def is_published(self):return True
    class Client:
        connected=True
        calls=[]
        def is_connected(self):return self.connected
        def publish(self,*args,**kwargs):self.calls.append((args,kwargs));return Receipt()
    client=Client();value=message(fixture(),CONFIG,MODELS,NOW)
    assert publish_once(client,value)
    assert len(client.calls)==1
    args,options=client.calls[0]
    assert args[0]=='agapay/stations/STATION_001/forecast' and options==dict(qos=1,retain=False)
    client.connected=False
    assert publish_once(client,value) is False and len(client.calls)==1

def test_reader_uses_existing_authority_and_does_not_cache_numbers_after_failure():
    calls=[];fail=False
    def handle(request):
        calls.append((request.method,request.url.path))
        if request.url.path.endswith('/login'):return httpx.Response(200,json={'access_token':'unit-token'})
        if request.url.path.endswith('/logout'):return httpx.Response(204)
        return httpx.Response(503) if fail else httpx.Response(200,json=fixture())
    with httpx.Client(base_url=ORIGIN,transport=httpx.MockTransport(handle)) as client:
        reader=ForecastReader(client,{'email':'unit@example.test','password':'unit-only'})
        assert reader.read()['prediction']['status']=='available'
        fail=True
        with pytest.raises(httpx.HTTPStatusError):reader.read()
        reader.close()
    assert all(path in ['/api/auth/login','/api/auth/logout','/api/defense-depth-forecasts/STATION_001'] for _,path in calls)

def test_old_or_stale_firmware_cannot_activate_the_publisher(tmp_path):
    import sqlite3
    from app.local_oled_feed import require_installed_firmware
    path=tmp_path/'device.sqlite3'
    with sqlite3.connect(path) as db:
        db.executescript('''CREATE TABLE telemetry(id,station_id,firmware_version,applied_config_hash,received_at,eligible_for_current,config_version);
            CREATE TABLE telemetry_provenance(telemetry_id,source_class,stream,ingress_identity);
            CREATE TABLE station_identities(station_id,state,device_id,version);''')
        db.execute('INSERT INTO telemetry VALUES(1,?,?,?,?,1,1)',('STATION_001','0.4.0',CONFIG,NOW.isoformat()))
        db.execute("INSERT INTO telemetry_provenance VALUES(1,'physical_device','operational','UNIT')")
        db.execute("INSERT INTO station_identities VALUES('STATION_001','commissioned','UNIT',1)")
    with pytest.raises(ValueError):require_installed_firmware(path,CONFIG,NOW)
    with sqlite3.connect(path) as db:db.execute("UPDATE telemetry SET firmware_version='0.4.1'")
    assert require_installed_firmware(path,CONFIG,NOW)[0]=='0.4.1'
    with pytest.raises(ValueError):require_installed_firmware(path,CONFIG,NOW+timedelta(seconds=31))
