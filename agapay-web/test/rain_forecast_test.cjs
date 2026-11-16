const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),ts=require('typescript');
const exportsObject={};vm.runInNewContext(ts.transpileModule(fs.readFileSync('src/lib/rain-forecast.ts','utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText,{exports:exportsObject});
const {parseRainOutlook}=exportsObject;
const fixture=()=>({station_id:'STATION_001',kind:'provider_rain_forecast',status:'available',units:'mm',checked_at:'2026-11-15T15:30:00Z',fetched_at:'2026-11-15T15:29:00Z',valid_until:'2026-11-15T15:44:00Z',windows:[16,17,18].map(h=>({start_at:`2026-11-15T${h}:00:00Z`,end_at:`2026-11-15T${h+1}:00:00Z`,precipitation_mm:0,probability_percent:0}))});
test('rain forecast preserves zero and separate hourly windows',()=>{const r=parseRainOutlook(fixture(),'STATION_001');assert.equal(r.windows[0].precipitation_mm,0);});
test('rain forecast rejects missing values, gaps, wrong station and expired values',()=>{for(const alter of [r=>r.windows[0].precipitation_mm=null,r=>r.windows[1].start_at='2026-11-15T17:30:00Z',r=>r.station_id='OTHER',r=>r.valid_until=r.checked_at]){const r=fixture();alter(r);assert.throws(()=>parseRainOutlook(r,'STATION_001'));}});
test('unavailable response cannot contain numeric windows',()=>{assert.throws(()=>parseRainOutlook({...fixture(),status:'unavailable'},'STATION_001'));});
