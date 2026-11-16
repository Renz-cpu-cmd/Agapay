# Original development database migration plan

**Prepared only. Do not apply until the owner approves the target, maintenance window and backup.** No migration of the original database was executed during the resident acceptance review.

**November 15 follow-up:** the [current readiness report](MIGRATION-READINESS-REPORT-2026-11-15.md) records a fresh successful copy migration and file restoration, but runnable application rollback and independent recovery remain open. It also identifies the dashboard/bench API versus resident acceptance API split. The original remains unmigrated; this plan is still not approved for execution.

**Storage audit update:** [risk review](FINAL-ACCEPTANCE-RISK-REVIEW-2026-11-14.md) found that the original and its rehearsal backups are inside the configured OneDrive root. The original in-place apply target is superseded by a proposed approved cutover to local runtime storage outside sync. No cutover or migration has occurred. This plan is not ready for execution until the storage, writer, encryption and runnable-rollback gates below are closed.

## Verified target and preflight

- Repository: `C:\Users\Asus\OneDrive\Documents\Agapay\Agapay`.
- Original SQLite file: `agapay-backend/agapay_dev.db`.
- Proposed local runtime target: `C:\Users\Asus\AppData\Local\AGAPAY\runtime\agapay-dev.sqlite3`, not created or configured. The original remains the preserved source. This target is for local development/defense; production requires managed PostgreSQL under `app/config.py`.
- Original SHA-256: `b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`.
- Read-only `PRAGMA integrity_check`: **ok**; `foreign_key_check`: **no violations**.
- Baseline: six users, one station, 131 telemetry rows, seven SOS requests. All table counts, not just these examples, are saved in ignored `data/final-acceptance-20261114/migration-preflight.json`.
- This legacy database has no current migration ledger. The serving application refuses it. The current ordered migration chain ends at `0010_station_tracking`.
- A separate earlier copy has already been upgraded successfully. It is not the original database and does not authorize upgrading the original.
- New shelter supply fields live in the existing resource JSON contract; this feature does not add a new database migration revision.

The live original may change before approval. Recheck its path, process configuration, hash, integrity and row counts at the approved maintenance window; do not treat this snapshot as a future backup confirmation.

## Backup and restore rehearsal completed

Used SQLite's backup API to read the original and create `data/final-acceptance-20261114/original-backup.sqlite3`. Restored that backup into a separate `restore-rehearsal.sqlite3`. The restored copy has valid integrity, no foreign-key violations and exactly matching counts for every original table. The original file hash remains unchanged.

Evidence: `migration-preflight.json`, `migration-restore-check.json` and `preservation-final.json` in that ignored directory. Backups contain private application records; keep them outside the proposed Git change and restrict access. This rehearsal covers backup restoration; it does not constitute an original-database migration.

The later read-only audit additionally compared all columns/values across all 11 source tables against the backup and restored copy: logical row fingerprints match (`readonly-row-fingerprint-check.json`). These working copies are under OneDrive too; before approval, arrange a protected independent recovery copy and a legacy-compatible encrypted archive/key-retrieval procedure. The existing `app/recovery.py` backup requires current schema and must not be assumed to package the legacy source without adaptation/rehearsal.

## Approved execution procedure

Prerequisites: approve the non-synced runtime and recovery paths; freeze the exact migration/application bytes and dependency locks; identify and rehearse a runnable compatible rollback; list the effective database URL for every API/ingestion/background writer and its launcher. No original-side write, move, attribute change or environment change is authorized by this document.

1. Identify every writer connected to the exact target: API workers, MQTT ingestion, background workers and any administrative scripts. Stop or pause only those reviewed writers. Do not stop unrelated brokers or services merely because they share this machine.
2. Take a new timestamped SQLite backup while writers are stopped. Include the application configuration and code revision needed to reopen that snapshot. Verify the backup's integrity, foreign keys and all table counts, then restore it into a temporary file and repeat those checks.
3. Rehearse the current code's migration on another copy of this newly captured backup outside sync. Compare original business rows/identifiers with logical fingerprints, document expected backfills/new rows, verify the migration ledger/checksums and run `require_current`. After approval, create the reviewed runtime target using the SQLite backup API, never by moving a live file. Verify that target before migration. Keep the OneDrive source preserved and prevent duplicate writers through the reviewed launcher configuration.
4. Confirm `AGAPAY_DATABASE_URL` for the migration and every future writer points to the approved new runtime absolute path. Record the actual target and code identity without logging credentials. From `agapay-backend`, the following is **prospective only**, after approval and completion of all prerequisites and steps 1–3:

```powershell
$env:AGAPAY_DATABASE_URL = 'sqlite:///C:/Users/Asus/AppData/Local/AGAPAY/runtime/agapay-dev.sqlite3'
& .venv-auth\Scripts\python.exe -m app.migrations --apply --writers-stopped --backup-confirmed
```

5. Verify all expected revisions/checksums and schema with `python -m app.migrations` without `--apply`; repeat integrity and foreign-key checks and compare preserved rows/counts against the recorded baseline. Do not manually stamp revisions, delete a migration lock without identifying its owner, reseed data or run a destructive reset.
6. Start the API with external notification delivery and exercise delivery disabled for the initial check. Confirm `/health`, `/ready`, real account access and read-only monitoring/SOS/resource endpoints. Missing sensor data or shelter counts must remain unknown; do not fill them as part of migration.
7. Review restored delivery/outbox reconciliation and pending work before enabling any real sender or MQTT-dependent workflow. Schema readiness alone does not authorize replaying queued notifications or issuing emergency dispatch.
8. Restore only the approved normal services. Capture final hashes, ledger, counts, logs and owner acceptance. Keep the verified backup until the owner accepts the migration and retention decision.

## Rollback procedure

There is no destructive downgrade command. Rollback restores the verified backup and its compatible code/configuration.

1. Stop the same target writers again. Preserve the failed or migrated database, logs and any new records in a separately named recovery copy. Never silently discard writes made after migration.
2. Confirm the backup and recovery destination are approved absolute paths outside cloud sync. Restore to a new recovery target first and verify integrity, foreign keys and logical contents. Preserve the only good original and the failed/newer runtime for review.
3. With all target SQLite connections closed, prove the reviewed code/configuration starts against that recovery target before approving any path switch. Handle that database's WAL/SHM sidecars as part of the reviewed restore; do not combine a restored database with unrelated or stale sidecars. Do not use a broad recursive delete or overwrite an unreviewed path.
4. Restore the matching previous code/configuration, check data and authentication read-only, and reconcile any newer recovery records manually. Keep notification transport disabled until delivery history is reviewed to prevent replay.
5. Restart only after the operator verifies the restored state. If the old code cannot serve the restored legacy schema, keep the database preserved and use the reviewed recovery environment instead of improvising schema changes.

## Approval boundary

The local database cutover/migration, production PostgreSQL transfer, operational activation, commit, merge and deployment remain separate decisions. This plan and its evidence are available for review; the open storage/writer/encryption/runnable-rollback prerequisites must be closed before requesting execution approval. Nothing here executes or approves those actions.
