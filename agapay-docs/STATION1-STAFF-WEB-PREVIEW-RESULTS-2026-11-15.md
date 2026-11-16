# Station 1: isolated staff-web preview results

November 15, 2026, Asia/Manila. The separately approved staff-web preview is running at **http://127.0.0.1:3026/dashboard**, using only rehearsal API **http://127.0.0.1:8116**. It was signed in with the rehearsal administrator and left open for review. This completes staff-preview connection and verification; the resident development app has not been reconnected.

## Scope and runtime identity

The user explicitly approved “staff-web preview only,” then authorized necessary work. Existing dashboards on 3100/3024, their APIs, accepted phone applications, original database, mobile checkpoint and operational delivery were preserved. No commit, push, merge, original migration, APK build/install, live ingestion, shelter record or SOS practice request was performed.

| Item | Verified result |
| --- | --- |
| Preview listener | `127.0.0.1:3026`, Node PID **29032** |
| Process ancestry | Worker 29032 → Next CLI 26648 → wrapper 4236 |
| Upstream | `AGAPAY_API_URL=http://127.0.0.1:8116` |
| Web origin | `AGAPAY_WEB_ORIGIN=http://127.0.0.1:3026` |
| Existing dashboard | PID 12476 / port 3100 still uses API 8100 |
| Existing acceptance web | PID 14676 / port 3024 still uses API 8016 |
| Rehearsal API | PID 10156, frozen backend source unchanged, MQTT disabled |
| Versions | Node 24.12.0; installed Next 16.4.2; webpack development server |
| Dependencies | Existing `node_modules` junction; no installation or upgrade |
| Private credentials | No inherited backend/provider/backup credentials in web worker |

The preview is a separate source copy under:

```text
C:\Users\Asus\AppData\Local\Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\AGAPAY\rehearsal\station1-20261115\staff-web
```

It has its own `.next`/type cache, control directory and logs. This is temporary package-local rehearsal storage, outside OneDrive. It is not an operational database deployment. No reboot/autostart registration was added. PIDs describe this verification session; recheck identity before stopping anything.

All **221** nonignored web files were hash-inventoried and copied. Two changes exist only in the private runtime clone:

1. Session cookie is `agapay_rehearsal_3026_session`. Cookies are shared across ports, so this prevents preview sign-in/logout from overwriting the existing dashboards' `agapay_session` cookie. Sign-in and logout Set-Cookie headers were checked; they never altered the original cookie name.
2. `@source './';` explicitly registers the copied `src` directory for Tailwind discovery. Presentation components and style rules were preserved.

The preview received an explicit minimal environment. The existing public browser Maps key was reused privately; no `.env.local` was copied and no key was printed. No local-demo data fallback was enabled. Next-generated metadata remains in the clone. Rehearsal account credentials remain in the owner-protected API `private/accounts.json`; none appears in this report or evidence.

## Verification

| Check | Result |
| --- | --- |
| Complete web unit suite on runtime copy | **153 passed**, 0 failed, 0 skipped |
| TypeScript `tsc --noEmit` on runtime project | Exit 0, no diagnostics |
| Live HTTP protocol checks | **37 passed** |
| Actual rendered pages | Dashboard, Stations, Station 1 detail, Shelters, SOS inspected |
| Captured browser console errors | None in the inspected session |
| Original web source preservation | **221/221** hash matches |
| Mobile checkpoint preservation | **234/234** hash matches |
| Frozen backend preservation | **195/195** hash matches |
| Original database | SHA-256 unchanged |
| Git | HEAD unchanged; index empty |
| Rehearsal SQLite | Integrity `ok`; 0 foreign-key violations |

The copied unit suite initially could not find its three relative contract fixtures. Only the existing synthetic JSON contract fixtures were supplied to the copied test location, after which all 153 tests passed. Initial diagnostic logs were retained. These fixtures were not loaded into backend records or intercepted into browser responses. No Flutter suite or full backend suite was rerun for this staff-preview operation.

The HTTP checks verified anonymous rejection, foreign-origin write rejection, administrator/officer sign-in, role identity, protected pages, monitoring, station workspace, shelter registry, SOS reads and policy. Officer user administration was rejected, resident web login was rejected, and a resident token could not access staff endpoints. Protocol test sessions were logged out. The separately created browser administrator session remains signed in for the user's preview.

## Observed data and visual behavior

- **Station 1:** `STATION_001`, AGAPAY Station 1; backend geometry remains **65 cm**, sensor thresholds **15/25/35 cm**. The dashboard and station detail show those thresholds.
- **Archived readings:** Dashboard shows “Last known,” zero online stations, no current highest depth, and 1.9 cm explicitly as historical/unconfirmed. Station detail shows `OFFLINE`, `LAST KNOWN DATA`, stale water sensor/connection and disabled rain gauge. The historical observation at `2026-11-14T21:35:43.599000Z` was not refreshed by opening the web app. No trained forecast or current rainfall was invented.
- **Shelters:** Google map rendered UCU and UCNHS pins. Both show **No record**, and the registry contains 0 records. They are real destination names; their presence is not verified current capacity or passable access. Staff inventory fields stay on the dashboard; residents are intended to receive capacity/availability only. No sample `4/100` or `100/100` was published as actual occupancy.
- **SOS:** The rendered list contains 0 test requests. There is no configured drill policy/roster, so request-specific call/confirmation controls were not exercised through this preview. No request was created to manufacture evidence.

Source review confirms the user's clarified manual workflow is already represented:

**Resident sends SOS → admin reviews → admin calls officer outside AGAPAY → officer agrees → admin records phone confirmation on dashboard → resident receives the recorded response status.**

`SosDrillWorkspace.tsx` explicitly describes external calls and separates “Record officer call” from the administrator's “Confirm officer by phone.” Backend `confirm_dispatch` requires an assigned officer, a recorded connected phone call to that officer, and a confirmation reference. Merely acknowledging receipt or recording a connected call does not record approval. Confirmation does not prove departure or arrival. No automatic calling or external dispatch transport is required to represent this manual sequence. Current rehearsal messages remain explicitly test-only. A witnessed end-to-end resident confirmation is still pending; the mobile app is not connected to API 8116 in this task.

### Remaining presentation observations

The frozen station-detail chart can expose a raw millisecond timestamp in its hover tooltip. The detail header also says “Location unavailable” while the dashboard separately shows approximate/last-known phone GPS. These existing presentation differences were recorded without changing the frozen design. At the inspected narrow browser sizes the layout reflows and scrolls; this was not a complete responsive-breakpoint or physical-phone acceptance test. No operational readiness claim follows from the preview.

## Preservation and next gates

Original database SHA-256 remains:

```text
b76688d7a316d4ab496c51ec7163d24212e640cffbd8f1ec00d379f846662438
```

HEAD remains `7edac17e38fd665a1c379d249d6152c4060cde6a`, branch `codex/mobile-home-redesign`; no staged files. Existing API/broker processes remained running. Rehearsal records remain **54,619 telemetry / 14 historical alerts / 0 SOS / 0 response resources**; station heartbeat timestamp unchanged. Data-copy release remains `RELEASED`, while external delivery generation remains **RECOVERING** and MQTT remains disabled.

There are still **0 alert authorities, 0 authority grants, 0 verified areas and 0 SOS drill policies**. Staff role alone does not create verified authority or current shelter counts. Configure reviewed jurisdiction/authority and staff-entered timestamped UCU/UCNHS occupancy before treating them as available. Separately review the practice roster/policy and perform a witnessed external-call/admin-confirmation exercise. Connecting a development mobile build to this API remains a separate approval. Original migration and live ingestion remain unapproved.

## Evidence and review links

Local evidence is under `data/staff-web-preview-20261115/`: source manifest, preparation/runtime identity, `web-http-checks.json`, `web-unit-tests.log`, `typecheck.log`, `final-preservation.json`, scripts and screenshots. Evidence is local and not committed or uploaded.

- [Dashboard screenshot](../data/staff-web-preview-20261115/dashboard.png)
- [Shelter screenshot](../data/staff-web-preview-20261115/shelters.png)
- [Station screenshot](../data/staff-web-preview-20261115/station.png)
- [SOS screenshot](../data/staff-web-preview-20261115/sos.png)

The browser preview is left on the Dashboard. Source files and existing app settings were not edited to make this connection.
