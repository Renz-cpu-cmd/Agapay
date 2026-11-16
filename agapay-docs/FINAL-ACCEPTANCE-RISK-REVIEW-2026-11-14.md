# Migration and acceptance risk review

Follow-up: [November 15 migration-readiness report](MIGRATION-READINESS-REPORT-2026-11-15.md) adds exact live targets, fresh disposable migration/restore evidence and the unresolved application-rollback gap. The dashboard uses bench API 8100 while the resident checkpoint uses acceptance API 8016. Original migration remains unapproved.

November 14, 2026, Philippine time. **The current migration plan needs the storage and recovery gates below before approval.** This review changes documentation only. It did not relocate databases, apply migrations, change OneDrive settings, stop services, enable dispatch or modify the accepted phone application.

Subsequent mobile work: the [OPPO offline-storage follow-up](design/OPPO-OFFLINE-STORAGE-2026-11-14.md) fixes the observed timeout and verifies encrypted saved views across a process restart with the API disconnected. That closes the specific observed failure in its tested scope; broader offline, production and migration gates below remain separate.

## What was verified now

| Item | Current observation |
| --- | --- |
| Original database | `C:\Users\Asus\OneDrive\Documents\Agapay\Agapay\agapay-backend\agapay_dev.db` |
| OneDrive configuration | Business account sync root is `C:\Users\Asus\OneDrive`; the database is inside it. No OneDrive process was running when checked. |
| Sync exclusion | No machine `EnableODIgnoreListFromGPO` policy key found. User exclusions, cloud upload history and tenant access were not established; absence of that key does not prove that every file is syncing. |
| File state | Locally present, Archive attribute, no file/directory junction observed. A local OneDrive path is not itself proof of a network-mounted filesystem. |
| SQLite mode | `journal_mode=delete`, `locking_mode=normal`; no `-wal`, `-shm` or `-journal` sidecars at inspection. No setting was changed. |
| Database checks | Integrity **ok**, no foreign-key violations, no migration ledger. Six users, one station, 131 telemetry rows, seven SOS requests. |
| Preservation | SHA-256 before and after: `b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`. |
| Backup contents | Read-only comparison of all columns/values in all **11 tables** matched the earlier SQLite backup and restored rehearsal copy, independent of row order. Values were hashed, not exported into the report. |
| Active local services | API listeners on 8014 and 8016 and MQTT listeners on 1883. No API listener on 8000 in this snapshot. Listener presence alone does not establish which database every worker uses. Nothing was stopped. |
| Production policy | `app/config.py` requires managed `postgresql+psycopg`, `sslmode=verify-full` and a root CA in production. Moving local SQLite does not satisfy this gate. |

Evidence: ignored `data/final-acceptance-20261114/onedrive-storage-readonly-audit.json` and `readonly-row-fingerprint-check.json`. Earlier test totals in the acceptance report were not rerun for this documentation-only review.

## Findings

### 1. The live database and rollback copies share a cloud-sync root

The original plan applies migrations directly to the OneDrive path. The backup, restore rehearsal, audit databases and local audit credential files also live beneath the same configured sync root. Git exclusion does not configure OneDrive. Consequently the existing backup is a verified content snapshot, but it is not an independent off-device recovery guarantee or proof of appropriate cloud access controls.

SQLite documents that an ordinary background copy during a transaction can be inconsistent. Its backup API provides a consistent snapshot, and a WAL, when present, forms part of persistent database state. These are database-copy rules, not a claim that this healthy database has already been corrupted. [SQLite corruption guidance](https://sqlite.org/howtocorrupt.html#_backup_or_restore_while_a_transaction_is_active), [backup API](https://sqlite.org/backup.html), [WAL state](https://sqlite.org/wal.html#the_wal_file).

**Engineering recommendation:** keep the authoritative writable SQLite database and its journals outside cloud-sync roots. Export only completed, verified and appropriately encrypted backup snapshots for off-device retention. This is an inference from the copy/restore failure modes above; the cited SQLite pages do not specifically certify or ban OneDrive.

Microsoft documents configurable upload exclusions, including limitations for existing/renamed files. An exclusion or paused client is not a database backup protocol. Do not assume changing an extension or stopping OneDrive once protects future runtime writes. [Microsoft OneDrive sync policies](https://learn.microsoft.com/en-us/sharepoint/use-group-policy#exclude-specific-kinds-of-files-from-being-uploaded).

Proposed **local development/defense** runtime target, subject to approval:

`C:\Users\Asus\AppData\Local\AGAPAY\runtime\agapay-dev.sqlite3`

The directory has not been created and no configuration points to it. The source checkout can stay in OneDrive; runtime state should use approved absolute paths. Separately review the rain journal (`rain_gauge_store_path` currently defaults under `data/live_rain`), audit databases, backup staging and private credentials. Do not silently relocate any of them as part of a single-file migration.

### 2. Relocation must prevent two authoritative databases

Changing the API's environment alone is insufficient. The default database URL is relative to the working directory, while API, MQTT and background workers can start with different environments. Record each writer's effective database target and launcher configuration. During an approved cutover, stop target writers, create a SQLite backup into the approved local target, verify it, rehearse migration, then point every approved writer to the same absolute URL.

Retain the source as an archival rollback candidate. Do not keep one process writing the OneDrive original while another writes the relocated database, merge the files, or let a default launcher silently recreate the old location. A read-only filesystem attribute or ACL change would itself require a reviewed action; none was applied here.

### 3. Counts alone are not sufficient preservation evidence

The earlier restore rehearsal compared counts. This review additionally compared logical row fingerprints across all 11 source tables and both existing backup copies; they match. The approved migration rehearsal must also compare preserved pre-existing fields/identifiers and explain intentional transformations. New ledger/security backfill rows must be assessed against the migration's documented behavior rather than insisting every new table is empty.

The previously exercised audit copy contains later test users and SOS actions, so it cannot replace a clean migration-only preservation comparison for the final target.

### 4. Recovery needs a concrete code/configuration pair and a legacy-compatible archive

The plan says to restore compatible earlier code, but that exact runnable legacy version has not been identified and rehearsed. The checkout contains extensive uncommitted redesign work. Pin the approved migration/application bytes with a commit or a sealed source manifest; record dependency locks and nonsecret configuration identity. Do not claim a rollback starts successfully merely because a backup opens in SQLite.

The project's `app/recovery.py` encrypted backup path calls `require_current` on its snapshot. It therefore cannot be assumed to package this unmigrated legacy database directly. Before approval, agree on and rehearse a legacy-compatible encrypted archival procedure and key recovery; after migration, use the reviewed current-schema recovery workflow. No encryption key or archive was created by this review.

Restore to a **new reviewed recovery target** first, prove integrity/content and compatible application startup with delivery disabled, then approve any path switch. Preserve newer records for manual reconciliation. Avoid overwriting the only surviving database as the first rollback step.

### 5. Local defense acceptance and production acceptance need different gates

Local SQLite outside OneDrive is a development/defense option. Production is a separate managed-PostgreSQL, verified-TLS deployment under the existing policy; the SQLite schema upgrade is not a production data-transfer plan. Keep notification/outbox reconciliation, operational SOS activation, sensor calibration and human response acceptance separate from either migration.

## Priorities before defense

| Priority | Work | Evidence to close it |
| --- | --- | --- |
| 1 | Approve the local runtime layout and controlled database cutover | Explicit target, all writer/launcher identities, fresh verified backup, protected independent recovery copy, clean migration rehearsal and runnable rollback. No approval inferred from this report. |
| 2 | Resolve OPPO encrypted offline saving, or explicitly scope the defense to an online demonstration | Reproduce the storage failure without clearing existing keys/data; verify save/restart/network-loss behavior for the same resident, server and device. An online-only scope does not close offline acceptance. |
| 3 | Have authorized admin maintain real shelter counts | Proper authority/grant and area setup; observed occupancy/capacity with timestamp; save/verify in dashboard; resident readback; full, stale and unknown cases. Supply quantities remain staff-only. Keep unknown values when evidence is missing. |
| 4 | Witness the intended manual SOS rehearsal | Received → admin review → assigned officer → recorded call → separate confirmation → resident readback; no-answer, reassignment, conflict and restart cases. Keep test labels and operational dispatch disabled. No real call unless explicitly authorized. |
| 5 | Freeze a reproducible defense build and its truthful claims | Named source/build hashes, normal versus synthetic mode, selected backend, accepted phone identities and a concise limitations sheet. Recheck changed areas after fixes; do not reuse old test totals as fresh evidence. |

The gates/roads and field sensor evidence can be described as unverified in an explicitly scoped academic demonstration. They cannot be represented as operational flood-safe access or calibrated field acceptance.

## Operational acceptance checklist

- [ ] Approved production architecture, managed PostgreSQL/TLS configuration, data transfer, concurrency checks, restore and rollback exercised against the exact release.
- [ ] Runtime databases/journals, keys and private working files have approved locations and access/retention controls; off-device recovery and key retrieval demonstrated.
- [ ] All preserved application records and approved transformations reconciled; every writer targets the intended database; no duplicate authoritative copy remains in use.
- [ ] Authorized current shelter activation/occupancy reaches residents with timestamps; unknown/stale/full restrictions verified end to end. Supplies remain staff-only.
- [ ] OPPO and Infinix offline reader, session isolation, cache expiry and recovery work as specified, or the product scope has been explicitly revised and accepted.
- [ ] Actual SOS operating procedure, duty coverage, fallback contacts, admin/officer authority and witnessed confirmation process accepted; activation reviewed separately from rehearsal.
- [ ] Any promised push/phone delivery, receipt and response claims have separate observed evidence. Provider acceptance alone is insufficient.
- [ ] Entrance access, road-condition limitations and public instructions accepted by the responsible authority; generic directions do not certify flood safety.
- [ ] Field installation, calibration, sensor fault/offline behavior and F16 evidence completed where field operation is claimed.
- [ ] Exact release tests, analysis, builds, visual review, security/deployment checks, monitoring and recovery ownership documented.

This review does not grant production readiness or request permission to commit. Storage layout, migration approval and the remaining acceptance evidence are still open.
