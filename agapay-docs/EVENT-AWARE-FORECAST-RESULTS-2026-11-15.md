# Event-aware forecasting: implemented, trained and replayed

Follow-up: [signed-error and threshold-crossing audit across all held-out groups](EVENT-SAFETY-AUDIT-2026-11-15.md). It documents model errors hidden by favorable individual examples, without changing model selection or publication.

November 15,2026. Final preservation check 22:45 PHT. **The offline source forecasting pipeline now runs end-to-end: measured records → quality-aware inputs → chronological event splits → training/model selection → held-out comparison → saved-model forecasts at 30/60/90 minutes.** This is a source-domain research workflow. Station 1 resident forecasts remain unpublished because the qualification requirements are not satisfied.

## Completed implementation

New code under `agapay-backend/app/ml/`:

- `event_forecast.py`: complete source event inventory, regional grouping, chronological role assignment, causal sampling, quality/missingness masks and prepared datasets.
- `event_benchmark.py`: event-weighted persistence/rate baselines, ridge and LSTM comparisons, training-only normalization, validation-only selection, uncertainty checks, saved model bundles and source-restricted inference.
- `event_replay.py`: command-line inference from a saved bundle using past source features and an absolute observation timestamp. Future outcomes are not passed to the predictor.

No source deployment, mobile installation, UI redesign or operational setting change was needed. The API's existing qualification boundary was preserved.

## Inventory and measurement definitions

Source: Sweetapple, Illingworth and Melville-Shreeve, [Blue Heart dataset](https://zenodo.org/records/20699635), DOI 10.5281/zenodo.20699635, CC BY 4.0. Publisher checksums were checked. The authors' companion analysis was read for rainfall definitions; downloaded code was not executed.

All 58 water gauges were inventoried with their original quality labels.33 have an estimated-bank threshold suitable for an elevation comparison. The remaining 25 retain an unknown threshold; no threshold was invented.51 source series measure elevation in mAOD and 7 measure depth in metres. **Only elevation series with compatible estimated-bank metadata enter this benchmark.** Subtracting the static bank elevation creates a model feature, not a conversion into Station 1 flood depth.

The inventory records 85 estimated-bank candidate episodes, including 8 chronic high segments and 30 episodes with at least one censored boundary. These are **not 85 verified floods**. First/last high timestamps, peak, sample count, uncertain observations, gaps and censoring remain recorded. Even a one-sample crossing remains identifiable in the inventory rather than being silently declared a sustained flood.

Episode rule: good measured high samples within 6 hours are grouped. Segments longer than 7 days are marked chronic. Model cohort selection requires at least 70% good source values, no more than 10% of good values above estimated bank, and at least 3 non-chronic episodes. This produces 6 gauges: Balancing Pond 3, Hampden Park Drive, Hydneye Sluice, Hydneye Spillway, Shinewater Outlet and Wannock Rd N. This is retrospective quality-based cohort selection, not proof of natural/unmanaged catchments.

For this cohort,6-hour event padding and a 24-hour regional merge gap produce 18 temporally separated regional groups. Gauges responding during the same grouped episode remain together. This operational grouping is not independent meteorological confirmation of storm identity. All source episode details are retained even when not used by the model.

## Event-aware evaluation and causal inputs

The protocol was written before fitting or scoring models. Whole regional groups were assigned chronologically:9 train,3 validation,2 calibration and 4 test. Boundaries lie between groups, and feature histories and future targets must stay within their role. No group is assigned to two roles. Training and model selection do not use test errors.

| Role | Forecast cases | Usable groups with high-water targets | High target entries at 30/60/90 minutes |
| --- | ---: | ---: | --- |
| Train | 18,078 | 4 | 1,046 /1,047 /1,046 |
| Validation | 2,701 | 1 | 136 /135 /135 |
| Calibration | 5,004 | 0 | 0 /0 /0 |
| Test | 40,350 | 2 | 25 /27 /25 |

Forecast cases and target entries overlap; those counts are not independent floods. Error aggregation first weights gauges equally within each regional group, then weights regional groups equally. Bootstrap resampling uses whole regional groups, never individual windows.

The stricter qualification rule—at least 2 usable high-water groups in every role—**failed**. Training was therefore run explicitly with `--exploratory` for this offline study. The failed gate remains in the manifests and results; it was not changed into a pass. This permits software/model research, not resident publication.

Preparation changes compared with the earlier exact-join 24-hour experiment:

- A 6-hour history with explicit water/rain availability masks accommodates source gaps. At least 75% of each history channel must be usable; the current water observation and every future target must be good/fresh.
- Water sampling uses the latest actual source observation at or before each grid time, with a 6-minute maximum age. It never interpolates, takes a future reading or skips a rejected latest reading to substitute an older good one.
- Rain remains the source 15-minute amount, lagged a full 15 minutes with a bounded timestamp alignment. Missing rain is not assumed zero.
- Numeric zero placeholders exist only inside model tensors and have separate missingness masks. They are not written as measured observations. Scalers use training values with valid masks only.
- Nominal 30/60/90-minute targets use actual good source readings at/before the target time. Verification found a maximum target observation lag of 300 seconds. Sampling resolution and alignment limit what these errors can establish.
- Every valid input's timestamp was checked to be within its partition and at/before its origin. All 121,050 test target entries were matched to original source measurements and units, within numerical tolerance. This is a target-entry count, not a count of independent measurements/events.

## Models trained and selected

Six candidates were compared: persistence, a causal 2-hour rate projection, level-only ridge, level+rain ridge, level-only LSTM and level+rain LSTM. The learned models use the masked 6-hour histories. Both LSTMs completed 20 epochs with 32 hidden units; CPU work used 2 PyTorch threads.15,000 training cases were sampled from 18,078 available cases with regional/quiet-period balancing. Seed 20261116 is an arbitrary reproducibility seed, not a collection date.

Ridge regularization was chosen from 0.1/10/1000 on validation only. LSTM epochs were chosen on validation only. The fixed selection score is 50% regional context MAE and 50% regional high-water MAE. A role with only one high-water group limits that selection's reliability.

| Candidate | Validation selection score, cm |
| --- | ---: |
| Persistence | 0.4760 |
| Rate projection | **0.2591** |
| Ridge, level | 0.2833 |
| Ridge, level+rain | 0.2878 |
| LSTM, level | 0.4497 |
| LSTM, level+rain | 0.3906 |

**Rate projection remains the validation-selected model.** Ridge performed well on some held-out measures, but it was not promoted after looking at test errors. All 4 learned models and both baselines are saved as reusable source-only bundles, including explicit `is_validation_selected` metadata.

## Held-out high-water results

The following MAE values are centimeters of **source elevation**, averaged across the 2 usable regional high-water groups with equal regional/gauge weighting. They are not Urdaneta accuracy.

| Candidate | +30 min | +60 min | +90 min |
| --- | ---: | ---: | ---: |
| Persistence | 3.367 | 7.714 | 10.707 |
| Rate projection, selected on validation | 4.045 | 7.802 | 12.283 |
| Ridge, level | 2.586 | 6.193 | 8.444 |
| Ridge, level+rain | 2.538 | 6.106 | 8.277 |
| LSTM, level | 3.381 | 7.668 | 10.705 |
| LSTM, level+rain | 3.394 | 7.452 | 10.434 |

This is promising evidence for further ridge-model study, **not a stable selection or local validation result**. The selected rate model improved overall/event-context error but had worse high-water MAE than persistence on this small test. At 90 minutes it missed 1 of 25 evaluated high target entries versus persistence's 6, while producing 16 proxy false-positive cases versus 8. These are offline case classifications around estimated banks, not real alerts or independent incidents. The tradeoff is not a blanket improvement.

The event bootstrap explicitly flags its 2-group sample as too small for strong generalization claims. Calibration has 2 context groups and 0 usable high-water groups; the 90% group-max interval cannot be finite at that sample count, so its width is `null` with an explicit reason. No confidence band or 85% accuracy claim was fabricated.

## Rainfall–river relationship assessment

The provided drainage metadata was inspected:15,267 links include river reaches, storm/foul systems and managed structures such as pumps, gates and weirs. It does not by itself certify that the chosen nearby rain gauge lies in a water gauge's contributing catchment. Physical pairing remains **unverified**.

Training-only lag exploration found associations for some pairs—for example Balancing Pond 3/Shinewater rain had correlation 0.562 at 45 minutes—but weak or unestimable relationships for others. These maxima were searched over lags and are descriptive, not causal significance tests.

Rain ablation gave mixed validation evidence: adding rain improved the LSTM score from 0.4497 to 0.3906, but worsened ridge slightly from 0.2833 to 0.2878. Hampden Park Drive has only 190 training cases and 0 validation/calibration cases under its nearest-rain pairing, despite later test cases; that gauge lacks its own temporal validation. Managed flows, spatial pairing and coverage remain material limits. **A rainfall recorder alone has not been validated as a local depth forecaster.** Water-level history remains a required model input.

## Actual inference, reproduction and tests

Research directories outside OneDrive:

- Complete inventory: `C:\Users\Asus\AGAPAY-Research\blue-heart-events-20261115`
- Final input benchmark: `C:\Users\Asus\AGAPAY-Research\blue-heart-event-benchmark-v1-20261115`
- Models/evaluation: `C:\Users\Asus\AGAPAY-Research\blue-heart-event-model-v1-20261115`

`evaluation.json` contains all validation/calibration/test scores, role-level event errors, classification counts, ablations, source associations and caveats. `protocol-before-training.json` preserves the pre-fit rule and source hashes. `protocol-code/` retains the exact fit code. `artifact-verification.json` verifies all 6 cold predictors and the actual source targets. Recovered ridge coefficients matched the original cached predictions; no extra neural epoch or parameter retuning was performed when completing bundles. The root model hash/validation-selected choice remained unchanged.

From `agapay-backend`, replay the selected model on the first evaluated high-water source case:

```powershell
.\.venv-open-hydro\Scripts\python.exe -m app.ml.event_replay --dataset C:/Users/Asus/AGAPAY-Research/blue-heart-event-benchmark-v1-20261115 --model C:/Users/Asus/AGAPAY-Research/blue-heart-event-model-v1-20261115 --case 7857
```

To inspect the learned rain-ridge candidate, use `--model C:/Users/Asus/AGAPAY-Research/blue-heart-event-model-v1-20261115/candidates/ridge_rain`. Its output identifies it as **not validation-selected**. Example output is also retained at `data/global-hydro-search-20261115/research-forecast-example.json`: historical UK source origin 2026-01-27 T 18:00 UTC, three computed horizons and explicit unpublished/Station 1-unqualified flags. It is not current weather or live local depth.

Sixteen focused tests passed, covering source identity/units, gaps and duplicates, latest-invalid observation handling, causal lag, quality/censoring retention, shared regional grouping, chronological role isolation, equal-event weighting, absolute freshness, Station 1 rejection and a metamorphic check that changing future ground truth cannot change a replay prediction. The saved predictor accepts past features and an actual source timestamp; all 6 models reject `STATION_001`.

## Preservation and remaining work

### Follow-up: actual outcomes for the supplied example

The raw Balancing Pond 3 measurements were checked at the exact three target timestamps on January 27, 2026. Each has quality flag `1`; measurement age is zero, so none of these three outcomes uses an earlier substitute. The raw archive matches its publisher checksum. Prepared targets match the raw measurements within 0.001 cm. Inference was run from unchanged saved parameters before comparing with measured outcomes.

| UTC target | Actual cmAOD | Ridge prediction cmAOD | Ridge absolute error cm | Rate absolute error cm | Persistence absolute error cm |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18:30 | 194.348 | 194.128 | 0.220 | 0.303 | 1.061 |
| 19:00 | 195.378 | 194.844 | 0.534 | 0.636 | 2.091 |
| 19:30 | 196.214 | 195.416 | 0.798 | 1.164 | 2.927 |

Across these three correlated horizons, mean absolute error is 0.517 cm for rain-ridge, 0.701 cm for rate and 2.026 cm for persistence. Ridge underpredicts all three outcomes; rate overpredicts them. Ridge wins this particular case, but validation selection remains rate. This post-fit example does not revise selection or establish overall/local accuracy.

Reproduce from the repository root with `.\agapay-backend\.venv-open-hydro\Scripts\python.exe data/global-hydro-search-20261115/verify_forecast_case.py`. Full timestamps, source members, quality flags, model/dataset hashes, predictions and signed/absolute errors are in `data/global-hydro-search-20261115/forecast-case-7857-actual-errors.json`. The script reads source/model files and writes only its local evidence JSON; no training or publication occurs. This follow-up is later than the preserved final checkpoint ZIP and does not overwrite that archive.

At 22:45 PHT, API 8126 PID 38896 remained the only MQTT 1884 owner;8100 absent.197 pinned backend files and 7 frozen shelter/client implementation/test files matched their checkpoint. The original database remained hash-identical. New real telemetry was received at 22:45:52; source depth 4.2547 cm. Shelters 2 and SOS 4 remained present; no SOS was created/acknowledged/resolved by this work. Notification deliveries and forecast deployments remain 0; external delivery and forecast downlink disabled. No UI, shelter/SOS workflow or running-source update occurred. No migration, push, merge or public deployment occurred.

The Station 1 API still returns `not_trained` with null forecast depths because no qualified local deployment is bound. This does not mean the research models were never trained. **Point-forecast generation and replay are implemented; trustworthy resident forecast publication remains unfinished.** It needs more independent validation/calibration events, a reviewed rainfall/contributing-catchment relationship, output-domain/uncertainty validation and evidence of transfer to the actual Urdaneta installation. Cardboard history is not representative storm hydrology. The current source experiment cannot remove those requirements.

Final local recovery package: `C:\Users\Asus\AGAPAY-Research\completed-event-aware-checkpoint-20261115`. Its ZIP contains the allowlisted source, reports, evidence, prepared benchmark, saved models and environment lock. `manifest.json` records each entry and the archive SHA-256; ZIP integrity is checked after creation. This is a local research checkpoint, not an independent/off-device backup. The existing independent recovery backup remains unchanged.
