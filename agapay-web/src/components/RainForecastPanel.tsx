"use client";
import {useEffect,useState} from 'react';
import {accountRequest} from '@/lib/accounts';
import {visiblePoll} from '@/lib/visible-poll';
import {parseRainOutlook,type RainOutlook} from '@/lib/rain-forecast';
import {Bar,BarChart,CartesianGrid,LabelList,ReferenceDot,ResponsiveContainer,Tooltip,XAxis,YAxis} from 'recharts';

const hour=(at:string)=>new Date(at).toLocaleTimeString('en-PH',{timeZone:'Asia/Manila',hour:'2-digit',minute:'2-digit',hour12:false});
export default function RainForecastPanel({stationId}:{stationId:string}){
  const [data,setData]=useState<RainOutlook|null>(null),[deadline,setDeadline]=useState(0),[clock,setClock]=useState(0);
  useEffect(()=>{let stopped=false;setData(null);setDeadline(0);const timer=setInterval(()=>setClock(Date.now()),5000);
    const stop=visiblePoll(async signal=>{const started=Date.now();try{const raw=await accountRequest(`rain-forecasts/${stationId}`,'GET',undefined,AbortSignal.any([signal,AbortSignal.timeout(9000)]));const next=parseRainOutlook(raw,stationId);if(!stopped&&!signal.aborted){setData(next);setDeadline(next.valid_until?started+Date.parse(next.valid_until)-Date.parse(next.checked_at):0);setClock(Date.now());}}catch{if(!stopped&&!signal.aborted){setData(null);setDeadline(0);}}},60000);
    return()=>{stopped=true;stop();clearInterval(timer);};},[stationId]);
  const available=data?.station_id===stationId&&data.status==='available'&&clock<deadline;
  const bars=available?data.windows.map(p=>({hour:`${hour(p.start_at).slice(0,2)}–${hour(p.end_at).slice(0,2)}`,amount:p.precipitation_mm})):[];
  return <section className="forecast-panel design-panel p-4 flex flex-col gap-3" aria-label="Rain forecast"><header className="flex justify-between"><h2>Rain forecast</h2></header>
    {available?<><p className="text-xs">{new Date(data.windows[0].start_at).toLocaleDateString('en-PH',{timeZone:'Asia/Manila',month:'short',day:'numeric'})} · PHT · mm per hour</p>
    <div style={{height:160,minWidth:0}} aria-label="Hourly forecast rainfall"><ResponsiveContainer width="100%" height="100%"><BarChart data={bars} margin={{top:24,right:8,left:-20,bottom:0}}><CartesianGrid vertical={false} stroke="var(--design-line)" strokeDasharray="3 3"/><XAxis dataKey="hour" tick={{fontSize:10,fill:'var(--adaptive-secondary)'}} axisLine={false} tickLine={false}/><YAxis width={36} tickCount={3} tickFormatter={v=>Number(v).toFixed(1)} domain={[0,(max:number)=>Math.max(1,max*1.3)]} tick={{fontSize:10,fill:'var(--adaptive-secondary)'}} axisLine={false} tickLine={false}/><Tooltip formatter={v=>[`${Number(v).toFixed(1)} mm`,'Rain forecast']}/><Bar dataKey="amount" fill="var(--adaptive-blue,#0ea5e9)" radius={[7,7,0,0]} maxBarSize={20} isAnimationActive={false}><LabelList dataKey="amount" position="top" formatter={v=>Number(v).toFixed(1)} fill="var(--adaptive-primary,#1b3657)" fontSize={12}/></Bar>{bars.filter(p=>p.amount===0).map(p=><ReferenceDot key={p.hour} x={p.hour} y={0} r={3} fill="var(--adaptive-blue,#0ea5e9)" stroke="none"/>)}</BarChart></ResponsiveContainer></div>
    <div className="grid grid-cols-3 gap-3">{data.windows.map(p=><div key={p.start_at}><span className="text-xs">{hour(p.start_at).slice(0,2)}–{hour(p.end_at).slice(0,2)}</span><strong className="block">{p.precipitation_mm.toFixed(1)} mm</strong><span className="text-xs">{p.probability_percent}% chance</span></div>)}</div><p className="text-xs">Updated {hour(data.fetched_at!)} PHT</p></>:<p role="status">Rain forecast unavailable</p>}
    </section>;
}
