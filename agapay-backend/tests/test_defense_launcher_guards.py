"""Pure launcher guard checks; no service or broker is started."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import pytest
import subprocess,sys

spec=importlib.util.spec_from_file_location('defense_launcher',Path(__file__).resolve().parents[1]/'scripts/defense_runtime.py')
launcher=importlib.util.module_from_spec(spec);spec.loader.exec_module(launcher)

def settings(**changes):
    return SimpleNamespace(**dict(rain_gauge_enabled=True,mqtt_host='127.0.0.1',mqtt_port=1884,mqtt_client_id='agapay-bench-backend-dev',**changes))

def test_no_handover_without_explicit_record_and_quiescent_capture():
    for release in [{},{'approval_reference':'synthetic unit fixture','station_id':'STATION_001','quiescent_capture_verified':False}]:
        with pytest.raises(RuntimeError,match='approval'):launcher.validate_live_release(settings(),release,bench_running=False)

def test_running_bench_prevents_replacement_even_with_a_complete_fixture_record():
    release=dict(approval_reference='Synthetic unit-test fixture only',station_id='STATION_001',quiescent_capture_verified=True)
    with pytest.raises(RuntimeError,match='second ingestion owner'):launcher.validate_live_release(settings(),release,bench_running=True)

def test_wrong_broker_is_not_accepted_by_the_guard():
    release=dict(approval_reference='Synthetic unit-test fixture only',station_id='STATION_001',quiescent_capture_verified=True)
    s=settings();s.mqtt_port=1883
    with pytest.raises(RuntimeError,match='broker'):launcher.validate_live_release(s,release,bench_running=False)

def test_runtime_owner_lock_rejects_another_process_and_releases_on_exit(tmp_path):
    (tmp_path/'private').mkdir()
    code="import importlib.util; from pathlib import Path; s=importlib.util.spec_from_file_location('launcher',"+repr(str(spec.origin))+"); m=importlib.util.module_from_spec(s); s.loader.exec_module(m);\nwith m.owner_lock(Path("+repr(str(tmp_path))+")): pass"
    with launcher.owner_lock(tmp_path):
        result=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True)
        assert result.returncode!=0 and 'already owns this runtime' in result.stderr
    assert subprocess.run([sys.executable,'-c',code],capture_output=True).returncode==0
