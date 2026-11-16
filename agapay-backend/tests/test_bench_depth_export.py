"""Synthetic software fixtures only; no field or hardware acceptance."""
import csv,hashlib,json,sqlite3
from datetime import datetime,timedelta,timezone
import pytest
from app.ml import bench_depth,water_depth


def fixture_snapshot(tmp_path):
    path=tmp_path/'synthetic-bench.sqlite3';start=datetime(2026,1,1,tzinfo=timezone.utc);config='a'*64
    with sqlite3.connect(path) as db:
        db.executescript('''CREATE TABLE station_configurations(installation TEXT,validation_status TEXT,config_hash TEXT);
            CREATE TABLE telemetry(id INTEGER PRIMARY KEY,station_id TEXT,recorded_at TEXT,received_at TEXT,water_depth_cm REAL,sensor_quality TEXT,applied_config_hash TEXT);
            CREATE TABLE telemetry_provenance(telemetry_id INTEGER,source_class TEXT,stream TEXT);''')
        db.execute('INSERT INTO station_configurations VALUES(?,?,?)',(json.dumps({'datum':'Synthetic test bench datum'}),'prototype',config))
        for i in range(24*60):
            at=start+timedelta(minutes=i,seconds=15)
            db.execute('INSERT INTO telemetry VALUES(?,?,?,?,?,?,?)',(i+1,'BENCH_FIXTURE',at.isoformat(),(at+timedelta(seconds=1)).isoformat(),10+i*.002,'valid',config))
            db.execute('INSERT INTO telemetry_provenance VALUES(?,?,?)',(i+1,'physical_device','operational'))
    return path,config


def test_read_only_export_closes_bins_preserves_source_and_uses_chronological_partitions(tmp_path):
    snapshot,config=fixture_snapshot(tmp_path);before=hashlib.sha256(snapshot.read_bytes()).hexdigest();csv_path=tmp_path/'observations.csv'
    card,coverage=bench_depth.export(snapshot,config,csv_path)
    rows=list(csv.DictReader(csv_path.open(encoding='utf-8')))
    assert card.source_class=='physical_bench' and coverage['missing_minutes']==0
    assert all(bench_depth.utc(r['available_at'])>=bench_depth.utc(r['measured_at']) for r in rows)
    assert [r['partition'] for r in rows]==sorted([r['partition'] for r in rows],key=['train','calibration','test'].index)
    assert hashlib.sha256(snapshot.read_bytes()).hexdigest()==before
    bundle,report=bench_depth.train(csv_path,card)
    assert report['evaluation']['model']['30']['count']>0 and report['publication_eligible'] is False
    assert min(water_depth.stamp(r['origin']) for r in bundle['test_cases'])>card.training_cutoff+timedelta(minutes=90)
    with pytest.raises(ValueError,match='physical bench'):water_depth.validate_bundle(bundle,approval=True)
    with pytest.raises(FileExistsError):bench_depth.export(snapshot,config,csv_path)


def test_unknown_configuration_cannot_be_relabelled_as_bench(tmp_path):
    snapshot,_=fixture_snapshot(tmp_path)
    with pytest.raises(ValueError,match='prototype'):bench_depth.export(snapshot,'b'*64,tmp_path/'out.csv')
