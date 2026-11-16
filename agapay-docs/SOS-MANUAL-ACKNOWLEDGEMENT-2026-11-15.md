# SOS: external arrangements, one admin acknowledgement

November 15, 2026, Asia/Manila. **Implemented and verified on the OPPO and staff dashboard.** This supersedes the earlier requirement to configure officer rosters, duty policies and call records inside AGAPAY for the normal SOS flow.

The owner's clarified workflow is:

**Resident sends SOS → admin arranges an officer outside AGAPAY → admin acknowledges only when an officer is ready → resident sees Approved.**

AGAPAY records the administrator's readiness assertion. It does not make the call, select an officer, verify an external conversation, or infer departure/arrival. Normal requests require no in-system officer identity, coordinator, duty roster, call log or response drill policy.

## Resulting behavior

- The resident initially sees **Request received / Waiting for an available officer / Pending**.
- The admin opens the request, checks **An officer is ready to rescue this resident**, then selects **ACKNOWLEDGE — OFFICER READY**. The action stays disabled until readiness is explicitly checked.
- The resident automatically receives **APPROVED / Admin confirmed an officer is ready**, with the confirmation time.
- Admin identity, time, request reference and readiness assertion are persisted in the existing append-only mutation audit ledger. A schema migration was not needed.
- Older acknowledgement records that represented review are shown as **Under review**. They are not retrospectively declared officer-ready. The earlier SOS-001 drill remains preserved and its optional drill history is separated from the normal workflow.
- Offline approval is labeled **LAST KNOWN · APPROVED / Officer readiness needs rechecking**. Reconnect refreshes the same request rather than sending another SOS.
- Real resident-mode requests can be acknowledged only by an administrator with an explicit readiness assertion. Officer-role attempts return403; missing readiness returns422. Older practice API clients retain review-only compatibility and cannot create an officer-ready approval without the protected admin action.

## Physical and live API evidence

The separate **AGAPAY Defense** package was updated in place on OPPO CPH2269, preserving its encrypted storage and saved receipts. Neither accepted production nor previous development package was replaced or cleared.

| Step | Observed result, PHT |
| --- | --- |
| Resident submission | **15:48:41**, OPPO created labeled test **SOS-002** |
| Reference | `7be46e95-9625-4fd7-b2e2-8538fa21239a` |
| Before acknowledgement | Phone Pending; web awaited an available officer; confirmation button disabled until checkbox checked |
| Admin acknowledgement | **15:50:38**, one readiness-confirmation action changed request to ACKNOWLEDGED/version2 |
| Resident readback | OPPO automatically showed **APPROVED**; no separate assignment, phone-call or drill action |
| Offline cold restart | Same receipt/reference and approval survived, explicitly marked last-known; Home also retained last-known readings |
| Reconnect | Same receipt refreshed to Approved; total request count remained2, consisting of preserved SOS-001 plus new SOS-002 |
| Final verification | **15:59 PHT**, audit proof matched the resident receipt, admin retry was idempotent and officer-role readiness attempt was rejected |

There are **zero drill responses/events for SOS-002**, exactly one `external_officer_ready_confirmed` audit event for it, and zero notification deliveries. Its location/message explicitly identify a test, with no coordinates or GPS accuracy claim. This test did not establish a real officer agreement or actual rescue.

Evidence:

- [Admin's completed acknowledgement](../data/manual-sos-20261115/admin-approved.png)
- [Phone approval](../data/defense-integration-20261115/oppo-live/manual-sos-approved.png)
- [Offline approval](../data/defense-integration-20261115/oppo-live/manual-offline-receipt.png)
- [Reconnected receipt](../data/defense-integration-20261115/oppo-live/manual-reconnected.png)
- Machine-readable result: `data/manual-sos-20261115/acceptance.json`.

## Validation

| Check actually run on these changes | Result |
| --- | --- |
| Backend SOS, concurrency, compatibility and new readiness/mode cohort | **47 passed**,2 dependency warnings; repeated after final real-request guard |
| Complete web suite | **155 passed** |
| Web TypeScript | Clean |
| Complete Flutter suite | **362 passed** |
| Flutter analysis | **No issues** |
| Separate defense APK | Built successfully, versionCode2 |
| Physical pending → admin-ready → approved | Passed |
| Offline cold restart and reconnect | Passed, no duplicate |
| Legacy acknowledgement preservation | Passed; review-only record remains unapproved |

The first new backend test run exposed a missing account-reset fixture import in the new test module; that test setup was corrected and the cohort passed. Restricted-execution tooling also stalled before tests could progress; only those identified test processes were stopped and rerun with reviewed local-runtime/SDK-cache access. Running services were not affected by test-process recovery. Earlier full-backend totals were not presented as rerun evidence.

## Source, runtime and recovery

Changes are limited to the SOS API contract/read projection, the existing audit-field allowlist, a practice-only configuration default, the SOS screen/receipt/model/controller, web SOS controls and relevant tests. Home, charts, maps and other resident-page composition were preserved.

- Defense API remains **8126**, final worker **15988**; staff web remains **3036**, PID37864. These are verification snapshots, not reusable process-stop instructions.
- One MQTT client/owner was verified after each controlled defense-only restart. Actual ESP32 progression resumed; the Station1 geometry65cm, thresholds15/25/35cm and rain calibration0.7mm/tip remain unchanged.
- Current197-file pinned backend matches the tested source. Readiness schema remains0010; no database migration or restoration was performed.
- Delivery remains closed/RECOVERING; push/mail/forecast downlink unchanged and disabled. Bench8100 remains stopped; historical8116/3026 and accepted clients remain preserved.
- Original database SHA-256 remains `b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`. All14 pre-existing dirty files retained their original hashes. No commit, push or merge occurred; staging is empty.
- Defense APK SHA-256: `386dc9981fcda0a135992faca61f2c0db17ca890ae633f5147d7d7fc0b0eac8c`. Its prior APK is retained privately; both accepted app APK hashes stayed unchanged.
- Protected checkpoint: `C:\Users\Asus\AGAPAY-Defense\station1-20261115\private\manual-sos-before-20261115T073910Z`, including old source/APK, paired quiescent database/rain captures and a final-guard checkpoint. Source-only rollback retains collected records. These are local checkpoints; existing independent Drive recovery media were not overwritten.

## Practice versus future resident use

The defense environment remains explicitly **practice-only** for this verification. No real emergency dispatch was activated. The code now supports the clarified manual workflow for real resident requests through an explicit deployment setting `AGAPAY_SOS_PRACTICE_ONLY=false` and client request mode `resident`; that setting was exercised only in isolated tests, not enabled in the running defense environment.

Old or queued practice requests retain practice identity even when the server's mode changes. Their original payload-hash/receipt format is preserved; practice requests are never silently promoted into real incidents. A rehearsal server rejects resident-mode requests. The client derives the allowed mode from the server and preserves it in its saved outbox.

Officer arrangements and response-team procedures remain outside AGAPAY as the owner specified. No new organization-name, officer-directory or internal call-log requirement blocks this manual software flow. Real public deployment, emergency-provider messaging, forecast qualification, official shelter capacity and the witnessed physical water-level sequence remain separate work; none was claimed by this test.
