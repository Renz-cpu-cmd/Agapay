# Resident acceptance review and change summary

November 14, 2026, Philippine time. Follows the [Infinix audit](RESIDENT-DEVICE-AUDIT-2026-11-14.md). **Local software checks pass; operational acceptance is still pending.** Nothing was committed, merged or deployed.

Subsequent [storage and migration risk review](../FINAL-ACCEPTANCE-RISK-REVIEW-2026-11-14.md) verified that the healthy original database and its rehearsal backups sit inside the configured OneDrive root. The migration plan now requires an approved runtime cutover outside sync and stronger recovery evidence. No database move or migration was performed; the verification results below remain historical results of the preceding app review.

Latest mobile follow-up: [OPPO encrypted offline storage repair](OPPO-OFFLINE-STORAGE-2026-11-14.md) resolves the observed three-second storage timeout, verifies saved Home/SOS data across an API-disconnected cold restart and explicit reconnect, and records **360 passing Flutter tests**. The offline issue below describes the earlier inspection; full-airplane-mode, physical reboot and production acceptance are not implied by this follow-up.

## Accepted product decisions

- UCU and UCNHS are the owner's real designated shelter destinations. This does not invent present occupancy or confirm onsite gate access.
- **Web dashboard:** admin selects a shelter pin and maintains the number of individuals, maximum capacity, tent count, food packs and family kits, with observation times. Blank counts mean unknown; zero remains zero.
- **Resident map:** shelter name, availability and occupancy/capacity only. No supply inventory. New supply fields are also removed from resident API responses; revision history remains staff-only.
- **SOS:** resident sends → admin reviews and calls an officer → admin separately records officer confirmation → resident sees the recorded update. A received request, assignment or connected call alone is not dispatch confirmation.

## Implemented in this continuation

| Area | Change |
| --- | --- |
| Dashboard navigation | Added **Shelters** to the sidebar, opening the existing response resource registry. |
| Shelter map | Added real Google map pins and accessible list controls for UCU/UCNHS. Selecting an existing pin opens its current persisted record; a missing destination opens an unsaved draft with its entrance coordinates and no fabricated counts. Additional published records remain accessible. |
| Admin editor | Added staff-only tent, food-pack and family-kit fields and their observation time. Occupancy/capacity remain in the existing versioned record. Count inputs use whole nonnegative values. |
| Publication | Existing authority grants, jurisdiction, save-then-verify, expiry, revision history and conflict/manual-refresh requirements remain. Editing a published count makes it unverified until the admin verifies that revision. No stale write is replayed. |
| API eligibility | `route_candidate` now also requires current occupancy, known capacity/occupancy and remaining space. Unknown, stale, future-dated, full, closed, draft, expired and Exercise resources cannot claim available shelter routing. |
| Resident directions | Unknown owner-designated destinations remain labeled **Unconfirmed**; selected generic directions now say **Directions only · availability unconfirmed**, with a **Directions only** action. Road passability remains unconfirmed. |
| Manual officer confirmation | Added a separate admin action after a recorded connected phone call to the currently assigned on-duty officer. Confirmation needs its own reference. Reassignment invalidates the previous call evidence. It cannot skip to departure or arrival. |
| Resident response | Shows short recorded stages including **Waiting for officer confirmation** and **Officer confirmed · test**. Staff call references/reasons remain private. |

SOS remains within the existing **practice/drill** workflow: `operational_enabled=false`. No real phone call, push dispatch, emergency message or production activation was performed. The new action supports the specified manual process in rehearsal; it is not a hidden operational dispatch switch.

## Acceptance checklist

| Check | Result / remaining requirement |
| --- | --- |
| Complete Flutter suite | **356 passed**, 3 min, `mobile-tests.log`. |
| Flutter analysis | **No issues found**, `mobile-analyze.log`. |
| Embedded mobile-map JavaScript | **6 passed**, `mobile-map-tests.log`. |
| Complete web unit suite | **153 passed**, `web-tests.log`. |
| Web TypeScript | Passed, `web-typecheck.log`. |
| Dashboard optimized build | Passed in isolated runtime copy, `web-build.log`; no deployment. |
| Backend resource/SOS suite | **38 passed**, `backend-focused.log`; includes timestamp freshness, resident inventory filtering, whole counts, private revisions, manual confirmation sequence and reassignment. This is a focused backend suite, not a claim that the entire backend suite ran. |
| Actual dashboard pin | Browser clicked the Google UCU marker, edited counts, saved and separately verified the revision; light/dark review passed with no page errors. `dashboard-results.json`. Count edits used clearly labeled browser-only fixtures and were not written to the API. |
| Real API, separate from preview | Normal OPPO app used the real FastAPI server on port **8016**, backed by a migrated audit copy. Actual live shelter count remains **zero**. `api-results.json`, `api-server.log`. |
| Real API manual response | Reused existing audit SOS **8**; premature confirmation was rejected, connected test call recorded, separate admin confirmation persisted. Resident read model returned `ACCEPTED`, `operational_enabled=false`, and no staff reference details. No new SOS was sent in this continuation. |
| Original database | Unchanged SHA-256, integrity ok, no foreign-key violations. No migration applied. Backup restoration into a separate file matched every table count. See [migration plan](../ORIGINAL-DATABASE-MIGRATION-PLAN-2026-11-14.md). |
| Official shelter availability | **Pending actual admin records and authorized verification.** There are no current shelter records in the normal audit API. The owner elected to have the admin enter counts in the dashboard, rather than supplying counts in chat. |
| Original backend startup | **Pending approved migration.** A healthy audit copy does not repair the original environment. |
| OPPO offline saving | **Issue observed:** encrypted offline saving reports unavailable. Online views work. Existing storage was not cleared or reset. Investigate before accepting offline operation on this phone. |
| OPPO physical 2× text | Android denied ADB `WRITE_SETTINGS`; font scale remained **1.0**. No native 2× OPPO pass claimed. Automated narrow/2× layout checks pass, and prior Infinix physical 2× review remains separate evidence. |
| Gates and roads | Main-entrance pins follow the prior mapped-gate inference and owner direction. No onsite gate survey or flood-passability verification. Routes say road conditions unconfirmed. |
| Operational SOS, push and field hardware | Still pending their own activation, actual delivery/response and field acceptance. This review did not close F16 physical acceptance or scientific calibration gates. |

## OPPO normal-build inspection

Connected **OPPO CPH2269 / Android 11**, serial `CAAYMZMJSSB6PR4S`, 720 × 1600, density 320 (360 dp width). Backed up its existing development APK before replacing only `com.agapay.agapay_mobile.development`. The accepted production package was left in place.

Inspected normal login, Home and lower scrolling, direct Shelters action, both shelter cards, UCU generic GPS route, Alerts, SOS/history/detail, Profile and lower settings. The normal API supplied no fresh sensor data or shelter occupancy: Home showed **UNKNOWN / No valid reading**, and both destinations showed **Unconfirmed —/—**. No `4/100`, `100/100`, tent or food counts appeared in this normal app.

The UCU tap returned a real GPS/Google walking route of approximately **189 m / 3 min** at the device position, with **Directions only · availability unconfirmed** and **road conditions unconfirmed** visible. The saved SOS detail displayed the admin-recorded phone confirmation and **Officer confirmed · test**. No real call or dispatch was made. Layouts inspected at the phone's normal text size had no observed overflow.

Evidence: `oppo-03-normal-home.png`, `oppo-04-home-lower.png`, `oppo-05-shelters.png`, `oppo-09-officer-confirmed.png`, `oppo-10-alerts.png`, `oppo-11-profile.png`, `oppo-12-settings.png`, `oppo-14-generic-directions.png`, `oppo-review.png`. Files are in ignored `data/final-acceptance-20261114/`; request/location details should be reviewed before sharing.

## Real API versus fixture evidence

The real API audit uses a new copy of the earlier migrated snapshot. It contains zero resource records and eight SOS requests; the original still contains seven SOS requests. Two audit staff accounts were created only in this copied database. An explicit test policy, simulated connected call and simulated officer confirmation were recorded against the existing practice SOS. The actual phone displays the resulting test state.

Dashboard visual editing used browser interception against the actual rendered page, with a visible **SYNTHETIC UI TEST · COUNTS ARE NOT LIVE** banner. The real API returned an empty registry before interception. Provider map tiles and marker clicks were real; people/supply counts and the two save/verify writes were browser fixtures. They cannot be cited as official shelter availability.

Local review URL: [isolated dashboard](http://127.0.0.1:3024/response-resources). API documentation: [isolated API](http://127.0.0.1:8016/docs). The user's existing dashboard on port 3100 and earlier API on port 8014 were not stopped. The local review API is an audit copy, not the original development database.

## File inventory and preservation

`data/final-acceptance-20261114/change-inventory.json` lists every currently modified/untracked file with Git status. It includes the earlier redesign, not just this continuation.

- **Runtime changes in this continuation:** backend `resource_schemas.py`, `routers/response_resources.py`, `services/response_resources.py`, `sos_response_schemas.py`, `services/sos_response.py`; web `ResponseResources.tsx`, new `ShelterRegistryMap.tsx`, `Sidebar.tsx`, `SosDrillWorkspace.tsx`; mobile `shelter_explorer.dart`, `sos_response_activity.dart`.
- **Test-only changes in this continuation:** backend `test_response_resources.py`, `test_sos_response.py`; web `response_resources_test.cjs`. Earlier redesign test changes remain listed separately in the inventory.
- **Preview-only source:** untracked `agapay-mobile/tools/home_redesign_preview.dart`, from the earlier redesign. The OPPO build uses normal `main.dart`; the Infinix preview was not reinstalled in this continuation.
- **Untracked runtime widgets/models from earlier work:** `shelter_destination.dart`, `monitoring_cards.dart`, `resident_trend_chart.dart`. These are implementation files, not disposable test artifacts. New `ShelterRegistryMap.tsx` is also runtime source.
- **Untracked tests from earlier work:** `home_redesign_test.dart`, `resident_preview_test.dart`, `resident_trend_chart_test.dart`, `shelter_routing_test.dart`.
- **Documentation:** earlier design reports plus this acceptance review and the migration plan. No old report's historical test count was presented as the latest result.
- **Ignored local evidence:** APKs, before-install backup, screenshots, scripts, logs, audit database copies, credentials/session files and isolated dashboard runtime under `data/`. Do not stage these wholesale. The runtime clone exists only to avoid disturbing the user's running dashboard; its Tailwind scan was explicitly configured for the source tree.
- **Unrelated preserved files:** the pre-existing diffs in `agapay-web/AGENTS.md` and `agapay-web/next-env.d.ts` are unchanged, confirmed against their pre-review diff after normalizing line endings.

The final normal OPPO APK and installed/production hashes are recorded in `oppo-final-verification.json`. `git diff --check` passed. Nothing was staged, committed, merged or deployed.

## Review images

| Image | Data scope |
| --- | --- |
| [Dashboard shelter map and inventory](../../data/final-acceptance-20261114/dashboard-02-shelter-map-inventory.png) | Browser-only synthetic counts; live provider map. |
| [Dark dashboard inventory](../../data/final-acceptance-20261114/dashboard-04-dark-inventory.png) | Browser-only synthetic counts; live provider map. |
| [OPPO normal Home](../../data/final-acceptance-20261114/oppo-03-normal-home.png) | Real API audit copy, no fresh readings. |
| [OPPO generic directions](../../data/final-acceptance-20261114/oppo-14-generic-directions.png) | Real GPS/Google route; unknown shelter capacity. |
| [Weather-style charts](../../data/device-audit-20261114/preview-03-charts.png) | Earlier labeled synthetic Infinix preview. |
| [Rainfall bars](../../data/device-audit-20261114/preview-04-rain.png) | Earlier labeled synthetic Infinix preview. |

Before a defense freeze or operational acceptance, resolve the pending data/migration/offline/activation items above and obtain the appropriate review. No commit approval is requested while those blockers are being reported.
