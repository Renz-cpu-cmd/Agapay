"""Pin and start the additive loopback gateway; never stop the live API."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import zipfile

ROOT = Path('C:/Users/Asus/AGAPAY-Defense/station1-20261115')
TARGET = ROOT / 'forecast-gateway-20261115'
WORKSPACE = Path(__file__).resolve().parents[1]


def main():
    resume = sys.argv[1:] == ['--resume']
    local_refresh = sys.argv[1:] == ['--refresh-local-view']
    current_refresh = sys.argv[1:] == ['--refresh-current-depth']
    pool_refresh = sys.argv[1:] == ['--refresh-read-pool']
    refresh = sys.argv[1:] == ['--refresh-owned'] or local_refresh or current_refresh or pool_refresh
    saved = None
    if refresh or resume:
        saved = json.loads((TARGET / 'source-manifest.json').read_text())
        for name, expected in saved.items():
            assert hashlib.sha256((TARGET / name).read_bytes()).hexdigest() == expected
    if refresh:
        backup = TARGET / ('source-before-read-pool.zip' if pool_refresh else 'source-before-current-depth.zip' if current_refresh else 'source-before-local-depth-view.zip' if local_refresh else 'source-before-research-window.zip')
        assert not backup.exists(), 'Existing refresh checkpoint; inspect before another change'
        with zipfile.ZipFile(backup, 'x', zipfile.ZIP_DEFLATED) as archive:
            archive.write(TARGET / 'source-manifest.json', 'source-manifest.json')
            for name in saved:
                archive.write(TARGET / name, name)
    elif not resume:
        assert not TARGET.exists(), 'Target already exists; inspect its identity instead of overwriting'
    with socket.socket() as check:
        check.bind(('127.0.0.1', 8127))
    manifest = json.loads((ROOT / 'private/source-manifest.json').read_text())
    for name, expected in manifest.items():
        assert hashlib.sha256((ROOT / 'backend' / name).read_bytes()).hexdigest() == expected, name
    if not resume:
        TARGET.mkdir(exist_ok=refresh)
        for name in manifest:
            destination = TARGET / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / 'backend' / name, destination)
        additions = ['app/forecast_companion.py', 'app/services/rain_forecast.py', 'app/services/ml_predictor.py', 'app/ml/current_depth.py']
        for name in additions:
            shutil.copy2(WORKSPACE / name, TARGET / name)
        pinned = {name: hashlib.sha256((TARGET / name).read_bytes()).hexdigest()
                  for name in sorted(set(manifest) | set(additions))}
        (TARGET / 'source-manifest.json').write_text(json.dumps(pinned, indent=2))
    else:
        pinned = saved
    allowed = {'SYSTEMROOT', 'WINDIR', 'PATH', 'TEMP', 'TMP', 'USERPROFILE', 'APPDATA',
               'LOCALAPPDATA', 'PROGRAMDATA', 'COMSPEC', 'PATHEXT', 'NUMBER_OF_PROCESSORS',
               'PROCESSOR_ARCHITECTURE', 'OS'}
    env = {k: v for k, v in os.environ.items() if k.upper() in allowed}
    env.update(AGAPAY_MQTT_ENABLED='false', AGAPAY_NOTIFICATION_PROVIDER='disabled',
               AGAPAY_DEFENSE_DEPTH_VIEW_ENABLED='true',
               AGAPAY_IDENTITY_MAIL_PROVIDER='disabled', AGAPAY_HYBRID_PROJECTION_ENABLED='false',
               AGAPAY_DATABASE_URL='sqlite:///file:' + (ROOT / 'runtime/database.sqlite3').as_posix() + '?mode=ro&uri=true')
    command = [sys.executable, '-m', 'uvicorn', 'app.forecast_companion:build', '--factory',
               '--host', '127.0.0.1', '--port', '8127', '--workers', '1', '--no-access-log']
    with (TARGET / 'stdout.log').open('w') as out, (TARGET / 'stderr.log').open('w') as err:
        process = subprocess.Popen(command, cwd=TARGET, env=env, stdout=out, stderr=err,
                                   creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        ready = False
        for _ in range(40):
            if process.poll() is not None:
                raise RuntimeError('New gateway exited; inspect its sanitized startup log')
            try:
                with opener.open('http://127.0.0.1:8127/ready', timeout=2) as response:
                    ready = json.load(response)['status'] == 'ready'
                if ready:
                    break
            except OSError:
                time.sleep(.25)
        assert ready, 'Gateway readiness failed'
        listener_pid = int(subprocess.check_output(['powershell', '-NoProfile', '-Command',
            '(Get-NetTCPConnection -LocalPort 8127 -State Listen).OwningProcess'], text=True,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).strip())
        record = {'pid': process.pid, 'listener_pid': listener_pid, 'command': command, 'cwd': str(TARGET),
                  'upstream': 'http://127.0.0.1:8126', 'port': 8127,
                  'mqtt_subscriber': False, 'database_mode': 'read-only', 'source_files': len(pinned)}
        (TARGET / 'runtime.json').write_text(json.dumps(record, indent=2))
        print(json.dumps(record))
    except BaseException:
        process.terminate()
        process.wait(timeout=10)
        raise


if __name__ == '__main__':
    main()
