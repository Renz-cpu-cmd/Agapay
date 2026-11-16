"""Offline event-aware source-domain forecasting. Never deploys to Station 1."""
import argparse,datetime,hashlib,json,math,random,zipfile
from pathlib import Path
import numpy as np
import pandas as pd

STEP=900
HORIZONS=(30,60,90)
PROTOCOL={
    'version':'source_event_v1','seed':20261116,'lookback_hours':6,'origin_step_minutes':60,
    'water_max_age_minutes':6,'rain_lag_minutes':15,'rain_max_alignment_age_seconds':60,
    'minimum_history_fraction':.75,'event_high_gap_hours':6,'regional_padding_hours':6,
    'regional_merge_gap_hours':24,'maximum_discrete_event_days':7,
    'minimum_gauge_good_fraction':.70,'maximum_high_fraction':.10,
    'minimum_regional_groups':12,'chronological_group_fractions':[.50,.20,.15,.15],
    'ridge_alphas':[.1,10.,1000.],'lstm_hidden':32,'lstm_epochs':20,'train_case_cap':15000,
    'model_selection':'0.5 validation regional context MAE +0.5 regional high-water MAE; no test-based selection',
    'publication_eligible':False,'station1_qualified':False,
    'threshold_semantics':'Provider estimated bank elevation; high-water proxy, not verified flooding',
}

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def utc(seconds):return datetime.datetime.fromtimestamp(int(seconds),datetime.timezone.utc).isoformat()

def read_series(archive,row,parameter):
    with zipfile.ZipFile(archive) as z:
        raw=pd.read_csv(z.open(row.dataPath),dtype=str)
        labels=pd.read_csv(z.open(row.dataQualityFlagsPath),dtype=str)
    if parameter not in raw or 'Quality - '+parameter not in labels:raise ValueError('Source parameter mismatch')
    for frame in [raw,labels]:
        if not frame.timestamp.str.contains(r'(?:Z|[+-]\d{2}:\d{2})$',regex=True,na=False).all():raise ValueError('Explicit source timezone required')
    t=pd.DatetimeIndex(pd.to_datetime(raw.timestamp,format='mixed',utc=True))
    qt=pd.DatetimeIndex(pd.to_datetime(labels.timestamp,format='mixed',utc=True))
    if t.has_duplicates or qt.has_duplicates:raise ValueError('Duplicate timestamps require source review')
    q=pd.Series(labels['Quality - '+parameter].values,index=qt).reindex(t).fillna('unknown')
    value=pd.to_numeric(raw[parameter],errors='coerce').to_numpy()
    order=np.argsort(t.asi8)
    return {'t':t.asi8[order]//10**9,'v':value[order],'q':q.to_numpy()[order]}

def good(series):return (series['q']=='1') & np.isfinite(series['v'])

def episodes(series,threshold,gap_hours=6):
    """Group measured high samples; retain censoring and intervening uncertainty."""
    valid=good(series);indices=np.flatnonzero(valid & (series['v']>=threshold))
    if not len(indices):return []
    breaks=np.r_[0,np.flatnonzero(np.diff(series['t'][indices])>gap_hours*3600)+1,len(indices)]
    result=[]
    for a,b in zip(breaks,breaks[1:]):
        ix=indices[a:b];left,right=ix[0],ix[-1];peak=ix[np.argmax(series['v'][ix])]
        result.append({'start':int(series['t'][left]),'end':int(series['t'][right]),
            'peak_at':int(series['t'][peak]),'peak_value':float(series['v'][peak]),'high_samples':len(ix),
            'uncertain_samples_inside':int((~valid[left:right+1]).sum()),
            'largest_gap_seconds_inside':int(np.diff(series['t'][left:right+1]).max()) if right>left else 0,
            'left_censored':bool(left==0 or not valid[left-1] or series['t'][left]-series['t'][left-1]>3600),
            'right_censored':bool(right==len(valid)-1 or not valid[right+1] or series['t'][right+1]-series['t'][right]>3600),
            'chronic':bool(series['t'][right]-series['t'][left]>7*86400)})
    return result

def regional_groups(events,padding=6*3600,gap=24*3600):
    intervals=sorted((e['start']-padding,e['end']+padding,e['gauge'],e['id']) for e in events if not e['chronic'])
    groups=[]
    for start,end,gauge,event in intervals:
        if groups and start-groups[-1]['end']<=gap:
            g=groups[-1];g['end']=max(g['end'],end);g['members'].append(event);g['gauges'].append(gauge)
        else:groups.append({'id':len(groups)+1,'start':start,'end':end,'members':[event],'gauges':[gauge]})
    for group in groups:group['gauges']=sorted(set(group['gauges']))
    return groups

def partition_groups(groups,first,last):
    if len(groups)<12:raise ValueError('Need at least12 independent regional groups for four chronological roles')
    n=len(groups);counts=[int(n*.50),max(2,int(n*.20)),max(2,int(n*.15))]
    if n-sum(counts)<2:raise ValueError('Insufficient separate test groups')
    indices=[0,counts[0],sum(counts[:2]),sum(counts),n]
    cuts=[first]
    for k in indices[1:-1]:cuts.append((groups[k-1]['end']+groups[k]['start'])//2)
    cuts.append(last+STEP)
    ranges={};assignments={}
    for role,a,b,left,right in zip(['train','validation','calibration','test'],indices,indices[1:],cuts,cuts[1:]):
        ranges[role]=(int(left),int(right))
        for group in groups[a:b]:
            if not left<=group['start']<=group['end']<right:raise ValueError('Regional event crosses a partition')
            assignments[group['id']]=role
    return ranges,assignments

def causal_align(series,origins,max_age,lag=0):
    """Latest recorded sample at/before cutoff; a rejected latest sample stays missing."""
    cutoff=np.asarray(origins)-lag;ix=np.searchsorted(series['t'],cutoff,side='right')-1
    safe=np.maximum(ix,0);age=cutoff-series['t'][safe]
    mask=(ix>=0)&(age>=0)&(age<=max_age)&good(series)[safe]
    value=np.where(mask,series['v'][safe],np.nan)
    observed=np.where(ix>=0,series['t'][safe],-1)
    return value,mask,age,observed

def inventory(source,out):
    index=pd.read_csv(source/'index_telemetry_data.csv').fillna('')
    metadata=json.loads((source/'blue-heart-record.json').read_text())
    expected={f['key']:f['checksum'] for f in metadata['files']}
    for name in ['4_fluvial_telemetry_data.zip','7_rain_gauge_telemetry_data.zip','index_telemetry_data.csv']:
        if 'md5:'+hashlib.md5((source/name).read_bytes()).hexdigest()!=expected[name]:raise ValueError('Publisher checksum mismatch')
    rows=[];all_events=[];cohort=[];rivers={}
    for row in index[index.gaugeType=='Fluvial'].itertuples():
        parameter='Water Level [mAOD]' if 'Water Level' in row.gaugeParameters else 'Water Depth [m]'
        series=read_series(source/'4_fluvial_telemetry_data.zip',row,parameter)
        valid=good(series);threshold=float(row.bankLevelEstimate_mAOD) if parameter=='Water Level [mAOD]' and row.bankLevelEstimate_mAOD!='' else None
        events=episodes(series,threshold) if threshold is not None else []
        high_fraction=float(np.mean(series['v'][valid]>=threshold)) if threshold is not None and valid.any() else None
        eligible=bool(threshold is not None and valid.mean()>=.70 and high_fraction<=.10 and sum(not e['chronic'] for e in events)>=3)
        for i,e in enumerate(events):e.update(gauge=row.locationName,id=f'{row.locationName}:{i+1}',threshold=threshold,threshold_unit='mAOD')
        all_events.extend(events)
        record={'name':row.locationName,'parameter':parameter,'rows':len(valid),'good_fraction':float(valid.mean()),
            'quality_counts':dict(zip(*[x.tolist() for x in np.unique(series['q'],return_counts=True)])),
            'threshold':threshold,'high_fraction':high_fraction,'episodes':events,'cohort_eligible':eligible}
        rows.append(record)
        if eligible:cohort.append(row.locationName);rivers[row.locationName]=series
        print(json.dumps({'inventoried':row.locationName,'episodes':len(events),'eligible':eligible}),flush=True)
    model_events=[e for e in all_events if e['gauge'] in cohort]
    groups=regional_groups(model_events)
    result={'protocol':PROTOCOL,'gauges':rows,'all_episodes':all_events,'cohort':cohort,'regional_groups':groups,
        'all_events_are_highwater_proxies_not_confirmed_floods':True,'unknown_threshold_gauges_retained_without_invented_threshold':True}
    (out/'inventory.json').write_text(json.dumps(result,indent=2))
    return index,result,rivers

def geographic_distance(row,other):
    a,b=map(math.radians,[row.locationLatitude,other.locationLatitude]);dlat=b-a;dlon=math.radians(other.locationLongitude-row.locationLongitude)
    return 6371*2*math.asin(math.sqrt(math.sin(dlat/2)**2+math.cos(a)*math.cos(b)*math.sin(dlon/2)**2))

def prepare(source,out,index,inv,rivers):
    groups=inv['regional_groups'];first=min(s['t'][0] for s in rivers.values());last=max(s['t'][-1] for s in rivers.values())
    ranges,assignment=partition_groups(groups,first,last)
    manifest={'protocol':PROTOCOL,'ranges':ranges,'regional_group_roles':assignment,'rain_pairings':[],
        'source_doi':'10.5281/zenodo.20699635','source_semantics':'mAOD retained; numeric model feature is cm relative to static estimated bank',
        'publication_eligible':False,'station1_qualified':False}
    (out/'split-protocol.json').write_text(json.dumps(manifest,indent=2))
    rain_rows=list(index[index.gaugeType=='Rain'].itertuples());rain_cache={};cases={k:[] for k in ranges}
    observations=[]
    for gauge,name in enumerate(inv['cohort']):
        row=next(r for r in index.itertuples() if r.locationName==name);rain_row=min(rain_rows,key=lambda r:geographic_distance(row,r))
        if rain_row.locationName not in rain_cache:
            rain_cache[rain_row.locationName]=read_series(source/'7_rain_gauge_telemetry_data.zip',rain_row,'Rainfall Depth [mm]')
        rain=rain_cache[rain_row.locationName];river=rivers[name];bank=float(row.bankLevelEstimate_mAOD)*100
        t=np.arange(math.ceil(river['t'][0]/STEP)*STEP,(river['t'][-1]//STEP)*STEP+1,STEP,dtype=np.int64)
        water,wmask,wage,wt=causal_align(river,t,360)
        amount,rmask,rage,rt=causal_align(rain,t,60,900);rmask&=amount>=0
        amount=np.where(rmask,amount,np.nan);water=water*100
        features=np.column_stack([water-bank,amount,wmask,rmask,np.where(wmask,wage,360)/60,np.where(rmask,rage,60)/60]).astype(np.float32)
        # Numeric zeros are computational placeholders only, with explicit masks.
        features[:,:2]=np.nan_to_num(features[:,:2],nan=0.)
        for i in range(23,len(t)-6):
            if t[i]%3600 or not wmask[i] or not all(wmask[i+j] for j in [2,4,6]):continue
            history=features[i-23:i+1]
            if history[:,2].mean()<.75 or history[:,3].mean()<.75:continue
            role=next((key for key,(a,b) in ranges.items() if a<=t[i-23]-960 and t[i+6]<b),None)
            if role is None:continue
            group=next((g['id'] for g in groups if g['start']<=t[i+3]<=g['end']),0)
            if group and assignment[group]!=role:raise ValueError('Regional group leaked across roles')
            y=np.asarray([water[i+j]-water[i] for j in [2,4,6]],dtype=np.float32)
            cases[role].append((history,y,int(t[i]),gauge,group,float(water[i]-bank),int(wt[i])))
        manifest['rain_pairings'].append({'gauge':name,'rain':rain_row.locationName,'distance_km':geographic_distance(row,rain_row),
            'contributing_catchment_verified':False,'quality_good_water':int(wmask.sum()),'quality_good_lagged_rain':int(rmask.sum())})
        observations.append({'gauge':name,'bank_cmAOD':bank,'origin_age_max_minutes':6,'raw_time_alignment':'past-only asof; no interpolation'})
    arrays={};coverage={}
    for role,rows in cases.items():
        if not rows:raise ValueError('No complete source cases for '+role)
        x,y,t,g,e,a,measured=map(np.asarray,zip(*rows))
        arrays[role]={'x':x.astype(np.float32),'y':y.astype(np.float32),'t':t.astype(np.int64),'gauge':g.astype(np.int32),'event':e.astype(np.int32),'anchor':a.astype(np.float32),'measured':measured.astype(np.int64)}
        high=(a[:,None]+y)>=0
        event_ids=sorted({int(v) for v in e[(high.any(axis=1))&(e>0)]})
        coverage[role]={'cases':len(rows),'regional_groups_with_high_targets':event_ids,'high_targets_by_horizon':high.sum(axis=0).tolist(),
                        'all_groups':sorted({int(v) for v in e if v>0})}
        np.savez_compressed(out/(role+'.npz'),**arrays[role])
    manifest.update(coverage=coverage,measurement_semantics=observations,
        validation_guard='At least2 distinct regional groups with usable high targets in every role; inspect censoring and proxy validity',
        eligible_for_source_experiment=all(len(v['regional_groups_with_high_targets'])>=2 for v in coverage.values()))
    (out/'split-protocol.json').write_text(json.dumps(manifest,indent=2))
    print(json.dumps({'cohort':inv['cohort'],'regional_groups':len(groups),'coverage':coverage,'eligible':manifest['eligible_for_source_experiment']},indent=2),flush=True)
    return arrays,manifest

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--reuse-inventory',type=Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/'protocol-before-inventory.json').write_text(json.dumps(PROTOCOL,indent=2))
    if a.reuse_inventory:
        inv=json.loads(a.reuse_inventory.read_text());index=pd.read_csv(a.source/'index_telemetry_data.csv').fillna('');rivers={}
        (a.out/'inventory.json').write_text(json.dumps(inv,indent=2))
        for row in index[index.locationName.isin(inv['cohort'])].itertuples():
            rivers[row.locationName]=read_series(a.source/'4_fluvial_telemetry_data.zip',row,'Water Level [mAOD]')
    else:index,inv,rivers=inventory(a.source,a.out)
    prepare(a.source,a.out,index,inv,rivers)

if __name__=='__main__':main()
