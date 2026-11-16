"""Post-fit error/estimated-bank audit. Reads research artifacts; never deploys."""
import argparse
import datetime
import json
from pathlib import Path

import numpy as np

from app.ml.event_forecast import HORIZONS, sha, utc


def summarize_cases(anchor, truth_delta, prediction_delta):
    """Crossing opportunities start below bank; ongoing high water is separate."""
    anchor = np.asarray(anchor)
    truth_delta = np.asarray(truth_delta)
    prediction_delta = np.asarray(prediction_delta)
    if not (anchor.shape == truth_delta.shape == prediction_delta.shape):
        raise ValueError('Shape mismatch')
    if not all(np.isfinite(v).all() for v in [anchor, truth_delta, prediction_delta]):
        raise ValueError('Non-finite audit input')
    error = prediction_delta - truth_delta
    high = anchor + truth_delta >= 0
    predicted_high = anchor + prediction_delta >= 0
    crossing = (anchor < 0) & high
    high_error = error[high]
    n = int(high.sum())
    return {
        'cases': len(anchor), 'high_cases': n,
        'context_mae_cm': float(np.abs(error).mean()) if len(error) else None,
        'context_signed_error_cm': float(error.mean()) if len(error) else None,
        'high_mae_cm': float(np.abs(high_error).mean()) if n else None,
        'high_signed_error_cm': float(high_error.mean()) if n else None,
        'high_underprediction_fraction': float((high_error < -1e-6).mean()) if n else None,
        'high_worst_underprediction_cm': float(np.maximum(-high_error, 0).max()) if n else None,
        'high_underprediction_p95_cm': float(np.quantile(np.maximum(-high_error, 0), .95)) if n else None,
        'high_hits': int((high & predicted_high).sum()),
        'high_misses': int((high & ~predicted_high).sum()),
        'proxy_false_positive_cases': int((~high & predicted_high).sum()),
        'crossing_opportunities': int(crossing.sum()),
        'crossing_hits': int((crossing & predicted_high).sum()),
        'crossing_misses': int((crossing & ~predicted_high).sum()),
        'ongoing_high_cases': int(((anchor >= 0) & high).sum()),
    }


def _average(rows, key):
    values = [row[key] for row in rows if row[key] is not None]
    return float(np.mean(values)) if values else None


def audit(data, prediction):
    """Equal gauges within regions, then equal regions; case counts stay counts."""
    prediction = np.asarray(prediction)
    if prediction.shape != data['y'].shape or prediction.shape[1] != 3:
        raise ValueError('Expected three-horizon predictions for every case')
    result = {'horizons': {}, 'regional_groups': {}}
    for j, horizon in enumerate(HORIZONS):
        total = summarize_cases(data['anchor'], data['y'][:, j], prediction[:, j])
        regions = []
        for event in sorted(set(data['event']) - {0}):
            gauges = {}
            group_mask = data['event'] == event
            for gauge in sorted(set(data['gauge'][group_mask])):
                mask = group_mask & (data['gauge'] == gauge)
                gauges[str(int(gauge))] = summarize_cases(data['anchor'][mask], data['y'][mask, j], prediction[mask, j])
            rows = list(gauges.values())
            region = {'gauge_metrics': gauges}
            for key in ['context_mae_cm', 'context_signed_error_cm', 'high_mae_cm',
                        'high_signed_error_cm', 'high_underprediction_fraction']:
                region[key] = _average(rows, key)
            region['high_cases'] = sum(r['high_cases'] for r in rows)
            region['crossing_opportunities'] = sum(r['crossing_opportunities'] for r in rows)
            region['crossing_hits'] = sum(r['crossing_hits'] for r in rows)
            region['gauge_groups_with_crossing_opportunities'] = sum(r['crossing_opportunities'] > 0 for r in rows)
            region['gauge_groups_with_any_crossing_hit'] = sum(r['crossing_hits'] > 0 for r in rows)
            result['regional_groups'].setdefault(str(int(event)), {})[str(horizon)] = region
            regions.append(region)
        for key in ['context_mae_cm', 'context_signed_error_cm', 'high_mae_cm',
                    'high_signed_error_cm', 'high_underprediction_fraction']:
            total['regional_macro_' + key] = _average(regions, key)
        total['regional_groups_with_high_targets'] = sum(r['high_cases'] > 0 for r in regions)
        total['regional_groups_with_crossing_opportunities'] = sum(r['crossing_opportunities'] > 0 for r in regions)
        total['regional_groups_with_any_crossing_hit'] = sum(r['crossing_hits'] > 0 for r in regions)
        total['regional_groups_with_zero_crossing_hits'] = sum(r['crossing_opportunities'] > 0 and r['crossing_hits'] == 0 for r in regions)
        result['horizons'][str(horizon)] = total
    return result


def run(dataset, models, output):
    if output.exists():
        raise ValueError('Refusing to overwrite an existing audit directory')
    evaluation = json.loads((models / 'evaluation.json').read_text())
    protocol = json.loads((dataset / 'split-protocol.json').read_text())
    inventory = json.loads((dataset / 'inventory.json').read_text())
    assert sha(dataset / 'split-protocol.json') == evaluation['dataset_protocol_sha256']
    assert sha(models / 'model.json') == evaluation['model_json_sha256']
    roles = ['validation', 'calibration', 'test']
    data = {role: dict(np.load(dataset / (role + '.npz'))) for role in roles}
    results, hashes = {}, {}
    for name in evaluation['models_evaluated']:
        path = models / (name + '-predictions.npz')
        hashes[name] = sha(path)
        cached = dict(np.load(path))
        results[name] = {}
        for role in roles:
            results[name][role] = audit(data[role], cached[role])
            for h in HORIZONS:
                old = evaluation['scores'][name][role]['horizons'][str(h)]
                new = results[name][role]['horizons'][str(h)]
                assert new['high_misses'] == old['proxy_threshold_misses']
                assert new['high_hits'] == old['proxy_threshold_hits']
                assert new['proxy_false_positive_cases'] == old['proxy_threshold_false_alarms']
                macro = new['regional_macro_high_mae_cm']
                assert (macro is None and old['regional_high_water_mae_cm'] is None) or np.isclose(macro, old['regional_high_water_mae_cm'])
    groups = []
    for group in inventory['regional_groups']:
        if protocol['regional_group_roles'][str(group['id'])] != 'test':
            continue
        members = [event for event in inventory['all_episodes'] if event['id'] in group['members']]
        groups.append({**group, 'start_utc': utc(group['start']), 'end_utc': utc(group['end']),
                       'retained_source_episodes': len(members),
                       'source_episodes_with_censored_boundary': sum(e['left_censored'] or e['right_censored'] for e in members)})
    report = {
        'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'post_fit_descriptive_audit': True, 'selection_unchanged': evaluation['selected_model'],
        'evaluation_sha256': sha(models / 'evaluation.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'dataset_sha256': {role: sha(dataset / (role + '.npz')) for role in roles},
        'cached_prediction_sha256': hashes, 'test_group_inventory': groups,
        'gauge_index': protocol['rain_pairings'], 'models': results,
        'definitions': {
            'error_sign': 'prediction minus observation; negative means underprediction',
            'threshold': 'zero relative to provider estimated bank elevation, not verified flooding',
            'crossing_opportunity': 'observed origin below estimated bank and future target at/above bank; endpoint proxy, not reconstructed first crossing',
            'macro_weight': 'equal gauges with eligible observations within each regional group, then equal eligible regional groups',
            'regional_any_hit': 'at least one crossing-opportunity prediction succeeds; does not imply every gauge/episode was detected or timely warning',
            'case_counts': 'correlated origins/horizons; not independent incidents',
            'grouping': 'source episodes merged regionally with 6h padding and 24h gap, not proven independent meteorological storms',
            'quiet_group_zero': 'included in pooled case counts, excluded from regional macro averages',
        },
        'limitations': ['No threshold, model parameters or validation choice retuned after observing test data',
                        'Only two usable test regional groups with high targets; one validation group and zero calibration groups',
                        'Prepared cases require rainfall/history coverage; absent sampled high targets do not establish absence of an actual source episode',
                        'No event-independent confidence guarantee or local Station1 transfer validation',
                        'No first-crossing lead-time claim: hourly origins, target asof tolerance and censored source boundaries limit such inference'],
        'publication_eligible': False, 'station1_qualified': False, 'runtime_modified': False,
    }
    output.mkdir(parents=True)
    (output / 'audit.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    for name in ['persistence', 'rate', 'ridge_rain', 'lstm_rain']:
        print(json.dumps({'model': name, 'test': results[name]['test']['horizons']}))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', type=Path, required=True)
    parser.add_argument('--models', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.dataset, args.models, args.output)
