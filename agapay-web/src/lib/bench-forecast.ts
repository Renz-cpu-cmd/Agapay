export type BenchForecast={kind:string;publication_eligible:boolean;station1_qualified:boolean;prediction:{station_id:string;status:string;checked_at:string;valid_until:string|null;input_last_recorded_at:string|null;forecasts:{horizon_minutes:number;water_depth_cm:number|null;target_at:string|null}[]}};
const stamp=(v:unknown)=>typeof v==='string'&&/(Z|[+-]\d{2}:\d{2})$/.test(v)?Date.parse(v):NaN;
export function parseBenchForecast(raw:unknown,station:string):BenchForecast{
  const r=raw as BenchForecast;
  if(!r||r.kind!=='experimental_bench_depth_forecast'||r.publication_eligible!==false||r.station1_qualified!==false||r.prediction?.station_id!==station||!Number.isFinite(stamp(r.prediction.checked_at))||!Array.isArray(r.prediction.forecasts)||r.prediction.forecasts.length!==3)throw Error('Invalid depth forecast');
  const p=r.prediction,checked=stamp(p.checked_at),last=stamp(p.input_last_recorded_at),until=stamp(p.valid_until);
  if(p.status==='available'&&(!Number.isFinite(last)||last>checked||checked-last>120000||!Number.isFinite(until)||until<=checked||until-checked>60000))throw Error('Depth input expired');
  p.forecasts.forEach((v,i)=>{if(v.horizon_minutes!==[30,60,90][i])throw Error('Invalid horizon');if(p.status==='available'){if(typeof v.water_depth_cm!=='number'||!Number.isFinite(v.water_depth_cm)||v.water_depth_cm<0||v.water_depth_cm>1000||stamp(v.target_at)!==last+v.horizon_minutes*60000)throw Error('Depth or target invalid');}else if(v.water_depth_cm!==null||v.target_at!==null)throw Error('Unavailable depth has numeric forecast');});
  return r;
}
