export default function ForecastInfo(){
  return <details className="text-xs" style={{maxWidth:320}}><summary aria-label="Depth forecast details" title="Forecast details" style={{cursor:'pointer',listStyle:'none',fontSize:18,textAlign:'right'}}>ⓘ</summary><div className="design-panel p-3" role="note"><p>Model review: incomplete. Not approved for resident flood warnings.</p><p>The model uses prototype sensor measurements. Alerts use measured depth.</p></div></details>;
}
