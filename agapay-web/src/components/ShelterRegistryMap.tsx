"use client";

import {useEffect,useRef,useState} from "react";
import {useTheme} from "@/context/ThemeContext";
import {loadGoogleMapLibraries} from "@/lib/google-maps";

export type RegistryRow={id:string;kind:string;authority_id:string;mode:string;area_ids:string[];version:number;data:Record<string,unknown>;source:string;verification:string;effective_state:string;issuer_name:string;verified_at:string|null;expires_at:string|null;route_safety:string};
export type ShelterPin={id:string;name:string;address:string;latitude:number;longitude:number;capacity?:number};
const destinations:ShelterPin[]=[
  {id:"UCNHS",name:"UCNHS",address:"High School Drive, San Vicente West",latitude:15.9776252,longitude:120.5628442,capacity:300},
  {id:"UCU",name:"UCU",address:"Urdaneta–Manaoag Road, San Vicente West",latitude:15.9817381,longitude:120.5601377,capacity:200},
];
function current(value:unknown,now:number){const at=typeof value==="string"?Date.parse(value):NaN;return Number.isFinite(at)&&at<=now&&now-at<=30*60*1000;}
export function shelterAvailability(row:RegistryRow,now:number){
  const d=row.data;
  if(row.mode!=="Actual"||row.verification!=="verified"||!row.expires_at||Date.parse(row.expires_at)<=now||!Number.isFinite(Date.parse(row.expires_at))||!current(d.capacity_observed_at,now))return "Unconfirmed";
  if(!Number.isInteger(d.capacity)||!Number.isInteger(d.occupancy))return "Unconfirmed";
  if(d.state!=="active")return "Unavailable";
  return Number(d.occupancy)<Number(d.capacity)?"Available":"Unavailable";
}
export default function ShelterRegistryMap({rows,selectedId,blocked,now,onSelect,onNew}:{rows:RegistryRow[];selectedId?:string;blocked:boolean;now:number;onSelect:(row:RegistryRow)=>void;onNew:(pin:ShelterPin)=>void}){
  const {theme,ready}=useTheme(),container=useRef<HTMLDivElement>(null),handlers=useRef({onSelect,onNew,blocked});
  handlers.current={onSelect,onNew,blocked};
  const [mapError,setMapError]=useState("");
  const key=process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY??"",mapId=process.env.NEXT_PUBLIC_GOOGLE_MAP_ID??"DEMO_MAP_ID";
  const pins:((ShelterPin)&{row?:RegistryRow})[]=[];
  for(const pin of destinations){const row=rows.find(r=>new RegExp(`(^|[^A-Z])${pin.id}([^A-Z]|$)`).test(`${r.id} ${r.data.name}`.toUpperCase())||String(r.data.name).toUpperCase()===(pin.id==="UCU"?"URDANETA CITY UNIVERSITY":"URDANETA CITY NATIONAL HIGH SCHOOL"));pins.push({...pin,row});}
  for(const row of rows.filter(r=>!pins.some(p=>p.row?.id===r.id))){const point=row.data.point as {latitude:number;longitude:number}|undefined;if(point&&Number.isFinite(point.latitude)&&Number.isFinite(point.longitude)&&Math.abs(point.latitude)<=90&&Math.abs(point.longitude)<=180)pins.push({id:row.id,name:String(row.data.name),address:String(row.data.address??""),...point,row});}
  const signature=JSON.stringify(pins.map(p=>[p.id,p.name,p.latitude,p.longitude,p.row?.id,p.row?.version]));
  useEffect(()=>{
    if(!ready||!key||!container.current)return;
    let disposed=false,map:google.maps.Map|null=null;const markers:google.maps.marker.AdvancedMarkerElement[]=[];
    setMapError("");
    loadGoogleMapLibraries(key).then(({maps,core,marker})=>{
      if(disposed||!container.current)return;
      map=new maps.Map(container.current,{center:{lat:15.9797,lng:120.5615},zoom:15,mapId,colorScheme:theme==="dark"?core.ColorScheme.DARK:core.ColorScheme.LIGHT,gestureHandling:"cooperative",streetViewControl:false,mapTypeControl:false});
      const bounds=new google.maps.LatLngBounds();
      for(const p of pins){const position={lat:p.latitude,lng:p.longitude};bounds.extend(position);const m=new marker.AdvancedMarkerElement({map,position,title:p.name,content:new marker.PinElement({background:p.row&&p.row.id===selectedId?"#2563eb":"#64748b",glyphText:p.name,borderColor:"#ffffff",glyphColor:"#ffffff"})});m.addListener("click",()=>{const h=handlers.current;if(!h.blocked){if(p.row)h.onSelect(p.row);else h.onNew(p);}});markers.push(m);}
      if(pins.length>1)map.fitBounds(bounds,60);
    }).catch(()=>{if(!disposed)setMapError("Map unavailable. Select a shelter below.");});
    return()=>{disposed=true;for(const m of markers){google.maps.event.clearInstanceListeners(m);m.map=null;}if(map)google.maps.event.clearInstanceListeners(map);container.current?.replaceChildren();};
    // The map changes only when pins, selection or theme change; the clock updates labels below.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  },[ready,key,mapId,theme,signature,selectedId]);
  const selected=rows.find(r=>r.id===selectedId),s=selected?.data.supplies as Record<string,unknown>|null;
  function stock(key:string){const status=s?.[key+"_status"];if(status==="in_stock")return "In stock";if(status==="out_of_stock")return "Out of stock";if(status==="unknown")return "Unknown";const count=s?.[key];return typeof count==="number"?(count>0?"In stock":"Out of stock"):"Unknown";}
  return <section className="design-panel p-4 flex flex-col gap-3" aria-label="Shelter map and inventory">
    <h3>Evacuation centers</h3>
    {key?<div ref={container} style={{height:320,borderRadius:12}} role="region" aria-label="Shelter location map"/>:<p role="status">Map not configured. Select a shelter below.</p>}
    {mapError&&<p role="status">{mapError}</p>}
    <div className="flex gap-2 flex-wrap">{pins.map(p=><button key={p.id} type="button" className={`design-button ${p.row&&p.row.id===selectedId?"active":""}`} disabled={blocked} onClick={()=>p.row?onSelect(p.row):onNew(p)}>{p.name} · {p.row?shelterAvailability(p.row,now):`Capacity ${p.capacity??"unknown"} · Occupancy unknown`}</button>)}</div>
    {selected?<div className="grid gap-3"><h4>{String(selected.data.name)}</h4><strong>{shelterAvailability(selected,now)} · {String(selected.data.occupancy??"—")}/{String(selected.data.capacity??"—")} individuals</strong><p className="subtle-note">People checked: {String(selected.data.capacity_observed_at??"Not recorded")}</p><div className="grid grid-cols-3 gap-3">{[["Tents","tents"],["Food packs","food_packs"],["Family kits","family_kits"]].map(([label,k])=><div key={k}><small>{label}</small><p>{stock(k)}</p></div>)}</div><p className="subtle-note">Stock checked: {String(selected.data.supplies_observed_at??"Not recorded")} · {current(selected.data.supplies_observed_at,now)?"Recorded stock":"Last known / unconfirmed"}. Staff only.</p></div>:<p>Capacities reported by owner: UCU 200 · UCNHS 300. Select a pin to enter current occupancy.</p>}
  </section>;
}
