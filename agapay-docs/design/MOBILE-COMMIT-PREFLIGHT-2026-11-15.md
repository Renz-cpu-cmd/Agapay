# Mobile commit preflight: November 15, 2026

**Later same-day follow-up:** the exact allowlist below has now been staged and reviewed without a commit. See the [staged result](MOBILE-STAGED-REVIEW-2026-11-15.md). Empty-index references below describe this earlier preflight snapshot.

**Prospective scope only. No files were staged and no commit was created.** This records a mobile-only candidate set for a later deliberate staged-diff review. It does not approve migration, deployment or operational SOS dispatch.

## Baseline and preservation

- Branch: `codex/mobile-home-redesign`.
- Base HEAD: `1db9320c2744c4b0ec2e238b08eb752984832201`.
- All 234 source entries still match `data/mobile-checkpoint-20261114/manifest.json`.
- Preserved normal development APK uses `lib/main.dart` and API `http://127.0.0.1:8016`; it is distinct from the synthetic preview.
- Prior evidence: 360 Flutter tests passed, analysis clean and OPPO offline cold-start verification completed. These suites/device checks were not rerun for this preflight; no mobile source changed here.

## Candidate scope

| Group | Files | Review note |
| --- | ---: | --- |
| Runtime source/assets | 44 | Resident views, charts, navigation, shelter routing and encrypted saved-data behavior |
| Tracked generated localization source | 2 | Keep aligned with the changed ARB source; these are required tracked Dart sources |
| Tests and test support | 34 | Includes the new behavior checks and existing-file formatting churn |
| Development preview tool | 1 | Required by `test/resident_preview_test.dart`; guarded for debug/development and not imported by normal library code |
| Total | 81 | Exact allowlist below |

The candidate excludes backend, web, documentation, private native configuration, credentials, APKs, ZIPs, databases, keystores and cache/build outputs. Existing backend/web work stays separate, including unrelated `agapay-web/AGENTS.md` and `agapay-web/next-env.d.ts` changes. Documentation from this audit is also separate from this prospective mobile-only scope.

Content scanning checked signatures for private keys, literal provider/API tokens, credential-bearing URLs and JWT-like strings. Its one finding, `test/shared_freshness_test.dart:127`, is an intentional invalid credential-bearing URL on `api.example.test` in a negative release-origin validation test. It was reviewed as a synthetic fixture. No unresolved high-confidence signature or forbidden artifact was found in the candidate. Pattern scanning is a preflight aid, not a guarantee that every possible secret has been excluded.

Targeted source review covered map camera/route fitting, chart gaps and timestamp spacing, shelter unknown/full routing guards, offline/last-known and SOS drill labels, shared secure-storage settings and the 15-second read deadline, and preview isolation. This does not replace reading the final staged diff. No storage namespace/key reset, live shelter seeding or operational dispatch activation is proposed by this preflight.

## Review before a future local commit

1. Reconfirm branch, HEAD and each candidate hash against the private JSON manifest. Stop and review any intervening changes.
2. Deliberately stage only reviewed paths from this allowlist, then inspect the actual staged diff and staged file list for secrets, generated artifacts, unrelated changes and unintended formatting. The current index remains empty.
3. Keep test support and the development-only preview dependency when including its test; keep generated localization aligned with the ARB source. Separate formatting-only churn if the reviewer prefers a smaller behavioral diff.
4. Obtain approval for the concrete staged result before creating the local commit. No push, merge or deployment follows automatically.

Suggested title: `feat(mobile): streamline resident views and preserve offline data`

Suggested description: Simplify resident status, charts, alerts and shelter selection while keeping unknown capacity and unverified road conditions explicit. Preserve encrypted last-known data and saved SOS receipts across slow OPPO storage reads without automatic resets.

Private hash manifest: `data/migration-readiness-20261115/proposed-mobile-commit.json`. Plain exact allowlist: `data/migration-readiness-20261115/proposed-mobile-paths.txt`. Both are local evidence, excluded from the proposed commit. The durable list below contains paths only.

## Exact prospective allowlist

```text
agapay-mobile/assets/maps/agapay_google_map.html
agapay-mobile/lib/controllers/product_preferences_controller.dart
agapay-mobile/lib/controllers/theme_controller.dart
agapay-mobile/lib/l10n/app_en.arb
agapay-mobile/lib/l10n/generated/app_localizations.dart
agapay-mobile/lib/l10n/generated/app_localizations_en.dart
agapay-mobile/lib/navigation/main_navigation_shell.dart
agapay-mobile/lib/screens/alerts/alert_details_screen.dart
agapay-mobile/lib/screens/alerts/alerts_screen.dart
agapay-mobile/lib/screens/alerts/community_alert_detail_screen.dart
agapay-mobile/lib/screens/alerts/community_alert_widgets.dart
agapay-mobile/lib/screens/alerts/delivery_evidence_screen.dart
agapay-mobile/lib/screens/auth/recovery_screen.dart
agapay-mobile/lib/screens/exercises/exercise_screen.dart
agapay-mobile/lib/screens/exercises/exercise_test_alert_screen.dart
agapay-mobile/lib/screens/forecast_record_screen.dart
agapay-mobile/lib/screens/home/home_screen.dart
agapay-mobile/lib/screens/map/map_screen.dart
agapay-mobile/lib/screens/map/shelter_explorer.dart
agapay-mobile/lib/screens/profile/account_security_screen.dart
agapay-mobile/lib/screens/profile/edit_profile_screen.dart
agapay-mobile/lib/screens/profile/privacy_screen.dart
agapay-mobile/lib/screens/profile/profile_screen.dart
agapay-mobile/lib/screens/sos/sos_screen.dart
agapay-mobile/lib/services/auth_api.dart
agapay-mobile/lib/services/firebase_push.dart
agapay-mobile/lib/services/notification_receipts.dart
agapay-mobile/lib/services/reader_cache.dart
agapay-mobile/lib/services/sos_drafts.dart
agapay-mobile/lib/widgets/common/alert_subscriptions.dart
agapay-mobile/lib/widgets/common/exercise_test_opt_in.dart
agapay-mobile/lib/widgets/common/hybrid_trend_panels.dart
agapay-mobile/lib/widgets/common/official_notices.dart
agapay-mobile/lib/widgets/common/offline_reader_banner.dart
agapay-mobile/lib/widgets/common/product_capability_settings.dart
agapay-mobile/lib/widgets/common/resident_decisions.dart
agapay-mobile/lib/widgets/common/resource_instructions.dart
agapay-mobile/lib/widgets/common/sos_outbox.dart
agapay-mobile/lib/widgets/common/sos_receipt.dart
agapay-mobile/lib/widgets/common/sos_response_activity.dart
agapay-mobile/lib/widgets/common/station_tracking_panel.dart
agapay-mobile/lib/widgets/common/water_depth_dial.dart
agapay-mobile/test/alert_governance_test.dart
agapay-mobile/test/community_alert_test.dart
agapay-mobile/test/community_verification_test.dart
agapay-mobile/test/coordinate_integrity_test.dart
agapay-mobile/test/exercise_opt_in_test.dart
agapay-mobile/test/expansion_state_identity_test.dart
agapay-mobile/test/forecast_test.dart
agapay-mobile/test/hybrid_projection_test.dart
agapay-mobile/test/interval_configuration_test.dart
agapay-mobile/test/location_precision_test.dart
agapay-mobile/test/map_live_updates_test.cjs
agapay-mobile/test/map_theme_test.cjs
agapay-mobile/test/map_verification_test.dart
agapay-mobile/test/mobile_presentation_test.dart
agapay-mobile/test/monitoring_contract_test.dart
agapay-mobile/test/navigation_test.dart
agapay-mobile/test/notification_receipts_test.dart
agapay-mobile/test/operational_home_test.dart
agapay-mobile/test/product_preferences_test.dart
agapay-mobile/test/rain_presentation_test.dart
agapay-mobile/test/resident_decisions_test.dart
agapay-mobile/test/resident_sos_map_test.dart
agapay-mobile/test/response_resources_test.dart
agapay-mobile/test/rise_rate_presentation_test.dart
agapay-mobile/test/shared_freshness_test.dart
agapay-mobile/test/station_tracking_test.dart
agapay-mobile/test/support/accounts.dart
agapay-mobile/test/theme_test.dart
agapay-mobile/test/ui_consistency_test.dart
agapay-mobile/lib/models/shelter_destination.dart
agapay-mobile/lib/services/device_secure_storage.dart
agapay-mobile/lib/widgets/common/monitoring_cards.dart
agapay-mobile/lib/widgets/common/resident_trend_chart.dart
agapay-mobile/test/home_redesign_test.dart
agapay-mobile/test/resident_preview_test.dart
agapay-mobile/test/resident_trend_chart_test.dart
agapay-mobile/test/secure_reader_storage_test.dart
agapay-mobile/test/shelter_routing_test.dart
agapay-mobile/tools/home_redesign_preview.dart
```
