# AGAPAY defense readiness summary — November 16, 2026

One-page view of what AGAPAY Station 1 does today, the evidence behind each claim, and what to do on defense day. Detailed reports are linked; this file does not replace them.

## What works end to end

| Capability | Status | Evidence |
| --- | --- | --- |
| ESP32 ultrasonic + rain gauge → MQTT → backend (API 8126, single ingestion owner) | Live | [Live handover results](STATION1-LIVE-HANDOVER-RESULTS-2026-11-15.md) |
| Four alert tiers on hardware, web and phone (NORMAL → ADVISORY → WARNING → EVACUATE → NORMAL), LEDs and buzzer | Physically witnessed | [Physical alert rehearsal](PHYSICAL-ALERT-REHEARSAL-2026-11-15.md) |
| Staff web dashboard (port 3036) with live depth, rain, forecast charts, shelters and SOS | Verified | [Staff web preview](STATION1-STAFF-WEB-PREVIEW-RESULTS-2026-11-15.md), [Defense integration](DEFENSE-INTEGRATION-RESULTS-2026-11-15.md) |
| Resident app (AGAPAY Defense package): simplified Home, weather-style charts, offline "Last known" data, shelters, SOS | Verified on OPPO and Infinix | [Live depth device acceptance](STATION1-LIVE-DEPTH-DEVICE-ACCEPTANCE-2026-11-16.md), [OPPO offline storage](design/OPPO-OFFLINE-STORAGE-2026-11-14.md) |
| SOS: resident sends → admin arranges an officer outside AGAPAY → admin taps *Acknowledge — Officer Ready* → resident sees *Approved* | Verified on OPPO, practice mode | [SOS manual acknowledgement](SOS-MANUAL-ACKNOWLEDGEMENT-2026-11-15.md) |
| Shelters UCU (200) and UCNHS (300), Barangay San Vicente; residents see capacity and availability only, supplies stay staff-only; full shelters cannot be routed to | Verified | [Shelter capacity results](SHELTER-CAPACITY-AND-ML-RESULTS-2026-11-15.md), [Shelter routing](design/SHELTER-ROUTING-2026-11-14.md) |
| Local 30/60/90-minute depth forecast from live Station 1 readings on web, phone and OLED; hidden automatically when inputs are invalid or stale | Verified, OLED physically witnessed | [Numeric recovery](STATION1-NUMERIC-RECOVERY-ACCEPTANCE-2026-11-16.md), [OLED physical acceptance](STATION1-OLED-PHYSICAL-ACCEPTANCE-2026-11-16.md) |
| Rain forecast card | Implemented | [Live forecast cards](LIVE-FORECAST-CARDS-RESULTS.md) |
| Encrypted Google Drive backup + offline recovery kit, documented rollback | Verified | [Backup and rollback readiness](BACKUP-ROLLBACK-READINESS-2026-11-15.md) |

## Shelter state at last confirmation (15:49 PHT)

| Shelter | Occupancy / capacity | Resident sees | Route offered |
| --- | --- | --- | --- |
| UCU | 200 / 200 | Unavailable | No |
| UCNHS | 100 / 300 | Available | Yes |

Occupancy counts as current for **30 minutes**. After that the app shows the shelter as unconfirmed and stops recommending it. Re-enter occupancy from the staff dashboard shortly before the demonstration.

## Forecasting: what to say

- **Demonstrated:** AGAPAY generates 30/60/90-minute depth predictions from real Station 1 sensor readings and shows them on web, phone and OLED, withholding them when the input data is invalid.
- **Researched:** LSTM, ridge and rate models were trained and compared against persistence on public USGS and UK Blue Heart data with chronological, event-separated splits. Low average error did not guarantee catching threshold crossings (at 90 min: rate missed 1/6, ridge 2/6, LSTM 6/6). See [event-aware results](EVENT-AWARE-FORECAST-RESULTS-2026-11-15.md) and [event safety audit](EVENT-SAFETY-AUDIT-2026-11-15.md).
- **Not yet established:** field accuracy for real Urdaneta flooding. The bench data is cardboard-target data with quiet levels, so there is no basis for an 85% accuracy figure.

## Test results (latest full run, November 16)

| Suite | Result |
| --- | --- |
| Backend core / ML / hybrid | 1,158 passed (58 skipped) / 53 passed / 29 passed |

Backend note: the core run (1,216 tests) started just before 20 numpy-based research tests were moved to the ML profile, so those 20 ran in both suites (ML 53 = 33 + 20). Under the current profile split, core collects 1,196 tests and ML 53; nothing was skipped or lost.
| Web (`npm test`) | 161 passed; TypeScript clean |
| Flutter | 372 passed; `flutter analyze` clean |
| Firmware host tests | All passed |

## Defense-day checklist

1. Power the ESP32 and place the target at the NORMAL position. The OLED should show depth, a green LED and a quiet buzzer.
2. From the project root, check then start services (starts only what is missing; never touches the old bench API 8100):
   ```powershell
   agapay-backend\scripts\start-forecast-defense.ps1 -CheckOnly
   agapay-backend\scripts\start-forecast-defense.ps1
   agapay-backend\scripts\start-local-oled-defense.ps1
   ```
3. Connect the phone by USB with debugging allowed and open **AGAPAY Defense**. The startup script sets up the USB tunnel.
4. Sign in to the staff dashboard at `http://127.0.0.1:3036` and re-enter UCU/UCNHS occupancy.
5. Optional live demo: move the target through the alert tiers, send a test SOS from the phone, and acknowledge it from the dashboard.
6. Forecasts reappear about 35 minutes after the last invalid reading. Avoid bumping the rig right before presenting.

## Known limits (state them plainly)

- Station geometry is a 65 cm cardboard bench datum (thresholds 15/25/35 cm), not a field-calibrated river installation.
- Rain conversion is 0.70 mm/tip; tip counting and persistence are verified, but no measured-volume calibration record was found ([remaining requirements](DEFENSE-REMAINING-REQUIREMENTS-2026-11-16.md)).
- Walking routes come from map routing and do not confirm flood-safe passage.
- SOS acknowledgement records the admin's statement that an officer is ready. It cannot verify the outside call. External notifications and automatic dispatch are disabled.
- The original development database has not been migrated; see the [migration plan](ORIGINAL-DATABASE-MIGRATION-PLAN-2026-11-14.md).

## Where the full history lives

[DEFENSE-INTEGRATION-CONTINUATION-2026-11-15.md](DEFENSE-INTEGRATION-CONTINUATION-2026-11-15.md) is the running checkpoint log with process IDs, hashes and recovery steps. Raw evidence stays under the git-ignored `data/` folder.
