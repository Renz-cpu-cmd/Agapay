"""Leakage and source-contract checks; synthetic fixtures are never trained/published."""
import numpy as np
import pytest
from app.ml.open_hydro import HORIZONS, SERIES, SITE, STEP, normalize, split_ranges, windows, source_identity


def test_foreign_public_data_cannot_be_relabeled_station1():
    manifest={'source':'Blue Heart public observations','site':'BLUE_HEART_MILL_DITCH_FORK',
              'stage_semantics':'source elevation cmAOD','rain_semantics':'15minute totals lagged one interval'}
    assert source_identity(manifest)['source_site']=='BLUE_HEART_MILL_DITCH_FORK'
    manifest['site']='STATION_001'
    with pytest.raises(ValueError,match='relabeled'):source_identity(manifest)


def feature(kind, time='2026-08-01T00:00:00Z', value='1.0'):
    parameter, unit, identifier = SERIES[kind]
    return {'properties': {'monitoring_location_id': SITE, 'parameter_code': parameter,
                           'unit_of_measure': unit, 'time_series_id': identifier,
                           'time': time, 'value': value, 'approval_status': 'Provisional'}}


def test_source_units_datum_and_quality_are_preserved():
    rain, quality, rejected = normalize([feature('rain')], 'rain', 0, 2_000_000_000)
    stage, _, _ = normalize([feature('stage')], 'stage', 0, 2_000_000_000)
    assert list(rain.values()) == [25.4]
    assert list(stage.values()) == [30.48]
    assert quality == {'Provisional': 1} and rejected == 0


def test_duplicate_or_wrong_source_requires_review():
    with pytest.raises(ValueError, match='Duplicate'):
        normalize([feature('rain'), feature('rain')], 'rain', 0, 2_000_000_000)
    wrong = feature('rain');wrong['properties']['unit_of_measure'] = 'mm'
    with pytest.raises(ValueError, match='units changed'):
        normalize([wrong], 'rain', 0, 2_000_000_000)


def test_missing_or_invalid_rain_is_not_zero_filled():
    values, _, rejected = normalize([feature('rain', value=None), feature('rain', value='-1')], 'rain', 0, 2_000_000_000)
    assert values == {} and rejected == 2


def test_complete_targets_and_history_stay_inside_each_time_partition():
    times = np.arange(1000) * STEP
    data = np.column_stack([np.arange(1000), np.ones(1000)])
    partitions = split_ranges(times)
    origins = []
    for start, end in partitions.values():
        x, y, origin, anchors = windows(times, data, start, end, lookback=8)
        assert len(x) > 10
        assert np.all(origin - 7 * STEP >= start)
        assert np.all(origin + max(HORIZONS) * 60 < end)
        assert np.all(y == np.asarray(HORIZONS) / 15)
        assert np.all(x[:, -1, 0] == anchors)
        origins.append(set(origin))
    assert all(not a & b for i, a in enumerate(origins) for b in origins[i + 1:])


def test_gaps_in_history_or_future_targets_invalidate_the_window():
    times = np.arange(40) * STEP
    data = np.column_stack([np.arange(40), np.ones(40)])
    _, _, complete, _ = windows(times, data, 0, 40 * STEP, lookback=8)
    times = np.delete(times, 20);data = np.delete(data, 20, axis=0)
    _, _, missing, _ = windows(times, data, 0, 40 * STEP, lookback=8)
    assert len(missing) < len(complete)
    assert all(not (t - 7 * STEP < 20 * STEP < t + 6 * STEP) for t in missing)
