# AGAPAY defense integration: execution results

November 15, 2026, Asia/Manila. **Update: the approved live handover subsequently passed.** Read [Station 1 live handover results](STATION1-LIVE-HANDOVER-RESULTS-2026-11-15.md) for the current owner, live evidence, correction, recovery and remaining acceptance items.

The following sections preserve the **earlier preparation-stage report**, including its historical runtime and pending-approval statements. They are not the current ownership state: API 8126 now owns ingestion and API 8100 is stopped.

## Implemented environment

| Component | Result |
| --- | --- |
| Runtime | `C:\Users\Asus\AGAPAY-Defense\station1-20261115`, owner/SYSTEM restricted, outside OneDrive/package storage |
| Shared API | `http://127.0.0.1:8126`, pinned backend, one worker, historical preparation copy |
| Staff web | `http://127.0.0.1:3036`, server-side upstream 8126, independent cookie `agapay_defense_session` |
| Resident APK | Separate `com.agapay.agapay_mobile.defense`, label **AGAPAY Defense**, normal `lib/main.dart`, API 8126 |
| OPPO | Installed alongside both accepted packages; USB reverse 8126 established |
| External delivery | Disabled; recovery generation remains **RECOVERING** |
| Live ownership | Bench API 8100 remains the sole active MQTT ingestion owner |

The former 8116/3026 rehearsal, existing 3100/3024 dashboards, original database, encrypted recovery backup and offline kit remain preserved. New ports keep the accepted checkpoint intact. No source UI redesign occurred. The only original mobile/web generated-code change is the forecast contract checksum for an explicitly bench-classified draft model; presentation code remains unchanged.

The APK SHA-256 is `3260c293367b5735be0747565d9e7bbc4015ad2ec746a2c39bfcd0361f1e139c`. Installation verified that both existing packages' APK hashes stayed unchanged:

- Production: `96fa9f7e19fb1e7aa1d0d57fc1239275ede5718bba21fe4bf0977fae24c6c3a6`.
- Previous development: `acbf748fee46fb6766a19458b106275d75115c2ac435b3bcb78a8b0c4b92f147`.

The defense package has separate Android storage, so accepted encrypted data, login sessions and SOS receipts are not reused across backends. Its copied dependency lock matches the original. Firebase delivery remains disabled. Generated credentials and pending broker settings are restricted to the runtime's private directory and were not printed or uploaded.

## Validation actually run

| Check | Observed result |
| --- | --- |
| Backend core profile | **1,068 passed, 58 skipped**, 30 warnings; 24m12s |
| Backend ML profile | **33 passed**, 2 dependency warnings |
| Backend hybrid profile | **29 passed**, 2 dependency warnings |
| Final focused MQTT/export checks | **3 passed**, 2 dependency warnings |
| New export/classification checks without shared DB fixtures | **3 passed** |
| Pure live-launcher ownership/approval guards | **4 passed**, including cross-process exclusive ownership |
| Complete copied Flutter suite | **360 passed** |
| Flutter analysis | **No issues** |
| Separate Android debug build | **Succeeded** |
| Copied web suite | **153 passed** |
| Web TypeScript | **Clean, exit 0** |
| Shared API HTTP acceptance | **36 passed**, repeated after a controlled defense-only restart |
| Staff web authentication/proxy HTTP checks | **37 passed** |
| Firmware host bench tests | Passed actual firmware acquisition, unchanged alert tiers, offline journal, ACK/reboot and rain contract checks |
| Firmware release guards | Rejected prohibited bench/unprovisioned release configurations as expected |
| Existing rainfall model parity | Hashes verified; 100 Python/browser origins matched within **8.88e-16 mm** |
| Rollback capsule | Disposable startup ready; full OpenAPI exactly matches active bench |

The 58 skipped core checks are explicitly skipped tests in the local profile; this is not a complete PostgreSQL/provider/production acceptance claim. The core warning set includes an earlier fake MQTT client's background downlink warning. Its fixture was corrected to disable the unrelated publisher, and the relevant test passed again with only the known dependency deprecations. Other warnings include Starlette/AnyIO and Firebase API deprecations. No CI, real external provider, field-calibration or operational-response acceptance is claimed.

The API tests verified audience/role restrictions, shared measurement timestamps, correct 15/25/35 cm thresholds, prototype configuration identity, empty shelter registry, drill-only SOS policy state, withheld forecasts and recovery fencing. The preparation snapshot remains explicitly stale/offline. Restarting only the new API preserved its database and left the live bench untouched.

## Forecasting: real work and exact limitation

The LSTM `model.h5`, `scaler.pkl` and `train_model.py` were verified to be empty placeholders. This execution does not call a ridge model an LSTM or claim 85% accuracy.

Implemented a read-only export/training command using genuine authenticated ESP32 observations from one configuration hash. It closes UTC minute bins with medians, retains original receipt availability, does not interpolate missing minutes, partitions chronological four-hour evaluation blocks, and uses the existing causal depth/rate features and fixed ridge regularization. Blocks are temporal bench units, not independent flood events.

Added a **physical_bench** draft model classification and regenerated shared contracts. Existing field approval continues to require **physical_field**, independent review, field-reviewed datum/configuration and qualified decision uncertainty. Bench or synthetic data cannot pass it. An incomplete training artifact is not a valid publishable registry candidate.

The evaluated snapshot contains **61,719** telemetry rows overall. The selected configuration exported **1,419 observed minute bins**, spanning November 13 13:21 UTC through November 15 02:41 UTC, with **822 missing minutes**. The existing quality/causality requirements yield **53 training origins, 0 calibration origins and 0 complete held-out origins** at the required horizons. A real fixed-ridge artifact was fit and retained, but held-out errors and predictive uncertainty cannot be reported. No model was registered, approved, deployed or published. Resident forecasts correctly remain unavailable.

The reproducible offline command is:

```powershell
Set-Location agapay-backend
.venv-auth\Scripts\python.exe -m app.ml.bench_depth --snapshot <new-read-only-snapshot.sqlite3> --configuration-hash 198f54baa791602e1db4178dc104a229add527c35fe359d658dc4f6c389d7610 --output <new-output-directory>
```

The existing rainfall Random Forest remains independently evaluated on ERA5 rainfall, with saved held-out MAE approximately **0.2965 mm**, versus persistence **0.3236 mm** and zero-rainfall **0.3823 mm** across the reported hourly targets. Its parity and artifact hashes were rechecked. Those scores are rainfall errors, not flood-depth accuracy, and were not substituted into the resident forecast card.

## Staff operations and physical checks

UCU and UCNHS remain recognized destinations with unknown/unconfirmed capacity because no authoritative, timestamped shelter records were supplied. Residents continue to receive capacity/availability without private supply fields. Existing tests verified full, stale and unknown restrictions; no real capacity was invented and no route was certified flood-safe.

The manual SOS code remains: resident request → admin review → external officer call → officer agreement → admin records phone confirmation → resident sees the recorded response state. Acknowledgement or a connected call alone does not record approval, departure or arrival. Automated drill tests passed. A real participating-person roster, reviewed drill duty window and witnessed call are still needed; no fictional call was recorded in the shared environment.

The OPPO was locked during GUI inspection. The owner was asked to unlock it; no PIN or lock was bypassed. No new phone-screen success is claimed. The Infinix was absent. Browser UI inspection in this fork was unavailable because no browser provider was connected and native Chrome could not be restored through the available control API. The new web tab was queued for this fork; HTTP/component verification is distinct from rendered inspection.

## Startup, preservation and next decision

```powershell
agapay-backend\scripts\start-defense.ps1 -CheckOnly
# Start only missing prepared defense services, then verify their identities:
agapay-backend\scripts\start-defense.ps1
```

These commands never stop the bench or migrate a database. Future live mode requires an explicit owner approval reference and a verified quiescent capture. The replacement refuses to start while the bench API is listening and stops itself if the bench reappears.

The [concrete live handover review](STATION1-LIVE-HANDOVER-REVIEW-2026-11-15.md) describes exact service interruption, native recovery, settings, acceptance and rollback. The owner must explicitly approve that action before ingestion can move to the shared defense API. The old bench dashboard 3100 will temporarily lose API 8100 during replacement ownership; the defense clients use 3036/8126.

Final preservation verified all **14 pre-existing dirty tracked files** unchanged, the original database hash unchanged, both accepted APK hashes unchanged and all 234 mobile checkpoint entries unchanged except the generated contract checksum. Existing dashboard/API targets are unchanged. The broker connection audit found only bench PID **18180** connected to the ingestion listener. The new API worker after its controlled restart is **10772**; defense web worker is **37864**. PIDs must be rechecked before later actions.

No additional commit, push, merge, original database migration, public deployment, operational notification eligibility change or real emergency dispatch occurred. A final preservation receipt and complete logs are retained under `data/defense-integration-20261115/`. The [continuation checkpoint](DEFENSE-INTEGRATION-CONTINUATION-2026-11-15.md) records the next executable steps if the session must resume.
