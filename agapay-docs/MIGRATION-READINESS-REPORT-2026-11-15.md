# Migration readiness: November 15, 2026

**Backup follow-up:** the [recovery readiness report](BACKUP-ROLLBACK-READINESS-2026-11-15.md) records an encrypted Drive roundtrip, successful restored bench startup and a demonstrated historical legacy-read recovery artifact. Independent offline key custody still needs owner confirmation; original migration remains unapproved. Earlier recovery gaps below describe this preceding snapshot.

**Later same-day follow-up:** the [Station 1 architecture review](STATION1-INTEGRATION-ARCHITECTURE-2026-11-15.md) maps station/authentication differences, identifies live SOS schema drift and records fresh isolated compatibility results. The exact mobile allowlist is now staged for review, without a commit. Earlier empty-index references below remain historical. No original migration or service cutover has occurred.

**Original-database migration remains unapproved and is not ready for execution.** Fresh disposable-copy migration and database-file restoration passed. Independent recovery storage and a runnable application rollback remain unresolved. The normal dashboard and preserved resident APK also target different APIs and databases.

This review read the original database and live runtime configuration without changing them. It wrote new evidence files and migrated/restored newly created disposable copies only. It did not move a database, change an environment, restart a service, enable dispatch, stage files, commit, merge or deploy. The stable mobile source and accepted phone installation were not changed.

## Runtime identity and the integration split

Repository root below is `C:\Users\Asus\OneDrive\Documents\Agapay\Agapay`. Paths beginning with `data\` are relative to that root. PIDs and open-file observations are snapshots, not a maintenance-window guarantee.

| Component | Listener / PID | Effective target |
| --- | --- | --- |
| Preserved original database | No open-file owner found during the query | `C:\Users\Asus\OneDrive\Documents\Agapay\Agapay\agapay-backend\agapay_dev.db` |
| Device-audit API | `127.0.0.1:8014`, PID 31256, parent 23920 | `data\device-audit-20261114\backend-audit.sqlite3` |
| Resident acceptance API | `127.0.0.1:8016`, PID 4180, parent 24952 | `data\final-acceptance-20261114\api-audit.sqlite3` |
| Bench API | `127.0.0.1:8100`, PID 18180, parent 17000 | `C:\Users\Asus\AGAPAY-Bench\bench-20261113\backend\bench.sqlite3` |
| Normal web dashboard | `127.0.0.1:3100`, PID 12476 | Explicit API origin `http://127.0.0.1:8100` |
| Isolated acceptance web | `127.0.0.1:3024`, PID 14676 | Explicit API origin `http://127.0.0.1:8016` |
| Preserved development resident APK | Build manifest, not a new phone inspection | API origin `http://127.0.0.1:8016` |

**Migrating the workspace original would not connect the normal dashboard to the resident APK.** Dashboard 3100 uses the bench database; the resident checkpoint uses the acceptance database on 8016. The intended integrated rehearsal environment must be chosen explicitly before any cutover or APK configuration change. Leave existing targets intact until then.

The bench API runs from `C:\Users\Asus\AGAPAY-Bench\bench-20261113\backend`, with `PYTHONPATH` pointing to the repository's `agapay-backend` and module target `app.main:app`. It is not using automatic reload. Its already-loaded code must not be assumed to match later workspace changes; source-path inspection alone does not prove runtime code identity. No restart was performed to resolve that uncertainty.

## Writers and delivery state

The bench API has MQTT and rain-gauge ingestion enabled. Its rain journal is `C:\Users\Asus\AGAPAY-Bench\bench-20261113\backend\rain-events.sqlite3`. Restart Manager confirmed PID 18180 held the bench application database. This is an active runtime outside OneDrive, not an independent backup of the workspace original. Existing bench backup/journal files are not substitutes for verified recovery of the original.

The 8014 and 8016 process environments explicitly disable MQTT and notification transport and set exercise real delivery to false. All three inspected API environments select the disabled notification provider. HTTP APIs can still write authentication/session, SOS, administrative and other application records when requests invoke those paths. Embedded ingestion/background work and separately launched migration, recovery or administrative scripts must be accounted for at the eventual chosen target. A listener or disabled notification provider does not make a database read-only.

Two MQTT broker processes remain running: PID 3516 on loopback port 1883, and PID 31512 on `192.168.0.20:1883`. Brokers are indirect producers; the API subscriber writes application data. Neither broker was stopped. No listener on port 8000 was found. No separately matched project worker process or scheduled writer task was identified in this inventory; name-based matching cannot exclude every transient/manual writer. An empty original-file owner query likewise does not prove future quiescence.

The current SOS response implementation reports `mode='drill'` and `operational_enabled=False`; processing reports zero external messages. This audit did not activate operational dispatch, contact an officer, send a rehearsal request or claim a newly witnessed acknowledgment. The running bench's loaded source version remains a separate acceptance question. Keep real emergency dispatch disabled.

## Fresh copy migration and preservation

The original has 11 application tables and no current migration ledger. Read-only integrity checking returned `ok`, with no foreign-key violations. Its SHA-256 before and after the rehearsal remained:

```text
b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438
```

Ran `app.verify_upgrade` using the backend authentication virtual environment, opening the original read-only and creating the new `data\migration-readiness-20261115\clean-migration-rehearsal.sqlite3`. Only that disposable destination was upgraded. All ten ordered revisions through `0010_station_tracking` passed current-schema and revision-checksum verification. All original table fields/rows were preserved:

| Table | Preserved rows |
| --- | ---: |
| stations | 1 |
| telemetry | 131 |
| users | 6 |
| auth_sessions | 4 |
| sos_requests | 7 |
| administrator_setup | 1 |
| alerts | 3 |
| notification_devices | 2 |
| alert_transitions | 5 |
| notification_events | 3 |
| notification_deliveries | 4 |

The migrated copy adds `auth_sessions.public_id`, which did not exist in the source. All four sessions have non-null, unique new IDs; original columns remain preserved. The resource registry has zero rows. No shelter counts or demonstration accounts were seeded. Passing this migration does not establish live staff-entered shelter availability or road passability.

## Restoration passed; application rollback is still blocked

Created a fresh original backup using SQLite's backup API and restored it to a separately named disposable file. Integrity, foreign keys and logical fingerprints of all columns/values in all 11 original tables matched. This establishes **database-file restoration** for the observed source.

The restored legacy copy fails the current backend's `require_current` check with `Schema migration required: run python -m app.migrations offline`. A compatible previous application/configuration artifact has not been identified and started against that restored copy. Consequently **full application rollback has not passed**. Do not describe a successful file restore as a runnable rollback, or migrate a restored legacy backup merely to disguise this gap.

The [existing migration plan](ORIGINAL-DATABASE-MIGRATION-PLAN-2026-11-14.md) preserves newer failed-runtime records separately and requires compatible code/configuration plus a proven recovery startup before a path switch. That requirement remains open.

## Storage and independent recovery

The original, source checkpoint and these new rehearsal copies remain beneath the configured OneDrive root `C:\Users\Asus\OneDrive`. No OneDrive process was running at inspection; that does not change the configured storage boundary or establish cloud access controls. The local ZIP is a useful checkpoint, not independent disaster recovery.

Neither proposed directory existed at inspection:

- Runtime: `C:\Users\Asus\AppData\Local\AGAPAY\runtime`
- Local backup staging: `C:\Users\Asus\AppData\Local\AGAPAY\backups`

No independent protected recovery destination has been selected or verified. A second directory on the same disk would still require an independent recovery copy and verified restoration. Original backup encryption and key retrieval also need rehearsal: the current `app/recovery.py` requires current schema and cannot be assumed to archive this unmigrated legacy source without an adapted, reviewed procedure.

Any local SQLite cutover is a development/defense decision. It does not satisfy the production managed-PostgreSQL and TLS policy.

## Required before asking to execute an original migration

1. Select the intended integrated environment and exact database; record dashboard, mobile, ingestion and background-worker targets. Resolve the 3100/8100 versus resident/8016 split deliberately.
2. Approve runtime and protected independent recovery paths; rehearse encrypted legacy archival, key retrieval and restoration outside the synchronized workspace.
3. Freeze reproducible application/migration bytes and dependencies. Identify a compatible rollback artifact and prove startup/read-only account and data access against a restored legacy snapshot, with external delivery disabled.
4. Re-inventory every writer for the selected target and agree on the maintenance window. Do not stop unrelated bench ingestion or brokers merely to migrate an inactive workspace file.
5. At that window, capture a fresh consistent backup, repeat integrity/row preservation and migration checks on a copy, then obtain execution approval for the concrete target and rollback plan. Prevent duplicate writers after any approved cutover.

Shelter records still require real staff-entered counts with timestamps; unknown/stale records must stay unconfirmed. A witnessed manual SOS procedure and physical route/access acceptance are separate from schema readiness. No operational deployment approval follows from this audit.

## Evidence and Git boundary

Ignored, private local evidence is in `data/migration-readiness-20261115/`: `listeners-final.json`, `processes-sanitized.json`, `runtime-targets.json`, `web-runtime-targets.json`, `code-origins.json`, `rain-writer-targets.json`, `file-users.json`, `bench-file-users.json`, `scheduled-writers.json`, `clean-migration-rehearsal.log`, `session-id-backfill-check.json`, and `rehearsal-and-rollback.json`. `final-preservation.json` records the final original/checkpoint/candidate hashes, empty index and current migration-source hashes; those working-tree hashes are not a reproducible rollback artifact. Database copies contain private records and must remain outside Git.

The mobile source still matches all 234 entries in the November 14 checkpoint. Its development APK hash remains `acbf748fee46fb6766a19458b106275d75115c2ac435b3bcb78a8b0c4b92f147`; the checkpoint targets API 8016. This review did not reinstall or inspect the phone. The earlier 360 Flutter tests and clean analysis remain prior results; they were not rerun for this migration-readiness task. Fresh validation here covers migration preservation, schema checks, backup restoration and current runtime inventory.

An [81-file prospective mobile commit preflight](design/MOBILE-COMMIT-PREFLIGHT-2026-11-15.md) is prepared. The Git index remains empty. No commit, push, merge, deployment or original migration was performed.
