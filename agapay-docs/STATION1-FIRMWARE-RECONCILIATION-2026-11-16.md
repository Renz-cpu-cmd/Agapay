# Station 1 firmware reconciliation — mismatch resolved offline

**The captured installed application is an exact match for the saved default-development firmware and its ELF file.** The earlier abort compared it with a different pinned-debug build. A separate verified actual-image rollback set is now preserved. The ESP32 stayed on 0.4.0 throughout this investigation; no serial command, firmware write or forecast publication was performed.

## Evidence

| Artifact / check | Verified result |
| --- | --- |
| Immutable complete capture | 4,194,304 bytes; SHA-256 `bb689c3b7b4a34a896cfd9f41c3ed7d01332999aa063a60a3ffc0aef8a495157` |
| Protected duplicate | Byte-for-byte identical |
| Partition table | MD5 valid; bounded, nonoverlapping entries |
| Boot selection | OTA records have valid CRCs, sequences1 and0; higher sequence1 selects app0 at0x10000 |
| Active application | 918,656 bytes, SHA-256 `2e000df378518b9b1e4a2203dd13a6dd904c09e0ae3ffc36cdeb32f379c57ab2` |
| Application integrity | Official esptool parser: checksum and appended SHA-256 both valid |
| Matching saved binary | `agapay-firmware/.pio/build/esp32doit-devkit-v1/firmware.bin`, exact complete executable match |
| Matching saved ELF | SHA-256 `25c88b2463016ccea96a213c44072e5137664e830811b5ce108d8c20c12de3c4`, matching embedded ELF identity |
| Earlier debug reference | 923,760 bytes, SHA-256 `97ace72dd484f8af2d2d02a5646011758b583ab74a8a15d587f56a48d952340e`; different executable |
| Full original app0 slot | 1,310,720 bytes; SHA-256 `56f76cb9d2d25d2895a42fb4b13ac5539d6655e8929ae1de75d649fda1646667` |

Both images report the same bundled ESP-IDF descriptor version, but their ELF identities and executable bytes differ. The descriptor's March2024 SDK/library date is not an AGAPAY application build date. The old “currently running” debug-build label is insufficient proof of current device identity; exact captured/saved executable and ELF matching establishes the actual baseline here. This is a legitimate different saved build, not merely a header/padding difference. The comparison does not claim that today's edited source tree reproduces the original binary.

OTA selection follows the installed SDK's highest-valid-sequence algorithm; both template records can have valid CRCs, so assuming exactly one valid record would be incorrect. The selected record is sector0, sequence1, stateUNDEFINED; no pending/aborted image is involved. App1 does not start with an ESP application image magic. See [Espressif's v4.4.7 boot-selection implementation](https://github.com/espressif/esp-idf/blob/v4.4.7/components/bootloader_support/src/bootloader_common_loader.c) and [boot-partition mapping](https://github.com/espressif/esp-idf/blob/v4.4.7/components/bootloader_support/src/bootloader_utility.c).

Image checksum/digest checks use the existing official esptool4.11 parser plus explicit equality assertions; simply parsing a file does not alone enforce those comparisons. These hashes detect corruption and identify saved artifacts; they are not a secure-boot signature or field-forecast qualification. [Espressif image-format reference](https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/firmware-image-format.html).

## Preserved rollback set and offline verification

New protected directory:

`C:\Users\Asus\AGAPAY-Defense\station1-20261115\oled-forecast-20261116\rollback-reconciled-20261116`

It contains the exact executable, actual full app0 slot, matching ELF, partition table, OTA data and per-artifact manifest. The original full capture and old debug reference were not modified or replaced. These binaries contain device/network secrets and must remain private.

The offline rehearsal placed the candidate into an in-memory copy of the captured app0 slot, restored the exact original full slot, then confirmed that **all4MiB matched the original capture** and the restored image checksum/digest remained valid. Bytes outside app0 were unchanged. This is a verified file/memory restore rehearsal, not a physical flash-rollback test.

The separate actual-image guard passed **11 checks**, including rejection of truncated captures, changed bootloader, partitions, OTA selection, executable, slot tail and the old mismatching debug build. Direct official-parser checks also detected corruption in a memory-only copy. The original capture hash remained unchanged. No validation rule was removed to accept arbitrary new firmware.

## Controlled update prepared; hold remains

The proposed candidate remains unchanged: firmware0.4.1, SHA-256 `0e6d69158426b6dcb926ef5fc9be368fb693cb116933f73c76e685624a573791`. Geometry65cm, thresholds15/25/35cm,0.7mm/tip, measured-alert outputs and accepted mobile/web code remain unchanged.

Four separately gated helpers are prepared in `data/station1-oled-forecast-20261116/`:

1. `reconciled_preflight.py`: current live/device/source/configuration/data checks.
2. `capture_reconciled_device.py`: one new115200-baud complete private capture, exact reconciled-image guard, then stable SQLite Backup API captures of database/rain journal; auto-reset original on failure, no firmware writes.
3. `flash_reconciled_device.py`: requires successful capture/rollback/database guards, writes application only at0x10000, verifies, checks fresh0.4.1 physical telemetry/rain preservation and sole ingestion owner; restores the verified original full app0 slot if critical acceptance fails, without restoring databases.
4. `activate_reconciled_display_feed.py`: requires successful firmware receipt and owner confirmation of measured OLED/indicator behavior before starting only the approved display bridge.

The hardware/feed helpers require an explicit `reconciled-device-approval.json` receipt. **It is absent.** The user's current instruction still says not to flash or enable the publisher yet; autonomy applies to investigation/preparation while that action hold remains. No copy/paste handoff is needed: a direct in-chat action decision can release the prepared operation. Older one-shot retry helpers remain historical and must not be rerun.

Following authorization, every safeguard is rechecked at action time; any unexpected image, identity, unstable capture, data inconsistency or failed permission stops the attempt. NVS, partitions, history, accepted clients, operational delivery and dispatch remain protected. OLED numeric/unavailable/expiry/emergency-priority behavior still requires actual device witnessing after installation; it is not established by the offline reconciliation.

## Fresh live verification and evidence

At **14:21 PHT**, all live preservation checks passed while firmware0.4.0 continued operating. The same authenticated local endpoint returned numeric model output from genuine physical Station1 input: rounded30/60/90-minute depths1.7/1.6/1.5cm from the already pinned narrow-domain current-depth model. This is a timestamped observation, not a guarantee of continued availability or hydrological accuracy. Public publication eligibility remainedfalse. No synthetic reading, replay, model tuning or quality-flag clearing occurred.

Evidence: `firmware-reconciliation.json`, `reconciled-rollback-verification.json`, `reconciled-guard-tests.json`, `reconciled-live-check.json`, `reconciled-preservation-before.json`. No commit, push, merge, migration or public deployment.
