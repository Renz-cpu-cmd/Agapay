# Station 1 integration architecture review

**API startup follow-up:** the approved isolated [API 8116 is now running and verified](STATION1-REHEARSAL-API-RESULTS-2026-11-15.md). Neither client has been connected, and the older bench remains untouched. Earlier proposed/not-started wording below describes the preceding architecture snapshot.

**Backup follow-up:** see [November 15 recovery readiness](BACKUP-ROLLBACK-READINESS-2026-11-15.md) for verified encrypted Drive recovery and pinned current/historical startup checks. The mobile-only commit is now `7edac17`; earlier staged/no-commit wording below is historical. No shared service or original migration has been executed; offline key custody confirmation remains pending.

November 15, 2026, Asia/Manila. **Proposal only: no running service was retargeted or restarted.** Original migration, commit, push, merge, deployment and operational dispatch remain unapproved. The mobile source checkpoint and existing phone installation were preserved.

## Decision proposed

Use the **bench's Station 1 data as the provenance baseline for one isolated, shared defense-rehearsal environment**, served by a reproducible build of the reviewed current backend. Both the staff web dashboard and resident development app must use that one API and database. Keep the original legacy database, old audit environments and their accounts/SOS records preserved separately; do not merge rows merely because IDs match.

The bench is the observed hardware-connected prototype environment, not an approved operational flood-warning authority. Its configuration is explicitly `prototype`. No current environment qualifies as a verified operational source for shelter availability, flood-safe access or emergency dispatch.

Proposed rehearsal runtime (not created or started):

| Component | Proposed identity |
| --- | --- |
| Shared integration API | A pinned current backend build, proposed loopback endpoint `http://127.0.0.1:8116` after port/launcher review |
| Shared application database | `C:\Users\Asus\AppData\Local\AGAPAY\runtime\station1-rehearsal.sqlite3`, created from an approved consistent bench snapshot after recovery gates pass |
| Rain journal | Its own approved matching rain-journal snapshot under the same non-synced runtime directory; preserve its distinct provenance and retention |
| Staff web | Server-side API origin explicitly set to that integration API after approval |
| Resident development build | Explicit API origin for the same API, with an approved device tunnel/LAN path; separate from the accepted production installation |
| Initial ingestion and delivery | MQTT, mail, exercise delivery and operational dispatch disabled during snapshot acceptance |

That initial environment is a historical snapshot and must not be described as a fresh sensor feed. A later, separately approved ingestion handover must select one subscriber/owner and validate MQTT credentials, station identity, journals and freshness. Do not duplicate subscriber identities, replay sensor records or stop the present bench during this review. Production remains a separate managed-PostgreSQL/TLS deployment decision.

```mermaid
flowchart LR
  Device[Station 1 prototype] --> Broker[Bench MQTT broker]
  Broker --> Ingest[One approved ingestion owner]
  Ingest --> Store[(Shared Station 1 database)]
  Ingest --> Rain[(Separate rain journal)]
  Store --> API[One pinned integration API]
  Rain --> API
  Web[Staff web server] <--> API
  Mobile[Resident development app] <--> API
```

This is the proposed end state, not a claim that handover or shared operation has happened. API ports are deployment coordinates, not station identity or authorization boundaries.

## Observed current data flow

Snapshot captured at `2026-11-14T21:00:08Z` (November 15, 05:00 Philippine time). Repository root is `C:\Users\Asus\OneDrive\Documents\Agapay\Agapay`. PIDs and records can change; refresh them before executing a cutover.

| Client/API | Process | Target and purpose |
| --- | --- | --- |
| Normal web `3100` | Node PID 12476 | Explicit backend `http://127.0.0.1:8100`; current bench dashboard |
| Bench API `8100` | Python PID 18180, parent 17000 | `C:\Users\Asus\AGAPAY-Bench\bench-20261113\backend\bench.sqlite3`; active prototype/bench runtime |
| Acceptance web `3024` | Node PID 14676 | Explicit backend `http://127.0.0.1:8016`; isolated acceptance workspace |
| Resident checkpoint APK | Build manifest, no new phone inspection | Normal development entry point, explicit backend `http://127.0.0.1:8016` |
| Resident acceptance API `8016` | Python PID 4180, parent 24952 | Repository `data\final-acceptance-20261114\api-audit.sqlite3`; migrated legacy audit copy |
| Older device API `8014` | Python PID 31256, parent 23920 | Repository `data\device-audit-20261114\backend-audit.sqlite3`; earlier device audit copy |
| Original legacy source | No serving API assigned by this review | Repository `agapay-backend\agapay_dev.db`; preserved, unmigrated legacy source |

The bench API's working directory is `C:\Users\Asus\AGAPAY-Bench\bench-20261113\backend`. `PYTHONPATH` points to the repository backend; module target is `app.main:app`, without automatic reload. The audit APIs also import repository backend code. A source path does not freeze what a long-running Python process already loaded.

The bench broker, Mosquitto PID 31512, has authenticated listeners on `192.168.0.20:1883` and `127.0.0.1:1884`. The bench API uses **127.0.0.1:1884**, topic `agapay/stations/+/telemetry`, and enabled rain ingestion. Its journal is `C:\Users\Asus\AGAPAY-Bench\bench-20261113\backend\rain-events.sqlite3`. A separate broker PID 3516 serves loopback port 1883; it is not the bench API's configured broker. Broker password/ACL file contents were not exported or changed.

## Matching station ID, conflicting station records

| Snapshot field | Bench 8100 | Resident audit 8016 | Older audit 8014 |
| --- | --- | --- | --- |
| Station ID | `STATION_001` | `STATION_001` | `STATION_001` |
| Name | AGAPAY Station 1 | UCU Irrigation Canal Station | UCU Irrigation Canal Station |
| Sensor height | 65 cm | 120 cm | 120 cm |
| Advisory / warning / evacuate | 15 / 25 / 35 cm | 60 / 85 / 100 cm | 60 / 85 / 100 cm |
| Firmware recorded | 0.4.0 | 0.2.0 | 0.2.0 |
| Commissioned identity | Present, version 1 | None | None |
| Station configuration | Revisions 1 and 2, both `prototype` | None | None |
| Telemetry rows at snapshot | 53,550 | 131 | 131 |
| Sensor alert rows | 14 | 3 | 3 |
| SOS rows | 0 | 8 | 8 |
| Shelter records | 0 | 0 | 0 |

The shared ID does not prove a shared physical reference, configuration or record history. Bench commissioning is distinct from field review; the cardboard-derived water-depth proxy and real-world calibration remain separate. Retain bench configuration/provenance for its prototype rehearsal and reconcile physical meaning before field acceptance. Do not overwrite thresholds with audit defaults or combine these series into one calibrated history.

All three consistent SQLite snapshots passed integrity checks with zero foreign-key violations. These new local copies are private working evidence inside OneDrive, not independent recovery backups.

## Authentication and permissions

Settings below were reconstructed using each process environment, working directory and the current settings/.env parser. Explicit process flags are observed; reconstruction does not certify historical in-memory defaults if code/configuration changed after process startup. No live login, token creation, account alteration or credential test was performed against the running APIs.

| Setting/account state | Bench 8100 | Resident audit 8016 | Older audit 8014 |
| --- | --- | --- | --- |
| Environment | development | development | development |
| Active roles | 1 admin, 1 resident | 2 admins, 1 officer, 6 residents | 1 admin, 6 residents |
| Session lifetime | 7 days | 7 days | 7 days |
| Staff-MFA configuration required | false | false | false |
| First-admin local setup setting | true | true | true |
| Automatic demo seeding | false | false | false |
| Notification / identity-mail transport | disabled / disabled | disabled / disabled | disabled / disabled |
| Exercise real delivery | false | false | false |
| MQTT | enabled | disabled | disabled |
| Operational station review required | true | true | true |
| Configured identity-encryption / auth-proxy key | neither | neither | neither |

Existing staff MFA enrollment can still require verification even where the global setting is false. A local-setup setting does not mean setup is available when an administrator already exists. These development settings do not satisfy production identity policy.

Current code issues opaque bearer tokens, stores their hashes in the selected database, and checks active account, expiry, role and applicable MFA on requests. There is no universal shared login merely because APIs use the same code. Audit accounts and sessions are not proof of bench account access. Reauthenticate against the selected shared environment; do not copy tokens or blindly merge user IDs.

The web server reads its `agapay_session` cookie and forwards a bearer token to its configured backend with uncached requests. Staff page guards and server-to-backend staff assertions complement backend role checks. The native resident client sends bearer tokens directly and logs in with audience `mobile`; staff use audience `web`. Native Android traffic and server-to-server web requests are not governed by browser CORS in the same way as a direct Flutter-web client. The reconstructed CORS list contains only localhost/127.0.0.1 port 8080; a future direct browser client needs deliberate origin review.

Resident monitoring, community alerts, own SOS and published shelter reads remain distinct from staff operational alerts, resource editing/revisions, policy administration and other residents' SOS. Staff UI hiding alone is not the permission boundary.

## Concrete API drift found

Read-only GETs of the live OpenAPI documents show the bench `ResponseAction.action` enum **does not include `confirm_dispatch`**. Live 8016 includes it and matches current source schemas. Current source and the live bench have the same path set, so comparing URL paths alone would miss this incompatibility.

The current web SOS workspace offers the newer admin confirmation action. Simply pointing the resident build at the existing bench cannot prove that this workflow or the newer shelter inventory filtering is loaded there. The latter depends on handler behavior, which OpenAPI equality alone cannot establish. A controlled, pinned backend startup plus contract checks is required before client cutover. The bench was not restarted to hide this drift.

## Isolated compatibility evidence

Used SQLite's backup API with read-only source connections to capture each running application's database into a new named snapshot. Current backend source was tested against separate working copies of the **8100 and 8016 snapshots**, without upgrading either snapshot or changing a running service. Lifespan/current-schema checks passed for both. Test-created users, authorities, supplies, counts and SOS events exist only in the disposable working copies.

Both snapshot contract runs passed:

- Correct audience login succeeds; resident-to-web and staff-to-mobile login fail with 403. Anonymous monitoring fails with 401. Resident staff-management, policy and operational-alert access fail with 403; another resident's SOS is withheld with 404.
- Staff and resident monitoring expose the same Station 1 measurement/status fields within each shared snapshot. The bench snapshot is offline/last recorded; the older audit has no current depth. Nothing was relabeled as fresh.
- The real shelter registry begins empty. A synthetic admin save remains hidden until separately verified. A verified synthetic `4/100` record reaches the resident API without tent/food/family-kit fields; revision history remains staff-only. Full `100/100`, stale occupancy and wholly unknown counts are ineligible for shelter routing. Road safety remains `not_established`.
- Resident test SOS reaches the admin read model. Premature confirmation is rejected with 409. Assignment, a separately recorded **simulated** connected call and admin confirmation reach resident phase `ACCEPTED`; private reasons/details remain excluded. Every response remains `mode=drill`, `operational_enabled=false`. No real call or emergency dispatch occurred.

No external network connection was allowed by the snapshot harness; loopback socket support was allowed for Windows' in-process event loop. MQTT/mail/notification delivery were disabled. Initial harness attempts were stopped at sandbox startup or rejected malformed synthetic fixtures; final `v6` logs/results are the successful runs. These are candidate-source compatibility checks, not end-to-end acceptance of the already-running bench or phone.

Also ran seven existing backend modules from an isolated copied test directory and dedicated disposable test database: accounts, monitoring, sensor alerts, community alerts, resources, SOS and SOS response. **139 passed in 207.45 seconds, with 3 warnings.** Two are dependency deprecations. One is a `PytestUnhandledThreadExceptionWarning`: the test `FakeMqttClient` lacks `is_connected` in the forecast-downlink thread. No production source or unrelated test fixture was changed to suppress it; this run is not warning-free hardware/downlink acceptance.

The Flutter checkpoint source did not change, so its earlier 360 passing tests and clean analysis remain historical evidence. The entire Flutter/backend/web suites and a new physical shared-environment rehearsal were not claimed or rerun here.

## Remaining gates and order

1. Review this proposed source-of-truth architecture, station configuration meaning, target paths and launchers. Bench data is a prototype provenance baseline; official staff shelter records and operational approval remain missing.
2. Complete protected independent backup, matching rain-journal/application/configuration recovery and a runnable rollback. Local snapshots in OneDrive do not close those gates. The [original readiness report](MIGRATION-READINESS-REPORT-2026-11-15.md) still applies to the legacy source; its current application rejects restored legacy schema.
3. Freeze the reviewed backend build/dependencies and start only an approved isolated shared environment. Repeat permission and contract checks against its exact runtime, then approve any dashboard/mobile configuration or development APK change separately.
4. Prove staff-entered, timestamped UCU/UCNHS availability reaches the resident capacity view without supplies. Verify stale/full behavior and perform a witnessed practice SOS procedure; keep dispatch disabled.
5. Plan any real ingestion handover with explicit writers/downtime and duplicate prevention. Do not migrate the original, merge databases or activate operational dispatch as a shortcut.

## Evidence and preservation

Ignored private evidence: `data/integration-architecture-20261115/`. Relevant files are `runtime-inventory.json`, `listeners.json`, the three `api-*-openapi.json` documents, untouched `api-*-snapshot.sqlite3` files, final `api-8100-contract-v6.log` / `api-8016-contract-v6.log` and corresponding `api-*-contract-result.json`, `focused-tests.log`, `focused-tests-result.json`, and `staged-verification.json`. Do not stage credentials, database copies, logs or review trees.

Final read-only verification (`final-runtime-preservation.json`) found the same three API PIDs, normal web PID and bench broker still running. Live shelter counts remained zero in all three databases; bench SOS remained zero and both audit SOS counts remained eight. The original captured snapshots still match their initial hashes. Each successful snapshot contract run made 44 in-process HTTP checks against its disposable working copy, with zero live write requests by this audit.

The original database SHA-256 remains `b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`. All 234 mobile checkpoint source entries still match. Exactly the 81 previously allowlisted mobile paths are staged; [the staged review](design/MOBILE-STAGED-REVIEW-2026-11-15.md) records that separate, reviewable result. Documentation and all backend/web changes remain unstaged. No commit or operational change was performed.
