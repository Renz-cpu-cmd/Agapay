"""Offline open-data LSTM experiment. Never registers a model or writes telemetry.

Each water record retains its SOURCE measurement/datum, not Station 1 depth.
No model produced here is an operational AGAPAY forecast artifact.
"""
import argparse
import csv
import hashlib
import json
import math
import platform
import random
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

API = 'https://api.waterdata.usgs.gov/ogcapi/v0/collections'
SITE = 'USGS-02336300'
SERIES = {'stage': ('00065', 'ft', '2b9543799fe04eda97e45de0be703e8e'),
          'rain': ('00045', 'in', 'd22be988191e4064b1418a9ea9e1bace')}
STEP = 15 * 60
HORIZONS = (30, 60, 90)
LOOKBACK = 96  # 24 hours of genuine 15-minute observations


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stamp(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Timezone is required')
    return int(dt.timestamp())


def read_url(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'https' or parsed.hostname != 'api.waterdata.usgs.gov':
        raise ValueError('Only the official USGS API is allowed')
    request = urllib.request.Request(url, headers={'User-Agent': 'AGAPAY-open-hydro-research/1.0'})
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = response.read(40_000_001)
    if len(payload) > 40_000_000:
        raise ValueError('Response exceeds the research download bound')
    return payload


def normalize(features, kind, start, end):
    """Keep actual timestamps, units, quality labels and gaps. Never fill zeros."""
    parameter, unit, series_id = SERIES[kind]
    values = {}
    quality = Counter()
    rejected = 0
    for feature in features:
        p = feature['properties']
        if (p['monitoring_location_id'], p['parameter_code'], p['unit_of_measure'], p['time_series_id']) != (SITE, parameter, unit, series_id):
            raise ValueError('Source series or units changed; review metadata')
        t = stamp(p['time'])
        if not start <= t <= end:
            raise ValueError('API returned a value outside the requested interval')
        try:
            value = float(p['value'])
        except (TypeError, ValueError):
            rejected += 1
            continue
        if not math.isfinite(value) or value <= -999 or (kind == 'rain' and value < 0):
            rejected += 1
            continue
        if t in values:
            raise ValueError('Duplicate source timestamp requires manual review')
        values[t] = value * (30.48 if kind == 'stage' else 25.4)
        quality[str(p.get('approval_status'))] += 1
    return values, dict(quality), rejected


def fetch(out, start, end):
    out.mkdir(parents=True, exist_ok=False)
    begin, finish = stamp(start), stamp(end)
    if not begin < finish or finish > int(datetime.now(timezone.utc).timestamp()):
        raise ValueError('Use a historical interval')
    requests, normalized, quality = [], {}, {}
    metadata = read_url(API + '/time-series-metadata/items?' + urllib.parse.urlencode({'f': 'json', 'monitoring_location_id': SITE, 'limit': 100}))
    (out / 'metadata.json').write_bytes(metadata)
    meta = {f['properties']['id']: f['properties'] for f in json.loads(metadata)['features']}
    assert meta[SERIES['rain'][2]]['computation_identifier'] == 'Decumulated'
    assert meta[SERIES['stage'][2]]['computation_identifier'] == 'Instantaneous'
    for kind, (parameter, _, series_id) in SERIES.items():
        query = {'f': 'json', 'monitoring_location_id': SITE, 'parameter_code': parameter,
                 'time_series_id': series_id, 'time': start + '/' + end,
                 'limit': 10000, 'sortby': 'time'}
        url = API + '/continuous/items?' + urllib.parse.urlencode(query)
        features = []
        seen = set()
        page = 0
        while url:
            if url in seen or page >= 12:
                raise ValueError('Unexpected pagination')
            seen.add(url)
            payload = read_url(url)
            name = f'{kind}-{page:02d}.json'
            (out / name).write_bytes(payload)
            document = json.loads(payload)
            features.extend(document['features'])
            requests.append({'url': url, 'file': name, 'sha256': sha(out / name), 'rows': len(document['features'])})
            url = next((link['href'] for link in document.get('links', []) if link.get('rel') == 'next'), None)
            page += 1
        normalized[kind], labels, rejected = normalize(features, kind, begin, finish)
        quality[kind] = {'approval_status': labels, 'rejected_values': rejected}
        print(json.dumps({'downloaded': kind, 'valid_rows': len(normalized[kind]), 'quality': quality[kind]}), flush=True)
    paired = sorted(set(normalized['stage']) & set(normalized['rain']))
    if len(paired) < 3000:
        raise ValueError('Insufficient genuinely paired samples')
    with (out / 'paired.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['timestamp_utc', 'source_stage_cm', 'rain_interval_mm'])
        for t in paired:
            writer.writerow([datetime.fromtimestamp(t, timezone.utc).isoformat(), normalized['stage'][t], normalized['rain'][t]])
    manifest = {'site': SITE, 'site_name': 'Peachtree Creek at Atlanta, Georgia, USA',
                'source': 'USGS continuous observations', 'requested_start': start, 'requested_end': end,
                'retrieved_at': datetime.now(timezone.utc).isoformat(), 'requests': requests,
                'metadata_sha256': sha(out / 'metadata.json'), 'paired_csv_sha256': sha(out / 'paired.csv'),
                'paired_rows': len(paired), 'step_seconds': STEP,
                'gap_count': sum(b - a != STEP for a, b in zip(paired, paired[1:])),
                'quality': quality, 'license': 'USGS-produced data: U.S. public domain; credit USGS',
                'license_url': 'https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits',
                'stage_semantics': 'Height above the USGS gauge datum, not inundation depth or AGAPAY Station 1 depth',
                'rain_semantics': 'Decumulated precipitation total for the source interval, inches converted to mm',
                'station1_qualified': False}
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest


def split_ranges(times):
    """Four chronological time partitions. Every window stays within one partition."""
    first, last = int(times[0]), int(times[-1]) + STEP
    duration = last - first
    cuts = [first] + [first + int(duration * f) for f in (.60, .75, .85)] + [last]
    return dict(zip(['train', 'validation', 'calibration', 'test'], zip(cuts, cuts[1:])))


def windows(times, data, start, end, lookback=LOOKBACK):
    import numpy as np
    x, y, origins, anchors = [], [], [], []
    offsets = [h // 15 for h in HORIZONS]
    for i in range(lookback - 1, len(times) - max(offsets)):
        left, right = i - lookback + 1, i + max(offsets)
        if times[left] < start or times[right] >= end:
            continue
        if not np.all(np.diff(times[left:right + 1]) == STEP):
            continue
        x.append(data[left:i + 1])
        anchors.append(data[i, 0])
        y.append([data[i + offset, 0] - data[i, 0] for offset in offsets])
        origins.append(times[i])
    return (np.asarray(x, dtype=np.float32), np.asarray(y, dtype=np.float32),
            np.asarray(origins, dtype=np.int64), np.asarray(anchors, dtype=np.float32))


def metrics(truth, prediction):
    import numpy as np
    error = prediction - truth
    denominator = np.sum((truth - np.mean(truth)) ** 2)
    return {'mae_cm': float(np.mean(np.abs(error))), 'rmse_cm': float(np.sqrt(np.mean(error ** 2))),
            'r2': float(1 - np.sum(error ** 2) / denominator) if denominator > 0 else None}


def source_identity(manifest):
    """Foreign public observations keep their actual source, never Station 1."""
    source,site=manifest.get('source'),manifest.get('site','')
    if not ((source=='USGS continuous observations' and site.startswith('USGS-')) or
            (source=='Blue Heart public observations' and site.startswith('BLUE_HEART_'))):
        raise ValueError('Unsupported or relabeled public source')
    return {'source_site':site,'source_provider':source,
            'source_stage_semantics':manifest['stage_semantics'],
            'source_rain_semantics':manifest['rain_semantics']}


def train(dataset, out, epochs=20, seed=20261115):
    import numpy as np
    import torch
    from torch import nn
    if not 1 <= epochs <= 100:
        raise ValueError('Epoch count must be bounded')
    manifest = json.loads((dataset / 'manifest.json').read_text())
    identity=source_identity(manifest)
    assert manifest['paired_csv_sha256'] == sha(dataset / 'paired.csv')
    assert manifest['metadata_sha256'] == sha(dataset / 'metadata.json')
    assert all(sha(dataset / r['file']) == r['sha256'] for r in manifest['requests'])
    out.mkdir(parents=True, exist_ok=False)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    with (dataset / 'paired.csv').open(encoding='utf-8') as handle:
        records = list(csv.DictReader(handle))
    times = np.asarray([stamp(r['timestamp_utc']) for r in records], dtype=np.int64)
    data = np.asarray([[float(r['source_stage_cm']), float(r['rain_interval_mm'])] for r in records], dtype=np.float32)
    assert np.all(np.diff(times) > 0) and np.all(np.isfinite(data))
    splits = split_ranges(times)
    prepared = {key: windows(times, data, *interval) for key, interval in splits.items()}
    assert all(len(v[0]) >= 100 for v in prepared.values()), 'Too few complete windows in a chronological partition'
    train_rows = data[(times >= splits['train'][0]) & (times < splits['train'][1])]
    mean, std = train_rows.mean(axis=0), np.maximum(train_rows.std(axis=0), 1e-6)
    target_scale = np.maximum(prepared['train'][1].std(axis=0), 1.)

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.lstm = nn.LSTM(2, 32, batch_first=True)
            self.head = nn.Linear(32, 3)

        def forward(self, value):
            sequence, _ = self.lstm(value)
            return self.head(sequence[:, -1])

    model = Model()
    optimizer = torch.optim.Adam(model.parameters(), lr=.001)
    tx = torch.from_numpy((prepared['train'][0] - mean) / std)
    ty = torch.from_numpy(prepared['train'][1] / target_scale)
    vx = torch.from_numpy((prepared['validation'][0] - mean) / std)
    vy = torch.from_numpy(prepared['validation'][1] / target_scale)
    losses, best, best_epoch = [], math.inf, 0
    checkpoint = out / 'weights.pt'
    for epoch in range(epochs):
        model.train()
        permutation = torch.randperm(len(tx))
        for batch in permutation.split(128):
            optimizer.zero_grad()
            loss = nn.functional.mse_loss(model(tx[batch]), ty[batch])
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.)
            optimizer.step()
        model.eval()
        with torch.no_grad():
            validation = sum(nn.functional.mse_loss(model(x), y, reduction='sum').item() for x, y in zip(vx.split(128), vy.split(128))) / vy.numel()
        losses.append({'epoch': epoch + 1, 'validation_normalized_mse': validation})
        if validation < best:
            best, best_epoch = validation, epoch + 1
            torch.save(model.state_dict(), checkpoint)
        print(json.dumps(losses[-1]), flush=True)
    model.load_state_dict(torch.load(checkpoint, map_location='cpu', weights_only=True))
    model.eval()

    def predict(x):
        with torch.no_grad():
            return torch.cat([model(batch) for batch in torch.from_numpy((x - mean) / std).split(128)]).numpy() * target_scale

    calibration = prepared['calibration']
    q = np.quantile(np.abs(predict(calibration[0]) - calibration[1]),
                    min(1., math.ceil((len(calibration[0]) + 1) * .9) / len(calibration[0])), axis=0, method='higher')
    test_x, test_y, test_times, anchors = prepared['test']
    prediction = predict(test_x)
    # Trend uses only the nine recorded stage values ending at the origin (2h).
    grid = np.arange(-8, 1, dtype=np.float32) * 15
    centered = grid - grid.mean()
    slopes = (test_x[:, -9:, 0] @ centered) / (centered @ centered)
    baseline = {'persistence': np.zeros_like(test_y), 'causal_2h_trend': slopes[:, None] * np.asarray(HORIZONS)[None, :]}
    results = {}
    for j, h in enumerate(HORIZONS):
        truth = anchors + test_y[:, j]
        result = {name: metrics(truth, anchors + p[:, j]) for name, p in {'lstm': prediction, **baseline}.items()}
        result['lstm']['mae_skill_vs_persistence'] = 1 - result['lstm']['mae_cm'] / result['persistence']['mae_cm'] if result['persistence']['mae_cm'] else None
        result['empirical_90pct_interval'] = {'half_width_cm': float(q[j]),
            'test_coverage': float(np.mean(np.abs(prediction[:, j] - test_y[:, j]) <= q[j]))}
        high = truth >= np.quantile(train_rows[:, 0], .90)
        result['high_stage_subset'] = {'threshold_from_train_cm': float(np.quantile(train_rows[:, 0], .90)),
                                      'test_count': int(high.sum()),
                                      'lstm': metrics(truth[high], (anchors + prediction[:, j])[high]) if high.any() else None,
                                      'persistence': metrics(truth[high], anchors[high]) if high.any() else None}
        results[str(h)] = result
    with (out / 'heldout_predictions.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['origin_utc', 'horizon_minutes', 'observed_stage_cm', 'lstm_stage_cm', 'persistence_stage_cm', 'causal_trend_stage_cm'])
        for i, origin in enumerate(test_times):
            for j, h in enumerate(HORIZONS):
                writer.writerow([datetime.fromtimestamp(int(origin), timezone.utc).isoformat(), h,
                                 float(anchors[i] + test_y[i, j]), float(anchors[i] + prediction[i, j]),
                                 float(anchors[i]), float(anchors[i] + baseline['causal_2h_trend'][i, j])])
    report = {'model': 'LSTM(2 inputs,32 hidden,1 layer) + Linear(32,3); direct residual stage forecasts',
              **identity, 'seed': seed, 'epochs_run': epochs, 'selected_epoch': best_epoch,
              'horizons_minutes': list(HORIZONS), 'lookback_hours': 24, 'step_minutes': 15,
              'features': [manifest['stage_semantics'], manifest['rain_semantics']],
              'training_only_feature_mean': mean.tolist(), 'training_only_feature_std': std.tolist(),
              'training_only_target_scale': target_scale.tolist(), 'partitions': {
                  key: {'start_utc': datetime.fromtimestamp(a, timezone.utc).isoformat(),
                        'end_exclusive_utc': datetime.fromtimestamp(b, timezone.utc).isoformat(),
                        'complete_windows': len(prepared[key][0])} for key, (a, b) in splits.items()},
              'leakage_controls': ['Every history and all three targets stay within their own time partition',
                                   'No interpolation, forward fill, missing-rain zero fill or future rainfall inputs',
                                   'Scalers fit training rows only; model selected on validation only',
                                   'Interval widths from separate calibration partition; test used once after selection'],
              'heldout_metrics': results, 'validation_history': losses,
              'dataset_manifest_sha256': sha(dataset / 'manifest.json'), 'weights_sha256': sha(checkpoint),
              'heldout_predictions_sha256': sha(out / 'heldout_predictions.csv'),
              'environment': {'python': platform.python_version(), 'torch': torch.__version__, 'numpy': np.__version__, 'threads': 2},
              'publication_eligible': False, 'station1_qualified': False,
              'limitations': ['One foreign catchment and limited seasonal coverage; not local river validation',
                              'Source stage datum cannot be relabeled as AGAPAY water depth',
                              manifest.get('quality_caveat','Provisional source observations retain their quality labels in the dataset manifest'),
                              'Serial dependence makes nominal intervals experimental, not a safety guarantee',
                              'No rainfall-only Station 1 transfer, automatic deployment or alert qualification'],
              'finished_at': datetime.now(timezone.utc).isoformat()}
    (out / 'evaluation.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    download = commands.add_parser('fetch')
    download.add_argument('--out', type=Path, required=True)
    download.add_argument('--start', required=True)
    download.add_argument('--end', required=True)
    fitting = commands.add_parser('train')
    fitting.add_argument('--dataset', type=Path, required=True)
    fitting.add_argument('--out', type=Path, required=True)
    fitting.add_argument('--epochs', type=int, default=20)
    args = parser.parse_args()
    result = fetch(args.out, args.start, args.end) if args.command == 'fetch' else train(args.dataset, args.out, args.epochs)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
