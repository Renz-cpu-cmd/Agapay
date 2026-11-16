import numpy as np
import pytest
from app.ml.event_forecast import causal_align,episodes,regional_groups,partition_groups
from app.ml.event_benchmark import assert_lineage,event_objective,forecast


def series(t,v,q=None):
    return {'t':np.array(t),'v':np.array(v,dtype=float),'q':np.array(q if q is not None else ['1']*len(t))}


def test_alignment_never_takes_future_or_skips_rejected_latest_observation():
    s=series([0,301,601],[1,2,9],['1','1','3'])
    value,mask,age,actual=causal_align(s,np.array([300,600,900]),360)
    assert value[:2].tolist()==[1,2]
    assert mask.tolist()==[True,True,False]
    assert actual.tolist()==[0,301,601]
    assert np.isnan(value[-1])


def test_old_or_missing_data_stay_missing_and_rain_lag_is_causal():
    s=series([0,900,1800],[1,2,3])
    v,m,a,t=causal_align(s,np.array([900,1800,3000]),60,900)
    assert v[:2].tolist()==[1,2] and not m[-1]
    assert np.all(t[m]<=np.array([900,1800,3000])[m]-900)


def test_quality_flags_remain_excluded_and_episode_uncertainty_is_reported():
    s=series([0,300,600,900,1200,30000],[0,2,5,3,0,4],['1','1','3','1','1','1'])
    e=episodes(s,1)
    assert len(e)==2 and e[0]['high_samples']==2
    assert e[0]['peak_value']==3 and e[0]['uncertain_samples_inside']==1
    assert e[1]['right_censored']


def test_same_regional_event_across_gauges_is_one_group():
    items=[{'start':0,'end':3600,'gauge':'a','id':'a1','chronic':False},
           {'start':7200,'end':10800,'gauge':'b','id':'b1','chronic':False},
           {'start':10*86400,'end':11*86400,'gauge':'a','id':'a2','chronic':False}]
    groups=regional_groups(items)
    assert len(groups)==2 and groups[0]['members']==['a1','b1']


def test_partitions_keep_whole_regional_events_chronological_and_disjoint():
    groups=[{'id':i+1,'start':i*10*86400+86400,'end':i*10*86400+2*86400} for i in range(16)]
    roles,assignment=partition_groups(groups,0,160*86400)
    assert len(assignment)==16
    for group in groups:
        a,b=roles[assignment[group['id']]]
        assert a<=group['start']<=group['end']<b
    intervals=list(roles.values())
    assert all(a[1]==b[0] for a,b in zip(intervals,intervals[1:]))
    with pytest.raises(ValueError):partition_groups(groups[:5],0,160*86400)


def test_actual_age_lineage_rejects_cross_partition_inputs():
    x=np.zeros((1,24,6),dtype=np.float32);x[:,:,2:4]=1
    d={'x':x,'t':np.array([30000])}
    assert assert_lineage(d,(0,100000))['past_only_inputs']
    with pytest.raises(ValueError):assert_lineage(d,(10000,100000))


def test_event_objective_does_not_let_many_windows_outvote_another_event():
    d={'event':np.array([1]*100+[2]),'gauge':np.zeros(101),'anchor':np.ones(101),'y':np.zeros((101,3))}
    pred=np.zeros((101,3));pred[-1]=10
    assert event_objective(d,pred)==5


def test_foreign_forecast_engine_rejects_station1(tmp_path):
    import json
    (tmp_path/'model.json').write_text(json.dumps({'allowed_source_gauges':['source-only']}))
    with pytest.raises(ValueError,match='not qualified'):forecast(tmp_path,np.zeros((24,6)),'STATION_001',0,0)


def test_saved_ridge_replay_needs_fresh_absolute_measurement_time(tmp_path):
    import json
    coef=np.zeros((73,3));coef[0]=[1,2,3]
    (tmp_path/'model.json').write_text(json.dumps({'allowed_source_gauges':['source-only'],
        'model':{'type':'ridge','rain':False,'coef':coef.tolist()},'mean':[0]*6,'scale':[1]*6}))
    x=np.zeros((24,6),dtype=np.float32);x[:,0]=2;x[:,2:4]=1
    result=forecast(tmp_path,x,'source-only',100,30000,30000)
    assert [r['source_elevation_cmAOD'] for r in result]==[103,104,105]
    with pytest.raises(ValueError,match='timestamp'):forecast(tmp_path,x,'source-only',100,30000,0)
    with pytest.raises(ValueError,match='timestamp'):forecast(tmp_path,x,'source-only',100,30000)
    x[-1,4]=-1
    with pytest.raises(ValueError):forecast(tmp_path,x,'source-only',100,30000,30000)


def test_replay_predictions_do_not_depend_on_future_ground_truth(tmp_path):
    import json
    from app.ml.event_replay import replay
    dataset=tmp_path/'data';model=tmp_path/'model';dataset.mkdir();model.mkdir()
    coef=np.zeros((73,3));coef[0]=[1,2,3]
    (model/'model.json').write_text(json.dumps({'allowed_source_gauges':['source-only'],
        'model':{'type':'ridge','rain':False,'coef':coef.tolist()},'mean':[0]*6,'scale':[1]*6}))
    (dataset/'split-protocol.json').write_text(json.dumps({'rain_pairings':[{'gauge':'source-only'}],
        'measurement_semantics':[{'gauge':'source-only','bank_cmAOD':100}]}))
    x=np.zeros((1,24,6),dtype=np.float32);x[:,:,0]=2;x[:,:,2:4]=1
    values={'x':x,'gauge':np.array([0]),'t':np.array([30000]),'measured':np.array([30000]),'y':np.zeros((1,3))}
    np.savez(dataset/'test.npz',**values);before=replay(dataset,model)
    values['y'][:]=99999;np.savez(dataset/'test.npz',**values)
    assert replay(dataset,model)==before
