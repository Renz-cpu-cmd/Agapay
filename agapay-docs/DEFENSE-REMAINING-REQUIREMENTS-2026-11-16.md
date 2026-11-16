# Remaining AGAPAY defense requirements — OLED milestone closed

**The OLED milestone is closed for the accepted local defense demonstration. Firmware0.4.1 remains frozen.** Numeric display, physical expiry/recovery and NORMAL/quiet behavior passed; EVACUATE is an owner-confirmed pass. Earlier captured-window and duration limitations remain in the [physical report](STATION1-OLED-PHYSICAL-ACCEPTANCE-2026-11-16.md). Closure does not imply field flood-prediction qualification or activate operational/public delivery.

## Rain gauge: retain the completed checks; resolve the calibration evidence

The owner asked whether calibration was already completed. The records found distinguish these activities:

| Existing evidence | What it establishes |
| --- | --- |
| November13 `ultrasonic-calibration/ACCEPTANCE.md`, three ruler-position trials /60 valid readings | Single-point ultrasonic distance check of the approximate65cm rig |
| November14 integrated hardware acceptance | Physical station integration, rain counter persistence through power cycles, matching configuration and normal display |
| Subsequent genuine rain packets/tips and current journal | Tip/event handling,0.70mm-per-tip conversion and persistent cumulative counter |
| Controlled water volume, actual collector area and measured tip totals | No matching evidence found in the inspected acceptance/runbook/bench records |

This is a missing documented volume-calibration result, not a claim that the owner never performed such a check. The existing `data/bench-20261113/calibrate.py` explicitly captures **ultrasonic distance**. Keep0.70mm/tip and accepted hardware unchanged. Do not repeat physical work blindly or label tip-count verification as a new volume calibration. If earlier measured-volume records exist, reconcile those first.

A future volume check needs the actual gauge model/collector opening dimensions, known water volume, flow/duration, starting/ending counter and a documented uncertainty/tolerance appropriate to that model. With volume in mL and opening area in cm², equivalent rainfall is `10 × volume / area` mm; divide by observed tips for mm/tip. Opening dimensions must describe the actual collecting area. No guessed area, borrowed model-specific bottle volume or automatic coefficient adjustment is appropriate. General calibration guidance uses known water quantities and controlled flow; see the [WMO precipitation measurement guidance hosted by NWS](https://www.weather.gov/media/epz/mesonet/CWOP-WMO8.pdf) and [USGS precipitation-gauge calibration guidance](https://water.usgs.gov/water-resources/memos/memo.php?id=654).

No calibration pour/manual tip was requested or performed in this review. No electrical/wiring change, serial access, firmware build or coefficient/configuration change occurred. Any future calibration observations must be identified as controlled test activity in the evidence; do not silently treat poured water as natural storm observations in field-model evaluation. A changed coefficient would require separately reviewed configuration/model compatibility rather than editing the frozen device in place.

## Forecast validation: new saved-output audit, unchanged predictors

The saved pre-outcome checkpoint was hash-verified, and four local forecast origins were evaluated against subsequent trusted physical Station1 readings with a declared±2-second tolerance and no interpolation. Every target was after the archived checkpoint time, and origin measurements were received before issuance. Future targets stay pending. Display-rounded outputs and full-precision outputs are evaluated separately, with persistence at matching precision.

Snapshot at15:34 PHT:

| Precision / horizon | Scored cases | Model MAE cm | Persistence MAE cm |
| --- | ---: | ---: | ---: |
| Display0.1cm /30min |3|0.039367|0.039367|
| Display0.1cm /60min |1|0.133650|0.033650|
| Full model precision /30min |1|0.051670|0.000000|

Five targets were scorable; seven were still future targets at this snapshot. Individual cases retain timestamps, model IDs, input/target row IDs, firmware versions, signed errors and intervening invalid/review-sample counts. This is a small correlated **cardboard-bench** sample, with quiet levels and a controlled sensor disturbance; it establishes neither independent flood-event accuracy nor local field transfer. It provides no basis to tune the frozen predictors or claim an85% accuracy result. No model was trained, selected, registered or published by this audit.

The separate foreign event-aware benchmark remains frozen. Its validation-selected model is rate; the90-minute crossing audit found rate1/6 and rain-ridge2/6 misses across only two usable high-water regional groups. Those estimated-bank/elevation proxies are not Station1 flood-depth validation. Representative reviewed local rainfall/depth data, independent high-water and negative events, chronological separation, baseline skill and missed/false alarm/lead-time/uncertainty evaluation remain required. Reusing exposed test events for tuning would not produce new independent evidence.

New reproducible audit: `data/defense-readiness-20261116/audit_saved_forecast_outcomes.py`; output `saved-live-forecast-outcomes.json`. The inputs came from the immutable completed OLED evidence ZIP. Earlier successful inference/display tests remain integration evidence rather than predictive-skill evidence.

## Shelter readiness: preserve current staff edits

Actual read-only snapshot at15:31 PHT differs from older documents that listed both occupancies unknown:

| Shelter | Saved capacity | Saved occupancy | Record state | Readiness limitation |
| --- | ---: | ---: | --- | --- |
| UCU |200|Unknown|Inactive, version2 verified|Staff must enter current occupancy/opening and verify the resulting revision |
| UCNHS |300|100|Active, version3 unverified|Existing staff edit must be reviewed; its observation is stale and the revision is unverified |

UCNHS's saved100 is not a newly verified current count. Its capacity/occupancy observation time is November15,13:12 UTC. No value was overwritten, reset to0, inferred from capacity or refreshed without staff evidence. Both records remain unsuitable for an **Available** recommendation under existing guards. The administrator should confirm current people/capacity, actual opening status and observation time, save the exact revision and verify it under the existing barangay/area authority. Supplies remain staff-only; they do not refresh occupancy. Route directions do not establish flood-safe passage.

This review does not independently certify local-government authority or current shelter conditions. No shelter writes or authority grants were made.

## Final rehearsal and documentation

Use the preserved physical alert/SOS and app/web acceptance evidence; no repeated loud flood sequence or new firmware update is needed for this closed OLED milestone. A final scheduled rehearsal should confirm fresh station identity/data, source quality and offline behavior, charts across both clients/OLED, current staff-verified shelter records, and the resident→admin→external officer coordination→admin acknowledgement→resident status workflow. Any new SOS rehearsal stays practice-only and must not invent an external agreement, call or real dispatch.

The existing core services and display feed remain unchanged. At15:31 PHT: API8126 PID31992, gateway8127 PID12316, web3036 PID26500; physical0.4.1 NORMAL readings, rain counter516/0.70mm per tip, four SOS requests/two shelters, zero operational deployments/published forecasts/notification deliveries.13 frozen software hashes and the original DB hash matched. Forecast withholding from the15:09 invalid samples was still active at that snapshot; later recovery must be observed rather than assumed.

Priorities now have concrete evidence boundaries: reconcile any existing rain-volume calibration record; obtain current authorized shelter facts; collect representative field forecasting data; conduct the quiet integrated rehearsal with authorized participants; consolidate the preserved evidence for defense. No original DB migration, public deployment, operational dispatch, commit, push, merge, model retuning or accepted UI change occurred.
