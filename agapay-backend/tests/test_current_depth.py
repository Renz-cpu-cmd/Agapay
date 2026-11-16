from datetime import timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.database import SessionLocal
from app.ml.current_depth import predict_current_depth
from app.models import Station, Telemetry, TelemetryProvenance, StationCredential, utc_now
from station_support import device_token


@pytest.fixture
def current(client, monkeypatch):
    station = 'CURRENT_DEPTH_' + uuid4().hex[:8].upper()
    with SessionLocal() as db:
        if not db.scalar(select(Station).where(Station.station_id == station)):
            db.add(Station(station_id=station, station_name='Synthetic contract fixture', sensor_height_cm=65))
        db.commit()
    device_token(station)
    configuration = SimpleNamespace(validation_status='prototype', config_hash='a'*64)
    monkeypatch.setattr('app.device_config.current_configuration', lambda *_: configuration)
    bundle = dict(schema='local_current_depth_v1', station_id=station, source_class='physical_bench',
                  units='cm', feature='current_depth_cm', horizons_minutes=[30,60,90],
                  publication_eligible=False, station1_qualified=False, configuration_hash='a'*64,
                  training_cutoff=(utc_now()-timedelta(days=1)).isoformat(),
                  training_depth_range_cm=[1,10], weights=[[.1,0],[.2,0],[.3,0]])
    with SessionLocal() as db:
        credential = db.scalar(select(StationCredential).where(StationCredential.station_id == station))
        at = utc_now()-timedelta(seconds=1)
        row = Telemetry(station_id=station, sequence_no=1, water_depth_cm=4,
                        rainfall_mm=0, sensor_quality='valid', device_uptime_ms=1,
                        recorded_at=at, measured_at=at, schema_version=2, config_version=1,
                        source_id='TEST_'+station, eligible_for_current=True, disposition='current',
                        applied_config_hash='a'*64)
        db.add(row);db.flush()
        db.add(TelemetryProvenance(telemetry_id=row.id, credential_id=credential.id,
               ingress_transport='mqtt', ingress_identity='TEST_'+station,
               source_class='physical_device', stream='operational', registry_version=1))
        db.commit()
        yield db, row, bundle, configuration


def test_one_actual_fresh_sample_never_fabricates_history_or_publication(current):
    db,row,bundle,_ = current
    result = predict_current_depth(db,row.station_id,bundle)
    assert result.status == 'available' and result.source == 'model'
    assert result.sample_count == result.valid_sample_count == 1
    assert result.input_window_start == result.input_last_recorded_at
    assert result.forecast_id is None and result.deployment_version is None
    assert result.preview_allowed is False
    assert [p.water_depth_cm for p in result.forecasts] == [4.1,4.2,4.3]
    assert all(p.target_at == result.input_last_recorded_at+timedelta(minutes=p.horizon_minutes) for p in result.forecasts)


@pytest.mark.parametrize('fault', ['stale','quality','hash','domain','future','inactive','source','ingress','review'])
def test_current_depth_rejects_invalid_or_untrusted_source(current, fault):
    db,row,bundle,_ = current
    if fault == 'stale': row.recorded_at=utc_now()-timedelta(minutes=3)
    elif fault == 'future': row.recorded_at=utc_now()+timedelta(seconds=10)
    elif fault == 'quality': row.sensor_quality='invalid'
    elif fault == 'hash': row.applied_config_hash='b'*64
    elif fault == 'domain': row.water_depth_cm=20
    elif fault == 'inactive': db.scalar(select(Station).where(Station.station_id==row.station_id)).status='maintenance'
    elif fault == 'review':
        from app.governance_models import HazardDecision
        db.add(HazardDecision(telemetry_id=row.id, station_id=row.station_id, episode_tier='NORMAL',
                             reason='Synthetic review fixture', review_required=True))
    else:
        provenance=db.scalar(select(TelemetryProvenance).where(TelemetryProvenance.telemetry_id==row.id))
        if fault=='source': provenance.source_class='synthetic'
        else: provenance.ingress_identity='WRONG_DEVICE'
    db.flush()
    result=predict_current_depth(db,row.station_id,bundle)
    assert result.status != 'available'
    assert result.source == 'none' and all(p.water_depth_cm is None for p in result.forecasts)


def test_local_candidate_cannot_promote_itself_or_change_configuration(current):
    db,row,bundle,configuration=current
    bundle['publication_eligible']=True
    with pytest.raises(ValueError): predict_current_depth(db,row.station_id,bundle)
    bundle['publication_eligible']=False
    configuration.validation_status='field_reviewed'
    with pytest.raises(ValueError): predict_current_depth(db,row.station_id,bundle)
