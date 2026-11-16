# Reference APK architecture and resource audit

November 14, 2026. Read-only inspection of the connected Infinix X6885.

## Result

The installed Weather app exposes native Android view layouts and compiled resources that help explain its visual hierarchy. The resource audit is sufficient for the AGAPAY design work; installing JADX or Apktool and decompiling application logic is not necessary for the first Home redesign.

The original source project was not recovered. No reference code, artwork, animation, font or other packaged asset was copied into AGAPAY's application source.

## Verified package and tools

- Package: `life.channel.accurate.local.weather.forecast`; label Weather; version 1.9.2, code 71; minimum SDK 23, target SDK 35.
- Pulled the installed base APK and its arm64-v8a, English and xxhdpi configuration splits with ADB. This did not change the installed application.
- Inspected ZIP inventories, the manifest and resource table with the locally installed Android SDK's AAPT2 36.1.0.
- Read 344 default layout XML trees successfully from 349 layout resource entries. The remaining entries have other resource configurations; this is not a claim that only 344 layout files exist.
- JADX and Apktool were not found on PATH. No additional audit software was installed.
- Raw APKs, SHA-256 inventory, resource indexes and layout trees stay in ignored local storage: [`data/reference-apk-20261114-infinix/`](../../data/reference-apk-20261114-infinix/).

Base APK size: 26,661,973 bytes. SHA-256: `1a86968f090a9747e3d5022b8376b4545be4f2559da783b614bfabc2425daef9`. Split hashes and sizes are retained in `apk-inventory.json`.

## Architecture evidence

| Evidence | Finding | Limit |
| --- | --- | --- |
| Manifest | Launch activity is `com.enjoy.weather.forecast.channel.accurate.ability.HomeAbility`. | Activity name does not reveal its original source. |
| Base APK | Three DEX files; native view XML uses ConstraintLayout, NestedScrollView and custom text views. | Some UI can still be configured or drawn in code. |
| Installed splits | Native libraries are present in the arm64 split. No `libflutter.so`, `libapp.so` or `flutter_assets` found in the complete pulled set. | Supports the native Android view architecture finding; does not prove every component's implementation language. |
| Resources | 349 layout, 1,237 color and 1,301 dimension resource entries. Many names and paths are shortened. | Counts include framework/support/third-party resources, not only the weather dashboard. |
| Fonts | No `.ttf`, `.otf`, `.woff` or `.woff2` files found in the installed set, and no font resource type in the base table. | Exact runtime typeface remains unconfirmed. System fonts or programmatically configured fonts remain possible. |
| Assets | Animation-oriented JSON files named location, loading, radar and wind are packaged. | These were inventoried, not reused. |

Important: APK resource files use shortened directories such as `res/a8/`. An initial conventional `res/layout` path count was zero; the compiled resource table establishes that layouts are present. Do not interpret that path-only inventory field as absence of layouts.

## Cross-check against the live dashboard

Used the Infinix UI hierarchy in [`reference-app-20261114-phase1/04-home.xml`](../../data/reference-app-20261114-phase1/04-home.xml) to resolve the installed version's IDs, then inspected the matching layout resources.

| Observed element | Runtime ID / resource | Packaged definition found |
| --- | --- | --- |
| City title | `a34` / `0x7f09044f` | Matching title layouts include 18 sp white text. |
| Main temperature | `a45` / `0x7f090475` | The dashboard candidate `layout/dz` defines an 88 sp numeral; other contexts reuse the ID with smaller sizes. |
| Condition description | `a4k` / `0x7f090485` | The same dashboard candidate defines 20 sp white text. |
| Short-range precipitation summary | `a36` / `0x7f090451` | The dashboard candidate defines 14 sp white text. |

The matching combination of IDs and the observed reading hierarchy supports the dashboard association. XML sizes are packaged definitions; custom view logic and runtime settings can alter them. A custom typeface attribute contains numeric choices, so these results do not establish a font family.

The Infinix IDs differ from the OPPO's version 2.0.1 IDs. This audit applies to **1.9.2 only**; the OPPO is not currently USB-connected and its APK was not audited.

## Implications for AGAPAY

1. Give the measured depth the strongest type hierarchy. Retain AGAPAY's circular dial and vertical gauge; use its bundled Outfit/Inter/JetBrainsMono fonts.
2. Separate the large reading, the plain-language state, measurement time, and supporting metrics. Do not turn every item into equally prominent metadata.
3. Group measured depth, published forecast and rainfall as distinct visible chart sections. Keep actual time spacing, gaps, units, coverage and eligibility behavior.
4. Use AGAPAY's own colors, icons and components. Exact copying of the 88 sp weather numeral is unnecessary on the smaller 360 dp target and within the retained dial.
5. Keep the five existing navigation destinations and SOS access. Reference drawer/radar features do not add new data contracts or emergency capabilities.

## Scope and next phase

This audit modified neither the installed reference APK nor its behavior. No app was rebuilt, repackaged or patched. No network traffic, private app storage or credentials were inspected.

Additional reference scrolling captured the lower modules, supporting metric groups and chart sections in `data/reference-app-20261114-phase1/01-04`. These observations reinforce the existing screen proposal. Deeper code recovery would add little to the first Home presentation slice, so the implementation can proceed using AGAPAY-owned Flutter components and existing controllers.

A dedicated `codex/mobile-home-redesign` branch was created with existing working changes preserved. This document records the audit boundary; later implementation and validation are reported separately.
