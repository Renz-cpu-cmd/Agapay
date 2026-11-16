# Resident mobile stability checkpoint

November 14, 2026, Philippine time. The owner accepted closure of the observed OPPO offline-saving bug in its tested scope and requested stability before further acceptance work. **No mobile code or UI was changed while recording this checkpoint.**

## Preserved checkpoint

Local, ignored directory: `data/mobile-checkpoint-20261114/`.

| Artifact | Identity |
| --- | --- |
| Source archive | `mobile-source.zip`: 234 tracked/untracked mobile project files, including the redesign, storage repair, tests and preview source |
| Source archive SHA-256 | `c41134267d7f599bccd114f5505fe7e11393f2650edaa7b730ad89c59d5f92eb` |
| Normal development APK | `resident-development-debug.apk`, built from `lib/main.dart`, development/debug, API origin `http://127.0.0.1:8016` |
| APK SHA-256 | `acbf748fee46fb6766a19458b106275d75115c2ac435b3bcb78a8b0c4b92f147` |
| Source/artifact manifest | `manifest.json`, per-file hashes and verification scope |
| Manifest SHA-256 | `51c1ab73e8ce313d1c9782ee0fe213257f2261859b21038b9a278b5dfcd1c1d4` |
| Git base | `1db9320c2744c4b0ec2e238b08eb752984832201`, branch `codex/mobile-home-redesign` |
| Working changes | Captured in `mobile-working-tree.patch`; final source bytes, including untracked implementation files, are in the archive |

The checkpoint is an **uncommitted local artifact**, not a Git commit, clean release, deployment or independent disaster-recovery backup. It remains inside the OneDrive workspace. Private/local configuration and the assets/config directory are excluded; rebuilding requires the reviewed local configuration. The synthetic preview entry point is included as preview source but is not the normal APK entry point.

All source files were rehashed after capture and remained unchanged during snapshot creation. The archive and copied APK were checked against their manifest. Do not extract over the active checkout or apply the review patch without first preserving and comparing any newer work.

## Verification retained

The checkpoint copies the preceding storage repair's logs and final verification record:

- **360 Flutter tests passed**, analysis clean, normal APK build successful.
- OPPO process cold restart with the configured API disconnected restored saved Home data and the SOS receipt; saved response status remained **Last known**.
- Explicit Reconnect succeeded. The test API mapping was restored.
- All 11 pre-existing default secure-store keys and both wrapped-key files were preserved.
- Original database and accepted production APK hashes were unchanged; no new SOS was submitted.

These are the prior observed results documented in the [OPPO repair report](OPPO-OFFLINE-STORAGE-2026-11-14.md), not newly rerun tests. No tests were repeated for this source/archive documentation task.

## Two precautions retained for acceptance

**Slow loading:** source inspection confirms an animated Flutter splash while session restoration runs, plus sign-in and reconnect busy states. However, `main.dart` awaits theme restoration before `runApp`, so the animated Flutter splash does not cover that earlier interval. The visibility of a prolonged first-frame wait remains a targeted acceptance check; it has not been certified by the storage repair. No startup UI edit was made here.

**Unrecoverable storage failure:** reset-on-error is disabled, and the app has controlled sign-in/cache error paths. Automated device-key-failure coverage verifies non-destructive propagation. A witnessed end-user recovery procedure for genuinely unrecoverable device keys remains separate acceptance evidence. Do not clear keys, delete app data, switch to plaintext or claim old data is recoverable without that evidence.

These checks do not reopen the demonstrated three-second reader timeout as an unresolved bug. A reproducible new problem should be scoped and verified separately against this checkpoint before making further mobile changes.

## Remaining work, in order

1. **Storage and migration readiness:** approved runtime/recovery paths outside sync, writer identities, independent protected backup, clean migration rehearsal and runnable rollback. Migration remains unapproved. See the [risk review](../FINAL-ACCEPTANCE-RISK-REVIEW-2026-11-14.md) and [migration plan](../ORIGINAL-DATABASE-MIGRATION-PLAN-2026-11-14.md).
2. **Real staff-managed shelter availability:** authorized dashboard entry and verification of current occupancy/capacity; resident API readback; full/stale/unknown cases. Supplies remain staff-only and unobserved counts remain unknown.
3. **Witnessed SOS procedure:** human call and separate officer confirmation, resident readback, no-answer/reassignment and conflict cases. Operational emergency dispatch remains disabled.
4. **Integrated defense rehearsal:** exact source/APK/backend identities, both phone workflows, normal versus synthetic data labels, loading/recovery checks, restart/reconnect and a concise limitations sheet. Production PostgreSQL, real dispatch and field acceptance remain separate milestones.

No source relocation, database migration, phone installation, commit, merge, deployment or operational dispatch activation occurred while recording this checkpoint. The accepted production app and original database were not modified.
