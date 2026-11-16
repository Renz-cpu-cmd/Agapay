# Mobile staged review: November 15, 2026

**Exactly the approved 81-file allowlist is staged for review. No commit has been created.** This supersedes the empty-index status in the earlier [prospective preflight](MOBILE-COMMIT-PREFLIGHT-2026-11-15.md), which remains a historical record. Architecture, migration, push, merge, deployment and dispatch are separate approval boundaries.

## Concrete staged result

| Item | Verified result |
| --- | --- |
| Branch | `codex/mobile-home-redesign` |
| HEAD | `1db9320c2744c4b0ec2e238b08eb752984832201`, unchanged |
| Paths | Exactly the 81 paths in the preflight's durable allowlist; no additional staged path |
| Scope | 44 runtime files, 2 tracked generated localization sources, 34 test/support files, 1 development-only preview tool |
| Diff size | 3,432 insertions and 2,606 deletions across 81 files |
| Full patch | 356,648 bytes, 8,580 lines, preserved in ignored local evidence |
| Patch SHA-256 | `ed3123e3d0606be70c3683f43d19c456b36bc8c3373c8b5d2531cca1fe3a8192` |
| Working source | All 234 November 14 checkpoint entries still match their hashes |
| Indexed content | Every staged object matches its checkpoint working file after Git's normal clean/line-ending filters |
| Whitespace check | `git diff --cached --check` passed |

The index is ready for the owner's concrete diff review. Review it with `git diff --cached --stat` and `git diff --cached`; no command in this document creates a commit.

## Review performed

Reviewed the staged file list, complete content/signature scan and semantic changes across all 81 files, using the original staged patch and separate normalized/token comparisons to distinguish formatting churn from behavior. Review helpers operated on temporary copies only. The patch includes substantial test reformatting; it has not been rewritten or narrowed by changing the accepted checkpoint.

The staged implementation simplifies resident screens and uses the new chart/card widgets without changing source freshness timestamps. Chart review covered elapsed-time spacing, missing/invalid samples, gaps, zero values, Philippine time labels, recent-history limits, semantics and larger text. Shelter review covered the two designated entrance pins, capacity above the map, unknown/stale/full routing restrictions, generic-directions labels, location consent and stale/asynchronous GPS results. A provider walking route remains unverified for flood safety.

Storage changes use the existing namespaces/ciphers, disable Android reset-on-error and bound reader operations at 15 seconds. Debug logging reports type/timing rather than token or record contents. Saved SOS state retains receipt/last-known/dispatch-unconfirmed and drill distinctions. No resident supply inventory, fabricated normal-app capacity or operational dispatch activation is staged.

The generated English Dart localization files were compared with the ARB wording changes. They are tracked source needed by the app, not disposable build artifacts.

## Preview and credential boundaries

`tools/home_redesign_preview.dart` is included because the preview test imports it. Its `main()` rejects execution unless **both** `kDebugMode` and `appFlavor == 'development'` hold. The normal library source does not import that preview or its account fixtures. The normal entry point remains `lib/main.dart`; the preserved normal development APK uses API 8016. A release build selecting the preview entry point would fail its runtime guard rather than start synthetic data. No production entry-point/configuration change is staged.

Scanned the actual indexed bytes for private-key headers, provider/API-token signatures, JWT-like tokens and credential-bearing URLs. The sole signature finding remains `test/shared_freshness_test.dart:127`: an intentionally invalid credential-bearing URL on `api.example.test`, used to verify release-origin rejection. It is a synthetic negative fixture, not a live credential. No unresolved high-confidence signature was found; pattern scanning is not a proof that every possible secret has been excluded.

No credentials, local environment/native private configuration, keystores, APKs, ZIPs, databases, caches, build directories or local audit evidence are staged. Backend/web changes and all audit documentation remain unstaged, including the pre-existing unrelated web `AGENTS.md` and `next-env.d.ts` diffs.

## Validation and remaining boundaries

The indexed source matches the previously tested checkpoint after normal Git filters. No mobile source was edited in this task, so the earlier **360 passing Flutter tests, clean analysis and physical OPPO offline verification** remain prior evidence; they were not rerun or restated as fresh results. No phone package was installed or changed.

Fresh isolated backend checks are documented in the [architecture review](../STATION1-INTEGRATION-ARCHITECTURE-2026-11-15.md): both snapshot contract runs passed, plus 139 focused tests with three recorded warnings. Those checks are separate from mobile rendering and operational acceptance.

The current API-8016 build is not yet a shared bench deployment. The live API-8100 SOS schema lacks `confirm_dispatch`, station settings differ, independent recovery remains unresolved and dispatch remains disabled. A local mobile commit would preserve this frontend checkpoint; it would not resolve those integration or migration gates.

Suggested local commit title, **only after approval**:

```text
feat(mobile): streamline resident views and preserve offline data
```

Suggested description: Simplify resident status, charts, alerts and shelter selection while keeping unknown capacity and unverified road conditions explicit. Preserve encrypted last-known data and saved SOS receipts across slow OPPO storage reads without automatic resets.

Private evidence under `data/integration-architecture-20261115/`: `mobile-staged.patch`, `staged-verification.json` (all indexed object IDs/hashes), `semantic-review.json`, normalized review aids and their logs. These are intentionally unstaged. Keep the staged 81-file result intact for review; no commit, push, merge or deployment was performed.
