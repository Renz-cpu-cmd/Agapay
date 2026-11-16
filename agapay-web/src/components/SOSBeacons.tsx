"use client";

import { useEffect, useRef, useState } from "react";
import { useDialog } from "@/hooks/useDialog";
import { FigmaIcon } from "./DesignUI";
import { useSos } from "@/context/SosContext";
import { useAccount } from "@/context/AccountContext";
import { accountRequest, AccountError } from "@/lib/accounts";
import { sosTime, sosOfficerReady, sosStatusLabel, type SosRequest, type SosStatus } from "@/lib/sos";
import SosDrillWorkspace from "./SosDrillWorkspace";
import GoogleSosLocationMap from "./GoogleSosLocationMap";

const statusColor: Record<SosStatus, string> = { ACTIVE: "var(--adaptive-success, #00ff24)", ACKNOWLEDGED: "var(--adaptive-warning, #f5df00)", RESOLVED: "var(--adaptive-success, #00e83a)" };
const panel = { background: "var(--adaptive-surface, #00112e)", border: "1px solid #002967", borderRadius: 4 };
const button = "px-4 py-2 font-ui text-xs font-bold rounded transition-[filter] hover:brightness-90 disabled:opacity-50";
function Status({ item }: { item: SosRequest }) {
  return <span className="design-badge" style={{ color: statusColor[item.status], background: `color-mix(in srgb, ${statusColor[item.status]} 9%, transparent)` }}>{sosStatusLabel(item)}</span>;
}

function LocationMap({ item, initialShow = false }: { item: SosRequest; initialShow?: boolean }) {
  const [show, setShow] = useState(initialShow);
  if (item.latitude === null || item.longitude === null) return <p className="text-xs text-amber-400">Coordinates unavailable. Use the resident’s location description and contact details.</p>;
  const lat = item.latitude, lon = item.longitude;
  const live = item.location_source === "gps" && item.status !== "RESOLVED";
  const googleApiKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY ?? "";
  const googleMapId = process.env.NEXT_PUBLIC_GOOGLE_MAP_ID ?? "DEMO_MAP_ID";
  return <div className="flex flex-col gap-2">
    <p className="font-data text-xs text-slate-400">{lat.toFixed(6)}, {lon.toFixed(6)} · {item.location_source === "gps" ? `Device location · ±${Math.round(item.accuracy_m ?? 0)} m` : "Manually entered"}</p>
    {item.location_recorded_at && <p className="text-xs text-slate-500">Last device fix {sosTime(item.location_recorded_at)} PHT</p>}
    {live && <p className="text-xs font-bold text-green-400">● FOREGROUND LOCATION SHARING · Map refreshes about every 5 seconds</p>}
    {show ? <GoogleSosLocationMap key={`${lat}-${lon}`} apiKey={googleApiKey} mapId={googleMapId} latitude={lat} longitude={lon} label={`Location of SOS ${item.id}`}/> : <button className={button} style={{ background: "var(--adaptive-surface, #001637)", color: "var(--adaptive-blue, #38bdf8)" }} onClick={() => setShow(true)}>SHOW LOCATION ON MAP</button>}
    <a className="text-xs text-sky-400 underline" target="_blank" rel="noopener noreferrer" href={`https://www.google.com/maps/search/?api=1&query=${lat},${lon}`}>Open in Google Maps</a>
    <p className="text-xs text-slate-500">Online map · Coordinates are shared with Google Maps when opened. GPS updates arrive only while the resident keeps foreground sharing active.</p>
  </div>;
}

function SOSDetailModal({ initial, onClose, openMap }: { initial: SosRequest; onClose: () => void; openMap: boolean }) {
  const { update, refresh } = useSos();
  const {user}=useAccount();
  const dialogRef = useDialog(onClose);
  const [item, setItem] = useState(initial);
  const [busy, setBusy] = useState(false);
  const [drillStarted,setDrillStarted]=useState(false);
  const [officerReady,setOfficerReady]=useState(false);
  const [error, setError] = useState("");
  const [note, setNote] = useState("");
  const [editVersion,setEditVersion]=useState(initial.version);
  const [conflicted, setConflicted] = useState(false);
  const mutating = useRef(false);
  const generation = useRef(0);
  const alive = useRef(true);
  useEffect(() => {
    alive.current = true;
    let stopped = false;
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      if (!mutating.current && !conflicted) {
        const ticket = ++generation.current;
        try {
          const next = await accountRequest<SosRequest>(`sos/${initial.id}`);
          if (!stopped && ticket === generation.current) { setItem(next); setError(""); }
        } catch (e) {
          if (!stopped && ticket === generation.current) setError(e instanceof Error ? e.message : "Status refresh failed.");
        }
      }
      if (!stopped) timer = setTimeout(poll, 5000);
    }
    void poll();
    return () => { stopped = true; alive.current = false; ++generation.current; clearTimeout(timer); };
  }, [initial.id, conflicted]);
  async function change(status: SosStatus, ready=false) {
    if (mutating.current || conflicted) return;
    mutating.current = true; ++generation.current; setBusy(true); setError("");
    try {
      const updated = await update(item.id, status, note, editVersion, ready);
      if (alive.current) {setItem(updated);setEditVersion(updated.version);setOfficerReady(false);}
    } catch (e) {
      if (alive.current && e instanceof AccountError && e.status === 409) { setConflicted(true); setNote(""); setOfficerReady(false); }
      if (alive.current) setError(`${e instanceof Error ? e.message : "Update failed."} The requested change has not been confirmed. Refresh before retrying.`);
    } finally { mutating.current = false; if (alive.current) setBusy(false); }
  }
  return <div ref={dialogRef} role="dialog" aria-modal="true" aria-label="SOS details" tabIndex={-1} className="design-overlay">
    <div className="design-modal sos-detail">
      <div className="sos-detail-title">
        <FigmaIcon name="warning" size={28}/><h2 className="flex-1">SOS · #{item.id}</h2>
        <button aria-label="Close dialog" onClick={onClose} className="text-slate-400">✕</button>
      </div>
      <div className="sos-detail-body">
        <p className="text-xs text-amber-400">{item.practice?"Test request. No real emergency dispatch.":"Officer arrangements happen outside AGAPAY."}</p>
        <div className="grid grid-cols-2 gap-3">
          {[["Resident", item.resident_name], ["Phone", item.phone], ["Barangay", item.barangay], ["Location", item.location], ["Received (PHT)", sosTime(item.created_at)]].map(([k,v]) => <div key={k} className="min-w-0"><p className="text-xs text-slate-500">{k}</p><p className="font-ui text-xs font-bold text-slate-300 break-words whitespace-pre-wrap">{v}</p></div>)}
        </div>
        <p className="p-3 text-xs text-slate-400 whitespace-pre-wrap break-words" style={{ ...panel, background: "var(--adaptive-surface, #001434)" }}>{item.message || "No additional message."}</p>
        <div className="flex justify-between items-center"><span className="text-xs text-slate-500">Status</span><Status item={item}/></div>
        <div className="text-xs text-slate-400 flex flex-col gap-2 border-l-2 border-slate-700 pl-3">
          <p>Received · {sosTime(item.created_at)} PHT</p>
          {sosOfficerReady(item)&&<p>Officer ready · {item.officer_ready_confirmed_by} · {sosTime(item.officer_ready_confirmed_at??null)} PHT</p>}
          {!sosOfficerReady(item)&&item.acknowledged_at && <p>Earlier review · {item.acknowledged_by_name} · {sosTime(item.acknowledged_at)} PHT</p>}
          {item.resolved_at && <p>Resolved · {item.resolved_by_name} · {sosTime(item.resolved_at)} PHT</p>}
          {item.resolution_note && <p className="whitespace-pre-wrap break-words">Resolution: {item.resolution_note}</p>}
        </div>
        <LocationMap item={item} initialShow={openMap}/>
        {item.has_response_drill&&<details><summary>Earlier response drill</summary><SosDrillWorkspace requestId={item.id} onStarted={setDrillStarted}/></details>}
        {item.status!=="RESOLVED"&&!sosOfficerReady(item)&&!item.has_response_drill&&user.role==="admin"&&<label className="flex gap-2 text-sm" style={{display:"flex",alignItems:"center",gap:8}}><input type="checkbox" style={{width:16,height:16,flexShrink:0}} checked={officerReady} disabled={busy||conflicted} onChange={e=>setOfficerReady(e.target.checked)}/>An officer is ready to rescue this resident</label>}
        {item.status!=="RESOLVED"&&!sosOfficerReady(item)&&!item.has_response_drill&&<p className="text-xs">Arrange the officer outside AGAPAY. Only the admin confirms readiness here.</p>}
        {item.status === "ACKNOWLEDGED" && <label className="text-xs text-slate-400">Resolution note (optional)<textarea maxLength={500} value={note} disabled={busy || conflicted} onChange={(e) => setNote(e.target.value)} className="mt-2 w-full rounded border border-slate-700 bg-slate-950 p-2" rows={2}/></label>}
        {error && <p role="alert" className="text-xs text-red-400">{error}</p>}
        {conflicted && <button className="design-button" onClick={()=>void accountRequest<SosRequest>(`sos/${item.id}`).then(fresh=>{setItem(fresh);setEditVersion(fresh.version);setNote("");setConflicted(false);setError("");void refresh();}).catch(e=>setError(e.message))}>Refresh and review request</button>}
        <div className="flex gap-3">
          {item.status!=="RESOLVED"&&!sosOfficerReady(item)&&!item.has_response_drill&&user.role==="admin"&&<button disabled={busy||conflicted||!officerReady} onClick={()=>void change("ACKNOWLEDGED",true)} className={`${button} flex-1`} style={{background:"var(--adaptive-warning, #f5df00)",color:"var(--adaptive-action-foreground, #000)"}}>{busy?"SAVING…":"ACKNOWLEDGE — OFFICER READY"}</button>}
          {item.status === "ACKNOWLEDGED" && !drillStarted && <button disabled={busy || conflicted} onClick={() => void change("RESOLVED")} className={`${button} flex-1`} style={{ background: "var(--adaptive-success, #00e83a)", color: "var(--adaptive-action-foreground, #000)" }}>{busy ? "SAVING…" : "MARK RESOLVED"}</button>}
          <button onClick={onClose} className={button} style={{ background: "var(--adaptive-surface, #001637)", color: "var(--adaptive-muted, #94a3b8)" }}>CLOSE</button>
        </div>
      </div>
    </div>
  </div>;
}

export default function SOSBeacons() {
  const { page, filter, setFilter, error, syncedAt, loading, refresh, loadMore } = useSos();
  const [selected,setSelected]=useState<SosRequest|null>(null),[openMap,setOpenMap]=useState(false);
  const items=page?.items??[];
  function view(item:SosRequest,map=false){setOpenMap(map);setSelected(item);}
  return <div className="design-page sos-screen">
    <p className="subtle-note">Arrange an officer externally, then confirm readiness here.</p>
    {!!page?.counts.ACTIVE&&<div className="danger-banner"><FigmaIcon name="warning" size={24}/>● {page.counts.ACTIVE} ACTIVE SOS REQUEST{page.counts.ACTIVE===1?"":"S"} · Awaiting an available officer</div>}
    <div className="design-toolbar"><div className="design-controls">{(["ALL","ACTIVE","ACKNOWLEDGED","RESOLVED"] as const).map(f=><button key={f} className={`design-button ${filter===f?"active":""}`} aria-pressed={filter===f} onClick={()=>setFilter(f)}>{f} {page&&(f==="ALL"?Object.values(page.counts).reduce((a,b)=>a+b,0):page.counts[f])}</button>)}</div><button disabled={loading} className="design-button" onClick={()=>void refresh()}>{loading?"REFRESHING…":"REFRESH"}</button></div>
    {error&&<p role="alert" className="form-error">{error}</p>}
    <div className="design-table-wrap"><table className="design-table"><thead><tr>{["ID","Resident","Location","Received (PHT)","Status","Action"].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{items.map(item=><tr key={item.id}><td>SOS-{String(item.id).padStart(3,"0")}</td><td>{item.resident_name}</td><td className="max-w-72 break-words">{item.location}<small>{item.barangay}</small></td><td>{sosTime(item.created_at)}</td><td><Status item={item}/></td><td><button className={`design-button small ${item.status==="ACTIVE"?"danger":""}`} onClick={()=>view(item)}>{item.status==="ACTIVE"?"RESPOND":"View"}</button></td></tr>)}{!items.length&&<tr><td colSpan={6} className="design-empty">{loading?"Loading requests…":error?"Requests unavailable. Refresh when connected.":"No test requests in this view."}</td></tr>}</tbody></table></div>
    {page&&items.length<page.total&&<button className="design-button" disabled={loading} onClick={loadMore}>LOAD MORE · {items.length} of {page.total}</button>}
    {items.filter(item=>item.status==="ACTIVE").map(item=><article key={item.id} className="danger-banner sos-request-card">
      <header className="flex justify-between gap-4"><div className="flex gap-2 items-center"><FigmaIcon name="warning" size={24}/>NEW SOS REQUEST</div><small className="text-right text-slate-400">{sosTime(item.created_at)}<br/>SOS-{String(item.id).padStart(3,"0")}</small></header>
      <p className="text-xs text-slate-400">{item.resident_name} · {item.location}</p><p className="text-xs text-slate-400 break-words whitespace-pre-wrap">“{item.message||"No additional message."}”</p>
      <div className="dialog-actions mt-0"><button className="design-button primary" onClick={()=>view(item,true)}>VIEW ON MAP</button><button className="design-button yellow" onClick={()=>view(item)}>CONFIRM OFFICER READY</button></div>
    </article>)}
    <p className="subtle-note">{syncedAt?`Last synced ${sosTime(syncedAt)} PHT · Updates every 5 seconds`:"Connecting to SOS service…"}</p>
    {selected&&<SOSDetailModal key={selected.id} initial={selected} openMap={openMap} onClose={()=>setSelected(null)}/>}
  </div>;
}

