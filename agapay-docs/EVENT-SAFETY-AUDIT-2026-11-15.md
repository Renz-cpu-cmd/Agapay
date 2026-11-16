# Held-out forecasting audit: signed errors and threshold misses

November 15, 2026. This is a post-fit descriptive audit of the unchanged six source-domain predictors. It adds signed errors, underprediction tails and below-bank-to-high endpoint classification to the original event-aware evaluation. No training, threshold adjustment, model selection change or runtime deployment occurred.

## Main finding

The favorable Balancing Pond 3 example does not establish dependable high-water detection. At its 60-minute horizon, the actual elevation was **195.378 cmAOD**, above the source's estimated bank **195.200 cmAOD**, while rain-ridge predicted **194.844 cmAOD**, below bank. Its modest 0.534 cm error still misses this estimated-bank crossing proxy. Rate predicts above bank in this case.

Both rate and ridge miss the sampled February Wannock Rd N crossing. At the 90-minute horizon, actual elevation was 1700.240 cmAOD, versus estimated bank 1685.900 cmAOD; rate underpredicted by 14.758 cm and rain-ridge by 20.843 cm. These are source elevation errors, not Station 1 depth errors or verified flood classifications.

## Scope and counting

All six frozen candidate prediction files were audited on validation, calibration and test. Their existing high-water MAE, threshold hits/misses and false-positive case counts were independently reproduced against `evaluation.json`. Model/dataset/evaluation/prediction hashes remain in `audit.json`. The root model and protocol hashes were checked against the original fit report. Validation selection remains **rate**.

The held-out test role contains 40,350 eligible forecast origins across four regional groups plus quiet intervals. There are only two groups with usable high targets. Eligibility requires usable rainfall and water history; a group with no sampled high target is not evidence that its source episode never crossed bank.

| Test group | Padded UTC period | Source episodes retained | Usable high-target group? |
| --- | --- | ---: | --- |
| 15 | Jan 4–5, 2025 | 1 | No |
| 16 | Oct 22–23, 2025 | 1 | No |
| 17 | Jan 27–28, 2026 | 4 | Yes |
| 18 | Feb 18–19, 2026 | 1 | Yes |

None of these seven source episodes has a censored boundary according to the inventory rule. Regional grouping merges nearby source episodes using six-hour padding and a 24-hour gap; it does not prove meteorological independence. Full per-gauge/per-group records are retained.

Signed error is prediction minus observation. Negative means underprediction. A crossing opportunity means the origin observation is below estimated bank and a future measured endpoint is at or above bank. It does not reconstruct the first physical crossing time. An origin already above bank is counted separately as ongoing high water.

There are 1, 5 and 6 crossing-opportunity entries at 30, 60 and 90 minutes, respectively: **12 horizon entries from only six distinct origins across two regional groups**. Horizons and origins overlap. These must not be presented as 12 independent events.

## Crossing misses and false positives

Each entry is a forecast-case count, not a real incident or issued alert. False positives mean predicted high endpoint with measured endpoint below estimated bank, across the entire test role.

| Model | Misses / opportunities, 30 min | 60 min | 90 min | False-positive cases, 30 / 60 / 90 min |
| --- | ---: | ---: | ---: | ---: |
| Persistence | 1/1 | 5/5 | 6/6 | 3 / 5 / 8 |
| Rate, validation-selected | 0/1 | 1/5 | 1/6 | 4 / 6 / 16 |
| Ridge, level | 1/1 | 3/5 | 2/6 | 2 / 4 / 7 |
| Ridge, level + rain | 1/1 | 3/5 | 2/6 | 2 / 4 / 7 |
| LSTM, level | 1/1 | 5/5 | 6/6 | 3 / 5 / 8 |
| LSTM, level + rain | 1/1 | 5/5 | 6/6 | 3 / 4 / 7 |

Persistence predicts no change, so it cannot anticipate an endpoint crossing when the current value is below bank. High-state hit counts alone can conceal that limitation because most sampled high targets already have high origins. At 90 minutes, 19 of the 25 high-target cases start high.

At 90 minutes, rate detected at least one crossing opportunity in one of two eligible regional groups; rain-ridge also detected at least one in one of two. Both have zero crossing hits in group 18. “Any hit” does not mean every gauge/episode was warned or that sufficient lead time was achieved.

## Signed error and underprediction

The following high-water results first average eligible cases within each gauge, then gauges within each regional group, then regional groups equally. They do not allow the larger January group to dominate the smaller February group.

| Model | Horizon | High-water MAE, cm | Signed mean error, cm | Underprediction fraction |
| --- | ---: | ---: | ---: | ---: |
| Persistence | 30 | 3.367 | +0.434 | 42.2% |
| Persistence | 60 | 7.714 | −4.532 | 62.2% |
| Persistence | 90 | 10.707 | −5.105 | 59.3% |
| Rate | 30 | 4.045 | +4.027 | 2.5% |
| Rate | 60 | 7.802 | +4.376 | 18.8% |
| Rate | 90 | 12.283 | +8.560 | 15.0% |
| Ridge + rain | 30 | 2.538 | +2.426 | 7.8% |
| Ridge + rain | 60 | 6.106 | +0.492 | 43.3% |
| Ridge + rain | 90 | 8.277 | +1.915 | 34.9% |
| LSTM + rain | 30 | 3.394 | +0.736 | 44.3% |
| LSTM + rain | 60 | 7.452 | −3.858 | 65.3% |
| LSTM + rain | 90 | 10.434 | −4.144 | 59.3% |

Positive average bias does not eliminate dangerous underprediction. In the February group at 90 minutes, rate has mean signed error +14.579 cm but a sampled underprediction of 14.758 cm; rain-ridge has mean signed error +3.506 cm but a sampled underprediction of 20.843 cm. Errors on different phases of a rise/recession cancel in the signed mean. Per-gauge tails and worst underprediction remain in the JSON audit.

At 90 minutes, January/February high-water MAE is 2.608/21.958 cm for rate and 1.557/14.997 cm for rain-ridge. Their averaged scores conceal substantial event heterogeneity. Rate trades fewer sampled crossing misses for more false-positive cases; ridge has lower high-water MAE but additional crossing misses. Neither is established as operationally reliable.

## Reproduction and verification

From `agapay-backend`:

```powershell
.\.venv-open-hydro\Scripts\python.exe -m app.ml.event_safety_audit --dataset C:/Users/Asus/AGAPAY-Research/blue-heart-event-benchmark-v1-20261115 --models C:/Users/Asus/AGAPAY-Research/blue-heart-event-model-v1-20261115 --output ../data/global-hydro-search-20261115/event-safety-audit-new
```

The output directory must be unused. The saved original audit is `data/global-hydro-search-20261115/event-safety-audit-v1/audit.json`.

`verify_crossing_outcomes.py` checked all 12 crossing-opportunity entries directly against the checksum-verified raw source archive and quality flags, verified the origin observation timestamps, and matched prepared outcomes within 0.001 cm. The source target timestamps, actual elevations, model predictions and misses are in `event-safety-audit-v1/crossing-cases.json`. Its one-shot evidence writer refuses to overwrite existing output.

**20 focused tests passed**, including four new audit tests: crossing versus ongoing-high separation, unknown metrics when no high cases exist, equal-event/gauge weighting with a partial regional hit, and rejection of invalid inputs. Research NumPy/Pandas were used with the existing backend pytest installation loaded through an appended path; no package installation was necessary.

## Decision

Do not promote a model or tune an alarm threshold from this exposed test set. This is post-fit diagnosis, not a newly independent validation. Freeze these results as an evaluated benchmark. A future revised method needs a predeclared protocol and additional untouched events.

Qualification remains false: only one usable validation high-water group, zero calibration high-water groups and two test groups, unverified contributing-catchment pairing, no source-to-Urdaneta transfer validation. No calibrated uncertainty interval or first-crossing lead-time claim is supported. Station 1 forecasts remain unpublished. No live source, app, database, ingestion setting or dispatch eligibility was modified.
