"""Isolated, pinned defense runtime. Never stops or retargets the live bench.

Prepare once, then use start/status. MQTT is disabled until approved. A live
handover requires a separately reviewed command and explicit owner approval.
"""
import argparse,base64,hashlib,json,os,secrets,shutil,socket,sqlite3,subprocess,sys,time
from contextlib import contextmanager
from pathlib import Path

WORKSPACE=Path(__file__).resolve().parents[2]
DEFAULT_ROOT=Path('C:/Users/Asus/AGAPAY-Defense/station1-20261115')
OS_KEYS={'SYSTEMROOT','WINDIR','SYSTEMDRIVE','COMSPEC','PATH','PATHEXT','TEMP','TMP','APPDATA','LOCALAPPDATA','USERPROFILE','HOMEDRIVE','HOMEPATH','USERNAME','USERDOMAIN','COMPUTERNAME','OS','PROCESSOR_ARCHITECTURE','NUMBER_OF_PROCESSORS','PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMDATA','ALLUSERSPROFILE'}
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,value):Path(path).write_text(json.dumps(value,indent=2),encoding='utf-8')
def child_env(home):
    env={k:v for k,v in os.environ.items() if k.upper() in OS_KEYS}
    env.update(json.loads((home/'private/environment.json').read_text()))
    env.update(PYTHONPATH=str(home/'backend'),PYTHONNOUSERSITE='1',PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    return env
def validate(home):
    home=home.resolve()
    if home!=DEFAULT_ROOT.resolve():raise ValueError('This reviewed launcher accepts only its named defense directory')
    if any(p.lower() in ('onedrive','packages','localcache') for p in home.parts):raise ValueError('Defense runtime must be outside synchronized/package storage')
    return home
def prepare(home):
    home=validate(home)
    if home.exists():raise ValueError('Never overwrite an existing defense root')
    source=WORKSPACE/'agapay-backend';evidence=WORKSPACE/'data/defense-integration-20261115'
    for name in ['bench-checkpoint.sqlite3','rain-checkpoint.sqlite3']:
        with sqlite3.connect((evidence/name).as_uri()+'?mode=ro',uri=True) as db:
            if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('Source checkpoint integrity failed')
    home.mkdir(parents=True)
    if os.name=='nt':
        subprocess.run(['icacls',str(home),'/inheritance:r','/grant:r',os.environ['USERNAME']+':(OI)(CI)F','*S-1-5-18:(OI)(CI)F'],check=True,stdout=subprocess.DEVNULL)
    for name in ['backend','private','logs','mobile','web']:(home/name).mkdir()
    manifest={}
    for p in (source/'app').rglob('*'):
        if p.suffix not in ('.py','.json') or '__pycache__' in p.parts:continue
        relative=p.relative_to(source);target=home/'backend'/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target);manifest[relative.as_posix()]=sha(target)
    for p in source.glob('requirements*.txt'):
        shutil.copy2(p,home/'backend'/p.name);manifest[p.name]=sha(p)
    shutil.copy2(__file__,home/'defense_runtime.py')
    env={
        'AGAPAY_ENVIRONMENT':'development','AGAPAY_DATABASE_URL':'sqlite:///'+(home/'runtime/database.sqlite3').as_posix(),
        'AGAPAY_MQTT_ENABLED':'false','AGAPAY_RAIN_GAUGE_ENABLED':'false','AGAPAY_NOTIFICATION_PROVIDER':'disabled',
        'AGAPAY_IDENTITY_MAIL_PROVIDER':'disabled','AGAPAY_FORECAST_DOWNLINK_ENABLED':'false',
        'AGAPAY_EXERCISE_NOTIFICATIONS_ENABLED':'false','AGAPAY_EXERCISE_REAL_DELIVERY_ENABLED':'false',
        'AGAPAY_PREDICTION_PREVIEW_ENABLED':'false','AGAPAY_HYBRID_PROJECTION_ENABLED':'false',
        'AGAPAY_LOCAL_ADMIN_SETUP_ENABLED':'false','AGAPAY_SEED_DEMO_DATA':'false','AGAPAY_DEPLOYMENT_CONFIRMED':'false',
        'AGAPAY_OPERATIONAL_REVIEW_REQUIRED':'true','AGAPAY_STAFF_MFA_REQUIRED':'false','AGAPAY_OBSERVABILITY_ENABLED':'false',
        'AGAPAY_READ_MODEL_CACHE_ENABLED':'false','AGAPAY_READ_MODEL_WORKER_ENABLED':'false',
        'AGAPAY_RAIN_GAUGE_STORE_PATH':str(home/'runtime/rain.sqlite3'),'AGAPAY_RECOVERY_TEMP_DIRECTORY':str(home/'private')}
    write(home/'private/environment.json',env);write(home/'private/source-manifest.json',manifest)
    os.environ.clear();os.environ.update(child_env_with_os(env));os.chdir(home/'backend');sys.path.insert(0,str(home/'backend'))
    from app.recovery import backup,restore
    key_location=json.loads((WORKSPACE/'data/backup-rollback-20261115/key-location.json').read_text(encoding='utf-8-sig'))
    key=base64.b64decode(Path(key_location['key_file']).read_bytes().strip(),validate=True)
    archive=home/'private/preparation.agapaybak'
    backup(archive,key,source=evidence/'bench-checkpoint.sqlite3',rain=evidence/'rain-checkpoint.sqlite3',writers_stopped=True)
    restored=restore(archive,home/'runtime',key);del key
    from app.database import SessionLocal
    from app.account_schemas import RegisterRequest
    from app.services.accounts import create_user
    from app.services.delivery_recovery import release_restored_data,status
    credentials={}
    with SessionLocal() as db:
        for role in ['admin','officer','resident']:
            password=secrets.token_urlsafe(30);email=f'defense.{role}@example.com'
            actor=create_user(db,RegisterRequest(name='DEFENSE '+role.capitalize(),email=email,phone='+639123456789',barangay='DEFENSE REHEARSAL ONLY',password=password),role)
            credentials[role]={'id':actor.id,'email':email,'password':password}
        release_restored_data(db,actor_id=credentials['admin']['id'],reason='Owner-authorized isolated DEFENSE preparation copy; operational delivery remains fenced')
        db.commit();fence=status(db);assert fence['state']=='RECOVERING' and not fence['open']
    write(home/'private/accounts.json',credentials)
    result={'root':str(home),'stage':'prepared_historical_copy','api_port':8126,'web_port':3036,'mqtt_enabled':False,
        'source_files':len(manifest),'native_restore_status':restored['status'],'delivery_state':'RECOVERING',
        'source_capture_atomic_across_files':False,'bench_untouched':True,'mobile_package':'com.agapay.agapay_mobile.defense'}
    write(home/'private/preparation.json',result);write(evidence/'defense-preparation.json',result);print(json.dumps(result))
def child_env_with_os(settings):
    return {**{k:v for k,v in _INITIAL_ENV.items() if k.upper() in OS_KEYS},**settings,'PYTHONNOUSERSITE':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'}
def validate_live_release(settings,release,*,bench_running):
    if not release.get('approval_reference') or release.get('station_id')!='STATION_001' or release.get('quiescent_capture_verified') is not True:
        raise RuntimeError('Explicit approval and a verified quiescent capture are required')
    if bench_running:raise RuntimeError('Bench API is still running; refuse a second ingestion owner')
    if not settings.rain_gauge_enabled or settings.mqtt_host!='127.0.0.1' or settings.mqtt_port!=1884 or settings.mqtt_client_id!='agapay-bench-backend-dev':
        raise RuntimeError('Reviewed station broker, owner identity and rain journal are required')
@contextmanager
def owner_lock(home):
    path=Path(home)/'private/api-owner.lock'
    handle=path.open('a+b')
    try:
        if path.stat().st_size==0:handle.write(b'0');handle.flush()
        handle.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:raise RuntimeError('Another defense API process already owns this runtime') from None
        yield
    finally:handle.close()
def serve(home):
    home=validate(home)
    with owner_lock(home):serve_locked(home)
def serve_locked(home):
    home=validate(home);env=child_env(home);os.environ.clear();os.environ.update(env);os.chdir(home/'backend');sys.path.insert(0,str(home/'backend'))
    manifest=json.loads((home/'private/source-manifest.json').read_text())
    for name,expected in manifest.items():
        if sha(home/'backend'/name)!=expected:raise ValueError('Pinned source changed: '+name)
    from app.config import get_settings
    s=get_settings();assert not s.forecast_downlink_enabled
    assert s.notification_provider=='disabled' and s.identity_mail_provider=='disabled' and s.operational_review_required
    live=s.mqtt_enabled
    if live:
        release=json.loads((home/'private/live-release.json').read_text())
        with socket.socket() as sock:
            validate_live_release(s,release,bench_running=sock.connect_ex(('127.0.0.1',8100))==0)
    else:assert not s.rain_gauge_enabled
    from app.database import engine,SessionLocal
    from app.migrations import require_current
    from app.services.delivery_recovery import status
    from app.services.privacy_governance import require_released
    require_current(engine)
    with SessionLocal() as db:
        require_released(db);fence=status(db);assert fence['state']=='RECOVERING' and not fence['open']
    import uvicorn
    server=uvicorn.Server(uvicorn.Config('app.main:app',host='127.0.0.1',port=8126,workers=1,reload=False))
    if live:
        import threading
        def watch_owner():
            while not server.should_exit:
                time.sleep(2)
                with socket.socket() as sock:
                    if sock.connect_ex(('127.0.0.1',8100))==0:
                        # Shut down only this replacement; lifespan stops its MQTT client.
                        server.should_exit=True;return
        threading.Thread(target=watch_owner,daemon=True).start()
    server.run()
def start(home):
    home=validate(home)
    with socket.socket() as sock:
        if sock.connect_ex(('127.0.0.1',8126))==0:raise ValueError('Port 8126 occupied; verify the existing service instead of replacing it')
    with (home/'logs/api.stdout.log').open('ab') as out,(home/'logs/api.stderr.log').open('ab') as err:
        process=subprocess.Popen([sys.executable,str(home/'defense_runtime.py'),'serve','--root',str(home)],cwd=home/'backend',env=child_env(home),stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    write(home/'private/api-process.json',{'launcher_pid':process.pid,'script':str(home/'defense_runtime.py'),'port':8126})
    enabled=json.loads((home/'private/environment.json').read_text()).get('AGAPAY_MQTT_ENABLED')=='true'
    print(json.dumps({'started_pid':process.pid,'port':8126,'mqtt_enabled':enabled}))
def status(home):
    import urllib.request
    home=validate(home);opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open('http://127.0.0.1:8126/ready',timeout=8) as r:ready=json.load(r)
    print(json.dumps({'root':str(home),'ready':ready,'configuration':json.loads((home/'private/preparation.json').read_text())}))
_INITIAL_ENV=os.environ.copy()
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('command',choices=['prepare','serve','start','status']);parser.add_argument('--root',type=Path,default=DEFAULT_ROOT);args=parser.parse_args()
    globals()[args.command](args.root)
