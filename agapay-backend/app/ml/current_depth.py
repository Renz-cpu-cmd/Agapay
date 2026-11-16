"""Current-depth-only local defense inference. Never an operational adapter.

This separately fitted model needs one fresh observation, not invented rate
history. Publication still requires the independent field-model registry.
"""
import math
from datetime import timedelta

from sqlalchemy import select

from app.governance_models import HazardDecision
from app.models import Station, StationIdentity, Telemetry, TelemetryProvenance, utc_now
from app.prediction_schemas import ForecastPoint, HORIZONS, PredictionResponse
from app.services.ml_predictor import as_utc, MAX_AGE_SECONDS, FORECAST_TTL_SECONDS
from app.ml.water_depth import digest, stamp


def predict_current_depth(db, station_id, bundle):
    from app.device_config import current_configuration
    configuration = current_configuration(db, station_id)
    if (bundle.get('schema') != 'local_current_depth_v1'
            or bundle.get('station_id') != station_id
            or bundle.get('source_class') != 'physical_bench'
            or bundle.get('units') != 'cm'
            or bundle.get('feature') != 'current_depth_cm'
            or bundle.get('horizons_minutes') != list(HORIZONS)
            or bundle.get('publication_eligible') is not False
            or bundle.get('station1_qualified') is not False
            or not configuration or configuration.validation_status != 'prototype'
            or configuration.config_hash != bundle.get('configuration_hash')):
        raise ValueError('Current-depth model requires the matching local bench configuration')
    weights = bundle['weights']
    bounds = bundle['training_depth_range_cm']
    if (len(weights) != 3 or any(len(row) != 2 or any(not math.isfinite(v) for v in row) for row in weights)
            or len(bounds) != 2 or not 0 <= bounds[0] <= bounds[1] <= 1000
            or stamp(bundle['training_cutoff']) > utc_now()):
        raise ValueError('Invalid current-depth model artifact')
    now = utc_now()
    # Same authenticated physical-device, commissioning and current-selection
    # boundary as the history-based reader. No synthetic/replayed observations.
    latest = db.scalar(select(Telemetry).join(TelemetryProvenance,
        TelemetryProvenance.telemetry_id == Telemetry.id).join(StationIdentity,
        StationIdentity.station_id == Telemetry.station_id).where(
        Telemetry.station_id == station_id, Telemetry.eligible_for_current.is_(True),
        TelemetryProvenance.source_class == 'physical_device',
        TelemetryProvenance.stream == 'operational', StationIdentity.state == 'commissioned',
        StationIdentity.version == Telemetry.config_version,
        StationIdentity.device_id == TelemetryProvenance.ingress_identity,
    ).order_by(Telemetry.recorded_at.desc(), Telemetry.id.desc()).limit(1))
    at = as_utc(latest.recorded_at) if latest else None
    data = dict(station_id=station_id, checked_at=now, source='none', model_version=digest(bundle),
                input_status='insufficient_data', sample_count=int(latest is not None), valid_sample_count=0,
                input_window_start=at, input_last_recorded_at=at,
                timestamp_basis='device_measured', preview_allowed=False,
                forecasts=[ForecastPoint(horizon_minutes=h) for h in HORIZONS])

    def unavailable(status, reason):
        data['input_status'] = status
        return PredictionResponse(**data, status=status, reason=reason)

    if latest is None:
        return unavailable('insufficient_data', 'No authenticated physical reading is available.')
    if at > now or as_utc(latest.received_at) > now:
        return unavailable('invalid_data', 'The current reading has a future timestamp.')
    if now - at > timedelta(seconds=MAX_AGE_SECONDS):
        return unavailable('stale_data', 'The latest reading is too old for a forecast.')
    station = db.scalar(select(Station).where(Station.station_id == station_id))
    review = db.scalar(select(HazardDecision.telemetry_id).where(
        HazardDecision.telemetry_id == latest.id, HazardDecision.review_required.is_(True)))
    depth = latest.water_depth_cm
    if (not station or station.status != 'active' or latest.applied_config_hash != configuration.config_hash
            or latest.sensor_quality != 'valid' or depth is None or not math.isfinite(depth)
            or review is not None or not bounds[0] <= depth <= bounds[1]):
        return unavailable('invalid_data', 'The current reading fails quality, configuration or model-domain checks.')
    outputs = [depth + row[0] + row[1] * depth for row in weights]
    if any(not math.isfinite(v) or not 0 <= v <= min(1000, station.sensor_height_cm) for v in outputs):
        return unavailable('invalid_data', 'Model output is outside the station depth range.')
    generated = utc_now()
    expires = min(generated + timedelta(seconds=FORECAST_TTL_SECONDS), at + timedelta(seconds=MAX_AGE_SECONDS))
    if expires <= generated:
        return unavailable('stale_data', 'The reading expired during inference.')
    data.update(source='model', input_status='usable', checked_at=generated, generated_at=generated,
                valid_until=expires, valid_sample_count=1,
                forecasts=[ForecastPoint(horizon_minutes=h, water_depth_cm=v, target_at=at+timedelta(minutes=h))
                           for h, v in zip(HORIZONS, outputs)])
    return PredictionResponse(**data, status='available', reason='Local current-depth model output; field warning approval is unchanged.')
