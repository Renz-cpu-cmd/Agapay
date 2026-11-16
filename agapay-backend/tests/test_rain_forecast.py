from datetime import datetime, timedelta, timezone
import pytest
from app.services.rain_forecast import RainForecastClient, format_outlook

NOW = datetime(2026, 11, 15, 15, 20, tzinfo=timezone.utc)


def source():
    start = NOW.replace(minute=0, second=0)
    return {'utc_offset_seconds': 0,
            'hourly_units': {'time': 'unixtime', 'precipitation': 'mm', 'precipitation_probability': '%'},
            'hourly': {'time': [int((start + timedelta(hours=i)).timestamp()) for i in range(8)],
                       'precipitation': [0, 1, 2, 3, 4, 5, 6, 7],
                       'precipitation_probability': [10] * 8}}


def test_hourly_amounts_are_preceding_complete_future_intervals():
    row = format_outlook(source(), 'STATION_001', 15.98, 120.56, NOW, NOW)
    assert row['windows'][0]['start_at'] == '2026-11-15T16:00:00+00:00'
    assert row['windows'][0]['end_at'] == '2026-11-15T17:00:00+00:00'
    assert row['windows'][0]['precipitation_mm'] == 2
    assert row['provider_model_run_at'] is None


@pytest.mark.parametrize('bad', ['missing', 'units', 'gap', 'nan'])
def test_provider_gaps_units_and_missing_values_never_become_dry_forecast(bad):
    raw = source()
    if bad == 'missing': raw['hourly']['precipitation'][2] = None
    if bad == 'units': raw['hourly_units']['precipitation'] = 'inch'
    if bad == 'gap': raw['hourly']['time'][2] += 10
    if bad == 'nan': raw['hourly']['precipitation'][2] = float('nan')
    with pytest.raises(ValueError): format_outlook(raw, 'STATION_001', 15.98, 120.56, NOW, NOW)


def test_expired_response_rejected_and_fetch_failure_is_explicit():
    with pytest.raises(ValueError): format_outlook(source(), 'STATION_001', 1, 2, NOW - timedelta(minutes=15), NOW)
    client = RainForecastClient(fetch=lambda *_: {}, clock=lambda: NOW)
    assert client.outlook('STATION_001', 15.98, 120.56)['windows'] == []


def test_cache_separates_coordinates_but_not_station_names_and_reuses_only_fresh_data():
    calls = []
    def fetch(*coords): calls.append(coords); return source()
    client = RainForecastClient(fetch=fetch, clock=lambda: NOW)
    a = client.outlook('STATION_001', 15.98, 120.56)
    b = client.outlook('STATION_002', 15.98, 120.56)
    assert len(calls) == 1 and a['station_id'] != b['station_id']
    client.outlook('STATION_003', 16, 120)
    assert len(calls) == 2
