# Station 1 numeric recovery acceptance — completed

**Numeric forecasts returned automatically at 09:28 PHT on November 16, 2026.** The local Station 1 forecasting integration is accepted for the defense prototype. This closes the pending numeric-return check from the earlier device report; public forecast publication and real-world predictive accuracy remain separate, unapproved/unestablished matters.

| Check | Actual result |
| --- | --- |
| Clean rolling source window | 1,049 trusted samples at 09:28:14; zero invalid/review samples and zero duplicate boot/sequence identities |
| Local model endpoint | Staff and resident reads returned `available`, `source=model`, device-measured inputs and numeric 30/60/90-minute forecasts |
| Source identity | Actual physical ESP32 telemetry row matched the input cutoff and configuration hash |
| Existing Infinix v7 | Numeric chart returned through normal polling, without restart, reinstall, manual refresh or data clearing |
| Staff web | Chart labels matched the exact BFF response; valid target times and rain chart verified |
| OLED measured reading/status | Owner reported **1.2, NORMAL**; matched backend row 86831, 1.167702 cm, valid/NORMAL at 09:23:17 PHT |
| Rejected observations | All six earlier plausibility-review samples remain intact with flags still set |
| Frozen implementation | All 38 implementation-file hashes still match the preserved v7 checkpoint; model artifacts unchanged |

## Timeline and numbers

The final review sample remains recorded at **08:53:07.001 PHT**. At 09:27:44 three flagged samples were still inside the rolling window, so values remained withheld. At 09:28:14 none remained inside that window, and inference resumed. This was window expiry, not deletion, manual approval or threshold adjustment.

The staff response at 09:28:14.946 used physical input **1.167702 cm at 09:28:13.004 PHT**, with 1,050 valid observations in its exact request window:

| Horizon | Target PHT | Model output cm |
| --- | --- | ---: |
| 30 min | 09:58:13.004 | 1.193111 |
| 60 min | 10:28:13.004 | 1.198889 |
| 90 min | 10:58:13.004 | 1.199795 |

The existing Infinix chart was observed at 09:28:41 with **≈1.2 cm** at **09:58 /10:28 /10:58**. The staff chart also displayed1.2 cm at each horizon, matching its separately fetched BFF response. The rounded labels describe displayed model output, not verified prediction accuracy.

Model identity remains `5846277f9aa3a695f0357b3c17bea875ae0b6f4a32f3d4963b2c1f18ab2384b1`; configuration remains `198f54baa791602e1db4178dc104a229add527c35fe359d658dc4f6c389d7610`. There was no retraining, model substitution, source replay, flag clearing, geometry/threshold change or firmware reset.

## OLED scope

The owner selected the appropriate scope at the agent's discretion. This read-only acceptance checks the **sensor/status display**. Firmware reports 0.4.0 and the correct configuration identity. Serial was not opened and the device was neither flashed nor rebooted.

OLED forecast-page support exists in the source, but its operational MQTT forecast downlink remains **disabled**. Numeric OLED forecasts were not claimed or enabled. The physical OLED evidence is an owner reading, not a remote screenshot or inference from source code alone.

## Preservation and freeze

Read-only checks at 09:29:55 PHT passed: database integrity/FKs, original development database SHA-256, all API 197/gateway 200 pinned files, matching v7 implementation hashes, unchanged saved model artifacts and all six rejected samples. Geometry remains65 cm; thresholds15/25/35 cm. Existing app APK remains version7, SHA-256 `4d8a651985ede3294daabab5992b1e2a579d90df9ad2bf2e4fb3dba9a97370d6`.

Runtime identities were reverified: API 8126 PID 31992 as the sole MQTT ingestion owner, read-only gateway 8127 PID 12316, web 3036 PID 26500. PIDs are snapshots; recheck before later actions. Forecast deployments, published forecasts and notification deliveries remain 0; two shelter records and four SOS requests remain present. External delivery and SOS operational activation remain disabled. No commit, push, merge, original database migration or public deployment occurred.

The accepted implementation is frozen by verified hashes and existing recovery checkpoints. This was a read-only acceptance observation; no implementation edits, builds, installs or test-suite reruns were needed. The earlier 372-test Flutter / 47-test backend results remain historical test evidence, not newly run suites.

## Evidence

New evidence is in `data/station1-depth-recovery-20261116/`, preserving the earlier device evidence unchanged:

- `live-depth-reconnect-history.json`: rolling input quality, timestamps and duplicate counts through automatic return.
- `live-depth-v7-http.json`: actual staff/resident forecasts, source-row proof and unchanged operational endpoint restriction.
- `phone-recovery-verification.json`, `infinix-depth-recovery-before.png`, `infinix-depth-recovery-after.png`: existing v7's automatic numeric return with actual target times.
- `web-live-depth-v7-verification.json`, `web-live-depth-v7.png`: exact-response-to-render verification.
- `oled-owner-confirmation.json`, `oled-readonly-scope.json`: physical owner reading and unchanged downlink setting.
- `frozen-software-source-check.json`, `preservation-verification.json`: implementation/model/data/ownership and retained rejection evidence.

Earlier `infinix-depth-v7-acceptance.json` correctly records that numeric reappearance had not yet been observed at its capture time. It remains historical evidence. The new recovery receipt supplies that subsequently observed result; it does not rewrite the past receipt.

The remaining priorities are representative field-model evaluation, authorized current shelter occupancy/opening records, physical rain-gauge calibration and the final integrated defense rehearsal. Prototype integration acceptance does not certify real flood-prediction performance or authorize public forecast delivery.
