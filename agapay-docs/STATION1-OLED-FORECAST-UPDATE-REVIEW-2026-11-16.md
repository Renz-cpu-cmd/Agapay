# Station 1 OLED forecast update — ready for controlled device review

The display-only implementation and firmware build are complete. **The ESP32 has not been reset or flashed, and the new publisher has not connected to MQTT.** Physical OLED forecast acceptance remains pending.

The proposed change extends the accepted sensor → API → app/web forecast path to the existing SH1106 OLED. Its rotating forecast page shows approximate 30/60/90-minute depth predictions, or `FORECAST UNAVAILABLE`. The measured-depth page, 65 cm geometry, 15/25/35 cm thresholds, 0.7 mm/tip, LEDs, buzzer and emergency-page override retain their existing behavior. Forecasts cannot control measured alarms.

## Verified implementation

- Separate `esp32-local-oled-forecast` development profile, firmware version 0.4.1. Default and production builds do not enable the local point feed; the protected release compile rejects that flag.
- The bridge authenticates to the same resident-authorized loopback endpoint at API 8127. It does not query/retrain/substitute a model, ingest telemetry, subscribe to MQTT or change API settings.
- Separate v2 local-scope message, exact station/configuration, real input/target timestamps, point predictions only. No invented confidence intervals. The existing operational v1 contract remains separate.
- Nonretained QoS 1 publication only to `agapay/stations/STATION_001/forecast`. Unique publisher ID and local process lock; API 8126 remains the only ingestion owner. Operational downlink stays disabled.
- Source freshness, validity, model identity, output range, synchronized clock, bounded expiry and ordered horizons are enforced. Local display numbers also require valid current sensing and connected Wi-Fi/MQTT.
- The runtime cannot start without a separately recorded approval, candidate hash, verified installed 0.4.1 telemetry and existing delivery fences. `release.json` is absent.
- Main OLED title is `LOCAL FORECAST`; approximately rounded values do not imply predictive accuracy. The short footer identifies the lack of field validation. Alarms follow the sensor only.

## Actual checks

| Check | Observed result |
| --- | --- |
| Native ESP32 candidate | Build succeeded; 919,952-byte binary, 69.7% flash / 15.5% RAM |
| Backend focused cohort | 53 passed; two existing dependency deprecation warnings |
| New native local-message decoder | 28 checks passed; production-profile guard rejected local feed |
| Existing OLED contracts | 89 model and 25 v1 parser checks passed |
| Render inspection | 30 host frames generated; local numbers/unavailable layouts inspected at 128×64 |
| Existing firmware host suite | Acquisition, alert outputs, rain/depth journals, reconnect, ACK, NVS and JSON/auth contracts passed |
| Actual current HTTP → native decoder | Withheld response decoded with zero numeric points; no MQTT publication |
| Saved numeric HTTP → native decoder | Original 09:28:14 PHT response replayed **offline with its original clock**; three points decoded; never published |
| Protected runtime | API 31992 / gateway 12316 / web 26500; sole ingestion owner 31992 verified at 13:22 PHT |
| Preservation | All 197 API / 200 gateway pinned files, 38 frozen app/web files, original DB and models matched; six rejected samples retained |

Candidate SHA-256: `0e6d69158426b6dcb926ef5fc9be368fb693cb116933f73c76e685624a573791`.

Prepared root: `C:\Users\Asus\AGAPAY-Defense\station1-20261115\oled-forecast-20261116`.

The installed firmware still reports **0.4.0**. At 13:23:57 PHT the live source returned `invalid_data` because its history contained eight invalid samples (1,041 valid / 1,049 total). The latest current measurement was valid. Numeric display must wait for an eligible clean source window; no flags, rejection rules, thresholds or histories were changed to force values.

## Controlled deployment sequence — not executed

This is the action-time gate from the user's earlier requirement to stop before interrupting the accepted hardware bench. Opening the bootloader and flashing COM9 temporarily stops telemetry. Authorization must cover this controlled reset/readback/application update and local publisher activation. It does **not** enable operational forecasting or public notifications.

1. Recheck current process identities, source/configuration/candidate hashes, original DB, sole ingestion owner and disabled delivery. Confirm connected COM9 is the Silicon Labs CP210x device and the sensor can remain safely unattended during its reboot. Record latest boot/sequence, rain lifetime counter/journal and alert state.
2. Create a new private readback directory under the protected target. In an authorized serial session, use the existing esptool to verify ESP32 MAC **20:50:0D:D1:F6:B8** and 4 MiB flash. Do not write anything if identity differs. Read full flash to that private directory with `--after no_reset`, retaining the device in the bootloader while capture completes. Full flash contains secrets: no chat, Git, source ZIP or public evidence upload.
3. With telemetry paused, use SQLite's Backup API for consistent defense DB and rain-journal copies; confirm cutoffs/counters remain stable across both captures. Run integrity/FK checks on copies. Capture does not replace/restore either running database.
4. Run the offline `verify_flash_backup.py` guard. It requires exact known reference bootloader, partition table, OTA selection data and application at app0; it extracts the actual original 0x140000-byte app0 rollback image. **Abort on any mismatch.** Do not infer an active slot merely from a matching partition table. If capture/validation fails, reset the original device without writing.
5. Verify the candidate again. Write **only candidate application bytes at 0x10000**, then verify those bytes and reset. Do not erase flash, NVS, rain/depth storage, OTA selection or partition table. The preserved reference and candidate partition tables match.
6. Wait for fresh authenticated physical telemetry with firmware 0.4.1, exact configuration hash, progressing unique sequence, unchanged commissioning identity and continuous persisted rain counter. Verify API/web/mobile freshness and measured alerts. If critical checks fail, use the application-only rollback below.
7. Record actual approval and verified firmware receipt in the protected release record. Then start the pinned bridge in a hidden background process with a sanitized inherited environment. Keep handles/logs/PID under the new target. The launcher uses an existing protected resident account and broker identity without printing credentials; it cannot start a second ingestion subscriber.
8. Verify actual publish receipts and device subscription receipt; MQTT publish acknowledgement alone does not prove OLED reception. Ask the owner to witness the rotating page and compare numbers against the same response/input cutoff. If the source is withheld, witness `FORECAST UNAVAILABLE` and preserve the cause while waiting for natural recovery.

Serial command shapes, to be run only after approval and identity checks:

```powershell
$oledPython = 'C:\Users\Asus\OneDrive\Documents\Agapay\Agapay\agapay-backend\.venv-ml\Scripts\python.exe'
$oledEsptool = 'C:\Users\Asus\.platformio\packages\tool-esptoolpy\esptool.py'
$oledTarget = 'C:\Users\Asus\AGAPAY-Defense\station1-20261115\oled-forecast-20261116'
& $oledPython $oledEsptool --chip esp32 --port COM9 --before default_reset --after no_reset read_mac
& $oledPython $oledEsptool --chip esp32 --port COM9 --before no_reset --after no_reset flash_id
& $oledPython $oledEsptool --chip esp32 --port COM9 --before no_reset --after no_reset read_flash 0 0x400000 "$oledTarget\private-readback\full-flash.bin"
& $oledPython 'data\station1-oled-forecast-20261116\verify_flash_backup.py' --readback "$oledTarget\private-readback\full-flash.bin"
# Stop here unless identity, stable backups and readback-review all pass.
& $oledPython $oledEsptool --chip esp32 --port COM9 --before no_reset --after no_reset write_flash 0x10000 "$oledTarget\firmware\.pio\build\esp32-local-oled-forecast\firmware.bin"
& $oledPython $oledEsptool --chip esp32 --port COM9 --before no_reset --after hard_reset verify_flash 0x10000 "$oledTarget\firmware\.pio\build\esp32-local-oled-forecast\firmware.bin"
```

These commands are a reviewed procedure, not proof of execution. A serial failure may leave the ESP32 in its bootloader; explicitly restore normal boot before ending an aborted session.

## Application-only rollback

Stop **only the new display publisher**, using its freshly verified PID/command identity. Leave API 8126, gateway 8127, broker and web running. Do not restore old databases or discard newly ingested readings. If device recovery requires rollback, verify the private readback hash/rollback image and write `actual-original-app0.bin` at **0x10000**, verify it, reset and recheck fresh 0.4.0 telemetry/configuration/rain persistence. No erase, partition/NVS rewrite or database rewind. Preserve all candidate/update failure receipts for review.

## Physical acceptance still required

- Actual numbers with matching model/input/target times and correct three horizons.
- Withheld/rejected messages clear values; no synthetic sensor event or alarm injection.
- Stop **only the display publisher** and witness expiry/unavailable, then restart it and witness eligible real-data recovery. This tests a display-feed outage, not a full Wi-Fi/broker outage.
- Confirm measured reading, LED/buzzer and EVACUATE screen priority remain correct. Full network/sensor-fault behavior has host-test coverage; do not claim a newly witnessed physical test until performed.

No firmware flash, serial open, broker publication, local commit, push, merge, original DB migration or public deployment has occurred during preparation. The new checkpoint is local recovery material; the independent encrypted backup and offline recovery key remain protected and unchanged.

Evidence: `data/station1-oled-forecast-20261116/`. Native firmware source changes are limited to the local profile, parsing and OLED presentation; backend changes add only the separate bridge and focused tests. Mobile/web are untouched by this OLED task.
