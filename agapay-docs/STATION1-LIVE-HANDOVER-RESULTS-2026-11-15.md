# Station 1 live defense handover results

**Later follow-up, 15:06 PHT:** OPPO live Home, simulated SOS confirmation, offline cold-start receipt and reconnect checks passed. One practice SOS and one explicitly simulated drill policy now exist. See [physical phone/SOS acceptance](OPPO-LIVE-SOS-ACCEPTANCE-2026-11-15.md). The handover-time counts and locked-phone observations below are historical snapshots; real operational dispatch and a witnessed call remain unaccepted.

November 15, 2026, Asia/Manila. **The owner-approved local handover from API 8100 to API 8126 passed.** API 8126 is the single ESP32 MQTT ingestion owner. Staff web 3036 and the separate resident development package target that shared backend. Physical phone acceptance remains pending because the OPPO is locked.

## Current runtime

| Component | Verified state |
| --- | --- |
| Defense API | `http://127.0.0.1:8126`, worker PID **35404**, MQTT/rain enabled |
| Staff web | `http://127.0.0.1:3036/dashboard`, PID **37864**, upstream 8126 |
| Resident development app | **AGAPAY Defense**, `com.agapay.agapay_mobile.defense`, API 8126 through existing USB reverse |
| Bench API 8100 | Stopped after a paired quiescent capture; its database and rain files preserved |
| Old dashboard 3100 | Still running with its original upstream 8100; intentionally disconnected during defense ownership |
| Historical rehearsal | API 8116 PID 10156 / web 3026 PID 29032 unchanged, MQTT disabled |
| Existing dashboard 3024 | PID 14676, original API 8016 unchanged |
| MQTT client connection | Exactly one client connection to loopback broker 1884, owned by PID 35404 |
| External delivery | Disabled; delivery generation remains **RECOVERING**, closed |

PIDs are observations at verification, not reusable stop instructions. Recheck process identity, creation time, working directory, command and effective configuration before any future intervention. Broker processes were not stopped or reconfigured.

The runtime remains `C:\Users\Asus\AGAPAY-Defense\station1-20261115`, outside OneDrive/package storage, with owner/SYSTEM access. Station **STATION_001** retains **65 cm geometry**, **15/25/35 cm thresholds**, and **0.7 mm/tip**. Configuration hash is `198f54baa791602e1db4178dc104a229add527c35fe359d658dc4f6c389d7610`. Its prototype/cardboard-derived provenance remains unchanged; this is not field calibration.

## Live evidence

The accepted handover started at **12:05:12 PHT**. It captured the stopped bench at telemetry ID **64190** / rain event ID **23862**, restored through native encrypted recovery, recreated only the defense accounts, released copied data while keeping delivery closed, and started one replacement worker.

At **12:08:34 PHT**, independent post-handover verification found:

- **78** new current depth measurements, unique logical keys, sequence **96006163 through 96006240**, increasing measurement times within the same device boot.
- **32** new rain packets; latest packet sequence **2492**, cumulative tip count **456**, calibration **0.7 mm/tip**.
- No new physical tips occurred during this check: observed increment **0 tips / 0 mm**. This verifies connected counter/journal progression, not a witnessed tipping test or complete rainfall coverage. Coverage gaps remain explicit.
- Six successive resident/staff-web readback pairs remained **fresh / online**. Several pairs returned exactly the same measurement timestamp and value; later pairs may differ by the normal two-second acquisition cadence.
- A rendered Chrome Guest dashboard displayed **one online station**, approximately **1.9 cm**, the live water-depth chart, the configured thresholds and unavailable forecasts. No presentation redesign was performed.
- SQLite integrity and foreign-key checks passed; no duplicate station/configuration/boot/sequence keys were found.
- No notification deliveries, shelter records, SOS requests, SOS drill policies or forecast deployments were present in the defense environment.

API/resident-role readback is not a claim that the locked phone screen was inspected. The OPPO remains USB-connected and its separate defense package/tunnel are present. Infinix is not connected. No lock was bypassed.

Rendered evidence: [live staff dashboard](../data/defense-integration-20261115/live-staff-dashboard.png), SHA-256 `35bfa6907a1668c910ad645020c7dad74b12f57322d8c2edbfbd51b76849bd7c`.

## Corrections and rollback history

Four earlier attempts rolled back automatically before final acceptance. Controller defects involved an unclosed SQLite read connection on Windows, an unsuitable virtual environment, and a Python namespace collision in cookie handling. These were corrected and recovery/authentication was rehearsed without interrupting the bench before retrying.

The fourth attempt exposed a real monitoring consistency defect. Python SQLite legacy transaction mode did not start a database snapshot for SELECTs. If ingestion committed between the latest-reading and latest-valid-reading queries, one response could combine two different observations and falsely report a retained depth. A deterministic test reproduced `latest_depth=10` with `current_depth=20` in one response.

The scoped eight-line service correction begins a SQLite read transaction before the monitoring prefetches when no database transaction already exists. It preserves an existing write transaction. The new tests commit a genuine separate-connection write between queries under WAL, verifying both valid and invalid next packets. Invalid readings still retain the previous valid depth and do not become fresh. This correction and concurrency regression were tested for SQLite; no new PostgreSQL concurrency validation is claimed.

All **24** depth observations collected during the two interrupted live intervals were retained in protected raw branch snapshots, then recovered through the authenticated historical-ingestion path with their original measurement times. Recovery did not move the current-measurement cursor or relabel those observations as live. Logical-key conflicts fail closed. Raw rain journals from those intervals are also preserved; their events had zero tip increments and were not replayed as new rainfall.

The fifth attempt, with the tested monitoring correction pinned, passed direct API, resident-role and staff-web checks. The bench remains stopped; no later rollback was executed.

## Validation and preservation

| Check performed during this handover | Result |
| --- | --- |
| Deterministic concurrency regression before correction | Reproduced the defect: 1 failed / 1 passed |
| Monitoring, query-budget, shared read-model, policy and operational-eligibility cohort after correction | **52 passed / 1 skipped**, 2 dependency warnings |
| Native recovery / account / copied-data release rehearsal | **79 tables verified**, all 3 roles; 24 historical observations recovered, cursor unchanged |
| Staff-web staged authentication/proxy checks after pinning correction | **37 passed** |
| Live handover acceptance and final repeated client readback | Passed |
| Startup/preflight `-CheckOnly` after handover | Passed |
| Rollback readiness helper, check-only | Passed; did not stop the live service |
| Original database, frozen bench files, accepted APK hashes | Unchanged |
| All 14 pre-existing dirty files | Hashes unchanged |
| Git HEAD / index | `7edac17e38fd665a1c379d249d6152c4060cde6a` / empty staging area |

The previously completed full suites remain **1,068 core**, **33 ML**, **29 hybrid**, **153 web** and **360 Flutter** passing tests, as recorded in the preparation report. They were not all rerun after the eight-line monitoring correction; the focused 52-test cohort above is the post-correction evidence. No CI, operational-provider or public-deployment acceptance is claimed.

The original `agapay-backend/agapay_dev.db` SHA-256 remains `b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`. The separate accepted Android APKs retain their recorded hashes. No original database migration, APK replacement, Git commit/push/merge or public deployment occurred.

## Recovery and startup

Protected accepted checkpoint:

`C:\Users\Asus\AGAPAY-Defense\station1-20261115\private\handover-20261115T040512Z`

It contains the paired quiescent bench/rain captures, previous defense runtime, private settings/manifests and authenticated native backup. The encrypted archive SHA-256 is `00072ce6151491b7ff60fb1e14e2cbd9489d8ade3b93ddfd1f3c0d805cd961ef`. Existing independent Drive backup and offline recovery kit remain untouched. These new local checkpoints do not imply that subsequently collected readings have been independently backed up.

From the project root:

```powershell
# Read-only runtime/source/configuration/integrity checks:
agapay-backend\scripts\start-defense.ps1 -CheckOnly

# Start only missing prepared defense services; never stops the bench or restores a database:
agapay-backend\scripts\start-defense.ps1

# Check readiness for a rollback without performing it:
agapay-backend\.venv-auth\Scripts\python.exe data\defense-integration-20261115\rollback_completed_handover.py
```

For an authorized rollback, append `--execute --approval-reference <actual-approval-reference>` to the last command. It rechecks current identities, frozen source-file hashes and integrity, stops only the new owner, captures all new database/rain records into another protected checkpoint, then restarts the pinned bench against its original paths. A capture failure leaves ingestion stopped instead of starting a second owner. Raw branch preservation requires explicit historical reconciliation; no blind row-ID merge is performed. The automatic rollback path ran successfully during the earlier failed attempts; the completed-handover wrapper has been checked without executing another interruption.

The live launcher rejects startup if API 8100 is present and shuts down only the replacement if 8100 returns. Do not start 8100 manually alongside defense ownership.

## Remaining acceptance items

1. **Forecast qualification:** The existing real bench candidate has 53 training origins and zero complete calibration/held-out origins. Resident forecasts remain `not_trained` / unavailable; no unsupported prediction was published. Live ingestion does not establish predictive validity or 85% accuracy.
2. **Shelter authority:** UCU/UCNHS require genuine authorized, timestamped occupancy/capacity records and legitimate staff authority setup. No sample capacity was presented as live. Unknown/stale/full records remain ineligible for recommendations; road directions are not certified flood-safe passage.
3. **Phone inspection:** Owner must unlock the OPPO and open AGAPAY Defense. Verify login, current measurements and offline behavior on screen; Infinix inspection remains unavailable until connected.
4. **Witnessed physical sequence:** NORMAL → ADVISORY → WARNING → EVACUATE → NORMAL has not been performed during this handover. Report delivered before this step, as requested.
5. **Manual SOS drill:** A reviewed drill policy, participating staff/officer details and witnessed external call are still needed. No real or fictional officer agreement, dispatch or resident approval was recorded. Operational dispatch stays disabled.

Evidence files are under ignored local `data/defense-integration-20261115/`: `handover-result.json`, `handover-final-verification.json`, `monitoring-consistency-regression.log`, `handover-restore-rehearsal.json`, `web-http-checks.json`, the screenshot and numbered attempt records. They are not tracked source or independent recovery media. Private keys, broker credentials and account passwords were not printed, staged or uploaded.
