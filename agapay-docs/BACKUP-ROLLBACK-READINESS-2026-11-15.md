# Backup and rollback readiness: November 15, 2026

**API startup follow-up:** after explicit authorization, the isolated [Station 1 API passed startup verification](STATION1-REHEARSAL-API-RESULTS-2026-11-15.md). Its copied-data release did not activate delivery or alter any live database. Client reconnection and original migration remain unapproved.

**Owner confirmation follow-up:** after the offline-copy/hash-verification/safe-storage checklist, the owner replied "yeah all good". Offline custody is now recorded as owner-confirmed, not independently inspected. The [isolated API start review](STATION1-REHEARSAL-START-REVIEW-2026-11-15.md) is prepared; starting that service and reconnecting clients still require authorization. Earlier pending-custody wording below is historical.

**An encrypted off-device backup is now stored in the owner's private Google Drive, downloaded again, authenticated and restored successfully on disposable targets.** Current-source recovery and historical legacy-source startup passed. The owner still needs to copy the separate recovery kit to offline storage and confirm custody before a shared rehearsal environment is created.

The mobile design remains frozen at local commit `7edac17e38fd665a1c379d249d6152c4060cde6a`. No further commit, push, merge, original migration, live restore, service retargeting or dispatch activation occurred.

## Independent encrypted copy

- Destination: [AGAPAY Recovery](https://drive.google.com/drive/folders/11yggDd7fPfvJ2zhNMPGX5z0NuCVMbiB4), created in the connected owner's My Drive.
- Backup: [AGAPAY preservation archive](https://drive.google.com/file/d/1V8mYGrr93Y2C-aWTRI0zsYtc50ez-08H/view?usp=drivesdk).
- Filename: `AGAPAY-preservation-20261115.tar.gz.aesgcm`.
- Size: **62,929,989 bytes**.
- SHA-256 of the uploaded original and actual Drive download: `f64cd6a5c5116257ba4a580780100c5727a109c56fdb9cc3a58b862648bc3cb9`.
- Folder and file metadata report `shared=false`; folder permission metadata contains only the owner. No sharing permission was granted. Folder readback lists only this encrypted archive.

The archive uses the project's existing AES-256-GCM encryption implementation. Its randomly generated 32-byte key was never printed, placed in the archive or uploaded to Drive. The archive was fetched through the Drive connector, materialized locally, compared byte-for-byte by SHA-256 and authenticated before extraction. No signed download URL was retained in the report.

The sealed preservation bundle contains a standard encrypted bench `.agapaybak`, an unmigrated original SQLite snapshot, current and historical backend source capsules, dependency inventories, capture/hash manifests and recovery notes. Database and source contents remain inside the encrypted payload. The standard bench backup includes its separate rain journal and remains subject to the native recovery tool's quarantine controls.

Sources were opened read-only and captured using SQLite Backup API. The live bench application database and rain journal were captured consecutively, **not as an atomic cross-file checkpoint**. Each SQLite snapshot passed integrity and foreign-key checks. Live writers were not stopped; the native packaging tool's `writers_stopped=True` assertion applied only to the frozen snapshot inputs. A future ingestion handover or live cutover still needs its own reviewed writer/maintenance procedure.

## Separate offline recovery kit: owner action remains

The owner selected an offline key copy. Local staging is outside OneDrive:

```text
C:\Users\Asus\AppData\Local\AGAPAY\recovery-private\20261115-f8d29342
```

It contains:

- `AGAPAY-recovery-20261115.key` — the recovery key; do not upload or paste it in chat.
- `restore_bundle.py` — code-only outer-bundle authentication/extraction helper.
- `OFFLINE-RECOVERY-INSTRUCTIONS.txt` — cloud reference, archive/helper hashes and usage notes.

NTFS readback shows inherited full control only for the current Windows user and SYSTEM, from an explicitly protected parent directory. The helper hash is `5e45e9d11b927afb792b1b27889886abe6d6ef777c38078e05d1818345a07503`. Its offline receipt should be used to verify the helper before running it.

Only the internal C: volume on disk 0 was available during storage inventory. This protected local folder is **not yet proof of independent offline key custody**. Copy the kit to independently kept offline storage, or preserve the key securely on paper with a separate retained helper copy, then confirm completion. Do not place the kit in Drive or OneDrive. Without that independent key copy, loss of the laptop could leave the cloud archive unusable.

Automatic approval review rejected an attempted upload of the plaintext restore helper: it was outside the explicitly authorized encrypted-backup payload and would disclose private project code unnecessarily. No workaround upload was attempted. The helper remains local with the offline materials; folder readback confirms the encrypted archive is the only uploaded file.

## Recovery checks from the actual cloud download

| Check | Fresh result |
| --- | --- |
| Drive upload/download | Equal size and SHA-256 |
| Outer archive authentication | Passed; seven payload members matched the manifest |
| Wrong key | Rejected with no restore destination created |
| Modified ciphertext | Rejected with no restore destination created |
| Existing destination | Refused; no overwrite |
| Native bench restore | `verified_and_quarantined`; all **79 catalog tables** fingerprint-verified before intentional quarantine changes |
| Restored sessions | Revoked by the recovery tool; not reused |
| Quarantine startup gate | Correctly blocked the API before test-only release |
| Pinned current application | Started in-process only after a simulated release on the disposable copy; `/health`, `/live` and `/ready` returned 200 |
| Resident account/API reads | Synthetic copied-environment account registration/login and station/monitoring/shelter/own-SOS reads passed; staff alert access returned 403 |
| Delivery after simulated data release | Still `RECOVERING`, `open=false`; no activation command or external dispatch |
| Bench geometry | Preserved **65 cm**, thresholds **15/25/35 cm** |
| Rain journal | All columns/values matched across all **10 tables** |
| Original legacy archive | All columns/values matched the source across all **11 tables** |
| Historical legacy application | Startup and five HTTP reads passed with all original table fingerprints unchanged after temporary test-session cleanup |

All HTTP checks used in-process test clients, not a new listening API or a shared rehearsal deployment. The simulated copied-environment administrator and privacy release were test-only; they are not real operator attestations and do not release any live database. No phone build was installed or reconfigured.

## Runnable legacy recovery artifact identified

Historical revision **`d2eb26c5b596ae1856c48e959203ece4de68a397`**, immediately before the migration-framework introduction, matches the legacy database's model shape. A capsule of that revision was included in the encrypted archive. Code extracted from the actual Drive download successfully served `/health`, `/api/auth/me`, `/api/stations`, `/api/monitoring/stations` and `/api/sos` against a new legacy copy. A temporary session was created only on that copy and removed afterward; all original rows remained identical.

This closes the earlier absence of any demonstrated legacy-compatible startup artifact **for controlled local recovery reads**. It does not approve exposing the historical backend, which predates later security and workflow changes. The current backend still rejects the original legacy schema, and no migration of the original is approved.

The current source capsule includes 195 Python/catalog/requirements files, including all ten migration JSON catalogs, plus the installed dependency inventory. Its exact working bytes, including existing uncommitted backend changes, are hash-pinned in `source-manifest-complete.json`; this is not a claim that those changes were committed. The first capsule omitted the JSON catalogs; the check failed before archive creation, and the completed capsule was used for the uploaded backup and successful restore.

Both historical and current startups reused the installed backend virtual environment. A clean-machine dependency installation, model binary recovery, broker/deployment secrets and field calibration were not verified. Models and deployment secrets are explicitly excluded from the preservation bundle. Keep forecasting, ingestion and external transports disabled during recovery until their own dependencies and approval gates pass.

## Focused tests

Ran `test_privacy_recovery.py` and `test_delivery_recovery.py` against the pinned source in an isolated copied test directory and dedicated disposable database: **38 passed in 97.52 seconds, two dependency deprecation warnings**. This covers encrypted authentication failures, refusal to overwrite, quarantine and delivery-replay fencing. The earlier fake-MQTT-thread warning from the separate integration suite was not fixed or declared resolved by this run.

No mobile source changed and no Flutter/UI suite was rerun. The prior 360 passing Flutter tests remain historical checkpoint evidence.

## Next boundary

1. Owner confirms the independent offline key/helper copy is secured.
2. Review the approved rehearsal source, target paths and launcher using the [Station 1 architecture proposal](STATION1-INTEGRATION-ARCHITECTURE-2026-11-15.md). Keep the benchmark configuration's prototype meaning explicit.
3. Only then prepare a separately authorized shared rehearsal service; do not retarget the existing bench/dashboard or reinstall the development app implicitly.
4. Original migration, operational data release, delivery activation and deployment remain separate approval decisions. New staff-entered shelter records and witnessed practice SOS are still pending.

Final preservation checks confirmed the original database SHA-256 remains `b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`, all 234 mobile checkpoint entries and all 195 frozen backend source files are unchanged, HEAD remains `7edac17`, and the index is empty. All seven previously inventoried API/web/broker processes remain running. No shared rehearsal listener was created by this task.

Private local evidence is under `data/backup-rollback-20261115/`: `backup-preparation.json`, `drive-roundtrip.json`, `source-manifest-complete.json`, `current-cloud-rollback-result.json`, `legacy-cloud-rollback-result.json`, `recovery-integrity-checks.json`, `recovery-tests-result.json`, `final-preservation.json`, `runtime-preservation.json` and logs. Raw copies and keys must remain outside Git. The key file itself is outside the repository and was never logged.
