**Superseded device/build status:** [Live device acceptance and current quality hold](STATION1-LIVE-DEPTH-DEVICE-ACCEPTANCE-2026-11-16.md). Defense v7 is now installed and its live chart was observed; the earlier v6 preparation report below is historical.

# Station 1 depth integration — November 16, 2026

The separate Defense mobile build now reads the actual Station 1 local-model endpoint, using the existing weather-style depth chart. Version 6 built successfully, but **has not been installed or inspected on a phone**: the owner said to continue backend work with the phone and hardware unavailable.

The gateway is deployed and both authenticated staff and resident HTTP reads passed. They currently return `stale_data` and three null values. The last physical observation was November 15 at 19:07:16.353 UTC (November 16 at 03:07 PHT), depth 1.339203 cm. Old observations are not replayed as fresh. This phase does not establish field flood-prediction accuracy or operational model approval.

## What changed

- The explicit development-only `AGAPAY_LOCAL_DEPTH_FORECASTS=true` build uses `/api/defense-depth-forecasts/STATION_001`. Production/staging/release builds cannot enable this local view. Normal `/api/predictions` publication gates remain unchanged.
- The local endpoint verifies the existing API session and returns only forecast/time/source metadata. It exposes neither training rows nor coefficients nor private evaluation. The complete model workspace remains staff-only; resident requests to it return 403.
- Response and mobile checks retain `scope=local_defense`, `source_class=physical_bench`, matching configuration identity and false publication/qualification flags. The response cannot impersonate a registered published forecast or a synthetic preview. Account changes, logout, expiry and backgrounding still invalidate forecast reads.
- The Home depth card reuses `ResidentTrendChart`; the accepted mobile composition was preserved. Main cards keep concise titles. Source/model review facts remain in Info and provider credits remain in About. Alerts still use measured depth.
- The web's technical empty-state wording was shortened to **Waiting for fresh readings**, **Collecting readings**, **Check sensor readings** or **Forecast unavailable**. TypeScript passed and actual stale-state browser verification was rerun; no API/MQTT restart was needed for that copy change.
- With sufficient valid history the existing local depth/rate model is used. If and only if its status is `insufficient_data`, a separately fitted current-depth model may use one actual fresh observation. It does not fabricate rate samples or fill gaps. Stale, invalid or service-error responses do not trigger this fallback.
- The fresh-observation reader enforces commissioned physical-device identity, current eligibility, configuration, active lifecycle, timestamps, quality, plausibility review, training domain and output range. Its TTL is at most 60 seconds and never exceeds the source's 120-second freshness limit. Missing or rejected input returns null forecast values.

## Models and limits

Both models use the previously captured actual Station 1 cardboard-bench snapshot, not foreign river elevation. The snapshot and fixed chronological split were preserved; no model was selected by its exposed test performance. There are 53 complete training origins, 18 calibration origins and 12 test origins. Four-hour blocks are temporal units, not independent flood events. Neither candidate beats persistence at all horizons; neither qualifies for resident flood warnings.

| Model | Identity | Inputs |
| --- | --- | --- |
| Fixed ridge depth/rate | `5846277f9aa3a695f0357b3c17bea875ae0b6f4a32f3d4963b2c1f18ab2384b1` | Valid recent depth/rate history |
| Fixed ridge current-depth | `94a85e333539ecf64ed6046c85e075fa62ecdb49df3bcc072cc830c7c5548a76` | One valid fresh depth, within 1.5107–1.9566 cm training domain |

The current-depth-only artifact has its own pre-fit protocol, coefficients, dataset identity, training cutoff and descriptive calibration/test metrics. Its test MAEs are 0.164, 2.752 and 2.283 cm at 30/60/90 minutes. It deliberately uses a different schema from operational adapters, and cannot be registered as an approved field model. The narrow training domain can still withhold immediate output after reconnect; it is not widened to make the card display numbers.

The originally saved pre-outcome HTTP forecast was compared with subsequent actual telemetry using a declared nearest-sample tolerance of two seconds and no interpolation:

| Horizon | Saved forecast cm | Actual cm | Signed error cm | Actual timestamp offset |
| --- | ---: | ---: | ---: | ---: |
| 30 min | 3.7856 | 4.203251 | -0.417649 | +0.001 s |
| 60 min | 3.2736 | 4.168949 | -0.895312 | -0.278 s |
| 90 min | 2.7147 | Missing within tolerance | — | — |

This is one correlated forecast origin, not independent field validation. The saved response was not overwritten or used to tune either model. Evidence: `data/station1-local-forecast-20261115/recorded-forecast-outcomes.json`.

## Runtime and preservation

Verified process snapshots at approximately 07:12 PHT; recheck identities before acting:

| Component | Endpoint | Worker PID | Source |
| --- | --- | ---: | --- |
| Authoritative API / sole MQTT owner | `127.0.0.1:8126` | 31992 | 197 pinned files, unchanged |
| Read-only forecast gateway | `127.0.0.1:8127` | 33780 | 200 pinned files |
| Separate staff web | `127.0.0.1:3036` | 26500 | Existing prepared web |

The earlier user-launched runtime processes were found absent. The unchanged native bench broker and guarded prepared Defense services were resumed. No second MQTT owner was started. The final gateway update stopped only the identity-verified gateway worker/launcher; API 8126 and its MQTT connection remained running throughout that update. There was an actual source-history gap; it was not filled or relabelled. The sensor subsequently remained unavailable, as the owner confirmed.

Read-only preservation checks passed: database integrity/FKs, original development database SHA-256, frozen foreign benchmark, same 65 cm geometry and 15/25/35 cm thresholds, exactly one MQTT client owner, zero operational forecast deployments/published forecasts/notification deliveries, two shelter records and four SOS requests. External delivery, mail and forecast downlink stay disabled; SOS remains practice-only. Original database migration, commit, push, merge and public deployment were not performed.

## Verification

- **55 focused backend tests passed** for current-depth rejection cases, gateway/auth, prediction contracts, rain and model preparation. **Four startup/single-owner guard tests also passed.** Two existing test-library deprecation warnings remain.
- **371 Flutter tests passed** and Flutter analysis found no issues.
- Previous unchanged web evidence: **161 tests**, TypeScript clean and rendered rain/depth/About checks. A new real-browser check against the running web verified stale depth values are absent and model review details remain accessible. A fresh depth chart was not claimed during the hardware outage.
- Actual HTTP checks verified both roles, unauthenticated denial, resident denial of the private model workspace, false local qualification/publication flags, no private model material and unchanged unavailable operational prediction state. Verification sessions were logged out without storing tokens.
- Separate Defense **APK version 6** built and package/version checked. SHA-256: `e6992f531eae114661716e867928eb6faa570e5fac7e1a6cc776237847abded1`. It is **ready, not installed**. OPPO/Infinix v5 installation and earlier rain/offline checks remain historical evidence, not proof of v6 depth rendering.

Evidence directory: `data/station1-local-forecast-20261115/`. Important new receipts are `backend-depth-final.log`, `launcher-guards-final.log`, `flutter-depth-final.log`, `flutter-depth-analysis.log`, `mobile-v6-build.json`, `depth-view-verification-20261116.json`, `web-depth-stale-verification.json` and `final-preservation.json`.

## Resume

From the repository root, with the existing native bench broker already running:

```powershell
./agapay-backend/scripts/start-forecast-defense.ps1
./agapay-backend/scripts/start-forecast-defense.ps1 -CheckOnly
```

When the Infinix is connected, unlocked and authorized, this reviewed helper updates only its `.defense` package from the expected v5 APK, checks accepted package hashes, preserves application data and restores only the 8127 tunnel:

```powershell
./agapay-backend/.venv-auth/Scripts/python.exe ./data/station1-local-forecast-20261115/update_phone.py --infinix-depth
```

Do not run it against an unexpected installed version without reviewing that newer baseline. No further physical flood-alert/SOS sequence is needed merely to install the chart. First verify genuine fresh telemetry, then the authenticated local response, Home depth/rain chart, Info, cold restart, expiry/offline and reconnect. Retain the measured-alert and external-delivery fences.

## Recovery

The protected root is `C:\Users\Asus\AGAPAY-Defense\station1-20261115`.

- `private/forecast-depth-before-v6`: previous v5 APK, exact six mobile preimages, added-file list and before/after hashes.
- `forecast-gateway-20261115/source-before-current-depth.zip`: previous gateway source **and its source manifest**. Restore only after stopping the verified gateway process; remove the newly added `app/ml/current_depth.py`, restore prior source/manifest and resume the guarded gateway. Do not stop API/MQTT or restore a database for this client-only rollback.
- Earlier `source-before-local-depth-view.zip`, `source-before-research-window.zip` and client v3/v4/v5 checkpoints remain intact.
- `private/depth-status-wording-v6` preserves the one web preimage before the concise empty-state wording change.

These are local recovery checkpoints; the prior independent encrypted Drive backup and offline recovery key remain unchanged. The new source/evidence checkpoint excludes credentials, private account settings and live databases. No downgrade or database rollback was executed during this phase.

Remaining acceptance: reconnect hardware and phone for actual v6 live chart verification; acquire representative local field/high-water data and independent validation for operational flood forecasting; obtain current authorized shelter occupancy/opening records; finish physical rain-gauge acceptance. None of those results is fabricated by this integration.
