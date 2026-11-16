# Station 1 live defense handover: approval review

November 15, 2026, Asia/Manila. **Historical approval review: the owner subsequently approved this operation and the live handover passed.** See [current handover results](STATION1-LIVE-HANDOVER-RESULTS-2026-11-15.md). The review-time PIDs and pending-approval language below are retained as historical context, not current runtime instructions.

## Concrete operation

Move the single MQTT ingestion role from the bench API on **8100** to the prepared defense API on **8126**. The defense staff web on **3036** and the separately installed resident `AGAPAY Defense` package both use 8126. Existing 8116/3026 remain a preserved historical rehearsal. Dedicated new ports avoid changing those checkpoints or requiring another APK rebuild merely to select a final API.

The active bench owner at review is **PID 18180**, launcher/parent **17000**, with database `C:\Users\Asus\AGAPAY-Bench\bench-20261113\backend\bench.sqlite3`. These are snapshots, not permission to stop reused PIDs: verify executable, creation time, command, working directory and effective database immediately before the operation. Leave the broker **31512** and system broker **3516** untouched.

1. Recheck the defense source hashes, successful tests, broker listener, station configuration and current process identities. Stop on any mismatch.
2. Save the prepared defense database/rain files, credentials, settings and source manifests into a new protected checkpoint. Preserve existing copies and all development receipts. Do not overwrite the accepted apps or original databases.
3. Stop only the verified bench API owner and its matching launcher. Verify no other source-database writer or MQTT ingestion owner remains. Then capture the application database and separate rain journal while ingestion is quiescent. Verify integrity, foreign keys, configuration, telemetry ordering and rain counters before proceeding. Earlier consecutive captures do not satisfy this final gate.
4. Stop only the new defense API. Restore the final capture into a new runtime directory through native recovery; retain the old defense runtime as a separately named checkpoint. Recreate the same private defense accounts as needed. Release copied data only; keep the delivery generation **RECOVERING**.
5. Apply the already validated private pending settings: development environment; loopback broker **127.0.0.1:1884**; the existing station-ingestion broker account/client identity; rain ingestion enabled at **0.7 mm/tip**; forecast downlink disabled; mail, push, exercise real delivery and operational dispatch disabled. Keep operational review required and the Station 1 configuration **prototype**.
6. Record the actual owner approval reference and verified quiescent capture in the owner-protected release record. The launcher refuses live mode without this record, refuses startup while 8100 is listening, and shuts down only the replacement if 8100 reappears.
7. Start one API worker/embedded MQTT owner on **8126**. Verify actual subscription, increasing unique sequence numbers, current device timestamps, rain journal/ACK behavior and fresh shared readback. Do not replay historical rows as live observations.
8. Reauthenticate the defense clients against the refreshed copy; invalidate stale test sessions. Verify the same current readings on web and phone, including offline/stale handling, before the witnessed physical alert sequence.

The existing dashboard service on **3100** remains running but its old API 8100 will be unavailable during defense ownership. Use **3036** and `AGAPAY Defense` for the integrated rehearsal. This temporary bench interruption is the consequential action requiring approval. No original schema migration, notification eligibility change, public deployment or real external contact is included.

## Prepared recovery

- Git revision `7edac17e38fd665a1c379d249d6152c4060cde6a` supplies an immutable **183-file** backend rollback capsule in the protected defense root.
- That capsule started successfully against a disposable bench copy; its **complete OpenAPI document exactly matches** the active 8100 service. This establishes copied-database startup/interface compatibility, not a byte-for-byte reconstruction of modules already loaded in memory.
- Original bench environment values needed for rollback are privately retained, including its existing database/rain/broker configuration. They are not printed or included in Git.
- If acceptance fails after handover, first stop the replacement owner and preserve its new database/rain records. Only then restart the bench using the pinned rollback source and original paths. Never run both owners. Retain any records collected during the failed interval for explicit reconciliation; do not silently merge histories or discard them.
- The verified encrypted Drive backup and separately kept offline recovery kit remain unchanged. New quiescent checkpoints supplement them.

## Evidence and outstanding items

`data/defense-integration-20261115/handover-review.json` records the non-secret operation identity and pending-settings validation. Private pending settings and rollback environment remain under `C:\Users\Asus\AGAPAY-Defense\station1-20261115\private`.

The OPPO app is installed but its GUI inspection requires the owner to unlock it. The Infinix is not connected. No physical alert sequence or officer call has been witnessed in this execution. Official shelter authority/counts and participating-person SOS duty details remain missing; those cannot be manufactured by the cutover.

Forecast qualification is a separate evidence gate. A real-data bench candidate was fit, but the captured data supplied **53 training origins and zero complete calibration/held-out origins**. No resident forecast is approved or published. Enabling telemetry does not waive that restriction.
