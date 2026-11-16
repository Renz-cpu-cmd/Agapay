# Station 1 OLED update — aborted before firmware write

The approved update stopped at its full-flash backup safeguard. **Firmware 0.4.1 was not installed. Original firmware 0.4.0 recovered, fresh telemetry passed, and the owner confirmed that the physical OLED is updating normally.** The display-only publisher remains off.

## Execution and failure

At 13:40 PHT, read-only checks passed for the sole ingestion owner, source/configuration/candidate hashes, database integrity, commissioned device identity, valid NORMAL sensing and disabled external delivery. Windows and pyserial identified the expected CP210x on COM9. Actual serial identity subsequently matched ESP32 MAC `20:50:0D:D1:F6:B8` and 4 MiB flash.

An initial command-quoting failure prevented one Python preflight invocation from running. It was corrected using a script file; the full preflight then passed before serial access. The earlier sandbox-only CIM restriction was resolved through the normal reviewed escalation. No rejected permission was bypassed.

The 460800-baud full-flash read progressed to **2,457,600 / 4,194,304 bytes (58%)**, then esptool reported:

> Corrupt data, expected 0x1000 bytes but received 0x10 bytes

No complete full-flash file was produced. Consequently, actual-image/boot-layout comparison, extracted rollback application and new paired quiescent database/rain backups were **not completed**. Those conditions were mandatory, so no firmware-write command was issued. The exact transport cause is not established; a lower-rate short read succeeding would not itself prove a complete reliable backup.

The immediate no-reset recovery command could not reconnect to the flasher. A subsequent normal bootloader reset and read-only MAC check at **115200 baud**, followed by hard reset, succeeded. This restored execution of the existing firmware without writing or erasing flash. No application rollback or database restore was needed.

## Verified recovery at 13:44 PHT

| Check | Actual result |
| --- | --- |
| Firmware | Original 0.4.0, correct configuration hash |
| Sensor telemetry | Fresh physical rows 94599–94601; valid NORMAL/NORMAL, approximately 1.25–1.61 cm |
| Progression | New boot `STATION_001-101`, three distinct advancing sequences |
| Rain persistence | Both preceding/current boot sessions retain lifetime count **516**; new events add **0 tips / 0 mm** |
| Database integrity | Main/rain checks passed; original development DB hash unchanged |
| Existing software | All 197 API / 200 gateway pinned files, 38 frozen app/web files and saved models match |
| Runtime | API 8126 PID31992 remains sole ingestion owner; gateway 8127 PID12316 and web 3036 PID26500 unchanged |
| Delivery fences | Operational downlink/notifications/dispatch remain disabled; deployments/published forecasts/deliveries remain zero |
| Existing records | Two shelters, four SOS requests and six earlier flagged observations preserved |
| Physical OLED | Owner explicitly confirmed: **“Yes, the OLED is updating normally”** after recovery |

The recovery verifies normal measured telemetry and the owner's physical display observation. It does not constitute a new four-tier LED/buzzer test, forecast-number display acceptance or a complete flash backup.

## Preserved evidence and next gate

Workspace evidence: `data/station1-oled-forecast-20261116/`:

- `deployment-preflight.json`, `deployment-preservation-before.json`: successful immediate pre-update checks.
- `device-capture-result.json`: failed capture and initial failed reset, retained as historical evidence.
- `abort-normal-boot-reset.log`: successful standard-speed recovery.
- `abort-recovery-verification.json`, `deployment-preservation-after-abort.json`: fresh telemetry, rain continuity and source/data/fence preservation.
- `oled-owner-recovery-confirmation.json`: owner-witnessed physical recovery.

Detailed serial logs remain in protected `C:\Users\Asus\AGAPAY-Defense\station1-20261115\oled-forecast-20261116\private-readback`. No serial handles or new publisher processes remain. The earlier verified source/candidate checkpoint remains intact under `private\oled-ready-20261116`; independent encrypted backup and offline recovery key are unchanged.

**Status: stopped after failed safeguard, as approved.** A later attempt must first resolve/recheck full-read reliability and produce a complete, validated private backup. Do not rerun the one-shot capture helper, overwrite its evidence, mark this as an accepted update or activate the publisher against 0.4.0. Review/authorize a revised controlled attempt before another reset. No commit, push, merge, migration or public deployment occurred.
