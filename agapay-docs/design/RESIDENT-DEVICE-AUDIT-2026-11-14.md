# Resident app device and API audit

November 14, 2026, Philippine time. Continuation of the [resident presentation changes](RESIDENT-OUTPUT-REFINEMENT-2026-11-14.md) and [shelter routing](SHELTER-ROUTING-2026-11-14.md). No commit, push or merge performed.

## Result and changes

Inspected the resident app on **Infinix X6885 / Android 16**, 1080 × 2400, density 420, serial `148027057Y003050`, using ADB taps, scrolling, screenshots and UI Automator. Only this phone was connected. OPPO inspection remains outstanding.

Reviewed the saved weather reference's precipitation presentation again. AGAPAY retains direct chart values, aligned times and short labels, while keeping its own units, missing-data gaps and publication gates. No proprietary code, fonts or assets were copied.

This inspection produced these changes:

- Added **Shelters** beside **Details** on the Home status card, accessible before scrolling through charts.
- Fixed Profile's overlapping area heading and floating label. It now shows **Your area**, spacing and **Choose area**.
- SOS now says **Test SOS · no emergency dispatch** and **Your requests**. Removed duplicated lower receipt identifiers while retaining the request reference, receipt, status, location consent and response evidence.
- Location sharing uses **Location updates**, **Off · request location retained** and **On · while app is open**.
- Failed notification loading says **Notifications unavailable**, without simultaneously implying a known empty history. Receipt failures say **Receipts pending**.
- Degraded-service banner: **Some updates unavailable**.
- Fixed preview named routes so logout and login return correctly.
- Added a missing occupancy freshness guard: matching shelter records with occupancy older than 30 minutes, future-dated or missing cannot claim **Available** or initiate a shelter route. Verification, expiry, cached-data, closed and full restrictions remain.
- Replaced a timing race in one station-tracking test with explicit test-clock advancement. Production tracking behavior was not changed. Chart formatter cleanup adds braces only.

Primary files: `home_screen.dart`, `monitoring_cards.dart`, `product_capability_settings.dart`, `sos_screen.dart`, `delivery_evidence_screen.dart`, `main_navigation_shell.dart`, `shelter_destination.dart`, the preview harness and associated tests. Unrelated web edits were left untouched.

## Physical review

Evidence is under ignored `data/device-audit-20261114/` at the repository root. Captures were opened for visual review. These are local working files, not committed assets; some contain location or request details.

| Screen or flow | Observations and captures |
| --- | --- |
| Home and charts | Scrolled the entire page; water, forecast, rainfall, direct point/bar labels, zero rainfall, missing sample gap and horizontal scrolling. `preview-01` through `preview-04`, `home-review.png`, `final-01-home.png`. |
| Alerts | Active/history, selected detail, timeline and area advisories. `preview-05` through `preview-10`. |
| Notifications | Final unavailable state is concise and does not imply an empty known feed. `final-10-notifications.png`. Actual push receipt was not tested. |
| SOS | Form, confirmation and consent reviewed without submitting a preview SOS. One separate real API test request was saved only in the audit database copy, described below. `preview-11` through `preview-13`, `backend-06-receipt.png`, `backend-15-reloaded-receipt.png`. |
| Profile | All settings groups, language-request dialog canceled, subscriptions, privacy including lower content, security, edit-profile/password fields. `preview-14` through `preview-23`, `final-02-settings.png`. No personal profile edit saved. |
| Authentication | Normal API login/logout, registration layout, final preview logout/login. `backend-11` through `backend-13`, `final-08-preview-logout.png`, `final-09-preview-login.png`. Opening registration did not create another account. |
| Stations | Map visibility and station cards. `preview-24-stations.png`, `preview-25-station-cards.png`. Missing coordinates and map failures also have automated coverage. |
| Capacity | Both cards appear above the map: UCU **Available 4/100**, UCNHS **Unavailable 100/100**, only in the labeled preview. `final-03-shelters.png`. |
| Available shelter | UCU selection drew a real GPS/Google walking route, approximately **189 m / 3 min** at the device's location. Both ends fit in the map. `final-04-ucu-route.png`, `final-11-ucu-light.png`. Distance is a snapshot. |
| Full shelter | Selecting UCNHS cleared the prior route and displayed **Shelter unavailable**. `final-05-full-shelter.png`. Earlier physical UCNHS routing with unknown capacity is recorded in the routing report. |
| Themes | Light/dark map and route presentation checked. Final light route: `final-11-ucu-light.png`. |
| Practice | Opened local examples, selected WARNING, returned; no exercise notifications enabled. `final-06-practice.png`, `final-07-practice-warning.png`. |
| Larger text | Temporarily set Android font scale to **2.0**. Reviewed Home, Profile/settings, station map, shelter cards and lower map area. Navigation wraps to two rows. Restored original **1.0**, confirmed in `font-scale-check.json` and `final-verification.json`. `large-01` through `large-07`, `large-review.png`, `final-detail-review.png`. |

No app layout overflow remained in these reviewed states. The phone's separate floating overlay was left unchanged. This is developer inspection, not a resident usability study. No current backend forecast publication was available for live forecast-detail inspection.

The final development preview remains open on the UCU route, in light theme. The banner says **Sample data · Live map / No emergency dispatch**. AGAPAY feeds and occupancy use fixtures there; GPS and Google routing are real.

## Real API integration, separate from preview

No API was initially listening on the usual local ports. The configured original `agapay-backend/agapay_dev.db` was behind the current schema; the schema-current check refused startup. The saved live-rain database was also legacy. Neither original database was migrated or seeded.

Created a SQLite backup and separate `backend-audit.sqlite3` copy in the ignored audit directory. Applied the existing ten migrations to that copy only, ending at `0010_station_tracking`. Started the real FastAPI application on **http://127.0.0.1:8014**, with MQTT, notification transport and real exercise delivery disabled. USB reverse exposed this test port to the phone.

Built and installed the normal development entry point, pointing at this API. Created one audit-only resident in the copied database and signed in on the phone. Actual monitoring, shelter-resource and community-alert reads returned **200**. The snapshot had one station with **no valid fresh readings** and **zero shelter records**. Normal Home showed UNKNOWN/unavailable values; shelters showed **Unconfirmed —/—**, without preview occupancy counts.

Submitted exactly **one** test SOS to the copied database, creating request **8**. The phone showed **REQUEST RECEIVED**, **dispatch unconfirmed** and **ACTIVE**, without inventing coordinator assignment or response progress. The receipt persisted after app restart and sign-in. No external emergency dispatch occurred. Logged out afterward and restored the labeled preview. Audit credentials/session files remain in the ignored folder and must not be shared.

Final `/health` and `/ready` both returned **200**; readiness reported `0010_station_tracking`. This confirms the isolated API instance's readiness, not current sensor/shelter data. The audit copy's integrity check returned **ok** and its SOS count increased from seven to eight. The original database file still matches its pre-audit SHA-256:

`b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`

Evidence: `backend-preservation.json`, `backend-migration.log`, `backend-read-results.json`, `backend-final-health.json`, `backend-server.log`, and `backend-*.png`. The isolated API remains running locally for review at [API documentation](http://127.0.0.1:8014/docs), backed by the audit copy. No MQTT publish, broker restart, firmware/configuration change or operational alert was part of this audit.

## Final checks

| Check | Result | Evidence in audit folder |
| --- | --- | --- |
| Complete Flutter suite | **356 passed**, serial, 3 min 1 sec | `tests-final.log` |
| Flutter analysis | **No issues found**, 12.4 sec | `analyze-final.log` |
| Embedded-map JavaScript | **6 passed** | `map-tests.log` |
| Focused tracking tests after timer correction | **8 passed** | `tests-tracking.log` |
| Normal development APK | Build succeeded | `build-backend-final.log`, `agapay-backend-audit-final.apk` |
| Labeled preview APK | Build succeeded | `build-preview-final.log`, `agapay-preview-audit-final.apk` |
| Installed preview | Hash matches saved preview artifact | `final-verification.json`, `apk-hashes.json` |
| Standard build output | Restored; hash matches normal APK | `final-verification.json` |
| Current process Flutter/Android error log | Empty | `device-runtime-errors.log` |
| Original database | Unchanged file hash | `backend-preservation.json` |
| Whitespace | `git diff --check` passed | Final command check |

Earlier audit runs found outdated wording/timestamp fixtures and the station-tracking timer race. The final complete run supersedes those attempts. The subsequent test-only timer fix and redundant-const cleanup do not alter the installed APK's runtime behavior.

Only `com.agapay.agapay_mobile.development` was installed. Its earlier APK was backed up first. The accepted production package and OPPO installation were not replaced. The standard build output contains the normal APK rather than the preview.

## Remaining limitations

- **Live availability:** no shelter resource records exist in the tested snapshot. Current official activation, verified occupancy/capacity and timestamps still need to come through the actual data workflow. `4/100` and `100/100` remain preview examples.
- **Original backend:** still requires a separate data-preserving schema update and startup verification. Migrating the audit copy did not repair or certify the original environment.
- **Directions:** Google calculates a walking road route; it does not automatically avoid AGAPAY flood reports or verify flood-safe passage. The UI says **Walking route · road conditions unconfirmed**. Unknown owner-designated destinations permit generic directions but are not labeled available.
- **Entrances:** the owner selected main entrances; the pins use mapped campus gates. The main-gate interpretation and physical access have not been surveyed onsite. Sources and inference are in the routing report.
- **Nearest shelter:** residents manually choose between UCU and UCNHS. Automatic ranking of the nearest available shelter is not implemented. Reliable recommendation needs current capacity and usable-road information.
- **Production services:** development map configuration was exercised. Production map keys/hosting, actual push receipt and emergency response remain separate acceptance work.
- **Second phone and field evidence:** OPPO was not connected for this final pass. Hardware calibration and field deployment were not revalidated. The repository's F16 physical-acceptance record remains pending; this UI/API audit does not close those gates.

No commit has been made. This report and the local captures provide the reviewable result and remaining limitations first.
