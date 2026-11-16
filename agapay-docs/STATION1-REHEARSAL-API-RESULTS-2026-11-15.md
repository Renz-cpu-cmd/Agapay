# Station 1 rehearsal API: startup results

> Follow-up: the user subsequently approved a separate staff preview on port 3026. It now uses API 8116 and passed verification. See [staff-preview results](STATION1-STAFF-WEB-PREVIEW-RESULTS-2026-11-15.md). Statements below about neither client being connected describe the earlier API-only checkpoint. The mobile app remains unchanged; no operational dispatch or original migration was enabled.

November 15, 2026, Asia/Manila. **The explicitly approved isolated API is running and passed its live acceptance checks.** Existing services and phone applications remain unchanged. This completes API-only startup; it does not connect either client, approve original migration or activate operational dispatch.

## Running service

| Item | Observed result |
| --- | --- |
| API | [127.0.0.1:8116](http://127.0.0.1:8116) |
| Health | [/health](http://127.0.0.1:8116/health), HTTP 200 |
| Readiness | [/ready](http://127.0.0.1:8116/ready), HTTP 200, schema `0010_station_tracking`, no required degraded component |
| API documentation | [/docs](http://127.0.0.1:8116/docs) |
| Bind | `127.0.0.1` only; one worker, no reload, hidden background window |
| Process identity | Listening Python PID **10156**, launcher/parent **35064**, both matched to this rehearsal's `serve_rehearsal.py` |
| Source | 195 hash-verified frozen Python/catalog/requirements files, matching the recovered capsule |
| Dependencies | Installed inventory matched the capsule before provisioning; no package installation or upgrade |
| Station | `STATION_001`, AGAPAY Station 1; **65 cm** geometry, **15/25/35 cm** thresholds |
| Configuration | Revision **2**, `prototype`, hash `198f54baa791602e1db4178dc104a229add527c35fe359d658dc4f6c389d7610` |

The service remained healthy after the launcher command exited. PIDs are a snapshot; verify the command path and current listener identity before any later stop operation. There is no reboot/autostart registration.

## Exact storage identity

The approved logical root is:

```text
C:\Users\Asus\AppData\Local\AGAPAY\rehearsal\station1-20261115
```

Windows resolves that path, for this packaged application, to:

```text
C:\Users\Asus\AppData\Local\Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\AGAPAY\rehearsal\station1-20261115
```

Filesystem identity checks confirmed these are the **same directory**. Both are outside OneDrive. The first settings guard stopped before any database restore when it compared the logical and canonical URL strings. The launcher was corrected to use the verified canonical path consistently; all 195 extracted application files remained unchanged. Initial helper versions and diagnostic evidence were preserved. Nothing was redirected into an existing bench or audit database.

This physical location is package-local storage for an isolated rehearsal, not an approved long-term production storage target. The encrypted Drive backup and independently kept offline kit remain the recovery basis.

The root is restricted to the Windows owner and SYSTEM. It contains pinned `backend`, restored `runtime`, restricted `private`, and `logs` directories. New database and rain paths are the `runtime\database.sqlite3` and `runtime\rain.sqlite3` children. The three rehearsal accounts are stored in `private\accounts.json`; passwords were not printed or uploaded. The offline backup key was read privately for restoration, never copied into the rehearsal root and is absent from the serving process environment.

## Restore, release and fences

Restored the exact verified native bench archive from the prior Drive download. Its SHA-256 is `11e495605c1b4ceca160384a14608ec17aa493ebc92ea27a34ef9cd8b9de1a4d`. Native recovery verified fingerprints of all **79 catalog tables** before intentional quarantine changes. It revoked old sessions and device authorizations; the application correctly refused startup while quarantined.

Created clearly named rehearsal-only admin, officer and resident accounts with new random credentials. The owner-approved copied-data release was recorded with the rehearsal administrator and an explicit isolated-practice reason. The resulting states are:

- Restored-data/privacy fence: `RELEASED` **on this new copy only**.
- Delivery generation: **`RECOVERING`**, `open=false`.
- External notification provider and identity mail: **disabled**.
- MQTT, rain ingestion, exercise delivery and forecast downlink: **disabled**.
- Operational SOS: **`mode=drill`, `operational_enabled=false`**.

No delivery activation command, real call, SOS submission, notification send or hardware handover occurred. The copied-data release is not a release of any live database or a field/operational attestation.

## Fresh runtime verification

**35 live HTTP request checks passed**, including expected access denials and successful `204` logout responses. These are runtime acceptance checks, not a claim that a complete test suite was rerun.

| Area | Result |
| --- | --- |
| Health, liveness, readiness | All HTTP 200; current migration/checksum gate passed at startup |
| Loaded capability | Live OpenAPI includes `confirm_dispatch`; this is the newer frozen backend, unlike the older running bench API |
| Authentication | All three rehearsal roles authenticated in the proper web/mobile audience; opposite audiences returned 403 |
| Anonymous access | Monitoring returned 401 |
| Resident permissions | Staff user administration, operational alerts, draft resources, maintenance context, SOS policy and delivery recovery returned 403 |
| Officer permissions | Administrator-only user list returned 403 |
| Staff/resident monitoring | Both read the same archived Station 1 timestamps and thresholds |
| Station configuration | 65 cm geometry, 15/25/35 thresholds and prototype revision 2 preserved |
| Shelter registry | Zero records for staff and resident reads; no sample counts or supplies inserted |
| SOS mode | Drill-only, no operational activation; policy remains unconfigured |
| Delivery recovery | Administrator read returned `RECOVERING`, `open=false`; resident access denied |
| Session cleanup | All verification sessions logged out; zero sessions remained afterward |
| Data integrity | Integrity `ok`, zero foreign-key violations |
| Rain preservation | All columns/values matched across all **10** rain-journal tables |

Actual process inspection additionally confirmed the pinned backend working directory, exactly one loopback listener, no external network connections observed, disabled MQTT/notification/mail settings and no inherited backup, Google, AWS, SMTP, MQTT, Firebase, identity-encryption, auth-proxy or OpenAI credentials among the checked keys. These checks examine the new process; no existing process environment was changed.

## Historical data remains historical

The snapshot contains **54,619 telemetry rows**, **14 sensor alerts**, **zero SOS requests** and **zero resources**. Those counts and the stored heartbeat timestamp remained unchanged through HTTP verification.

Final row fingerprints also matched the preserved snapshot for every column/value in `stations`, `telemetry`, `alerts`, `alert_transitions`, `station_configurations` and `station_identities`. These checks distinguish the intentionally changed authentication/recovery metadata from unchanged measurement and station history.

The last valid depth timestamp stayed `2026-11-14T21:35:43.599Z` (November 15, 05:35:43.599 Philippine time). Monitoring returned:

- `depth_fresh=false`, `depth_status=stale`.
- `heartbeat_fresh=false`, `is_online=false`, `connection_status=offline`.

Starting the API did not rewrite sensor times or make the archived readings fresh. The app/rain capture set remains consecutive, individually consistent snapshots rather than an atomic cross-file checkpoint. This API is not receiving new hardware observations.

## Corrected verifier issue and preserved evidence

The first live run reached the endpoint checks but its verifier incorrectly expected HTTP 200 for logout. The API correctly returned the documented **204 No Content**. The watchdog stopped only that new service (first listener PID 18592 / launcher 20148).

The first attempt's logs, identity records and copied database were preserved. Only its two leftover sessions belonging to the newly created rehearsal accounts were revoked after checking account ownership and creation times. The verification expectation was corrected, the same restored data was retained, and the complete second run passed. No migration, data reset, new snapshot substitution or frozen backend edit was used to obtain the pass.

## Existing work preserved

- Original database SHA-256 remains `b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`.
- All **234** mobile checkpoint source entries are unchanged; no APK was built, installed or reconnected.
- All **15** pre-existing files in the tracked/untracked preservation inventory are unchanged.
- HEAD remains `7edac17e38fd665a1c379d249d6152c4060cde6a`; the index is empty. No additional commit, push or merge.
- Dashboard PID 12476 on 3100 still uses API **8100**. Acceptance web PID 14676 on 3024 still uses API **8016**.
- Existing API PIDs 18180/4180/31256 and broker PIDs 31512/3516 remained running. None was stopped or retargeted.

No full Flutter, web or backend suite was rerun for this operational startup. Earlier suite results retain their previous scope.

## Remaining before integrated rehearsal

1. **Client connection is still unapproved.** Neither dashboard nor mobile uses API 8116 yet. Review this result before separately authorizing any client configuration/build change.
2. The copied database has **zero verified areas, alert authorities and authority grants**. The new administrator role alone does not create authority to publish verified shelter records. Review legitimate jurisdiction/authority setup before staff-entered UCU/UCNHS availability; do not invent evidence or bypass grants.
3. There is **no SOS drill policy/roster** yet. Configure a separately reviewed practice policy and perform the witnessed call/confirmation sequence before claiming integrated SOS rehearsal success. No practice SOS was sent during startup.
4. Live ingestion, onsite access, operational dispatch, original migration and production deployment remain separate and unapproved. Keep this service's disabled transports and recovery fence intact.

Private local evidence is under `data/rehearsal-start-20261115/`: `preflight-result.json`, `windows-path-mapping.json`, `provision-result.json`, `service-identity.json`, `api-verification.json`, `runtime-isolation.json`, `final-preservation.json`, `execution-receipt.json`, scripts and logs. Rehearsal credentials and failed-copy evidence remain in the protected rehearsal directory. No private file was uploaded in this task.
