"""Train, compare and replay SOURCE forecasts; has no database/API deployment path."""
import argparse,datetime,json,math,random
from pathlib import Path
import numpy as np
from app.ml.event_forecast import HORIZONS,PROTOCOL,sha,utc


def normalization(x):
    mean=np.zeros(x.shape[-1],dtype=np.float32);scale=np.ones_like(mean)
    for col,mask in [(0,2),(1,3)]:
        valid=x[:,:,col][x[:,:,mask]==1]
        mean[col]=valid.mean();scale[col]=max(float(valid.std()),1e-3)
    for col in [4,5]:mean[col]=x[:,:,col].mean();scale[col]=max(float(x[:,:,col].std()),1.)
    return mean,scale


def encode(x,mean,scale,rain=True):
    result=(x-mean)/scale
    result[:,:,0]=np.where(x[:,:,2]==1,result[:,:,0],0.)
    result[:,:,1]=np.where(x[:,:,3]==1,result[:,:,1],0.)
    return result.astype(np.float32) if rain else result[:,:,[0,2,4]].astype(np.float32)


def region_errors(data,prediction,high_only=False):
    result={};truth=data['anchor'][:,None]+data['y']
    errors=np.abs(prediction-data['y'])
    for event in sorted(set(data['event'])-{0}):
        gauges=[]
        for gauge in sorted(set(data['gauge'][data['event']==event])):
            mask=(data['event']==event)&(data['gauge']==gauge)
            values=[]
            for j in range(3):
                keep=mask & (truth[:,j]>=0) if high_only else mask
                values.append(float(errors[keep,j].mean()) if keep.any() else None)
            gauges.append(values)
        row=[]
        for j in range(3):
            v=[r[j] for r in gauges if r[j] is not None]
            row.append(float(np.mean(v)) if v else None)
        result[str(int(event))]=row
    return {k:v for k,v in result.items() if any(a is not None for a in v)}


def event_objective(data,pred):
    # Equal regional-event weight; within an event, equal gauge weight.
    event=region_errors(data,pred)
    rows=[value for row in event.values() for value in row if value is not None]
    context=float(np.mean(rows)) if rows else float(np.abs(pred-data['y']).mean())
    high=region_errors(data,pred,True)
    high_values=[v for row in high.values() for v in row if v is not None]
    return .5*context+.5*float(np.mean(high_values)) if high_values else context


def assert_lineage(data,interval):
    """Masks and actual observation ages certify past-only inputs inside the fold."""
    a,b=interval;x=data['x'];origins=data['t'];grid=origins[:,None]-(23-np.arange(24))[None,:]*900
    for col in [2,3]:
        if not np.isin(x[:,:,col],[0,1]).all():raise ValueError('Invalid observation mask')
    for mask,age,lag in [(2,4,0),(3,5,900)]:
        observed=grid-lag-np.rint(x[:,:,age]*60).astype(np.int64)
        valid=x[:,:,mask]==1
        if not np.all(observed[valid]>=a) or not np.all(observed[valid]<=np.broadcast_to(origins[:,None],grid.shape)[valid]):
            raise ValueError('Input observation crosses a partition or origin')
    if not np.all(origins+5400<b):raise ValueError('Future target crosses partition')
    return {'cases':len(origins),'past_only_inputs':True,'within_partition':True}


def rate_prediction(data):
    x=data['x'][:,-9:];mask=x[:,:,2];time=np.arange(-8,1)*15
    count=mask.sum(axis=1);tx=(mask*time).sum(axis=1)/np.maximum(count,1)
    vx=(mask*x[:,:,0]).sum(axis=1)/np.maximum(count,1)
    numerator=(mask*(time[None,:]-tx[:,None])*(x[:,:,0]-vx[:,None])).sum(axis=1)
    denominator=(mask*(time[None,:]-tx[:,None])**2).sum(axis=1)
    slope=np.divide(numerator,denominator,out=np.zeros_like(numerator),where=(denominator>0)&(count>=3))
    return slope[:,None]*np.asarray(HORIZONS)[None,:]


def score(data,prediction):
    truth=data['anchor'][:,None]+data['y'];error=prediction-data['y']
    high=region_errors(data,prediction,True);context=region_errors(data,prediction)
    result={}
    for j,h in enumerate(HORIZONS):
        keep=truth[:,j]>=0
        observed_high=keep;predicted_high=(data['anchor']+prediction[:,j])>=0
        event_high=[v[j] for v in high.values() if v[j] is not None]
        event_context=[v[j] for v in context.values() if v[j] is not None]
        result[str(h)]={'all_mae_cm':float(np.abs(error[:,j]).mean()),'all_rmse_cm':float(np.sqrt((error[:,j]**2).mean())),
            'high_water_cases':int(keep.sum()),'high_water_point_mae_cm':float(np.abs(error[keep,j]).mean()) if keep.any() else None,
            'regional_high_water_mae_cm':float(np.mean(event_high)) if event_high else None,
            'regional_high_water_events':len(event_high),'regional_context_mae_cm':float(np.mean(event_context)) if event_context else None,
            'proxy_threshold_hits':int((observed_high&predicted_high).sum()),'proxy_threshold_misses':int((observed_high&~predicted_high).sum()),
            'proxy_threshold_false_alarms':int((~observed_high&predicted_high).sum())}
    return {'horizons':result,'regional_high_water_errors':high,'regional_context_errors':context}


def model_factory(inputs):
    import torch
    from torch import nn
    class Model(nn.Module):
        def __init__(self):
            super().__init__();self.lstm=nn.LSTM(inputs,32,batch_first=True);self.head=nn.Linear(32,3)
            nn.init.zeros_(self.head.weight);nn.init.zeros_(self.head.bias)
        def forward(self,x):
            result,_=self.lstm(x);return self.head(result[:,-1])
    return Model()


def bootstrap_skill(data,pred,baseline,seed):
    a=region_errors(data,pred,True);b=region_errors(data,baseline,True)
    common=[k for k in a if k in b]
    if not common:return {'events':0,'interval':None}
    av=np.array([[np.nan if v is None else v for v in a[k]] for k in common]);bv=np.array([[np.nan if v is None else v for v in b[k]] for k in common])
    rng=np.random.default_rng(seed);samples=[]
    for _ in range(1000):
        ix=rng.integers(0,len(common),len(common));den=np.nanmean(bv[ix],axis=0)
        samples.append(np.divide(den-np.nanmean(av[ix],axis=0),den,out=np.zeros(3),where=den>0))
    return {'events':len(common),'resampling_unit':'whole regional group, not individual windows or gauges',
            'exploratory_95pct_skill_interval':np.quantile(samples,[.025,.975],axis=0).tolist(),
            'low_event_count':len(common)<10,'not_a_population_or_local_safety_guarantee':True}


def rain_association(train,pairings):
    rows=[]
    for gauge,pair in enumerate(pairings):
        x=train['x'][train['gauge']==gauge];change=x[:,-1,0]-x[:,-2,0]
        lags=[]
        for offset in range(24):
            valid=(x[:,-1,2]==1)&(x[:,-2,2]==1)&(x[:,-1-offset,3]==1)
            r=x[valid,-1-offset,1];v=change[valid]
            correlation=float(np.corrcoef(r,v)[0,1]) if len(r)>=50 and r.std()>0 and v.std()>0 else None
            lags.append({'rain_lag_minutes':15+offset*15,'cases':int(valid.sum()),'correlation':correlation})
        finite=[a for a in lags if a['correlation'] is not None]
        rows.append({'pair':pair,'best_training_only_positive_correlation':max(finite,key=lambda r:r['correlation']) if finite else None,
            'lags':lags,'hydrological_contribution_verified':False,'interpretation':'descriptive association; confounding and managed flows remain possible'})
    return rows


def persist_candidates(out,artifacts,common):
    """All validation-tuned models remain available for research, without promotion."""
    import shutil
    records={}
    for name,model in artifacts.items():
        target=out/'candidates'/name;target.mkdir(parents=True,exist_ok=False)
        bundle={**common,'model':model,'candidate_name':name,'is_validation_selected':name==common['selected_model']}
        if model['type']=='lstm':shutil.copy2(out/model['weights'],target/model['weights'])
        (target/'model.json').write_text(json.dumps(bundle,indent=2))
        records[name]={'model_json_sha256':sha(target/'model.json'),'is_validation_selected':bundle['is_validation_selected']}
    (out/'candidate-manifest.json').write_text(json.dumps(records,indent=2))
    return records


def run(dataset,out,exploratory=False):
    import torch
    protocol=json.loads((dataset/'split-protocol.json').read_text())
    if not protocol['eligible_for_source_experiment'] and not exploratory:raise ValueError('Qualification guard failed; exploratory offline research must be explicit')
    out.mkdir(parents=True,exist_ok=False)
    seed=PROTOCOL['seed'];random.seed(seed);np.random.seed(seed);torch.manual_seed(seed);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    prereg={'protocol':PROTOCOL,'dataset_protocol_sha256':sha(dataset/'split-protocol.json'),'module_sha256':sha(Path(__file__)),
        'data_module_sha256':sha(Path(__file__).with_name('event_forecast.py')),'exploratory':exploratory,
        'qualification_guard_passed':protocol['eligible_for_source_experiment'],'test_scores_used_for_selection':False,
        'publication_eligible':False,'station1_qualified':False,'started_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    (out/'protocol-before-training.json').write_text(json.dumps(prereg,indent=2))
    data={role:dict(np.load(dataset/(role+'.npz'))) for role in ['train','validation','calibration','test']}
    lineage={role:assert_lineage(d,protocol['ranges'][role]) for role,d in data.items()}
    tr=data['train'];rng=np.random.default_rng(seed)
    strata=np.where(tr['event']>0,tr['event'],-(tr['t']//(7*86400)+1))
    _,reverse,counts=np.unique(strata,return_inverse=True,return_counts=True)
    weights=1/counts[reverse];weights=weights/weights.sum()
    ix=rng.choice(len(weights),min(len(weights),15000),replace=False,p=weights)
    train={k:v[ix] for k,v in tr.items()};w=weights[ix];w=w/w.mean()
    mean,scale=normalization(train['x']);target_scale=np.maximum(train['y'].std(axis=0),1.)
    predictions={};validation_scores={};artifacts={};validation_grid=[]
    for name in ['persistence','rate']:
        predictions[name]={role:np.zeros_like(d['y']) if name=='persistence' else rate_prediction(d) for role,d in data.items()}
        validation_scores[name]=event_objective(data['validation'],predictions[name]['validation'])
        artifacts[name]={'type':name}
    for rain in [False,True]:
        name='ridge_rain' if rain else 'ridge_level';x=encode(train['x'],mean,scale,rain).reshape(len(ix),-1)
        x=np.column_stack([np.ones(len(x)),x]);vx=encode(data['validation']['x'],mean,scale,rain).reshape(len(data['validation']['y']),-1);vx=np.column_stack([np.ones(len(vx)),vx])
        best=None
        for alpha in [.1,10.,1000.]:
            penalty=np.eye(x.shape[1])*alpha;penalty[0,0]=0
            coef=np.linalg.solve(x.T@(x*w[:,None])+penalty,x.T@(train['y']*w[:,None]))
            objective=event_objective(data['validation'],vx@coef);validation_grid.append({'model':name,'alpha':alpha,'event_mae_cm':objective})
            if best is None or objective<best[0]:best=(objective,alpha,coef)
        objective,alpha,coef=best;validation_scores[name]=objective;artifacts[name]={'type':'ridge','rain':rain,'alpha':alpha,'coef':coef.tolist()}
        predictions[name]={}
        for role,d in data.items():
            matrix=encode(d['x'],mean,scale,rain).reshape(len(d['y']),-1);predictions[name][role]=np.column_stack([np.ones(len(matrix)),matrix])@coef
        print(json.dumps({'fitted':name,'validation_event_mae_cm':objective}),flush=True)
    for rain in [False,True]:
        name='lstm_rain' if rain else 'lstm_level';torch.manual_seed(seed)
        tx=torch.from_numpy(encode(train['x'],mean,scale,rain));ty=torch.from_numpy(train['y']/target_scale);tw=torch.from_numpy(w.astype(np.float32))
        vx=torch.from_numpy(encode(data['validation']['x'],mean,scale,rain));model=model_factory(tx.shape[-1]);optimizer=torch.optim.Adam(model.parameters(),lr=.001)
        best=float('inf');history=[];weight_path=out/(name+'.pt')
        def predict(value):
            model.eval()
            with torch.no_grad():return torch.cat([model(b) for b in torch.from_numpy(encode(value,mean,scale,rain)).split(256)]).numpy()*target_scale
        for epoch in range(20):
            model.train()
            for ids in torch.randperm(len(tx)).split(128):
                optimizer.zero_grad();error=(model(tx[ids])-ty[ids])**2;loss=(error.mean(dim=1)*tw[ids]).mean();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.);optimizer.step()
            objective=event_objective(data['validation'],predict(data['validation']['x']));history.append({'epoch':epoch+1,'validation_event_mae_cm':objective})
            if objective<best:best=objective;selected_epoch=epoch+1;torch.save(model.state_dict(),weight_path)
            print(json.dumps({'model':name,**history[-1]}),flush=True)
        model.load_state_dict(torch.load(weight_path,map_location='cpu',weights_only=True));validation_scores[name]=best
        artifacts[name]={'type':'lstm','rain':rain,'weights':weight_path.name,'sha256':sha(weight_path),'selected_epoch':selected_epoch,'history':history}
        predictions[name]={role:predict(d['x']) for role,d in data.items()}
    # Model/parameter/epoch choice has used validation only. Test scoring begins here.
    selected=min(validation_scores,key=validation_scores.get)
    scores={name:{role:score(data[role],pred[role]) for role in ['validation','calibration','test']} for name,pred in predictions.items()}
    calibration=data['calibration'];residual=np.abs(predictions[selected]['calibration']-calibration['y'])
    max_residual=[residual[calibration['event']==e].max(axis=0) for e in sorted(set(calibration['event'])-{0})]
    rank=math.ceil((len(max_residual)+1)*.90)
    width=np.sort(max_residual,axis=0)[rank-1].tolist() if max_residual and rank<=len(max_residual) else None
    bundle={'schema':'source_event_model_v1','selected_model':selected,'model':artifacts[selected],
        'mean':mean.tolist(),'scale':scale.tolist(),'target_scale':target_scale.tolist(),
        'allowed_source_gauges':[p['gauge'] for p in protocol['rain_pairings']],
        'measurement':'centimeters above source Ordnance Datum; not AGAPAY local depth',
        'publication_eligible':False,'station1_qualified':False,'exploratory':exploratory}
    (out/'model.json').write_text(json.dumps(bundle,indent=2))
    persist_candidates(out,artifacts,bundle)
    example_index=int(np.flatnonzero((data['test']['anchor'][:,None]+data['test']['y']>=0).any(axis=1))[0])
    ex=data['test'];name=bundle['allowed_source_gauges'][int(ex['gauge'][example_index])]
    actual_bank=float(next(r['bank_cmAOD'] for r in protocol['measurement_semantics'] if r['gauge']==name))
    example={'source_gauge':name,'origin_utc':utc(ex['t'][example_index]),'actual_origin_measurement_utc':utc(ex['measured'][example_index]),
        'observed_source_elevation_cmAOD':actual_bank+float(ex['anchor'][example_index]),
        'forecasts':[{'horizon_minutes':h,'target_utc':utc(ex['t'][example_index]+60*h),
                      'source_elevation_cmAOD':actual_bank+float(ex['anchor'][example_index]+predictions[selected]['test'][example_index,j])} for j,h in enumerate(HORIZONS)],
        'historical_replay_not_current_weather':True,'publication_eligible':False,'station1_qualified':False}
    (out/'example-forecast.json').write_text(json.dumps(example,indent=2))
    for name,pred in predictions.items():np.savez_compressed(out/(name+'-predictions.npz'),**{role:value for role,value in pred.items() if role!='train'})
    report={**prereg,'models_evaluated':list(predictions),'training_cases_available':len(tr['y']),'training_cases_used':len(ix),
        'validation_scores_cm':validation_scores,'validation_ridge_grid':validation_grid,'selected_model':selected,'scores':scores,
        'test_skill_vs_persistence':bootstrap_skill(data['test'],predictions[selected]['test'],predictions['persistence']['test'],seed),
        'test_skill_vs_rate':bootstrap_skill(data['test'],predictions[selected]['test'],predictions['rate']['test'],seed),
        'calibration':{'independent_context_groups':len(max_residual),'nominal_90pct_group_max_half_width_cm':width,
                       'reason':None if width else 'Too few independent calibration groups for finite90pct group-max bound',
                       'high_water_groups':protocol['coverage']['calibration']['regional_groups_with_high_targets']},
        'rain_association_training_only':rain_association(train,protocol['rain_pairings']),
        'rain_ablation_validation':{'ridge_rain':validation_scores['ridge_rain'],'ridge_level':validation_scores['ridge_level'],
                                    'lstm_rain':validation_scores['lstm_rain'],'lstm_level':validation_scores['lstm_level']},
        'limitations':['Source estimated-bank crossings are proxies, not verified flood labels',
                       'Independent-event validation/calibration coverage guard did not pass' if not protocol['eligible_for_source_experiment'] else 'Source-only event test; local transfer unverified',
                       'No directed contributing-catchment mapping verified for nearest rain pairs',
                       'Same source gauges across roles; spatial transfer is not tested','No local forecast publication'],
        'input_lineage':lineage,'model_json_sha256':sha(out/'model.json'),'example_forecast_sha256':sha(out/'example-forecast.json'),
        'finished_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    (out/'evaluation.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    print(json.dumps({'selected_model':selected,'validation_scores':validation_scores,'test':scores[selected]['test'],'calibration':report['calibration']},indent=2))


def forecast(bundle_dir,window,source_gauge,bank_cmAOD,origin_seconds,measured_seconds=None):
    """Replay/infer solely from supplied past history. Future targets are not accepted."""
    bundle=json.loads((bundle_dir/'model.json').read_text())
    if source_gauge=='STATION_001' or source_gauge not in bundle['allowed_source_gauges']:raise ValueError('Source model is not qualified for this station')
    x=np.asarray(window,dtype=np.float32)
    if x.shape!=(24,6) or not np.isfinite(x).all():raise ValueError('Invalid feature window')
    if measured_seconds is None or not 0<=origin_seconds-measured_seconds<=360:raise ValueError('Fresh absolute source measurement timestamp required')
    if abs(origin_seconds-measured_seconds-round(float(x[-1,4])*60))>1:raise ValueError('Measurement timestamp disagrees with source age')
    for mask,age,maximum in [(2,4,6),(3,5,1)]:
        if not np.isin(x[:,mask],[0,1]).all() or np.any((x[:,mask]==1)&((x[:,age]<0)|(x[:,age]>maximum))):raise ValueError('Invalid source mask or observation age')
    if x[-1,2]!=1 or x[-1,4]>6 or x[:,2].mean()<.75 or x[:,3].mean()<.75:raise ValueError('Insufficient fresh source observations')
    model=bundle['model'];batch=x[None,:]
    if model['type']=='persistence':delta=np.zeros(3)
    elif model['type']=='rate':delta=rate_prediction({'x':batch})[0]
    elif model['type']=='ridge':
        encoded=encode(batch,np.asarray(bundle['mean']),np.asarray(bundle['scale']),model['rain']).reshape(-1)
        delta=np.r_[1.,encoded]@np.asarray(model['coef'])
    else:
        import torch
        if sha(bundle_dir/model['weights'])!=model['sha256']:raise ValueError('Model hash mismatch')
        net=model_factory(6 if model['rain'] else 3);net.load_state_dict(torch.load(bundle_dir/model['weights'],map_location='cpu',weights_only=True));net.eval()
        with torch.no_grad():delta=net(torch.from_numpy(encode(batch,np.asarray(bundle['mean']),np.asarray(bundle['scale']),model['rain']))).numpy()[0]*np.asarray(bundle['target_scale'])
    return [{'horizon_minutes':h,'target_utc':utc(origin_seconds+h*60),'source_elevation_cmAOD':float(bank_cmAOD+x[-1,0]+v)} for h,v in zip(HORIZONS,delta)]


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--exploratory',action='store_true');a=p.parse_args();run(a.dataset,a.out,a.exploratory)
