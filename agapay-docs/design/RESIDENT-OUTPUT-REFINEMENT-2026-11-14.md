# Resident output refinement

Latest verification: [resident device and API audit](RESIDENT-DEVICE-AUDIT-2026-11-14.md) records the subsequent physical review, layout corrections, occupancy freshness guard and complete 356-test run. Results below describe the earlier presentation phase.

Follow-up: the owner added UCNHS/UCU selection and real device-location routing. See [simple shelter routing](SHELTER-ROUTING-2026-11-14.md) for the current map flow and preview GPS disclosure.

November 14, 2026 · `codex/mobile-home-redesign`

The owner requested fewer words throughout the resident app, removal of technical sections, and clearer charts informed by the installed weather app. This supersedes the initial Home-only scope.

## Implemented

- Home: large water reading, concise observed status, freshness, rainfall and station status. Removed threshold explanation, source/configuration panels, raw history table and repeated guidance blocks.
- Charts: time labels and values directly above line points; soft fill under connected water/forecast segments; rounded rainfall bars. Horizontally scrollable at narrow widths and large text.
- Alert details and forecast records: readings, charts, active/past status and actions replace technical metadata, model identifiers and source tables.
- Map and shelters: station names, status, water reading, location precision and useful shelter details. Removed raw source/quality/heartbeat diagnostics and duplicated explanations.
- Alerts and advisories: concise filters and status; issuer instructions, expiry, cancellation, past-peak and recovery values remain available. Removed provenance IDs and update-history diagnostics.
- Notifications: simple phone receipt/read states replace transport stage and provider evidence tables. Unknown phone receipt remains explicit.
- SOS: removed three repeated introductory explanation panels. Kept location consent, request reference, unconfirmed-send handling, receipts, response status and retry controls. Practice/no-dispatch labels remain.
- Profile, security, recovery, privacy and saved/offline views: shortened helper copy and labels. Kept policy content, account actions and consent controls.

## Data and behavior boundaries

No production controller, service, model, API, database or firmware changes. No reference code, images or fonts copied. AGAPAY keeps its branding and fonts. The two existing web modifications are outside this change.

Charts use at most the latest 12 supplied values without interpolation or aggregation. Horizontal spacing uses actual timestamps; invalid or duplicate time sequences show “Time unavailable”. Missing/invalid samples and long gaps break the line. Zero remains a value. Forecast publication/expiry gates and display resolution remain in use. Missing values remain unavailable; stale values remain last known. Shelter route eligibility and SOS idempotency/consent logic remain unchanged.

The development preview uses synthetic HTTP fixtures with an app-wide banner. It exercises the real resident screens and navigation without a live API, GPS, push delivery or emergency dispatch. Preview data is not evidence of calibrated hardware or operational readiness.

## Verification

Evidence is saved under ignored `data/resident-output-20261114/`, including before snapshots, analysis/test/build logs, APKs and phone screenshots.

- Full suite, serial: **340 passed**, 3 minutes 29 seconds (`tests-final.log`). Earlier iterations exposed outdated UI expectations; those checks were revised for the requested removal of diagnostic panels and shorter labels. Controller and transport behavior tests remain in place. The previous initial-Home parallel timer failure is recorded in the Phase 1 report.
- Final small improvements after that full run: second-level labels for closely spaced readings, moving the missing-value dash to the chart baseline, and refreshing synthetic rainfall per fixture request. **All 20 focused chart, preview, Home-layout and hybrid-feed tests passed** (`focused-final.log`); analysis again reported no issues. The full suite was not repeated after these focused changes.
- Both normal development and labeled synthetic preview APK builds succeeded. Separate APKs and hashes are saved. The standard build output was restored to the normal development APK after preview compilation.
- Updated only our existing `com.agapay.agapay_mobile.development` preview on Infinix X6885 / Android 16, serial `148027057Y003050`. Verified the prior installation matched our synthetic preview before replacement. OPPO and accepted builds were not changed.
- Native review: Home, Map, Alerts, SOS and Profile; chart scrolling, missing sample gap, forecast values, rainfall bars including zero, and light/dark switching. Final preview remains open on Home with its synthetic-data banner. Phone screenshots `device-05-*` show the tabs; `device-06-rain-bars-final.png`, `device-07-light-rain.png`, and `device-08-home-top-final.png` show the final chart/theme review.
- Preview-only overlay issue found on device was fixed by removing the toolbar tooltip outside the navigator overlay. A preview route/theme test now covers that case.

Live API, physical sensor calibration, actual push receipt and emergency response were not tested by this synthetic UI review.

No commit, push or merge performed.
