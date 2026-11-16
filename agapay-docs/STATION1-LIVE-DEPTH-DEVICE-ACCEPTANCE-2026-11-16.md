**Recovery update:** [Numeric return completed at09:28PHT](STATION1-NUMERIC-RECOVERY-ACCEPTANCE-2026-11-16.md). The quality-hold/pending statements below describe the earlier capture; they are retained as historical evidence.

# Station 1 live depth display and device acceptance

**Live depth inference was displayed on both the Infinix and staff web on November 16, 2026.** Defense v7 is installed, using the existing weather-style charts and genuine Station 1 input. Offline saved Home and network recovery were also observed.

**Current state:** the owner's subsequent target/gauge test created six plausibility-review samples. The backend and phone correctly withhold depth predictions while those samples remain in the 35-minute input window. Numeric forecast reappearance after that new test has **not** been observed. The last recorded review sample was 08:53:07 PHT; if no more invalid/review samples occur, the window can clear after approximately 09:28:07 PHT. This is conditional, not an observed recovery result. No flags were cleared or historical readings replayed to force numbers.

## Actual live evidence

The sensor reconnected around 08:10 PHT. Out-of-range startup/positioning observations ended at 08:15:07. The owner then reported the target steady. A bounded read-only observer recorded real timestamps, configuration identity, quality, history span and duplicate counts. At 08:50:31 it observed 1,043 recent trusted samples, zero invalid/review samples and zero duplicate boot/sequence identities.

Both staff and resident authenticated local-depth HTTP reads then returned `available`, `source=model`, `timestamp_basis=device_measured`, `preview_allowed=false`, with the same source configuration and trained depth/rate model. Inputs were matched to an actual physical-device telemetry row, not a synthetic fixture.

Example from the staff read at 08:50:32 PHT:

| Horizon | Actual target PHT | Predicted depth cm |
| --- | --- | ---: |
| 30 min | 09:20:31.001 | 1.148666 |
| 60 min | 09:50:31.001 | 1.163320 |
| 90 min | 10:20:31.001 | 1.173824 |

Actual input row 85848 measured **1.116249 cm at 08:50:31.001 PHT**. Model identity remains `5846277f9aa3a695f0357b3c17bea875ae0b6f4a32f3d4963b2c1f18ab2384b1`. No retraining, model selection, registry approval or publication was performed during this device acceptance.

- The staff web chart was checked against the **exact BFF response used to render it**: all three one-decimal labels matched. The rain chart and accessible model-review details also passed. Evidence: `web-live-depth-v7-verification.json`, `web-live-depth-v7.png`, `web-live-rain-v7.png`.
- The Infinix displayed all three depth points with real future times **09:22 / 09:52 / 10:22 PHT**, each approximately **1.2 cm** at that capture. Evidence: `infinix-depth-v7-live.png`. These are later source cutoffs than the HTTP example above; independent client polls are not presented as one simultaneous reading.
- Main cards retain concise labels, source/model facts remain in Info and provider/license credits remain in About. The phone Info and About screens were physically inspected. No certification badge was added.

## Fixes completed during device verification

1. **Local chart precision:** the shared operational formatter enforced whole centimetres, hiding small changes in the local view. The local chart now displays one decimal with the approximation symbol; reviewed operational display resolution remains unchanged.
2. **Local causal metadata:** the app rejects future/stale source times, mismatched horizon targets, excessive TTL, synthetic timestamp basis and invalid model identity before rendering local output.
3. **Concurrent read connections:** actual gateway requests exposed the default SQLite `SingletonThreadPool` closing connections still used by another request. Forecast reads now use `NullPool`, keeping a separate read-only file connection per session. A twelve-thread regression passed, including denial of attempted writes to a disposable read-only database. Twelve simultaneous authenticated requests to the actual endpoint all returned HTTP 200 in 0.33–0.93 seconds.

Only the additive gateway was restarted for the connection fix. The authoritative API and MQTT ingestion owner remained running. Existing original data, firmware, geometry, thresholds and accepted installed applications were preserved.

## Offline and reconnect evidence

Only the Infinix's **8127 USB reverse tunnel** was briefly removed. API/MQTT and genuine sensor ingestion continued. The separate `.defense` app was cold-started without clearing application data.

- Saved Home remained readable and displayed **Offline · saved view** and **Last known**, rather than fresh/current status.
- The offline depth card displayed **Forecast unavailable**, with no numeric forecast. Actual saved measurements remained distinct from forecast output.
- The tunnel was restored in a `finally` block. A new cold start recovered **Updated**, **Online** and fresh measured depth. `infinix-depth-v7-recovery-check.png` was visually inspected.
- Android's foreground transition and intermittent hierarchy-idle failure required bounded inspection retries. The source/API tunnel was restored after each attempt. These automation failures were not treated as successful full numeric-resumption tests.

During this check, the owner moved/touched the target or gauge and explicitly confirmed doing so. Actual depth briefly jumped to **33.63265**, **37.78295** and **34.2329 cm**, then returned near 1.2 cm. Six samples received `immediate_escalation_review`, `implausible_sample_review` or `implausible_recovery_held`. Measured alert escalation was retained; forecasting was withheld. The rain counter also advanced from 491 to 492 tips, with the physical tip recorded as 0.7 mm. This is observed counter behavior, not a physical calibration acceptance result.

The original numeric-resumption assertion therefore could not pass after reconnect. Follow-up actual HTTP and phone checks explicitly verified **fresh network readings plus the matching plausibility rejection and absent forecast values**. This is recorded separately from numeric forecast resumption; the acceptance receipt does not claim that numbers reappeared after the new rig test.

## Build, tests and runtime

- Separate Infinix package: `com.agapay.agapay_mobile.defense`, **version 7**. APK SHA-256: `4d8a651985ede3294daabab5992b1e2a579d90df9ad2bf2e4fb3dba9a97370d6`.
- Existing development package SHA-256 remains `816d58b74fd6c5c0a32559f37d7ed661dcf75b0850427c0c9eb1a3fb79d72e53`; no production package is installed on this Infinix. OPPO was not connected for this update.
- **372 Flutter tests passed; Flutter analysis clean.** Latest **47 focused backend tests passed**, including the connection regression. Earlier unchanged model-preparation nine tests, four owner/startup guard tests and 161-test web evidence remain separately identified.
- Verified runtime snapshots: API **8126 PID31992**, gateway **8127 PID12316**, staff web **3036 PID26500**. Recheck process identities before any action. API source197 / gateway source200 pinned files. The gateway's source connection remains read-only and it starts no MQTT subscriber.
- Final preservation checks passed: original database hash and frozen foreign benchmark unchanged; database integrity/FKs good; a single MQTT ingestion owner; geometry **65 cm**, thresholds **15/25/35 cm**; zero operational forecast deployments, published forecasts and notification deliveries; two shelters and four SOS requests retained.

The normal operational prediction endpoint still returns `not_trained`. Local depth envelopes retain false publication/qualification flags; resident access to the private model workspace remains 403. External delivery/mail/downlink remain disabled and SOS remains practice-only. This verifies live integration, **not field flood-prediction accuracy**. The locally fitted ridge model's earlier baseline/field-validation limitations remain unchanged.

## Evidence and recovery

Evidence is in `data/station1-local-forecast-20261115/`: `live-depth-reconnect-history.json`, `live-depth-v7-http.json`, `gateway-read-concurrency-live.json`, `mobile-v7-build.json`, `infinix-depth-v7-update.json`, `infinix-depth-v7-acceptance.json`, `post-live-plausibility-review.json`, screenshots and test logs. The device receipt explicitly records `numeric_forecast_reappearance_after_reconnect_verified=false`.

Protected root: `C:\Users\Asus\AGAPAY-Defense\station1-20261115`.

- `private/depth-labels-before-v7`: installed v6 APK and three exact source preimages.
- `private/gateway-read-pool-before`: previous gateway logs/runtime/source manifest.
- `forecast-gateway-20261115/source-before-read-pool.zip`: previous pinned gateway source and manifest.
- Earlier v3/v4/v5/v6 checkpoints, original database and independent encrypted backup/offline key remain intact.

Startup remains `./agapay-backend/scripts/start-forecast-defense.ps1`, with the prepared native broker running. Use `-CheckOnly` for read-only preflight. Do not start API8100 alongside the current owner or rerun one-shot installers against an unexpected installed APK hash. No commit, push, merge, original migration, public deployment or operational dispatch was performed.

Remaining: observe numeric forecast return after a clean input window, representative local field forecasting validation, current authorized shelter occupancy/opening records and physical rain-gauge calibration. Further manual target/gauge testing can create additional quality holds; those observations remain in the record rather than being erased.
