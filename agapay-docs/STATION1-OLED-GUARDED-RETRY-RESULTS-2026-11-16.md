# Station 1 OLED guarded retry — stopped at application-reference mismatch

**The single authorized 115200-baud capture completed, but the application-image safeguard failed. No firmware was written. Original firmware 0.4.0 resumed fresh valid NORMAL telemetry with the persisted rain counter unchanged.** OLED forecasting activation remains pending.

## Approved scope and preflight

The owner explicitly authorized one revised supervised attempt, with no automatic capture retries and mandatory stop on any failed safeguard. Before serial access the owner confirmed **“Power and USB are steady; I’m ready.”** This is an owner physical confirmation, not an instrumented voltage measurement.

Windows reported the expected CP210x USB device healthy on COM9. The existing Windows serial library opens the port exclusively; esptool successfully obtained that access. Live Station 1 remained valid/NORMAL on firmware 0.4.0 with the correct commissioned identity/configuration. API 8126 PID31992 remained the sole MQTT ingestion owner; gateway 8127 PID12316 and web 3036 PID26500 were unchanged. Frozen sources, models, geometry, database integrity and delivery fences passed before the device reset.

The retry used **new helper/receipt names** and a new protected directory, preserving the complete earlier failed-attempt record. It did not alter product firmware, app/web source, candidate binary, model, validation policy or previous rollback reference.

## Actual capture and mandatory abort

| Check | Result |
| --- | --- |
| Actual chip MAC | `20:50:0D:D1:F6:B8`, matching commissioned ESP32 |
| Actual flash capacity | 4 MiB |
| Transfer | Exactly one `read_flash 0 0x400000` at 115200 baud |
| Completion | 4,194,304 bytes; esptool reported **379.7 seconds**, no transfer error |
| Bootloader comparison | Exact preserved-reference match |
| Partition-table comparison | Exact preserved-reference match |
| OTA selection-data comparison | Exact preserved-reference match |
| Application comparison | **Mismatch** against preserved `firmware.bin`; guard failed |
| Extracted/validated original application rollback | Not completed after guard failure |
| New paired quiescent database/rain backup | Not performed after guard failure |
| Firmware write / erase / publisher activation | **None** |

The exact guard error was `Unexpected live firmware.bin; do not write firmware`. A shared reported version string (0.4.0) is not proof that two compiled application images are identical. The new capture was not substituted for the reference to force acceptance. The mismatch does not by itself establish either flash corruption or which build produced the running application.

The entire capture is preserved privately at:

`C:\Users\Asus\AGAPAY-Defense\station1-20261115\oled-forecast-20261116\private-readback-retry-115200\full-flash.bin`

File SHA-256: `bb689c3b7b4a34a896cfd9f41c3ed7d01332999aa063a60a3ffc0aef8a495157`.

The complete app0 **partition** SHA-256 is `56f76cb9d2d25d2895a42fb4b13ac5539d6655e8929ae1de75d649fda1646667`; this includes the whole slot and must not be described as the executable-image digest. The reviewed reference executable remains SHA-256 `97ace72dd484f8af2d2d02a5646011758b583ab74a8a15d587f56a48d952340e`. Exact reference-byte comparison, not a comparison of these differently sized artifacts' hashes, detected the mismatch.

The full flash contains credentials and device storage. Keep it private; do not attach it to chat, Git, public evidence or cloud storage. A complete file capture is not yet an accepted rollback image or independently verified recovery backup.

## Original-operation recovery

The capture helper automatically performed its documented normal-reset/read-only MAC command and hard reset at 115200 baud after the guard failed. It did not retry the flash read or write any application. At **14:02 PHT**:

- Firmware 0.4.0 delivered physical rows **94900–94902**, boot `STATION_001-104`, distinct advancing sequences, valid sensor quality and **NORMAL / NORMAL** measured/episode states, approximately1.63–1.65 cm.
- Preceding/current rain sessions retained lifetime count **516**; current events added0 tips/0 mm. Persisted rain history was not restored or cleared.
- Main/rain integrity and original development DB hash passed. Geometry65 cm and thresholds15/25/35 cm were unchanged; existing0.7 mm/tip configuration was preserved.
- All197 API /200 gateway pinned files,38 frozen app/web implementation files, model artifacts and six prior rejected observations matched their preserved evidence.
- API/gateway/web process identities and the sole ingestion owner were unchanged. Two shelters and four SOS requests remained. Deployments, published forecasts and notification deliveries remained zero. Operational downlink/notifications/dispatch stayed disabled; `release.json` remains absent.

The owner subsequently confirmed this reset's physical recovery: **“OLED updates normally; green indicator is on.”** The separate `retry-owner-recovery-confirmation.json` receipt records that response. Earlier first-attempt confirmation is not reused. This closes the physical normal-display/green-indicator recovery check; it does not establish numeric OLED forecasts, expiry, emergency-priority or a new four-tier physical acceptance.

## Evidence and continuation

Workspace evidence remains in `data/station1-oled-forecast-20261116/` with `retry-` prefixes:

- `retry-owner-readiness.json`, `retry-preflight.json`, `retry-preservation-before.json`.
- `retry-device-capture-result.json`: failed application guard and successful original reset.
- `retry-complete-capture-metadata.json`: complete capture size/hash and per-region match results.
- `retry-abort-recovery-verification.json`, `retry-preservation-after-abort.json`: fresh original telemetry/rain/data/source/fence verification.
- `retry-owner-recovery-confirmation.json`: owner-witnessed normal OLED/green-indicator recovery after this retry.
- Detailed serial and guard logs remain alongside the private full-flash capture.

The new `flash_after_retry_capture.py` and `activate_retry_display_feed.py` helpers were prepared and syntax-checked but **never executed**. Their presence is not evidence of a firmware update or MQTT publication. Earlier compiled firmware/protocol test results remain preserved; no changed firmware product source required another suite run in this attempt.

**Stop state:** this authorization's single capture attempt is consumed. Do not repeat reset/read/flash automatically. The next prerequisite is an offline provenance audit reconciling the captured application with preserved builds and defining a reviewed, verified actual-image rollback. Any later hardware attempt needs renewed controlled-attempt authorization and all remaining database/rain/device safeguards. No checks were disabled, no historical data was erased, and no commit, push, merge, migration or public deployment occurred.
