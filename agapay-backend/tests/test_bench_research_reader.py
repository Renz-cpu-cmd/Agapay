from types import SimpleNamespace
import pytest
from app.services import ml_predictor


def test_official_reader_keeps_original_sixty_minute_window(monkeypatch):
    seen = []
    monkeypatch.setattr(ml_predictor, '_predict_station', lambda *args: seen.append(args[-1]) or 'result')
    assert ml_predictor.predict_station(None, 'STATION_001', None, False) == 'result'
    assert seen == [60]


def test_shorter_research_window_requires_exact_prototype_candidate(monkeypatch):
    from app import device_config
    config = SimpleNamespace(validation_status='prototype', config_hash='a' * 64)
    monkeypatch.setattr(device_config, 'current_configuration', lambda *_: config)
    calls = []
    monkeypatch.setattr(ml_predictor, '_predict_station', lambda *args: calls.append(args[-1]) or 'research')
    predictor = SimpleNamespace(bundle={'card': {'station_id': 'STATION_001', 'source_class': 'physical_bench', 'configuration_hash': 'a' * 64}})
    assert ml_predictor.predict_bench_research(None, 'STATION_001', predictor) == 'research'
    assert calls == [35]
    config.validation_status = 'field_reviewed'
    with pytest.raises(ValueError): ml_predictor.predict_bench_research(None, 'STATION_001', predictor)
    config.validation_status = 'prototype'
    predictor.bundle['card']['source_class'] = 'physical_field'
    with pytest.raises(ValueError): ml_predictor.predict_bench_research(None, 'STATION_001', predictor)
