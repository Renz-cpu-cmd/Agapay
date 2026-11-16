import numpy as np
import pytest
from app.ml.event_safety_audit import audit, summarize_cases


def test_crossing_misses_are_separate_from_ongoing_high_water():
    row = summarize_cases(np.array([-1., -1., 1., -1.]), np.array([2., 2., 0., 0.]), np.array([0., 2., 0., 2.]))
    assert row['high_cases'] == 3
    assert row['crossing_opportunities'] == 2
    assert row['crossing_hits'] == 1 and row['crossing_misses'] == 1
    assert row['ongoing_high_cases'] == 1
    assert row['proxy_false_positive_cases'] == 1
    assert row['high_signed_error_cm'] == pytest.approx(-2 / 3)
    assert row['high_underprediction_fraction'] == pytest.approx(1 / 3)


def test_no_high_case_stays_unknown_rather_than_zero_error():
    row = summarize_cases(np.array([-2.]), np.array([0.]), np.array([1.]))
    assert row['high_mae_cm'] is None and row['high_signed_error_cm'] is None
    assert row['crossing_opportunities'] == 0


def test_macro_equal_region_weight_and_partial_region_hit_not_total_miss():
    data = {'anchor': np.full(102, -1.), 'y': np.full((102, 3), 2.),
            'event': np.array([1] * 100 + [2, 2]), 'gauge': np.array([0] * 100 + [0, 1])}
    prediction = np.full((102, 3), 2.)
    prediction[-2] = 0
    prediction[-1] = 6
    result = audit(data, prediction)['horizons']['30']
    assert result['regional_macro_high_mae_cm'] == 1.5
    assert result['regional_macro_high_signed_error_cm'] == .5
    assert result['regional_groups_with_any_crossing_hit'] == 2
    assert result['regional_groups_with_zero_crossing_hits'] == 0
    assert result['crossing_misses'] == 1


def test_nonfinite_and_misaligned_inputs_rejected():
    with pytest.raises(ValueError):
        summarize_cases(np.array([0.]), np.array([np.nan]), np.array([0.]))
    with pytest.raises(ValueError):
        summarize_cases(np.array([0.]), np.array([0., 1.]), np.array([0.]))
