"""Guarded local point-forecast publisher. --check never connects to MQTT.

--run additionally requires the reviewed firmware/activation record. It does not
start an ingestion subscriber, alter the API environment or enable publication.
"""
from datetime import datetime,timezone
from pathlib import Path
from contextlib import contextmanager
import argparse,hashlib,json,os,sys,time

from app.local_oled_feed import ForecastReader,ORIGIN,message,payload,publish_once,unavailable,require_installed_firmware
import httpx

HOME=Path('C:/Users/Asus/AGAPAY-Defense/station1-20261115')
TARGET=HOME/'oled-forecast-20261116'

@contextmanager
def display_lock():
    import msvcrt
    with (TARGET/'publisher.lock').open('a+b') as handle:
        if handle.tell()==0:handle.write(b'0');handle.flush()
        handle.seek(0)
        try:msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise RuntimeError('Another process owns the local OLED publisher') from None
        try:yield
        finally:handle.seek(0);msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1)


def configuration():
    settings=json.loads((HOME/'private/environment.json').read_text(encoding='utf-8'))
    assert settings['AGAPAY_MQTT_HOST']=='127.0.0.1' and int(settings['AGAPAY_MQTT_PORT'])==1884
    assert settings['AGAPAY_MQTT_USERNAME']=='backend-ingest'
    assert settings['AGAPAY_FORECAST_DOWNLINK_ENABLED']=='false'
    assert settings['AGAPAY_NOTIFICATION_PROVIDER']=='disabled' and settings['AGAPAY_SOS_PRACTICE_ONLY']=='true'
    config=json.loads((TARGET/'config.json').read_text(encoding='utf-8'))
    assert config['station_id']=='STATION_001' and config['api_origin']==ORIGIN
    assert config['interval_seconds']==10 and config['maximum_depth_cm']==65
    account=json.loads((HOME/'private/accounts.json').read_text(encoding='utf-8'))['resident']
    return settings,config,account

def verify_api_owner():
    # Existing local runtime inspection library; no new runtime installation.
    sys.path.append('C:/Users/Asus/OneDrive/Documents/Agapay/Agapay/agapay-backend/.venv-ml/Lib/site-packages')
    import psutil
    matches=[c for c in psutil.net_connections(kind='tcp') if c.status=='LISTEN' and c.laddr.port==8126]
    assert len(matches)==1 and matches[0].laddr.ip=='127.0.0.1'
    worker=psutil.Process(matches[0].pid)
    assert Path(worker.cwd()).samefile(HOME/'backend')
    env=worker.environ()
    assert env['AGAPAY_MQTT_ENABLED']=='true' and env['AGAPAY_FORECAST_DOWNLINK_ENABLED']=='false'
    assert env['AGAPAY_NOTIFICATION_PROVIDER']=='disabled' and env['AGAPAY_SOS_PRACTICE_ONLY']=='true'
    return worker.pid


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--check',action='store_true');modes.add_argument('--run',action='store_true')
    args=parser.parse_args()
    settings,config,account=configuration()
    manifest=json.loads((TARGET/'backend/source-manifest.json').read_text(encoding='utf-8'))
    assert all(hashlib.sha256((TARGET/'backend'/name).read_bytes()).hexdigest()==value for name,value in manifest.items())
    if args.run:
        release=json.loads((TARGET/'release.json').read_text(encoding='utf-8'))
        assert release['approved'] is True and release['approval_reference']
        assert release['observed_firmware_version']=='0.4.1'
        assert release['firmware_sha256']==config['candidate_firmware_sha256']
        assert release['station_configuration_hash']==config['configuration_hash']
        assert release['external_delivery_enabled'] is False
        assert hashlib.sha256((TARGET/'firmware/.pio/build/esp32-local-oled-forecast/firmware.bin').read_bytes()).hexdigest()==config['candidate_firmware_sha256']
        require_installed_firmware(HOME/'runtime/database.sqlite3',config['configuration_hash'])
        verify_api_owner()
    from contextlib import nullcontext
    with (display_lock() if args.run else nullcontext()), httpx.Client(base_url=ORIGIN,timeout=10,follow_redirects=False,trust_env=False) as client:
        reader=ForecastReader(client,account)
        mqtt_client=None
        try:
            if args.check:
                value=message(reader.read(),config['configuration_hash'],set(config['allowed_models']),maximum_depth_cm=65)
                destination=TARGET/'dry-run-payload.json'
                destination.write_bytes(payload(value))
                print(json.dumps({'checked':True,'status':value['status'],'points':value.get('points'),
                                  'payload_bytes':len(payload(value)),'mqtt_connected':False,'mqtt_published':False}))
                return
            import paho.mqtt.client as mqtt
            mqtt_client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,client_id='agapay-defense-oled-point-display')
            mqtt_client.username_pw_set(settings['AGAPAY_MQTT_USERNAME'],settings['AGAPAY_MQTT_PASSWORD'])
            # Even an old last-will is rejected and clears numeric display. It is
            # not retained and cannot be accepted as a fresh forecast on reboot.
            mqtt_client.will_set('agapay/stations/STATION_001/forecast',payload(unavailable(config['configuration_hash'])),qos=1,retain=False)
            mqtt_client.max_queued_messages_set(1)
            mqtt_client.connect('127.0.0.1',1884,keepalive=20)
            mqtt_client.loop_start()
            deadline=time.monotonic()+10
            while not mqtt_client.is_connected() and time.monotonic()<deadline:time.sleep(.1)
            assert mqtt_client.is_connected(),'Local display publisher did not connect'
            while True:
                verify_api_owner()
                try:value=message(reader.read(),config['configuration_hash'],set(config['allowed_models']),maximum_depth_cm=65)
                except Exception:value=unavailable(config['configuration_hash'])
                sent=publish_once(mqtt_client,value)
                (TARGET/'last-publish.json').write_text(json.dumps({'at_utc':datetime.now(timezone.utc).isoformat(),
                    'status':value['status'],'published':sent,'model':value.get('model'),
                    'input_at':value.get('input_at'),'valid_until':value.get('valid_until'),
                    'points':value.get('points'),'ingestion_subscriber':False,'operational_publication':False},indent=2),encoding='utf-8')
                time.sleep(config['interval_seconds'])
        except KeyboardInterrupt:pass
        finally:
            if mqtt_client:
                try:publish_once(mqtt_client,unavailable(config['configuration_hash']))
                finally:mqtt_client.disconnect();mqtt_client.loop_stop()
            reader.close()


if __name__=='__main__':main()
