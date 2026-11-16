# AGAPAY Home redesign: Phase 1 review

This records the initial Home pass. The owner's later instructions expand the work to all resident pages and remove technical sections entirely. See [resident output refinement](RESIDENT-OUTPUT-REFINEMENT-2026-11-14.md) for the current implementation and verification.

November 14, 2026. Branch: `codex/mobile-home-redesign`. Status: implemented and available for visual review on the connected Infinix. No commit, push or merge performed.

## What changed

Home now emphasizes the observed status and a larger depth readout, followed by freshness, supporting rainfall/station metrics, and three visible monitoring panels. The depth circle and vertical gauge remain together. Supporting cards have consistent spacing, typography, borders and light/dark surfaces; long station IDs use a smaller value style rather than awkward wrapping at ordinary phone widths.

The reference informed hierarchy and grouping. AGAPAY keeps its own branding, fonts, icons and content. No reference APK code or assets were imported. See the [APK resource audit](REFERENCE-APK-AUDIT-2026-11-14.md) and [screen inspection](MOBILE-REFERENCE-REVIEW-2026-11-14.md).

### Product source changes

| File | Change |
| --- | --- |
| [`home_screen.dart`](../../agapay-mobile/lib/screens/home/home_screen.dart) | Composes the new cards using existing monitoring/controller values and status wording. Rainfall and station cards stack at narrow widths or larger text. Bell target increased to 48 logical pixels. Existing actions, official notices and secondary controls retained. |
| [`monitoring_cards.dart`](../../agapay-mobile/lib/widgets/common/monitoring_cards.dart) | Adds PrimaryMeasurementCard, StationStatusCard, MetricCard, SectionHeader, ChartCard, FreshnessIndicator and AlertSeverityBadge. These render caller-provided values and do not fetch or derive measurements. |
| [`water_depth_dial.dart`](../../agapay-mobile/lib/widgets/common/water_depth_dial.dart) | Adds an optional prominent numeral treatment used by Home. Default treatment remains available to other callers. |
| [`hybrid_trend_panels.dart`](../../agapay-mobile/lib/widgets/common/hybrid_trend_panels.dart) | Adds an opt-in Home surface/header treatment for depth, forecast and rainfall panels. Existing chart calculations, data eligibility, time positioning, gaps, publication rules and non-Home defaults remain intact. |

### Verification and preview additions

| File | Purpose |
| --- | --- |
| [`home_redesign_test.dart`](../../agapay-mobile/test/home_redesign_test.dart) | Eight layout cases: widths 360/412 dp, light/dark, text scale 1/2. Checks rendered layout, retained depth/gauge, status, and presence of all three chart cards; optionally captures screenshots. |
| [`home_redesign_preview.dart`](../../agapay-mobile/tools/home_redesign_preview.dart) | Development-debug-only entry point using existing synthetic HTTP fixtures and the real Home/navigation widgets. The Home shell displays a synthetic-data/no-live-API disclosure and a theme switch. This is a review harness, not the normal application entry point or a release build. |

Controllers, services, data models, backend, firmware, databases, production station configuration and delivery controls were not changed. The existing five navigation destinations and SOS access remain. Existing unrelated edits in `agapay-web/AGENTS.md` and `agapay-web/next-env.d.ts` were left untouched.

## Observed verification

| Check | Result |
| --- | --- |
| Final `flutter analyze --no-pub` | No issues found. |
| New Home layout tests | All 8 passed. |
| Complete suite, default concurrency | 332 passed, 1 failed: `station_tracking_test.dart`, “an ended session stops reporting; a stale fix only skips”. |
| Station tracking in isolation | All 8 passed; tracking source/test code unchanged. |
| Complete suite, `--concurrency=1` | All 333 passed. |
| Normal development APK | Built successfully from the normal entry point; saved separately and not installed. |
| Synthetic preview APK | Built successfully; installed as a new `com.agapay.agapay_mobile.development` package on the Infinix. |
| Native Home review | Dark/light display, scroll, alert details, Android Back, timestamp expansion, history, evacuation-map navigation, notification-history navigation and area-selector opening observed. |
| OPPO | Not USB-connected during implementation; 360 dp covered by widget tests, not a new physical OPPO run. |
| Live backend/device telemetry/notification receipt | Not exercised in this synthetic preview. |

The first parallel-suite failure is retained rather than replaced by the later passing result. The failing test waits 30 ms while the controller's next periodic tick is also scheduled at 30 ms; this is consistent with a scheduling-sensitive expectation. Isolation and the serial rerun passed. This does not establish that the default-concurrency failure is permanently resolved.

The first run of the new layout tests assumed the fixture contained an observation tier. It did not; the fixture was corrected to explicitly supply WARNING rather than weakening the application's unknown-tier behavior.

All local test/build evidence is in [`data/reference-app-20261114-phase1/`](../../data/reference-app-20261114-phase1/), including:

- `flutter-analyze.log`
- `home-layout-tests.log` and `home-layout-tests-final.log`
- `mobile-regression.log`, `station-tracking-isolation.log`, `mobile-regression-serial.log`
- `development-build.log` and `synthetic-preview-build.log`
- `widget-previews/`: eight final widget screenshots
- `device-03` through `device-16`: observed device screens and selected hierarchy dumps

The first device capture was taken before the first rendered frame and is black. Later captures confirm successful rendering; do not use `device-01` as the completed Home screenshot. Capture 02 includes a floating phone overlay; cleaner review images follow.

## Screenshots for review

These are **synthetic UI-preview data**, not current flood conditions or evidence of working hardware/API/push delivery.

- [Dark Home on Infinix](../../data/reference-app-20261114-phase1/device-03-dark-home.png)
- [Light Home on Infinix](../../data/reference-app-20261114-phase1/device-04-light-home.png)
- [Supporting cards in light mode](../../data/reference-app-20261114-phase1/device-06-light-metrics.png)
- [Depth chart in dark mode](../../data/reference-app-20261114-phase1/device-07-dark-charts.png)
- [Expanded timestamped data](../../data/reference-app-20261114-phase1/device-08-timestamped-data.png)
- [Forecast/rainfall sections](../../data/reference-app-20261114-phase1/device-09-forecast-rainfall.png)
- [Rainfall panel and secondary actions](../../data/reference-app-20261114-phase1/device-10-lower-home.png)
- [360 dp dark widget render](../../data/reference-app-20261114-phase1/widget-previews/360-dark-home.png)
- [360 dp light widget render](../../data/reference-app-20261114-phase1/widget-previews/360-light-home.png)

The Infinix preview uses the existing fixtures. It therefore shows a single depth history point, unavailable published forecast, and fixture-specific rainfall coverage. No additional values were fabricated to make the charts appear populated. A visually populated chart/real-feed acceptance check remains separate.

## Build and phone preservation

No AGAPAY package was installed on the Infinix before this work. Installation used ADB without replacement mode, after checking the development package did not exist. Its label is **AGAPAY Development**, version `0.1.0-dev`. No accepted installed build was overwritten. The OPPO was not targeted for installation.

The previous local development APK was backed up as `before-development-debug.apk` before building. New artifacts are retained separately:

| Artifact | SHA-256 |
| --- | --- |
| `agapay-home-development-debug.apk` | `4e65fc1b4a7fd0b3be5a0f0104011439fcd39093af898369bc4bfa8f0d0b2a85` |
| `agapay-synthetic-home-preview.apk` | `114f35641fb5f44cfc1fff70f6121067772bd498a1d711923f82564d180381eb` |

The preview reuses test fixtures intentionally from a `tools/` entry point and refuses non-development/non-debug execution. It does not initialize live push or GPS, and its API client is mocked. It is intended to review Home presentation; it does not certify authentication flows or all routes in the normal app. The preview disclosure belongs to its Home shell and is not injected into separately pushed subroutes.

The normal APK is retained in standard build output as well as the named evidence artifact; the synthetic APK stays explicitly named in the evidence directory. Final device state: dark Home preview open, with its synthetic-data disclosure visible.

## Remaining review

Review Home's appearance before expanding this design system to Map, SOS, Alerts and Profile, as requested in the handoff. A connected OPPO run and a normal application run against an authorized live API remain outstanding. No CI result, production acceptance, physical calibration or emergency delivery claim follows from this local UI work.
