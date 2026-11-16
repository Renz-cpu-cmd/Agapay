# Shelter capacities, stock controls and open-data ML results

Verified November15,2026 at **21:23 PHT**. **UCU200 and UCNHS300 are saved in the shared defense backend and displayed on the OPPO.** Staff stock dropdowns are implemented and visible on the dashboard. A genuine open-data LSTM was trained and evaluated; it remains unqualified for local forecast publication.

## Shelter records now in the running system

The owner provided and explicitly validated these capacities, clarified that occupancy will be entered later by the admin, and identified **Barangay San Vicente** as the record owner. The local defense administrator now has the scoped barangay/area grant needed by the existing API; no authorization check was bypassed.

| Record | Capacity | Occupancy | Stock | Resident availability |
| --- | ---: | --- | --- | --- |
| UCU | 200 | Unknown, admin to enter | Unknown | Unconfirmed |
| UCNHS | 300 | Unknown, admin to enter | Unknown | Unconfirmed |

Both records are persisted in the Actual namespace, version2 after explicit revision review, and read back through resident authorization. The records' source/evidence explicitly identifies the owner's assertions. The issuer/area registration is **local defense configuration, not independent proof of official appointment or government endorsement**. The area identifier is a local identifier, not an invented PSGC code or validated boundary polygon. No Station1 area binding or citywide grant was created.

Activation is not reported, so both records start inactive in the registry; this must not be interpreted as a witnessed physical closure. Missing occupancy displays **Unconfirmed** on both clients and cannot produce an available-shelter recommendation. No occupancy of0,200 or300 was invented. Verification expires on November21 UTC; occupancy checks independently expire after30minutes. Saving a revision requires another explicit verification before it can be recommended.

The admin can select UCU/UCNHS, enter current individuals, record the check time and actual opening status, then save and verify the revision. At capacity,200/200 or300/300 is unavailable. Unknown, stale, unverified and closed records remain ineligible. Walking directions do not establish flood-safe passage.

Staff inventory uses **Unknown / In stock / Out of stock** for tents, food packs and family kits. Changing status clears an obsolete numeric count for that item, while unchanged legacy counts remain preserved. Contradictory status/count combinations and known stock without a check timestamp are rejected. Stock checks have a separate button and timestamp, so checking food cannot silently refresh old occupancy. Supplies and supply timestamps are removed from resident API responses; no resident inventory UI was added.

Live API/source evidence: `data/shelter-open-data-20261115/shelter-records.json`. The saved revision contents include honest placeholders for unsupplied office phone/hours; no contact number or24-hour availability was invented. A barangay operator should replace those with its actual contact instructions when available.

## Client and runtime verification

- Staff preview `http://127.0.0.1:3036/response-resources` showed both barangay records, UCU—/200, the three stock dropdowns and the scoped maintenance form. Left open for review.
- Separate **AGAPAY Defense version3** installed in place on the unlocked OPPO, package `.defense`. Resident Map→Shelters showed **UCNHS Unconfirmed —/300** and **UCU Unconfirmed —/200**, with no tents/food/family-kit fields. App data was not cleared. An initial Android accessibility-tree transition was retried after observation; the app was not reinstalled to obtain the screenshot.
- APK SHA256: `cc117d75dbd378f50a8e3a6682e3f0c8bc30daede4d85fa8d53691222d7b94ff`. Accepted production/development installed APK hashes remain unchanged.
- API8126 **PID38896** is the sole MQTT1884 client;8100 remains stopped. PID is a snapshot, not a permanent identity.197 pinned backend files match source. Final genuine station reading at21:23:32 was NORMAL4.271851cm, fresh/online.
- Rain journal/API remained connected/fresh at21:23:35, calibration/configuration matched,0.7mm/tip, latest counter473. The latest packet had no new tips; that does not prove a complete dry hour or physical gauge calibration. Feed `ml_ready=false` was preserved.
- Notification deliveries0, forecast deployments0, delivery fence RECOVERING/closed, SOS practice-only. Four existing SOS requests were preserved; this phase created/acknowledged/resolved none.

![Resident capacities verified on OPPO](../data/shelter-open-data-20261115/resident-capacities.png)

![Staff stock dropdowns](../data/shelter-open-data-20261115/dashboard-stock-controls.png)

## Training actually executed

The [open-data LSTM report](OPEN-DATA-LSTM-EXPERIMENT-2026-11-15.md) contains data provenance, exact split boundaries, training commands, weights, metrics and limitations.8,657 paired15-minute USGS source observations were downloaded;20 LSTM epochs completed. Validation selected epoch13.873 chronological held-out windows were evaluated at30/60/90minutes. LSTM MAE0.198/0.546/0.878cm was worse than persistence0.081/0.148/0.212cm, and the test partition had no high-stage examples. These are source-gauge results, not AGAPAY accuracy. No foreign observations entered local telemetry; no model was silently published.

## Checks actually run

| Check | Result |
| --- | --- |
| Backend response-resource tests | 24passed,2 existing dependency deprecation warnings |
| Open-data source/leakage tests | 5passed |
| Complete web suite | 156passed |
| Final focused web checks after unknown-occupancy display adjustment | 8passed |
| TypeScript check | Clean |
| Complete Flutter suite | 363passed |
| Final focused Flutter shelter/resource checks after display adjustment | 25passed |
| Flutter analysis | Clean |
| Defense APK build | Passed |
| Live capacity/privacy readback and physical OPPO screen | Passed |
| Database/rain integrity, foreign keys, source pins, originals and accepted packages | Passed |

No source claim relies only on an unexecuted proposed test. Broad suites were followed by focused checks for the final small status adjustment.

## Recovery and scope

Before the schema-validation source update, the API was stopped briefly and paired quiescent database/rain backups were captured under `C:\Users\Asus\AGAPAY-Defense\station1-20261115\private\shelter-stock-before-20261115T131122Z`. No schema migration was required. The first guarded attempt expected the old SOS count2, detected newly arrived requests and automatically restored previous **source only**. Existing/new records were never discarded. The corrected check verifies immutable prior SOS payloads while allowing legitimate new requests; the retry preserved all4 requests and resumed live ingestion with a single owner.

Final `completed` checkpoint includes the actual research responses/weights, scoped source/evidence ZIP and individually consistent online database/rain backups. The online pair is sequential, not atomic; it is not a handover capture. ZIP SHA256 `69b411149d0e6ced794bac23e9e8c39c70177b5f82575c0938ee9e680227e062`. Independent Drive recovery/offline kit remains unchanged and has not been updated with this subsequent data.

The original development database and frozen bench files are unchanged. Of14 earlier dirty files, four were intentionally extended for this shelter request; the other10 match their preserved hashes. Other mobile design/SOS behavior was preserved. Nothing was committed, pushed, merged or publicly deployed; the Git index is empty at7edac17. Generated APKs, raw data, weights, logs, helper scripts and screenshots are ignored/local. New source/tests/research requirements and these reports remain unstaged.

Remaining acceptance: admin-entered actual occupancy/opening/stock and office contact details; representative local forecasting validation; Infinix verification when connected; separate physical rain-gauge acceptance. The cardboard alert demonstration and prior manual SOS software results remain preserved. External notifications and operational dispatch stay disabled.
