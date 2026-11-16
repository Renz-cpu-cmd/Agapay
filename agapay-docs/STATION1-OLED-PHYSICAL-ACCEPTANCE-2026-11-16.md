# OLED physical acceptance — expiry passed, EVACUATE owner-confirmed

**Physical timed expiry and numeric recovery passed on firmware0.4.1. The owner subsequently confirmed that the evacuation check passed.** Measured sensing continued, and the owner confirmed green NORMAL indication and a quiet buzzer at the end. EVACUATE is recorded as an owner-reported pass; the earlier instrumented window did not independently establish the sustained-duration criterion.

The13 implementation files matched the completed live checkpoint before and after these checks. No firmware build/flash, model/threshold adjustment, app/web change or publisher-code edit occurred. The display-only feed was stopped/restarted solely for the authorized expiry test; the broker/API ingestion remained running.

## Witnessed expiry and recovery

- At15:04:33 PHT, one eligible real Station1 forecast was published with1.7/1.6/1.5cm points and a15:05:33 expiry. The test client disconnected cleanly without a last-will or replacement unavailable message. The previous continuous publisher was stopped first, so it could not refresh the message.
- The owner confirmed the new three numeric values; the separate receipt was recorded at15:05:31, before the deadline.
- After the deadline, the owner confirmed **“Yes, forecasts expired and measured readings keep updating.”** Receipt recorded15:06:58.
- Continuous publication restarted at15:07:05. The owner confirmed **“Yes, all three numeric forecasts returned.”** The API selected its already pinned depth/rate model naturally; no artifact, rule or history was changed.

This closes physical timed-expiry, continued measured-display operation and numeric recovery. The earlier14:40 interval remains explicitly unwitnessed in its historical record; it has not been rewritten as passed.

## Brief emergency check

The owner attempted the requested target position briefly, then reported that they could not sustain the noisy test because a boardmate was sleeping. No repeat was requested. The statement that it was working is retained as a brief owner report, not promoted to evidence of a sustained emergency-page override.

The captured window contains75 NORMAL decisions and3 invalid/out-of-range/no-echo samples; it does not establish three trusted EVACUATE samples or a sustained override across a normal page-rotation cycle. The read-only observer therefore did not pass that stage. This is an incomplete noise-limited acceptance check, not evidence of a diagnosed firmware fault.

The owner subsequently confirmed **“Yes, green is on and the buzzer is quiet.”** Three fresh valid NORMAL/NORMAL samples were also verified (96747–96749), with approximately1.77cm depth. Source settings, alerts and recovery rules were unchanged.

## Current forecast state

The continuous display-only workerPID38172 is running, with API31992 as the sole ingestion owner. At15:13 PHT the current measured depth was valid/NORMAL, while the forecast source correctly returned `invalid_data` with no numeric points because the history retained these invalid observations:

| Telemetry ID | PHT | Sensor fault |
| --- | --- | --- |
|96654|15:09:23.557|out_of_range|
|96655|15:09:25.557|no_echo|
|96656|15:09:27.541|no_echo|

The earliest those samples leave the35-minute input window is approximately **15:44:28 PHT**, provided no further invalid/review samples occur and other eligibility conditions pass. Numeric return has not been claimed in advance. Do not clear samples/flags, change the model/domain or replay readings to force values. Measured alarms remain independent of forecast availability.

Source/data verification passed:197 API /200 gateway /180 display pinned files,38 frozen app/web hashes, original DB, models, six earlier flagged samples and95,609 pre-write telemetry rows preserved. Rain lifetime count516. Two shelters/four SOS requests unchanged; deployments/published forecasts/notification deliveries remain0. External notifications and operational dispatch/public forecasting remain disabled.

## Subsequent owner confirmation

After reviewing this report, the owner explicitly stated **“the evacuation is passed.”** This updates the owner-reported EVACUATE outcome to **passed**. It does not rewrite the earlier noise-limited telemetry, create missing EVACUATE samples or establish an exact30-second duration that was not supplied in that statement. The separate `owner-evacuation-pass-confirmation.json` and `owner-updated-acceptance.json` receipts preserve the confirmation and its evidence level; the original `physical-acceptance.json` remains unchanged.

No additional loud test, firmware change or service operation was performed for this update. Owner confirmation does not activate public forecasts, notifications or operational dispatch.

## Instrumented follow-up procedure, if required

No further loud test is scheduled. If independent sustained-duration evidence is required later, use the following procedure when noise is acceptable; the expiry test need not be repeated without a new issue. Confirm fresh NORMAL sensing and unchanged fences first. Guide an actual cardboard movement to a valid depth above35cm, verify fresh physical EVACUATE observations, and have the owner confirm that the EVACUATE screen replaces normal/forecast paging for at least one full30-second page cycle, with red indication/buzzer. Then return the target to its normal position and verify physical green/buzzer-off plus fresh NORMAL recovery. Do not inject a forecast, alert or synthetic sensor value to stand in for this physical observation.

For future expiry checks, stopping the normal publisher alone can trigger an immediate MQTT last-will, which verifies feed-loss handling rather than timed expiry. Use the guarded one-shot genuine-message/clean-disconnect procedure and preserve previous receipts before rerunning it. Always restore the continuous feed after the observation.

## Evidence and freeze

Session: `data/station1-oled-forecast-20261116/physical-final-20261116T070424Z/`. It contains the actual transmitted message, owner receipts, baseline/normal telemetry, brief emergency-window observations, pending-stage record, quality-hold details, frozen software hashes and consolidated `physical-acceptance.json`. Earlier source/firmware/rollback checkpoints remain intact. A separate private evidence supplement preserves this session without overwriting previous archives.

The accepted implementation remains frozen at0.4.1 SHA-256 `0e6d69158426b6dcb926ef5fc9be368fb693cb116933f73c76e685624a573791`. No new full-suite test run is claimed for unchanged product code. No commit, push, merge, database migration, public deployment or operational delivery occurred.
