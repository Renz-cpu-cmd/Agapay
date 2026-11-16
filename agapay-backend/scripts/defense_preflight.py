"""Read-only identity/fence/freshness checks; never starts a subscriber."""
import argparse,hashlib,json,sqlite3,subprocess,urllib.request
from pathlib import Path
import psutil

DEFAULT_ROOT=Path('C:/Users/Asus/AGAPAY-Defense/station1-20261115')
def check(home):
    home=home.resolve()
    if home!=DEFAULT_ROOT.resolve():raise ValueError('Unexpected defense root')
    manifest=json.loads((home/'private/source-manifest.json').read_text())
    assert all(hashlib.sha256((home/'backend'/name).read_bytes()).hexdigest()==value for name,value in manifest.items())
    listeners=psutil.net_connections(kind='tcp');services=[];live=False;gateway=None
    for port,kind in [(8126,'api'),(3036,'web')]:
        matching=[c for c in listeners if c.status=='LISTEN' and c.laddr.port==port]
        if len(matching)!=1 or matching[0].laddr.ip!='127.0.0.1':raise ValueError(f'{kind} listener missing or not isolated')
        process=psutil.Process(matching[0].pid);env=process.environ();assert Path(process.cwd()).samefile(home/('backend' if kind=='api' else 'web'))
        if kind=='api':
            assert env['AGAPAY_DATABASE_URL']=='sqlite:///'+(home/'runtime/database.sqlite3').as_posix()
            live=env['AGAPAY_MQTT_ENABLED']=='true'
            assert env['AGAPAY_NOTIFICATION_PROVIDER']=='disabled' and env['AGAPAY_IDENTITY_MAIL_PROVIDER']=='disabled'
            if live:
                release=json.loads((home/'private/live-release.json').read_text())
                assert release.get('approval_reference') and release.get('quiescent_capture_verified') is True
        else:
            assert env['AGAPAY_WEB_ORIGIN']=='http://127.0.0.1:3036'
            assert env['AGAPAY_API_URL'] in ('http://127.0.0.1:8126','http://127.0.0.1:8127')
            if env['AGAPAY_API_URL'].endswith(':8127'):
                target=home/'forecast-gateway-20261115'
                proof=json.loads((target/'source-manifest.json').read_text())
                assert all(hashlib.sha256((target/name).read_bytes()).hexdigest()==value for name,value in proof.items())
                current=[c for c in listeners if c.status=='LISTEN' and c.laddr.port==8127]
                assert len(current)==1 and current[0].laddr.ip=='127.0.0.1'
                worker=psutil.Process(current[0].pid)
                assert Path(worker.cwd()).samefile(target) and 'app.forecast_companion:build' in worker.cmdline()
                assert worker.environ()['AGAPAY_MQTT_ENABLED']=='false'
                assert worker.environ()['AGAPAY_DATABASE_URL'].endswith('?mode=ro&uri=true')
                gateway={'pid':worker.pid,'port':8127,'pinned_files':len(proof),'source_database_read_only':True}
        services.append({'kind':kind,'pid':process.pid,'port':port})
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open('http://127.0.0.1:8126/ready',timeout=10) as response:ready=json.load(response)
    assert ready['status']=='ready' and ready['schema']=='0010_station_tracking'
    with sqlite3.connect((home/'runtime/database.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        station=db.execute("SELECT sensor_height_cm,threshold_advisory_cm,threshold_warning_cm,threshold_evacuate_cm FROM stations WHERE station_id='STATION_001'").fetchone()
        assert station==(65,15,25,35)
        assert db.execute('SELECT state FROM delivery_generations ORDER BY generation DESC LIMIT 1').fetchone()[0]=='RECOVERING'
        timestamp=db.execute('SELECT max(recorded_at) FROM telemetry').fetchone()[0]
        prerequisites={t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ['verified_areas','alert_authorities','authority_grants','sos_drill_policies']}
    owners=[c for c in listeners if c.status=='LISTEN' and c.laddr.port==8100 and c.laddr.ip=='127.0.0.1']
    if live:assert not owners,'Bench and defense must not both own MQTT'
    else:
        assert len(owners)==1
        bench=psutil.Process(owners[0].pid);bench_env=bench.environ()
        assert bench_env['AGAPAY_MQTT_ENABLED']=='true'
        assert bench_env['AGAPAY_DATABASE_URL']=='sqlite:///C:/Users/Asus/AGAPAY-Bench/bench-20261113/backend/bench.sqlite3'
    return {'passed':True,'services':services,'pinned_files':len(manifest),'historical_copy':not live,'last_recorded_at':timestamp,
        'bench_is_mqtt_owner':not live,'defense_ingestion_enabled':live,'delivery_fenced':True,'prerequisites':prerequisites,'forecast_gateway':gateway,
        'notice':'Verify observation freshness and physical acceptance separately; transport readiness alone is insufficient.'}
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,default=DEFAULT_ROOT);args=parser.parse_args()
    print(json.dumps(check(args.root),indent=2))
