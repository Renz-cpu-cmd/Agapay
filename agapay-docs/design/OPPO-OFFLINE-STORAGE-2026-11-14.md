# OPPO encrypted offline storage repair

November 14, 2026, Philippine time. **The observed offline-saving failure is resolved for the tested OPPO development build and API-disconnection scenario.** This does not approve database migration, production deployment or operational SOS dispatch.

## Diagnosis

The resident UI reported that encrypted offline saving was unavailable. Its previous catch-all error handling did not distinguish storage failures from application timeouts.

Added debug-only diagnostics containing only operation name, exception type and elapsed milliseconds. The existing three-second native-storage deadline produced **TimeoutException**, observed at approximately **3,998 ms** during an OPPO cold start. No cryptographic exception was observed in that reproduction. After allowing a longer bounded wait, an encrypted read completed in approximately **10,898 ms**, with subsequent writes completing in approximately **1,555 ms**. The generic failure banner then cleared.

This demonstrates an application deadline that was too short for the observed platform-channel operation. Startup contention/native initialization may contribute to the delay; this review did not isolate a defective hardware Keystore or establish a hardware-attestation result. API responses were small: approximately 288 bytes for identity, 4,638 for monitoring, 658 for SOS and 156 for shelter resources, below the reader entry budget.

The pinned `flutter_secure_storage` version is **10.3.1**. Its Android default enables `resetOnError`, which can erase stored data on certain errors. The package documents that default and its override. [Maintainer changelog](https://pub.dev/packages/flutter_secure_storage/changelog). No dependency or cipher upgrade was performed.

## Changes

- Added a shared device secure-storage configuration with **resetOnError=false**, retaining the existing default namespace and algorithms. Session, draft, preferences and push-local stores use it. Notification receipts keep their existing separate namespace and also disable automatic resets.
- Reader storage now waits at most **15 seconds** per native read/write/delete, rather than three seconds. It still fails within a bounded interval when native storage is unresponsive.
- Added sanitized debug diagnostics for slow successful operations and failures. Logs do not include keys, tokens, profiles, cached contents or exception messages.
- Added four platform-channel regression tests: delayed read, delayed write, non-destructive key failure, and bounded unresponsive storage.

No storage reset, app-data clear, uninstall, cipher downgrade or key replacement was used to make the test pass. Existing cache budgets, server/account isolation, token binding, expiry, 401/403 behavior, stale-data labels, explicit reconnect and SOS no-auto-replay rules remain in place.

Runtime files: `lib/services/device_secure_storage.dart`, `reader_cache.dart`, `auth_api.dart`, `sos_drafts.dart`, `notification_receipts.dart`, `firebase_push.dart`, and the theme/product preference controllers. New test: `test/secure_reader_storage_test.dart`.

## Physical verification

Device: **OPPO CPH2269, Android 11**, serial `CAAYMZMJSSB6PR4S`, normal development app `com.agapay.agapay_mobile.development`. The accepted production package was not replaced.

1. Backed up the installed development APK and captured encrypted preference files before diagnostic changes. No decrypted contents were exported.
2. Reproduced the three-second timeout in a diagnostic build.
3. Installed the bounded-wait fix and restored the same resident session against the existing isolated real API on port **8016**. The offline-saving warning disappeared; Home and the existing test SOS receipt loaded normally.
4. Removed only this app's USB reverse mapping for port 8016, making its configured API unreachable. Force-stopped and cold-started the app.
5. The app restored **Offline · saved view** and the saved Home data. Missing sensor readings remained unknown.
6. The previously saved SOS receipt remained readable with the same reference and received time, with **Last known: ACKNOWLEDGED** and **dispatch unconfirmed** visible. No new SOS was sent.
7. Shelter cards remained **Unconfirmed —/—**. Saved/unknown information did not become a current available-shelter claim.
8. Restored the API link in a `finally` block. Tapped **Reconnect** and verified offline mode and the storage-failure warning cleared.

Scope: this was a real API transport loss, not a mock HTTP client, but the phone's other networking was left unchanged. It does **not** establish offline Google map tiles, offline route calculation, full-airplane-mode behavior or physical reboot coverage. The tested restart was a process cold restart. Other reader safeguards have automated coverage.

Android UI Automator occasionally returned no root or an older hierarchy during startup/navigation. Intermediate capture scripts failed on that condition; the final script waited for a fresh expected screen and used its observed bounds. Final screenshots were visually inspected. These harness failures were not treated as successful assertions or evidence of a missing saved receipt.

## Preservation evidence

| Check | Result |
| --- | --- |
| Default secure-store keys | All **11 pre-existing keys** remain present; 11 before and 11 after. |
| Wrapped encryption-key files | Both existing wrapped-key files have unchanged SHA-256 hashes. |
| Ciphertext inspection | Known audit email, SOS reference and station-name markers are absent from raw stored preference values. Together with the unchanged encrypted-storage configuration, this supports encrypted persistence; it is not a cryptographic audit. |
| Original database | SHA-256 unchanged: `b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438`. |
| Audit SOS rows | Still **8**; no new request was created. |
| Accepted production APK | SHA-256 unchanged from the prior accepted-package snapshot. |
| Database/OneDrive settings | No relocation, migration or sync-setting change. |

## Verification results

- Complete Flutter suite: **360 passed**, 3 min 24 sec (`tests-final.log`).
- Flutter analysis: **No issues found**, 11.4 sec (`analyze-final.log`).
- Four new storage regression cases passed, including delayed native operations and failure preservation. Full-suite results supersede initial test-harness expectation failures.
- Normal development APK build succeeded. Final installed artifact/hash and post-build smoke results are recorded in `final-verification.json`.
- Web and backend suites were not rerun for this mobile-storage-only change. Their earlier results remain historical evidence.

Evidence is under ignored `data/offline-oppo-20261114/`: `diagnostic-failure.log`, `fixed-startup.log`, `api-response-sizes.json`, `physical-offline-check.json`, `reconnection-check.json`, `preservation-check.json`, test/analysis/build logs, APKs and screenshots. The encrypted preference archive and app-private working evidence must remain outside Git and must not be shared casually. Existing OneDrive storage/access concerns remain open; this task did not relocate those files.

Review images: [online repaired Home](../../data/offline-oppo-20261114/04-fixed-home.png), [offline cold-start Home](../../data/offline-oppo-20261114/06-offline-cold-home.png), [saved offline SOS receipt](../../data/offline-oppo-20261114/07-offline-sos.png), [unconfirmed offline shelters](../../data/offline-oppo-20261114/08-offline-shelters.png), [reconnected view](../../data/offline-oppo-20261114/09-reconnected.png).

## Acceptance decision

Close the specific observed **OPPO encrypted offline-saving timeout** blocker for the tested development-build scenario. Broader device-loss/reboot, production-release and full-network-loss acceptance remain separate coverage. The remaining priorities are approved storage/migration readiness, official staff-entered shelter records, witnessed human SOS procedure and the existing production/field gates.

No commit, merge, deployment, database migration or operational dispatch activation was performed.
