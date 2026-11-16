# Station 1 physical alert rehearsal

November 15, 2026, Asia/Manila. **All four alert tiers and final NORMAL recovery were observed through genuine ESP32 measurements, the shared defense backend, staff dashboard and OPPO.** The owner moved the cardboard and confirmed the corresponding hardware indicators. This is acceptance of the cardboard defense demonstration, not field flood calibration or public-service readiness.

## Accepted readings

Each backend stage required three consecutive fresh, unique measurements matching both the observation tier and persisted episode tier. API8126 was the only MQTT ingestion owner. No synthetic telemetry, historical replay or threshold changes were used.

| Stage | Accepted measurement, PHT | Backend depth | Sequence | Evidence |
| --- | --- | ---: | ---: | --- |
| Initial NORMAL | 16:10:14 | 1.65 cm | 96013493 | Fresh backend and OPPO Home baseline |
| ADVISORY, repeated steady hold | 16:15:08 | 20.77 cm | 96013640 | Backend, dashboard ADVISORY, OPPO Observed ADVISORY |
| WARNING | 16:16:42 | 34.76 cm | 96013687 | Backend, dashboard WARNING, OPPO Observed WARNING |
| EVACUATE | 16:18:46 | 40.06 cm | 96013749 | Backend, dashboard EVACUATE, OPPO Observed EVACUATE |
| Final NORMAL | 16:21:22 | 2.01 cm | 96013827 | Backend, dashboard NORMAL with zero active episodes, OPPO Observed NORMAL |

Screens were captured at different polling times rather than atomically: OPPO displayed approximately 1.2 / 19.8 / 32.2 / 40.2 / 2.7 cm respectively. The final dashboard capture displayed 5.4 cm, NORMAL, and zero active alerts. These are actual distinct measurements within their respective tiers, not a claim that every screen showed the same numeric sample simultaneously.

The final EVACUATE episode resolved at **16:21:16 PHT**, transition81, sequence96013824, depth2.059502cm. Earlier fresh NORMAL samples still showed EVACUATE with `recovery_pending`; the episode cleared on `sustained_recovery`. Final independent readback at16:27:58 remained fresh/online NORMAL,1.6479cm, with no active episode.

## Positioning transients and repeated captures

The physical movement did not produce one perfectly isolated five-transition episode. The complete database ledger for transitions71–81 is retained in the acceptance evidence:

| Transition | Episode | PHT | From → to | Depth |
| --- | --- | --- | --- | ---: |
| 71 | 23 | 16:12:06 | NORMAL → WARNING | 33.68 cm |
| 72 | 23 | 16:12:20 | WARNING → NORMAL | 2.13 cm |
| 73 | 24 | 16:12:42 | NORMAL → ADVISORY | 19.02 cm |
| 74 | 24 | 16:13:18 | ADVISORY → NORMAL | 0.98 cm |
| 75 | 25 | 16:15:02 | NORMAL → ADVISORY | 24.01 cm |
| 76 | 25 | 16:16:34 | ADVISORY → WARNING | 25.64 cm |
| 77 | 25 | 16:16:44 | WARNING → EVACUATE | 35.36 cm |
| 78 | 25 | 16:17:18 | EVACUATE → NORMAL | 2.06 cm |
| 79 | 26 | 16:17:22 | NORMAL → WARNING | 33.03 cm |
| 80 | 26 | 16:18:40 | WARNING → EVACUATE | 35.98 cm |
| 81 | 26 | 16:21:16 | EVACUATE → NORMAL | 2.06 cm |

- The first ADVISORY backend hold passed, but the target returned to NORMAL before its dashboard capture. `advisory.json` and `web-advisory.png` preserve that attempt. ADVISORY was repeated and confirmed on both screens in `advisory-attempt2.json` and the `*-advisory-confirmed` captures.
- WARNING briefly crossed into EVACUATE during positioning, followed by another recovery and new episode. All four episodes23–26 are resolved; no transitions were hidden or rewritten.
- The first EVACUATE phone screenshot displayed **Last known · EVACUATE**. A subsequent capture displayed **Observed · EVACUATE**,40.2cm, updated3seconds ago. Both captures are retained; the retained-reading frame is not used as proof of freshness.
- The initial `physical-start-normal` screenshot was scrolled below the top status. The actual top-of-Home baseline is `physical-home-top`.

## Hardware witness

The owner explicitly confirmed: **“Yes, all matched and buzzer stopped”** in response to green NORMAL, steady yellow ADVISORY, blinking yellow WARNING, red+buzzer EVACUATE, then green/buzzer off on return. This is owner-witnessed evidence, separate from independently recorded API/UI evidence. No serial/GPIO instrumentation, firmware flashing or output-test override was performed.

The firmware source agrees with this pattern: GPIO26 green, GPIO27 yellow, GPIO14 red and GPIO25 active-low buzzer; WARNING yellow blinks and only EVACUATE enables the buzzer. Telemetry during the accepted interval identified firmware0.4.0 and matched the applied Station1 configuration.

## Preservation and final checks

The read-only verifier completed successfully at **16:28:06 PHT**:

- 335 unique logical measurement rows between the accepted endpoints; no duplicate boot/sequence identities in that interval.
- One loopback MQTT1884 client, API8126 PID15988; no API8100 listener. Process identities are snapshots and must be rechecked before future intervention.
- Station65cm, thresholds15/25/35cm and configuration hash `198f54baa791602e1db4178dc104a229add527c35fe359d658dc4f6c389d7610` unchanged;197 pinned backend source files match the repository.
- Database and rain-journal integrity passed; database foreign-key checks passed. Original development database, frozen bench files, accepted installed APKs and14 pre-existing working files match their preserved hashes.
- External notification provider and forecast downlink remain disabled; delivery generation remains closed in RECOVERING, with zero notification deliveries. SOS remains practice-only with the same two requests; no external call or dispatch occurred.
- No application source/UI change, database migration, service handover, APK installation, new commit, push, merge or public deployment was performed during this physical acceptance step. The Git index remains empty at7edac17.
- Forecast API remains `not_trained` with null forecast depths and zero deployments; response-resource records remain empty. Missing qualifications and shelter records were not replaced with examples.

The existing automated-suite results are documented in [the manual SOS report](SOS-MANUAL-ACKNOWLEDGEMENT-2026-11-15.md):47 backend SOS,155 web and362 Flutter tests passed, TypeScript and Flutter analysis clean. Those suites were not rerun for this evidence/documentation-only step.

## Evidence and remaining acceptance

Machine-readable results and SHA256 screenshot/JSON/accessibility manifests: [acceptance.json](../data/physical-rehearsal-20261115/acceptance.json). Read-only recording and verification helpers are in the same ignored directory. Phone captures are in `data/defense-integration-20261115/oppo-live/physical-*`. These local files are not an independent recovery backup.

![Dashboard returned to NORMAL with zero active alerts](../data/physical-rehearsal-20261115/web-return-normal.png)

Remaining acceptance items are genuine staff-authorized UCU/UCNHS occupancy/capacity records, complete chronological held-out forecast examples and qualification, Infinix inspection when connected, and separate physical rain-gauge acceptance if required. Cardboard alert response does not establish field accuracy, flood-safe walking routes, predictive skill or actual rescue dispatch. The accepted mobile UI and simplified external-manual SOS design remain frozen.
