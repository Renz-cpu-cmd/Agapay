export type RainWindow={start_at:string;end_at:string;precipitation_mm:number;probability_percent:number};
export type RainOutlook={station_id:string;status:'available'|'unavailable';checked_at:string;valid_until?:string;fetched_at?:string;windows:RainWindow[]};
const stamp=(v:unknown)=>typeof v==='string'&&/(Z|[+-]\d{2}:\d{2})$/.test(v)?Date.parse(v):NaN;
export function parseRainOutlook(raw:unknown,station:string):RainOutlook {
  const r=raw as RainOutlook&{kind:string;units?:string};
  if(!r||r.station_id!==station||r.kind!=='provider_rain_forecast'||!Number.isFinite(stamp(r.checked_at))||!Array.isArray(r.windows))throw Error('Invalid rain forecast');
  if(r.status==='unavailable'){if(r.windows.length)throw Error('Unavailable rain contains values');return r;}
  const checked=stamp(r.checked_at),until=stamp(r.valid_until),fetched=stamp(r.fetched_at);
  if(r.status!=='available'||r.units!=='mm'||r.windows.length!==3||!Number.isFinite(until)||!Number.isFinite(fetched)||fetched>checked||until<=checked||until-fetched>900000)throw Error('Rain forecast expired or incomplete');
  r.windows.forEach((p,i)=>{const start=stamp(p.start_at),end=stamp(p.end_at);if(!Number.isFinite(start)||end-start!==3600000||start<checked||(i>0&&start!==stamp(r.windows[i-1].end_at))||typeof p.precipitation_mm!=='number'||!Number.isFinite(p.precipitation_mm)||p.precipitation_mm<0||p.precipitation_mm>2000||typeof p.probability_percent!=='number'||!Number.isFinite(p.probability_percent)||p.probability_percent<0||p.probability_percent>100)throw Error('Invalid forecast hour');});
  return r;
}
