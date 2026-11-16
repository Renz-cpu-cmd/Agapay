# OPPO reference-app inspection and AGAPAY mobile proposal

Date: November 14, 2026 (Philippine time). Initial reference review and proposal; the later [APK audit](REFERENCE-APK-AUDIT-2026-11-14.md) and [Phase 1 Home implementation](MOBILE-HOME-PHASE1-2026-11-14.md) record subsequent work and verification separately.

## Recommendation

Adapt the reference's reading hierarchy, supporting metric groups, charts, and detail navigation to AGAPAY. Make water depth and its freshness immediately understandable, keep the existing depth dial and vertical gauge, and give trend, rainfall, and published forecast panels clearer headings and spacing. Retain Home / Map / SOS / Alerts / Profile navigation and direct SOS access.

The reference is useful as a visual and interaction study. Its weather forecasts, radar, illustrations, and branded terminology do not become AGAPAY features or data sources through this redesign.

## What was actually inspected

- Connected OPPO CPH2269, Android 11; physical display 720 x 1600 pixels, density 320 dpi. Nominal logical size is 360 x 800 dp before system insets and any application-specific scaling.
- Foreground package: `life.channel.accurate.local.weather.forecast`, version 2.0.1, version code 73. The drawer labels the app **Weather**. No Play Store listing identity was independently checked.
- Used ADB taps, swipes, screenshots, and Android UI Automator dumps against the installed app. Screenshots were opened and visually inspected.
- Initial screen was a location explanation. Chose Manual Search, searched Urdaneta, and selected Urdaneta City, Pangasinan. This added/selected that city in the reference app. No Android location permission was granted during the inspection.
- Inspected dashboard, hourly and daily forecast lists/details, precipitation and wind charts, air-quality summary, other lower dashboard modules, drawer, settings, themes, layout customization, location manager, notification settings, radar, and short-range precipitation detail.
- Opened the wind chart selector and selected Hourly to confirm the displayed time basis changes. Notification toggles, theme choices, layout switches, and purchase controls were not changed.
- AGAPAY audit below is from current Flutter source, not from a newly installed or launched AGAPAY build on this phone.

Local reference captures are in [`data/reference-app-20261114/`](../../data/reference-app-20261114/): 27 PNG screenshots and 22 retained XML dumps. These are ignored working evidence and are not embedded in Git. The location-manager image includes location labels shown by the reference app; review before sharing captures externally.

## Observed screen inventory

Numbers refer to PNG/XML filename prefixes in the capture directory. Multiple captures can belong to one screen.

| Capture | Observed screen or state | Useful pattern / limitation |
| --- | --- | --- |
| 01 | Location explanation | Manual city selection is available alongside permission-based location. |
| 02, 03 | City search and results | Search results include region/country to distinguish similar names. Capture 02 was taken during transition; its XML reflects a later state. |
| 04 | First-run unit dialog | Icon, label, current unit, large row target; single Done action. Filename says home, but the screenshot is the unit dialog. |
| 05, 25 | Dashboard top | Centered location header, oversized primary reading, plain condition text, timestamp, short-range summary, four supporting metrics, hourly strip. |
| 06 | Dashboard forecast sections | Sticky location header, horizontally arranged hours/days, aligned chart values, detail links. |
| 07 | 48-hour forecast list | Rows show time and a few consistent metrics; chevron opens selected-hour details. |
| 08 | Selected-hour detail | Scrollable hour tabs with a selected dot; large reading then detailed metric grid. This is a separate screen, not an inline expansion. |
| 09 | 15-day forecast list | Repeated day/night groups and a summary notice; paid upgrade overlaps lower rows. |
| 10 | Daily detail | Date strip, day/night comparison, sunrise/sunset visual, extended metrics below. |
| 11 | Precipitation and wind | Numeric labels above bars; day/date labels below; separate wind panel with time-basis selector. Precipitation here is a probability percentage. |
| 12, 13 | Daily/Hourly selector and changed chart | Small popup exposes the two choices; selecting Hourly changes the wind chart's labels/data presentation. |
| 13 | Air quality and other metrics | Circular index plus a written category, then supporting measurements; Details module below. |
| 14 | Photography and allergy modules | Repeated section headers, two-column information, detail links. These subjects are outside AGAPAY's present scope. |
| 15 | Radar preview and footer | Map preview, sun/pressure module, Customize Layout action. Screenshot valid; XML dump failed to become idle and must not be used. |
| 16 | Navigation drawer | Location manager, notification/live-background switches, settings, themes, layout customization, developer links. Screenshot valid; XML is stale and must not be used. |
| 17, 18 | Settings | Grouped panels, icons at left, primary label and subtitle, selected value or switch at right. |
| 19 | Themes | Preview cards and selected checkmark, with tabs for icon/widget/notification/background. Only icon tab inspected. |
| 20 | Customize Layout | Module rows expose Show switches and drag handles; Current Condition has no equivalent visible switch/handle. Actual reordering/persistence was not tested. |
| 21 | Manage Location | Rounded summary cards, region subtitle, default badge, Edit/Add actions. Actual edit/delete was not tested. |
| 22 | Notification settings | Three labeled switches in one group. This is preferences, not notification delivery history. |
| 23, 24 | Full radar view | Initially blank map later loaded tiles and overlay. Back and menu controls float above the map; bottom region contains play, time slider, and metric tabs. Menu exposes Style/Tips; those subpages and playback were not tested. |
| 26 | MinuteCast | Next-two-hours summary, time/intensity chart, legend. Only the no-precipitation state was observed. |

### Interaction observations

1. Dashboard forecast section -> More Details -> hourly/daily list -> row -> selected-time/day detail. Android Back returned through these levels and retained the dashboard's scroll position in the observed flows.
2. The location header remains visible while scrolling the long dashboard. Other content is arranged as full-width sections with alternating blue surfaces and narrow dark separators.
3. Detail pages use a horizontal time/date strip to change context without introducing another primary navigation destination. Other tab selections were not systematically tested.
4. Radar begins as a dashboard preview and opens a larger map workspace. Loading was visible before map tiles appeared; this was not a verified error/offline state.
5. Drawer settings provide secondary controls; the reference has no persistent bottom navigation in the observed dashboard.

### Visual measurements and cautions

At the reported density, the screenshot's 24-pixel settings margin corresponds approximately to 12 dp; a 96-pixel touch area corresponds to 48 dp. The dashboard header's UI bounds are about 56 dp tall. These are screenshot/hierarchy measurements, not extracted design tokens.

The reference uses a very large, thin primary numeral; white primary text; pale secondary text; sky/blue backgrounds; cyan chart accents; and green switch/default treatments. Its exact font family, original color tokens, font scaling, and animation curves were not established.

Do not reproduce its dense three-column detail grid unchanged at 360 dp: long values and units crowd the right edge. The initial dashboard date appeared cropped in capture 05 but was fully visible in capture 25, so the inspection does not establish a persistent date-layout bug. Upgrade banners obscure lower forecast rows in the inspected lists. AGAPAY should keep content and important actions unobstructed.

## Current AGAPAY source audit

| Area | Current implementation | Redesign boundary |
| --- | --- | --- |
| Navigation | `lib/navigation/main_navigation_shell.dart`; IndexedStack with Home, Map, SOS, Alerts, Profile; tab identity retained; larger-text navigation handling | Restyle within the existing shell. Keep SOS reachable and selected-tab semantics. |
| Theme and widgets | `lib/core/theme/app_theme.dart`, `lib/core/ui.dart`; light/dark palettes, Panel, PageHeading, SelectionButton; Inter, Outfit, JetBrainsMono | Refine shared presentation first; preserve both themes and scalable text. |
| State and lifecycle | `lib/controllers/app_controller.dart`; ChangeNotifier controllers, AppScope, account ownership, foreground/background handling | Keep controller/service ownership and refresh behavior. |
| Home | `lib/screens/home/home_screen.dart`; status/advisory, source/freshness, circular dial plus gauge, quick actions and trend/forecast/rainfall panels | Improve hierarchy and readability; keep all three chart panels visible. |
| Monitoring and charts | MonitoringController, HybridProjectionController, ForecastController; `widgets/common/hybrid_trend_panels.dart` and `forecast_panel.dart` | Preserve actual elapsed-time positioning, missing-data gaps, units, timestamped values and publication eligibility. |
| Map | `lib/screens/map/map_screen.dart`, ShelterExplorer, AgapayGoogleMap; station/evacuation selection, coordinate validation, approximate-location overlays, text fallback | Improve map/list composition and station selection; no invented locations or external radar feed. |
| Alerts | Active/history episodes, official notices, community details, delivery evidence and notification history | Make episodes easier to scan while distinguishing measurements, authority advisories and receipt evidence. |
| SOS | `lib/screens/sos/sos_screen.dart`; confirmation/details phases, location acquisition, drafts/outbox, receipt/activity, sharing lifecycle | Visual refinement only; maintain request, retry, consent and response semantics. |
| Profile | ProfileScreen, ProductCapabilitySettings, station tracking, account/security/privacy subpages | Group preferences with icon/label/current value; retain capability and conflict states. |
| Authentication/data | AuthApi and existing domain models/controllers | Keep resident-only mobile authorization, API contracts, nullable data and account separation. |
| Tests | Existing gauge, rain, forecast, navigation, theme, freshness, map, alerts, SOS, notification, privacy and accessibility suites | Run relevant suites after implementation; no current test-pass claim is made by this review. |

This is a targeted architectural review. It does not certify the backend, firmware, device calibration, physical notification receipt, or current release acceptance. The handoff's statements that the whole system is tested were not adopted as new evidence.

## Proposed AGAPAY design system

Use the existing AGAPAY palette as the base: dark background `#000C21`, surface `#00112E`, raised surface `#071A34`, primary text `#EEF5FF`, accent/link `#69A7FF`. Keep the existing light palette as a first-class counterpart. A restrained blue gradient can distinguish the primary reading area; text should sit over a predictable surface rather than an animated weather photograph.

Proposed sizing, subject to Flutter and physical-device validation:

- 16 dp screen inset; 8/12/16/24 dp spacing; 16 dp card radius; subtle borders with fewer competing shadows.
- Outfit for primary depth and headings; Inter for readable body text; JetBrainsMono only for compact measurement metadata where useful.
- Primary depth about 52-64 logical pixels, fitting the retained circular dial; unit about 18; section heading 18-20; body 14-16; supporting text 12-14. Layout must wrap/stack when text scale increases.
- At least 48 dp interactive targets, explicit labels, and selected states conveyed through shape/text as well as color.
- Two columns for ordinary supporting metrics at 360 dp; one column when space or text scale requires it. Avoid borrowing the reference's crowded three-column detail grid.
- Use the existing severity/status mapping. Blue/cyan expresses navigation and neutral data; warning colors retain their actual domain meaning. Unknown is never rendered as a reassuring normal state.

## Screen-by-screen adaptation proposal

| AGAPAY screen | Proposed adaptation | Behavior that must remain |
| --- | --- | --- |
| Home | Station/area header and bell; status/advisory; one strong depth presentation with circle and vertical gauge; readable freshness line; supporting rainfall/trend metrics; quick actions; visible trend, published forecast and rainfall panels | Source provenance, channel-specific timestamps, stale/unknown states, official instructions, current chart semantics |
| Monitoring detail | Consistent labeled measurement rows; current reading first; timestamped historical values and source evidence on detail screen | Validated values, actual coverage, station identity, no inferred readings |
| Forecast/rainfall panels | Clear title, unit, time basis, labeled points/bars and a detail affordance; explicit selected time where existing data supports it | Published forecast eligibility, unknown gaps, measured rain interval/calibration labels. Never reinterpret percentage probability as measured mm |
| Map | Preserve prominent map and station/evacuation tabs; improve station summary cards and selected-card treatment; provide a clear path between pin and station evidence | Coordinate validation, approximate areas, text fallback, themed map, shelter/route limitations |
| Alerts | Severity label + station + time + concise summary in repeated cards; existing active/history selection; dedicated detail page | Official notices separate from sensor episodes; stale values and delivery evidence remain truthful |
| Notification history | Group records with clear time/status and consistent detail rows | Preference, OS permission, provider registration and delivery receipt remain distinct |
| Profile/settings | Group Account, Appearance, Alerts, Location, Privacy/Security; icon + label + supporting value; clear saving/conflict/error treatment | Existing preference saves, permission requests, tracking assignments and stale-write handling |
| SOS | More consistent spacing/type and an unmistakable confirmation/receipt layout | Direct tab access, practice/test disclosure where applicable, exact request state, no implication of dispatch without evidence |

Recommended first implementation slice: Home presentation and reusable metric/section widgets. Next: chart presentation and Map cards, then Alerts and Profile. New routes are optional only where an existing detail workflow benefits; avoid adding duplicate primary destinations.

Optional future work: customization of nonessential modules. It is not part of the first slice. Never allow customization to hide SOS, required status/advisory content, or the existing three visible home chart panels without a separately reviewed product decision.

## Acceptance plan for a later implementation

1. Create a dedicated `codex/` frontend branch after the proposal is accepted. Preserve existing unrelated working changes.
2. Change shared presentation and one screen at a time; avoid backend, firmware, database and production station changes.
3. Run Flutter analysis and relevant existing tests, including meaningful navigation, freshness, nullable-reading, rainfall, theme and accessibility coverage.
4. Build the agreed development variant. Obtain approval before replacing the known-good installed AGAPAY build, as requested in the handoff.
5. On the available OPPO and Infinix, verify the exact build's light/dark screens, scrolling, larger text, keyboard, bottom navigation, back behavior and every affected button. Capture actual results.
6. Verify displayed data against the running API independently from visual validation. Do not substitute synthetic readings without a visible synthetic label.
7. Keep observed screenshots, test results, API evidence and physical device/notification acceptance as separate evidence.

## Evidence limits and handoff state

- No AGAPAY application source changed, no branch created, and no build installed during this review. No commit, push or merge performed.
- Existing working changes were observed in `agapay-web/AGENTS.md` and `agapay-web/next-env.d.ts`; left untouched.
- Built-in Android `screenrecord` was unavailable on the OPPO (`inaccessible or not found`). No OPPO recording was produced; the later Infinix recordings are documented below. Exact transition duration, easing and performance remain unverified.
- UI Automator could not become idle for captures 15 and 16, likely while live content was active. That cause is an inference; their stale XML files were discarded. Screenshot evidence remains available.
- Not comprehensively inspected: all theme tabs, radar playback/styles/tips, paid features, account flows (none observed), true offline/error states, real incoming weather alerts, large text in the reference, or customization persistence. Settings for notifications were observed, not exercised.
- The initial blank radar later loaded successfully; it must not be documented as a persistent map failure.
- The phone was returned to the reference dashboard and the final foreground activity and screenshot were verified (capture 27). No AGAPAY runtime/test/physical acceptance claim follows from this reference review.

The user's current request authorizes this new reference study and redesign proposal. The prior layout-preservation document remains relevant to functional safeguards; this proposal is not itself approval to replace the existing composition. Present this review before major Flutter changes, as the pasted handoff requests.

## Infinix follow-up: recording verified

The user connected another phone and authorized use of tools needed for inspection. ADB detected Infinix X6885 running Android 16, with a 1080 x 2400 display and density 420 dpi (nominally about 411 x 914 dp before insets). Built-in `screenrecord` worked. Scrcpy was not found on PATH or among running processes; no additional software was installed because ADB provided control, screenshots, hierarchy extraction and video recording.

Important comparison constraint: this phone has the same package at **version 1.9.2, code 71**, versus **2.0.1, code 73** on the OPPO. Device size, operating system, app version and potentially preferences all differ. Visual differences cannot be attributed to screen size alone.

Evidence is saved separately in [`data/reference-app-20261114-infinix/`](../../data/reference-app-20261114-infinix/): 12 numbered screenshots, 6 XML dumps, 2 MP4 recordings and 2 contact sheets extracted from the videos.

| Recording | Verified file properties | Coverage |
| --- | --- | --- |
| `01-onboarding-walkthrough.mp4` | H.264, 1080 x 2400, about 51.05 seconds, 17,685,875 bytes | Location explanation, manual search and city results. The recording command had a 60-second limit; file duration is reported separately. |
| `02-navigation-walkthrough.mp4` | H.264, 1080 x 2400, about 74.99 seconds, 7,847,859 bytes | Dashboard, vertical scrolling, chart sections and opening the daily forecast list. Subsequent day-detail interactions are evidenced by screenshots 09-10, not claimed as included in this clip. |

Both MP4s were pulled from the phone, inspected with ffprobe, decoded with FFmpeg, and sampled into visually inspected contact sheets. The initial decode command produced output timestamp warnings; repeating with passthrough frame timing and a microsecond encoder time base completed without errors. Neither file contains an audio stream. These are usable visual references, not frame-rate or performance benchmarks.

Additional observations:

- More content fits across the Infinix: approximately six hourly columns are visible on its dashboard, versus about five on the inspected OPPO view. The selected-day detail still uses a day/night split.
- Selecting the next date changed the selected label/dot, measurements, descriptive text and background presentation. This reinforces the value of an explicit selected context for AGAPAY detail screens, without adopting weather-dependent decoration or inventing readings.
- Back navigation returned to the scrolled dashboard and the drawer opened successfully. Final screenshot 12 confirms the phone was left at the top of the reference dashboard.
- Manual search added/selected Urdaneta City on this phone. The first-run unit dialog was accepted unchanged. A notification permission prompt appeared; selected **Don't allow**, leaving the reference app's notification access disabled. No location permission was granted.
- Screenshot 05 was taken immediately before the notification prompt appeared; its later XML captures the permission dialog. Use screenshot 06 for that dialog and do not treat screenshot 05/XML as simultaneous evidence.

The original AGAPAY design recommendations remain applicable. The Infinix is the better available device for gathering video evidence; retain the narrower OPPO as a useful later layout check. No AGAPAY source, installed build, backend, firmware or database changed in this follow-up.
