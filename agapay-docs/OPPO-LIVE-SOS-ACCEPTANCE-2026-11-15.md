# OPPO live monitoring and SOS rehearsal acceptance

**Later owner clarification and implementation:** The normal SOS flow now uses a single admin acknowledgement after externally arranged officer readiness. Internal rosters/call logs are not required. See [manual SOS implementation and new physical acceptance](SOS-MANUAL-ACKNOWLEDGEMENT-2026-11-15.md). The earlier drill-only limitations and SOS-001 evidence below describe the previous implementation.

November 15, 2026, Asia/Manila. **Physical OPPO checks passed for live Home, the resident → admin → recorded officer-confirmation workflow, and offline cold-start/reconnect.** This was an explicitly simulated SOS incident, not an emergency dispatch or witnessed officer call.

The owner unlocked the OPPO, requested SOS testing, asked us to assume the call had happened, then clarified the intended operational use was future use and requested an immediate realistic test. The assumed call and officer agreement were therefore recorded only in the existing drill workspace, with explicit `SIMULATED` / `NOT-WITNESSED` references. No operational contact, departure or arrival was claimed.

## Observed flow on the actual clients

| Step | Observed result, PHT |
| --- | --- |
| Sign in on OPPO | Separate **AGAPAY Defense** resident login succeeded; Home showed live Station 1 readings, NORMAL status and 15/25/35 cm thresholds |
| Resident sends | At **14:55:39**, submitted **SOS-001** from the phone UI; reference `4ed8ecef-fc3e-400b-8b3e-5dd11a47da0a` |
| Staff receives | Web3036 automatically displayed one active request and the exact labeled rehearsal message |
| Admin reviews | At **14:56:06**, dashboard acknowledgement reached the OPPO as **ACKNOWLEDGED**; receipt continued to say dispatch unconfirmed |
| Drill setup | Saved revision1 using **DEFENSE Admin #3** and **DEFENSE Officer #4**, with explicitly simulated fallback contact; duty entries end16:00 PHT |
| Start response | **14:59:53**, recorded drill started; no responder acceptance implied |
| Assign officer | **15:00:18**, assigned the test officer account; phone showed **Waiting for officer confirmation** |
| Assumed call | **15:00:59**, recorded simulated connected-phone outcome; phone still showed waiting for confirmation |
| Admin confirms | **15:01:37**, separately recorded simulated officer agreement; phone displayed **Recorded stage: ACCEPTED / Officer confirmed · test** |
| Cold start offline | Removed only the OPPO's `tcp:8126` USB reverse and restarted only the defense package; Home showed **Offline · saved view / Last known** |
| Saved SOS offline | The same receipt, UUID, original time and last-known ACKNOWLEDGED status survived restart; response activity said **Assignment unconfirmed** rather than inventing a current confirmation |
| Reconnect | Restored only the removed tunnel and tapped **Reconnect**; the same request refreshed to the recorded test confirmation |

The request used a clearly labeled manual test location with no coordinates and no GPS accuracy claim. No GPS permission change, private-location upload, real call, external message or production notification occurred.

The request status and response stage are deliberately separate: **ACKNOWLEDGED** means staff review, while **ACCEPTED** in the drill activity means the separate recorded test confirmation. Neither establishes actual departure or arrival. The persistent receipt's dispatch-unconfirmed wording does not establish a real dispatch merely because a practice response was confirmed.

## Backend and preservation verification

At **15:06 PHT**, verification against the actual shared API8126 found:

- Exactly **one** SOS record after submission, cold restart and reconnect: no duplicate request.
- Request version **6**, `practice=true`, status **ACKNOWLEDGED**; response phase **ACCEPTED**, policy revision1.
- Event sequence exactly `started → assign → contact_attempt → confirm_dispatch`; no depart/arrive/close event.
- Call reference `SIMULATED-ASSUMED-CALL-NOT-WITNESSED`; confirmation reference `SIMULATED-OFFICER-AGREEMENT-NOT-WITNESSED`. Audit reasons explicitly state the owner-requested assumption.
- Resident response readback hid staff-only reasons, actor details and evidence/contact metadata.
- `operational_enabled=false`; delivery fence **RECOVERING**, closed; **zero notification deliveries**.
- Station1 remained online with fresh measurements; sample at15:06:16 PHT was approximately2.06cm.
- Database integrity and foreign-key checks passed. Original database SHA-256 unchanged; all14 pre-existing dirty files unchanged; pinned196-file backend unchanged; accepted production/development APK hashes unchanged.
- USB reverse8126 restored; other USB forwards left intact. Accepted packages were not stopped, cleared or reinstalled.

No application source was changed during these physical checks. Verification used the actual OPPO UI, actual rendered staff dashboard and live HTTP/database readback. The earlier automated suite totals were not rerun or represented as new results. Temporary Android accessibility failures during transitions were handled with fresh observations; stale XML was not used to claim a result. After the session's permission profile changed, authorized ADB access was completed through reviewed tool escalation.

## Evidence

- [Resident confirmation after reconnect](../data/defense-integration-20261115/oppo-live/sos-reconnected.png)
- [Staff confirmation event](../data/defense-integration-20261115/oppo-live/admin-officer-confirmed.png)
- [Original dashboard receipt](../data/defense-integration-20261115/oppo-live/admin-received.png)
- [Offline Home](../data/defense-integration-20261115/oppo-live/offline-startup-screen.png)
- [Offline saved receipt](../data/defense-integration-20261115/oppo-live/offline-sos-history.png)
- [Offline response unconfirmed](../data/defense-integration-20261115/oppo-live/offline-sos-details.png)
- Machine-readable assertions and audited test actions: `data/defense-integration-20261115/oppo-sos-acceptance.json`; corresponding XML observations are beside the screenshots.

The signed-in staff SOS page remains available at `http://127.0.0.1:3036/sos`. The OPPO remains on the refreshed test confirmation. SOS-001 remains an acknowledged, accepted **practice** record for inspection; it was not deleted or mislabeled as a real case.

## Operational use remains unfinished

The current backend explicitly supports practice SOS only: request creation sets `practice=true`, the response service always returns `operational_enabled=false`, and the dashboard identifies operational activation as unavailable. There is no ready production switch to turn on. Removing the test labels would not implement operational response.

Future operational use needs a separately reviewed manual-dispatch implementation/release, real authorized response-team accounts and jurisdiction, verified staff coverage and genuine fallback contacts, and a witnessed actual call/agreement rehearsal. Those records were not supplied by this simulated incident. The deadline worker, unavailable-first-officer fallback, actual officer departure/arrival and real emergency-provider operation were not accepted by this test.

The physical water-level alert sequence and Infinix inspection also remain pending. UCU/UCNHS still need authoritative capacity records, and depth forecasting remains withheld for insufficient complete held-out data. No push, merge, public deployment or original database migration occurred.
