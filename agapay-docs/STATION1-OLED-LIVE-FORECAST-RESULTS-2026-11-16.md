# Station 1 local OLED forecasting — installed and running

**Firmware0.4.1 is installed, the local display feed is running, and the owner physically read the +30/+60/+90-minute values1.7/1.6/1.5cm on the OLED.** The owner also witnessed `FORECAST UNAVAILABLE` when only the display publisher stopped. Continuous publication was restored and verified after testing. Physical timed-expiry and new emergency-screen witnessing remain outstanding because the owner was busy; they are not recorded as passed.

## What completed

1. Resolved the firmware mismatch offline. The installed0.4.0 executable matched the saved default-development binary/ELF exactly; the initial reference was a different debug build. The original references/captures remain intact. See [reconciliation](STATION1-FIRMWARE-RECONCILIATION-2026-11-16.md).
2. The owner directly released the no-flash-yet hold and authorized the controlled update, backups, local feed and display checks. Scope remains local defense integration with external/operational delivery disabled.
3. A fresh115200-baud complete4MiB capture passed the exact reconciled-image guard. Actual MAC, bootloader, partitions, OTA selection, full original app0, executable checksum/SHA-256 and known saved binary/ELF were verified. The actual original app0 rollback was extracted and retained.
4. SQLite Backup API copies of the database/rain journal passed integrity/FK checks and identical before/copy/after telemetry/rain cutoffs while the device was paused. This paired quiescent capture preceded every firmware write.
5. Wrote **only919,952 application bytes at0x10000**. Esptool verified the written hash and a separate `verify_flash` matched the digest. No flash-tool NVS, partition, OTA-selection or whole-chip erase/write occurred. Normal firmware boot still updates its own counters as designed.
6. Fresh authenticated physical telemetry reported0.4.1, exact configuration198f…, advancing unique sequences and valid NORMAL readings. Rain lifetime count remained516; all95,609 pre-write telemetry rows remain present. The owner confirmed OLED updating, green indicator on and buzzer quiet before feed activation.
7. Activated the pinned display-only bridge reading the same authenticated local forecast endpoint as the app/web. Owner reading1.7/1.6/1.5cm matched published point values. It does not subscribe to telemetry or drive LED/buzzer status.

## Actual acceptance evidence

| Check | Result / evidence level |
| --- | --- |
| Physical normal display/green/buzzer | Owner confirmed after installation |
| Physical three numeric forecast values | Owner read **1.7 1.6 1.5** for30/60/90min |
| Physical unavailable on display-feed loss | Owner explicitly confirmed `FORECAST UNAVAILABLE`; sensing/API stayed running |
| Timed numeric expiry | One genuine60-second message was sent, then cleanly disconnected without an unavailable/LWT replacement. Owner **did not watch** this interval |
| Exact-message expiry software check | Native decoder using the same installed-candidate parser/model headers accepted3 points before expiry, rejected with0 points at exact expiry, and disabled numeric visibility |
| Continuous feed restart | Passed; new actual worker identified and fresh available publish receipt verified |
| New physical emergency-page priority test | Deferred while owner busy; no synthetic sensor/alert message or physical flood sequence was injected |
| Existing emergency override / expiry contracts | Existing firmware/OLED host coverage passed; retained as software evidence, not new physical witnessing |

The cold-start/physical alert behavior before this OLED task remains historical evidence. Only the newly witnessed observations above are new physical acceptance. No model retraining, fabricated intervals, source replay, flag clearing or threshold adjustment was used to make numbers appear.

## Final live verification — 14:44–14:45 PHT

| Component | Verified snapshot |
| --- | --- |
| Actual firmware | 0.4.1, boot `STATION_001-105`; valid NORMAL/NORMAL, approximately1.73cm |
| Geometry / thresholds / rain scale | 65cm /15/25/35cm /0.7mm per tip, unchanged |
| API8126 | PID31992, sole telemetry-ingestion owner |
| Read-only gateway8127 | PID12316 |
| Staff web3036 | PID26500 |
| Display-only worker | PID2384, launcher13812; no ingestion subscription |
| MQTT clients on loopback1884 | Exactly ingestion31992 and display2384 |
| Live point feed | `available`, actual measured cutoff and30/60/90-minute targets;10-second refresh loop |
| Current model | Pinned narrow-domain current-depth model94a85e…; no new predictive qualification |
| Pinned sources |197 API /200 gateway /180 display files verified |
| Accepted app/web |38 frozen implementation hashes unchanged; no mobile install or app/web edit in this OLED task |
| Original DB / models / history | Original DB hash and models match; six earlier flagged samples retained; pre-write telemetry preserved |
| Resident/staff records | Two shelters, four SOS requests preserved |
| Operational/public delivery | Deployments, published forecasts and notification deliveries0; operational downlink, notifications and dispatch disabled |

PIDs and readings are time-specific observations, not permanent identifiers. A running local point feed is distinct from publishing a qualified operational flood forecast. The OLED uses approximate point values with no invented confidence bounds; measured sensing alone controls local warnings, LEDs and buzzer.

Candidate firmware SHA-256: `0e6d69158426b6dcb926ef5fc9be368fb693cb116933f73c76e685624a573791`.

Fresh pre-write full flash SHA-256: `85663dfaa40da93e6d0a751c409ea786fe0b3cec96065fdd7a8d64fdde74964b`.

Verified original0.4.0 executable SHA-256: `2e000df378518b9b1e4a2203dd13a6dd904c09e0ae3ffc36cdeb32f379c57ab2`.

## Startup and recovery

Keep the existing defense broker, API8126 and gateway8127 available and the ESP32 powered on its configured network. From the project root:

```powershell
# Start only the approved OLED feed, or report its existing healthy worker.
.\agapay-backend\scripts\start-local-oled-defense.ps1

# Read-only health/source/installed-firmware check.
.\agapay-backend\scripts\start-local-oled-defense.ps1 -CheckOnly

# Stop only the display feed; keep sensing, broker, API and clients running.
.\agapay-backend\scripts\start-local-oled-defense.ps1 -Stop
```

The helpers verify the approved release, pinned sources, fresh installed0.4.1 receipt, actual worker identity and existing ingestion owner. They start hidden, strip inherited service credentials, prevent duplicate publishers through the runtime lock, and never flash firmware or start ingestion. API/source failure can stop the display bridge; after resolving it, use the guarded startup command. This is not an unattended all-service supervisor.

Private pre-write snapshot/capture/rollback/logs: `C:\Users\Asus\AGAPAY-Defense\station1-20261115\oled-forecast-20261116\private-readback-reconciled-20261116`. The reconciled actual-image reference is beside it under `rollback-reconciled-20261116`. These contain credentials and must not be uploaded to chat/Git/cloud evidence.

If a future critical hardware failure requires rollback, stop only the verified display worker, reverify actual device identity and the saved full-slot checksum, write the **actual original app0 partition only at0x10000**, verify and reset, then check fresh0.4.0/configuration/rain continuity. Keep current databases and newly collected records; do not restore the old full flash, erase NVS/partitions, rewind SQLite or use the mismatching debug application. No physical rollback was needed or exercised in this successful update.

## Tests, checkpoints and remaining limits

Fresh reconciliation guard: **11 passed**. Native local parser baseline: **28 passed**, protected-release compile rejects local feed. The actual transmitted message passed before/at-expiry checks against matching candidate parser/model headers. The PowerShell entry point passed syntax and actual start/stop/check execution. Earlier53 backend,89 OLED-model,25 legacy-parser and full firmware host-contract checks remain applicable prior software evidence; no new full backend/web/Flutter suite run is claimed for unchanged product source.

Evidence is under `data/station1-oled-forecast-20261116/`, especially `reconciled-device-capture-result.json`, `reconciled-flash-result.json`, owner confirmation receipts, `reconciled-display-feed-activation.json`, `actual-message-expiry-verification.json`, `completed-live-verification.json` and `completed-preservation-verification.json`. Source/evidence/firmware/rollback checkpoints remain local; the independent encrypted Drive backup/offline key is unchanged and older. Post-update online SQLite copies, if recorded in the final checkpoint, are individually consistent sequential snapshots, not a paired atomic live capture.

Remaining: witnessed physical timed expiry/recovery and emergency-screen priority, plus the project's separate field-model validation, rain-gauge calibration and authoritative shelter occupancy work. The local integration does not establish real flood-prediction accuracy. No public deployment, operational dispatch, commit, push, merge, original database migration or unrelated UI changes occurred.
