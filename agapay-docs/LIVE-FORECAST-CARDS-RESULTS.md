# Historical v5 forecast-card results

**Superseded current status:** [Station 1 depth integration, November 16](STATION1-DEPTH-INTEGRATION-2026-11-16.md). The v6 APK is built but not installed; hardware is unavailable and current depth responses are stale. The remainder records the earlier v5 phase.

# Live forecasting and forecast cards

This update implements a live rain outlook in the staff web and separate Defense mobile app, plus a live locally trained depth model in the staff ML workspace. The existing weather-style chart presentation is reused. Main cards use short titles, figures and update times; provider credits are in **About AGAPAY**, and model review details are behind the depth card's Info control.

**The local depth model has not been approved for resident flood warnings.** No operational model approval, deployment or published flood-depth product was created. Removing repeated card text does not change that state. The normal resident depth card remains unavailable until its existing review requirements pass. No “official” or certification badge was added.

## Current data flow

```text
ESP32 → existing MQTT owner / API 8126 → authoritative defense database
                                             ↑ read-only forecast gateway 8127
                                             ├─ same API/auth proxy, one attempt
                                             ├─ provider rain forecast
                                             └─ staff-only local depth inference
Staff web 3036 and Defense mobile v5 → gateway 8127
```

API 8126 was never stopped during this work and remains the sole MQTT ingestion owner. The new loopback gateway starts no subscriber, migrates no database and reads the source database through SQLite read-only connections. Existing endpoint authorization remains with API 8126. The gateway forwards each mutation once and does not retry ambiguous failures. Resident accounts can read rain forecasts; they receive HTTP 403 for the local model workspace.

The gateway does not represent a different station or database. Station 1 retains its 65 cm prototype installation and 15/25/35 cm thresholds. Different historical station geometries were not combined.

## Rain forecasting

- Source: [Open-Meteo Weather Forecast API](https://open-meteo.com/en/docs), best-match provider weather models, using the station's existing registered area coordinates (15.98, 120.56), not a resident's GPS.
- Three upcoming **complete hourly intervals**, precipitation in mm and provider precipitation probability. These are not three synthetic 30/60/90-minute depth predictions.
- The provider defines precipitation as the preceding hour's accumulation. Returned timestamps are converted into explicit start/end intervals; partially elapsed intervals are excluded. No hourly-to-quarter-hour interpolation was introduced.
- Retrieval time is displayed accurately. The API response does not supply a model issue timestamp; none is invented. A ten-minute server cache retains the original retrieval time and bounded expiry. Missing, stale, invalid-unit or failed responses show no forecast values, rather than invented zero rain.
- The mobile card uses `ResidentTrendChart`, retaining real interval spacing, zero markers, numeric labels and accessible hourly-interval labels. Web uses the same visual hierarchy with hourly bars/zero markers. Forecast precipitation remains separate from the physical gauge measurement.
- Credits and the [CC BY 4.0 licence](https://open-meteo.com/en/license) are available in About on both clients, as requested. The About credit also identifies display selection/rounding. No paper-only attribution assumption was used.

Live rain responses were verified through both staff and resident sessions and visually checked in the running web and Infinix app. Observed zero-rain predictions came from the live provider response, not bundled examples. They are forecasts, not a guarantee of no local rain or flooding.

## Local depth model

A new consistent SQLite snapshot was captured using SQLite's Backup API in the existing protected defense-private directory. Integrity and foreign-key checks passed; the source was opened read-only. The foreign Blue Heart benchmark remains frozen and its cached predictions/evaluation and recovery archive were verified unchanged.

Snapshot: `private/local-forecast-research-20261115/station1-snapshot.sqlite3`, SHA-256 `05d8ddd3f491ceaaca8adc6eb9a624d5a2a7df58e7b631f15648077d0d8fc9b7` under the defense root. A pre-fit protocol was saved before fitting the new candidate.

Only the matching Station 1 prototype configuration was exported: 2,092 observed closed-minute bins, 901 missing minutes, spanning November 13 13:21 UTC through November 15 15:13 UTC. Missing periods were not interpolated. The existing fixed ridge method was fit with depth/rate features and chronological four-hour blocks: 53 training, 18 calibration and 12 complete test origins; six additional test origins were unavailable. Blocks are temporal evaluation units, not independent storms.

| Horizon | Local model MAE cm | Persistence MAE cm | Rate MAE cm |
| --- | ---: | ---: | ---: |
| 30 min | 0.164 | 0.160 | 0.181 |
| 60 min | 2.752 | 2.552 | 2.579 |
| 90 min | 2.283 | 2.119 | 2.171 |

The candidate remains worse than persistence at every horizon. It is a genuine locally fitted model, but the observations are cardboard-derived bench depth, not representative storm hydrology. It does not establish operational flood accuracy, a calibrated predictive interval or an 85% accuracy claim.

Model identity: `5846277f9aa3a695f0357b3c17bea875ae0b6f4a32f3d4963b2c1f18ab2384b1`. Artifacts, CSV, model card and evaluation are in the protected `long-horizon-evaluation` directory beside the snapshot. This is separate from the frozen foreign-source models.

Live inference now runs against actual current Station 1 observations. The staff-only reader uses a 35-minute history containing the existing 30-minute numerical feature window. Invalid observations inside that window, large gaps, stale data, configuration mismatch, plausibility review or station lifecycle restrictions still withhold values. Older flags outside the actual feature window do not block this prototype-only reader. The standard operational reader retains its original one-hour window. Tests enforce that the shorter reader cannot accept a field-reviewed or mismatched source.

The staff chart uses actual future target timestamps and a dashed forecast line, with one-decimal labels and the three horizon values. It shows no unsupported confidence band. Plain card titles do not promote the model; review status is accessible in Info, and operational publication gates remain unchanged.

## Verification

- **53 focused backend checks passed:** 49 forecast/model/auth/gateway tests and four existing single-owner/startup guard tests. Temporary test databases and mocked provider responses were used for automated failure cases. Two existing testing-library deprecation warnings remain.
- **161 web tests passed**, with TypeScript checking clean. Five focused rain/depth parser tests and type checking also passed after the final axis-format refinement.
- **368 Flutter tests passed**, including the shared chart interval/zero semantics check. Final Flutter analysis is clean. Two redundant null assertions were removed after the full test run; the change was compile-checked and does not alter runtime behavior.
- Real HTTP checks passed: staff/resident login, rain availability, staff model inference, resident denial of the private model route, and unchanged unavailable official prediction state. Verification credentials/tokens were not printed or saved in evidence. Verification sessions were logged out.
- Browser checks used an isolated Edge context against the actual web/API: both charts rendered; main cards contained no repeated provider/qualification prose; model details opened; About displayed provider/licence links. The check waits for client hydration before opening About. Screenshots were inspected; a clipped numeric axis was corrected before the final capture.
- Separate `.defense` **version 5** APK installed on OPPO and Infinix. SHA-256: `c2124d0bc16c3037235de1fc87bda62e2337e8085bb822f11416046cc52c224e`. Installed production/development applications were not replaced, and their hashes remained unchanged. No app data was cleared.
- OPPO version 4 live Home/rain was inspected; version 5 installation was verified. OPPO touch injection was restricted and the phone was disconnected before its final chart capture. The owner then connected the Infinix, authorized USB debugging and requested that it be used instead.
- On the **Infinix**, the normal rehearsal-resident login, fresh Home measurements, reused rain chart, concise card copy and About credits were physically inspected. A brief removal of only its 8127 tunnel preserved encrypted saved Home on cold start and labelled it Last known. Restoring the tunnel and allowing startup to complete recovered fresh readings without clearing data or creating an SOS. An initial four-second recovery probe saw the loading screen; the bounded follow-up verified successful recovery.

The principal evidence directory is `data/station1-local-forecast-20261115/`. It contains live responses, test logs, phone installation hashes, screenshots, browser verification, offline/recovery evidence and the final preservation receipt. Date-bearing directory names identify the start of the work; recorded UTC timestamps identify each actual check.

## Startup and rollback

From the repository root:

```powershell
./agapay-backend/scripts/start-forecast-defense.ps1
# Read-only service/data/source check:
./agapay-backend/scripts/start-forecast-defense.ps1 -CheckOnly
```

The workflow resumes only already prepared pinned gateway code, uses the existing guarded defense API startup, starts the separate web if missing and restores 8127 tunnels only for the two explicitly authorized phone serials when connected. It does not stop a running bench, migrate a database, retrain a model or activate external delivery. Running it with the prepared services already active passed without changing MQTT ownership. A complete machine reboot/cold service startup was not performed during this acceptance run.

Rollback material is in the protected defense root:

- `private/forecast-web-before-20261115`: original three web preimages and allowlisted added-file list; original web launcher/API 8126 setting remains preserved.
- `private/forecast-mobile-before-20261115`: previous Defense v3 APK and original source preimages.
- `private/forecast-cards-before-v5`: Defense v4 APK, client source preimages and precise added-file lists.
- `private/forecast-axis-before-v5`: the two source preimages before axis formatting.
- `forecast-gateway-20261115/source-before-research-window.zip`: prior gateway source checkpoint.

To return to the earlier clients, stop only identity-verified defense-web/gateway workers, restore these allowlisted source preimages in reverse order, remove only the listed added files and start the preserved original defense-web launcher. Restoring a prior debug APK uses the same `.defense` package and preserved signing identity; do not uninstall or clear its data. Original accepted applications and the original database need no rollback because they were not changed. A client downgrade was not executed in this run.

## Preservation and outstanding qualification

The final receipt verifies API 8126's 197 pinned files, gateway 8127's 199 pinned files, a single MQTT owner, original database hash, 65 cm geometry/thresholds, disabled external delivery, zero operational forecast deployments/published products, two shelter records and four SOS requests. Fresh sensor history continues to accumulate. No original database migration, new Git commit, push, merge, public deployment or real emergency dispatch occurred.

Source and recovery packages from this work are **local** checkpoints; they do not replace the earlier independent encrypted backup/offline key. Private credentials, account settings and the live database are excluded from the source/evidence ZIP.

Remaining depth-forecast requirements are representative local field measurements, independent high-water/validation/calibration events, useful baseline skill, uncertainty and threshold-crossing evidence, and reviewed site/datum/decision policy. They cannot be supplied by changing a display label. Current shelter occupancy and physical rain-gauge calibration remain separate acceptance items; no values or calibration results were invented here.
