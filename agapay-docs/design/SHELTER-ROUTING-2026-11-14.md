# Simple shelter routing

Latest verification: [resident device and API audit](RESIDENT-DEVICE-AUDIT-2026-11-14.md) adds the occupancy timestamp guard, repeats full/available behavior on the phone and separates real API integration from sample data. The tests below describe the preceding routing phase.

The owner designated **UCNHS** and **UCU** as the project's shelter destinations and selected their **main entrances** on November 14, 2026.

## Resident flow

Map → Shelters → UCNHS or UCU. Selecting a shelter captures the resident's current location and requests a walking route on the map. The page shows the chosen shelter, distance/time, short status, **Update location** and **Open Maps**. Selecting another shelter replaces the route. No straight-line substitute is drawn when routing fails.

The owner's capacity refinement puts a status and **occupancy/capacity** on each shelter card **above the map**: **Available · 4/100**, **Unavailable · 100/100**. Counts at or above capacity block location capture and routing. Zero occupants remains zero; missing counts show dashes. Missing or unconfirmed resource status is labeled **Unconfirmed**.

The map stays visible when location is unavailable, and the address remains readable. Location is requested after a shelter tap, respects the app's location setting and Android permission, and is shared with Google for routing. A location response from an earlier selection, another account or a signed-out session cannot populate the current route. Fixes older than two minutes or more than thirty seconds in the future are rejected.

## Entrance pins

| Destination | Mapped gate | Coordinates |
| --- | --- | --- |
| UCNHS | [OpenStreetMap node 7669312027](https://www.openstreetmap.org/node/7669312027), on [campus boundary 237881181](https://www.openstreetmap.org/way/237881181) | 15.9776252, 120.5628442 |
| UCU | [OpenStreetMap node 6503317169](https://www.openstreetmap.org/node/6503317169), on [campus boundary 1155179311](https://www.openstreetmap.org/way/1155179311) | 15.9817381, 120.5601377 |

Read directly from the OpenStreetMap API on November 14, 2026. Each boundary contains one tagged permissive gate. Treating that gate as the requested main entrance is an inference from the mapped campus boundary and road access; the nodes are not explicitly tagged `entrance=main`. No onsite survey was performed. Source XML is saved in ignored `data/shelter-routing-20261114/`.

This owner designation supersedes the older project's UCU-only destination choice. It does not convert historical documents into a current authority activation notice. No authority, capacity, occupancy, verification or expiry records were fabricated or written to the backend.

## Availability

The two configured destinations are always selectable for details. Without a matching current resource record, navigation to the owner-designated entrance remains available and the label is **Unconfirmed** with missing counts. Matching backend records retain existing closed/full/expired/unverified/cached routing restrictions. Additional published shelters remain accessible. Short labels separate a navigation destination from confirmed live availability.

Google computes the walking path; road reports remain overlays and are not automatically avoided by that path. The resident sees **Walking route · road conditions unconfirmed**. Route failures show **Route unavailable** and keep the other shelter choice available.

## Verification

- Final capacity revision, full Flutter suite: **355 passed** (`tests-capacity-full.log`). A final accessibility wrapper was checked by the **15 passing routing tests** (`tests-capacity-routing.log`). Earlier 349/11-test results are retained as intermediate evidence.
- Flutter analysis for the capacity revision: no issues (`analyze-capacity.log`).
- Embedded-map JavaScript tests: **6 passed** (`map-js-tests.log`). Native review exposed an existing theme-change error: `mapTypeId` was being passed into `moveCamera`. Only camera properties are now passed, following [Google's CameraOptions API](https://developers.google.com/maps/documentation/javascript/reference/map#CameraOptions). A strict camera stub covers the failure. Route bounds also take priority over the selected shelter's close-up so both ends of the path remain visible.
- Layout coverage includes 360 dp, light/dark and 2× text. Checks cover destination selection, actual route origin/destination, stale callbacks, denied/old GPS fixes, full shelters, location-off and sign-out.

Both normal development and preview APK builds succeeded. The preview is explicitly labeled **Sample data · Live map / No emergency dispatch**: weather/alert/SOS feeds and capacity counts use fixtures, while shelter routing uses the phone's real GPS and Google Maps. The owner's examples are used only in the mock transport: UCU 4/100, UCNHS 100/100. These counts were not written to the backend or represented as real occupancy.

Native review used Infinix X6885 / Android 16, serial `148027057Y003050`, in our existing `.development` preview. Android's normal location permission dialog was exercised. Both shelter selections returned real Google walking paths from the device position, with different destination pins and distance/time. The completed paths fit in the map; changing to light theme retained the route without the camera error. Final screenshots include `device-06-final-ucu.png`, `device-07-final-ucnhs.png` and `device-08-final-ucnhs-light.png`. These are software/provider/device observations; they do not confirm onsite shelter activation or passable flood conditions.

Only our development preview was updated. The accepted app and OPPO were not replaced. Separate normal and preview APKs and SHA-256 hashes are retained, and the standard build output is restored to the normal development APK. No backend record was added or altered. The preview remains available on the phone.

Evidence is under ignored `data/shelter-routing-20261114/`. No commit, push or merge performed.

Final capacity review on the same phone: `device-09-capacity-cards.png` shows both cards above the map; `device-10-full-shelter.png` shows the full UCNHS example with no route; `device-11-available-route.png` and `device-12-final-capacity-route.png` show the available UCU example drawing a real GPS/Google route. The installed APK hash matched the final preview artifact. The phone was left on that available route.
