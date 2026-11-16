"""Read-only bench export and chronological candidate evaluation; never publishes.

Minute medians end at the UTC minute boundary. Availability is no earlier than
that boundary and the latest source receipt. Missing minutes are not filled.
Four-hour blocks are evaluation blocks, not independent flood incidents.
"""
import argparse,csv,hashlib,json,sqlite3
from collections import defaultdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
from statistics import median
from app.forecast_schemas import ModelCard
from app.ml import water_depth


def utc(value):
    at=datetime.fromisoformat(value.replace('Z','+00:00'))
    return at.replace(tzinfo=timezone.utc) if at.tzinfo is None else at.astimezone(timezone.utc)


def export(snapshot,configuration_hash,destination):
    snapshot=Path(snapshot).resolve();destination=Path(destination)
    if not snapshot.is_file():raise ValueError('An existing immutable SQLite snapshot is required')
    with sqlite3.connect(snapshot.as_uri()+'?mode=ro',uri=True) as db:
        config=db.execute('SELECT installation,validation_status FROM station_configurations WHERE config_hash=?',(configuration_hash,)).fetchone()
        if not config or config[1]!='prototype':raise ValueError('Choose an explicitly prototype bench configuration')
        installation=json.loads(config[0]);bins=defaultdict(list)
        for station,measured,received,depth,quality in db.execute('''SELECT t.station_id,t.recorded_at,t.received_at,t.water_depth_cm,t.sensor_quality
            FROM telemetry t JOIN telemetry_provenance p ON p.telemetry_id=t.id
            WHERE t.applied_config_hash=? AND p.source_class='physical_device' AND p.stream='operational'
            ORDER BY t.recorded_at,t.id''',(configuration_hash,)):
            at=utc(measured);minute=at.replace(second=0,microsecond=0)+timedelta(minutes=1)
            bins[minute].append((station,utc(received),depth,quality))
    if len(bins)<12*60:raise ValueError('At least twelve hours of observed minute bins are required')
    times=sorted(bins);anchor=times[0];blocks=sorted({int((at-anchor).total_seconds()//14400) for at in times})
    if len(blocks)<4:raise ValueError('Insufficient chronological blocks for train/calibration/test separation')
    train_end=max(1,int(len(blocks)*.6));cal_end=max(train_end+1,int(len(blocks)*.8))
    if cal_end>=len(blocks):cal_end=len(blocks)-1
    assignments={block:('train' if i<train_end else 'calibration' if i<cal_end else 'test') for i,block in enumerate(blocks)}
    rows=[]
    for at in times:
        observed=bins[at];stations={r[0] for r in observed}
        if len(stations)!=1:raise ValueError('Export one physical station only')
        valid=[r[2] for r in observed if r[3]=='valid' and r[2] is not None]
        quality='valid' if len(valid)==len(observed) else 'invalid'
        block=int((at-anchor).total_seconds()//14400)
        rows.append(dict(station_id=observed[0][0],event_id=f'bench-block-{block:03d}',partition=assignments[block],
            measured_at=at.isoformat(),available_at=max(at,max(r[1] for r in observed)).isoformat(),
            depth_cm=median(valid) if quality=='valid' else '',quality=quality,source_class='physical_bench',
            datum=installation['datum'],units='cm',configuration_hash=configuration_hash))
    with destination.open('x',newline='',encoding='utf-8') as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    card=ModelCard(station_id=rows[0]['station_id'],datum=installation['datum'],configuration_hash=configuration_hash,
        source_class='physical_bench',data_license='Owner-authorized private AGAPAY defense research; redistribution not established',
        provenance='Actual authenticated ESP32 cardboard-bench observations; closed-minute medians from a read-only SQLite snapshot',
        calibration_history='Prototype installation only. Configuration boundaries are not pooled; river calibration is unavailable.',
        training_cutoff=max(utc(r['available_at']) for r in rows if r['partition']=='train'),
        limitations='Cardboard proxy; blocks are temporal evaluation units, not independent flood events. No field flood-warning validation.',
        dataset_sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
    return card,dict(source_snapshot_sha256=hashlib.sha256(snapshot.read_bytes()).hexdigest(),minute_bins=len(rows),
        first_at=times[0].isoformat(),last_at=times[-1].isoformat(),blocks=assignments,
        missing_minutes=int((times[-1]-times[0]).total_seconds()/60)+1-len(rows),
        aggregation='Closed-minute median; no interpolation; availability=max(bin end, latest receipt)',
        physical_meaning='Cardboard-derived bench depth; not river water level')


def train(csv_path,card):
    import numpy as np
    examples,events=water_depth.prepare(Path(csv_path),card,allow_incomplete=True)
    if len(examples['train'])<12:raise ValueError('Insufficient training origins: '+str(len(examples['train'])))
    x=np.array([[1,*r['features']] for r in examples['train']]);y=np.array([[v-r['features'][0] for v in r['targets']] for r in examples['train']])
    weights=np.linalg.solve(x.T@x+np.diag([0,1,1]),x.T@y).T.tolist()
    bundle=dict(card=card.model_dump(mode='json'),feature_version=water_depth.FEATURE_VERSION,
        weights=weights,train_events=events,test_cases=examples['test'])
    if not examples['test']:
        return bundle,dict(model_id=water_depth.digest(bundle),algorithm='Fixed ridge depth/rate candidate; not LSTM',
            model_fitted=True,status='insufficient_data',horizons_minutes=list(water_depth.HORIZONS),
            counts={k:len(v) for k,v in examples.items()},evaluation=None,publication_eligible=False,
            publication_blocker='No complete chronological held-out origins; no test metrics or forecast qualification are available',
            no_automatic_registration_or_publication=True)
    _,evaluation=water_depth.validate_bundle(bundle)
    residuals={}
    for i,h in enumerate(water_depth.HORIZONS):
        errors=sorted(abs(water_depth.values(weights,r['features'])[i]-r['targets'][i]) for r in examples['test'])
        residuals[str(h)]={'median_absolute_error_cm':float(np.median(errors)),'p90_absolute_error_cm':float(np.quantile(errors,.9)),
            'notice':'Descriptive held-out errors; not a calibrated predictive interval'}
    approval_reason=None
    try:water_depth.validate_bundle(bundle,approval=True)
    except ValueError as error:approval_reason=str(error)
    if approval_reason is None:raise AssertionError('Bench-only candidate must never pass field approval')
    return bundle,dict(model_id=water_depth.digest(bundle),algorithm='Fixed ridge depth/rate candidate; not LSTM',
        horizons_minutes=list(water_depth.HORIZONS),counts={k:len(v) for k,v in examples.items()},evaluation=evaluation,
        held_out_error_distribution=residuals,publication_eligible=False,publication_blocker=approval_reason,
        field_uncertainty='Unqualified: insufficient independent field/calibration events and no field-reviewed datum',
        no_automatic_registration_or_publication=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--snapshot',required=True,type=Path)
    parser.add_argument('--configuration-hash',required=True);parser.add_argument('--output',required=True,type=Path);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    card,coverage=export(args.snapshot,args.configuration_hash,args.output/'observations.csv')
    (args.output/'model-card.json').write_text(card.model_dump_json(indent=2),encoding='utf-8')
    report={'coverage':coverage,'source_class':'physical_bench','publication_eligible':False}
    try:
        bundle,result=train(args.output/'observations.csv',card);report.update(result)
        name='candidate.json' if result.get('evaluation') else 'unqualified-training-artifact.json'
        (args.output/name).write_text(json.dumps(bundle,indent=2,allow_nan=False),encoding='utf-8')
    except ValueError as error:report.update(status='insufficient_data',reason=str(error))
    (args.output/'evaluation.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps(report))

if __name__=='__main__':main()
