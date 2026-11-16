"""Produce a source-only historical forecast from saved models and past features."""
import argparse,json
from pathlib import Path
import numpy as np
from app.ml.event_benchmark import forecast
from app.ml.event_forecast import utc,sha


def replay(dataset,model_dir,role='test',case=0):
    protocol=json.loads((dataset/'split-protocol.json').read_text());values=dict(np.load(dataset/(role+'.npz')))
    bundle=json.loads((model_dir/'model.json').read_text())
    if not 0<=case<len(values['x']):raise ValueError('Case outside source dataset')
    gauge=protocol['rain_pairings'][int(values['gauge'][case])]['gauge']
    bank=next(r['bank_cmAOD'] for r in protocol['measurement_semantics'] if r['gauge']==gauge)
    result=forecast(model_dir,values['x'][case],gauge,bank,int(values['t'][case]),int(values['measured'][case]))
    return {'source_gauge':gauge,'origin_utc':utc(values['t'][case]),'measured_at_utc':utc(values['measured'][case]),
            'model_used':bundle.get('candidate_name',bundle.get('selected_model','source_model')),
            'validation_selected_model':bundle.get('selected_model'),
            'is_validation_selected':bundle.get('is_validation_selected',True),
            'current_source_elevation_cmAOD':float(bank+values['x'][case,-1,0]),
            'forecasts':result,'model_json_sha256':sha(model_dir/'model.json'),
            'historical_replay_not_live_station1':True,'publication_eligible':False,'station1_qualified':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--model',type=Path,required=True)
    p.add_argument('--role',choices=['validation','calibration','test'],default='test');p.add_argument('--case',type=int,default=0)
    a=p.parse_args();print(json.dumps(replay(a.dataset,a.model,a.role,a.case),indent=2))
