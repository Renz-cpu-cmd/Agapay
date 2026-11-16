# Open-data LSTM: trained and evaluated, not qualified for Station 1

November15,2026. **A genuine LSTM was trained from scratch on public paired rainfall/stage observations. It did not outperform persistence on its held-out period and is not published to AGAPAY residents.** The existing `model.h5` placeholder was not relabeled, replaced or declared validated.

## Data actually acquired

Credit: U.S. Geological Survey. Source gauge: **USGS-02336300, Peachtree Creek at Atlanta, Georgia, USA**. Data access uses the [official USGS continuous-values API](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous) and its [time-series metadata](https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata). USGS-produced data are described as U.S. public-domain material by the [USGS copyright policy](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits).

- Requested interval: August1–November1,2026 UTC,15-minute observations.
- Downloaded8,672 stage observations and8,662 precipitation observations;8,657 timestamp-matched pairs, with8 gaps retained rather than interpolated.
- Stage parameter00065, primary series `2b9543799fe04eda97e45de0be703e8e`: feet multiplied by30.48 to centimeters. **This is stage above the USGS gauge datum, not inundation depth or Station1 depth.**
- Precipitation parameter00045, primary series `d22be988191e4064b1418a9ea9e1bace`: metadata explicitly identifies the computation as **Decumulated**. Interval precipitation inches multiplied by25.4 to millimeters; it was not treated as an accumulating counter or a rain-rate measurement.
- Quality labels:1,852 stage observations Approved and6,820 Provisional; all8,662 precipitation observations Provisional. These labels remain in the exact raw responses/manifest and are a limitation, not an endorsement of final data quality.
- Exact HTTP response bytes, metadata, paired CSV, request URLs and SHA256 values are preserved in `data/open-hydro-usgs-20261115/`. Manifest: [manifest.json](../data/open-hydro-usgs-20261115/manifest.json).

No USGS measurement was inserted into Station1 telemetry, rainfall journals, hazard episodes or resident observations.

## Actual training and leakage controls

Implementation: `agapay-backend/app/ml/open_hydro.py`. Isolated environment `.venv-open-hydro`, Python3.12, PyTorch2.9.1+cpu, NumPy2.2.6; the API environment was not modified. CPU work was restricted to2 threads.

The model is a one-layer LSTM with2 input features,32 hidden units and a3-output linear head. Inputs are24hours of past source stage and interval rain. Targets are source-stage changes at30,60 and90minutes, added to the observed source stage at inference. It uses no future rainfall. Seed20261115,20 completed epochs; validation selected epoch13.

| Chronological partition | Complete windows | Purpose |
| --- | ---: | --- |
| First60% of elapsed time | 4,942 | Training, including feature/target scaling |
| Next15% | 1,057 | Model selection only |
| Next10% | 783 | Interval calibration after selection |
| Final15% | 873 | Held-out evaluation after model selection |

Every window's entire24-hour history and all future targets must lie inside its own partition. Windows across a missing timestamp are rejected. Missing rainfall is not replaced by zero; no interpolation, forward filling or random train/test mixing occurs. Scalers use training rows only. Batches may shuffle within the training partition. Held-out origins overlap in time, so873 windows are not873 independent flood events.

## Held-out results

Errors below are centimeters in the **source gauge's datum**; they are not Urdaneta accuracy measurements.

| Horizon | LSTM MAE | Persistence MAE | Causal2-hour trend MAE | LSTM RMSE |
| --- | ---: | ---: | ---: | ---: |
| 30min | 0.198 | 0.081 | 0.101 | 0.258 |
| 60min | 0.546 | 0.148 | 0.188 | 0.619 |
| 90min | 0.878 | 0.212 | 0.273 | 0.963 |

Persistence uses the current source stage unchanged. The trend baseline fits only the nine source-stage measurements ending at the origin. **The LSTM is worse by MAE than both baselines at every horizon.** High R² on mostly stable measurements must not be reported as an accuracy percentage.

There were **zero held-out target observations above the training-stage90th-percentile threshold**,84.7344cm above the source gauge datum. This experiment therefore does not demonstrate high-water or flood-event forecasting skill. Nominal90% absolute-residual intervals were calibrated separately; empirical held-out coverage was approximately99.3–99.5%, with half-widths1.157/2.377/3.833cm. These are experimental dependent-series intervals, not a flood-safety guarantee.

Weights: `data/open-hydro-lstm-20261115/weights.pt`. Evaluation, normalization parameters, complete partition timestamps, validation losses, environment and hashes: [evaluation.json](../data/open-hydro-lstm-20261115/evaluation.json). All2,619 held-out horizon predictions are in `heldout_predictions.csv` alongside the actual source observations and both baselines.

## Reproduce without touching the API

From `agapay-backend`, using the separately installed research environment:

```powershell
.\.venv-open-hydro\Scripts\python.exe -m app.ml.open_hydro train --dataset ../data/open-hydro-usgs-20261115 --out ../data/open-hydro-lstm-reproduction-20261115 --epochs 20
```

The output directory must be new; existing evidence is never overwritten. The command verifies input response/manifest hashes before fitting. Research dependencies are documented in `requirements-open-hydro.txt`; CPU PyTorch comes from its official wheel index. Source-contract, units, missing-data, duplicate-timestamp and temporal-boundary tests passed5/5.

## Publication decision

`publication_eligible=false`, `station1_qualified=false`. No adapter, registry binding, alert eligibility or forecast deployment was activated. Station1's actual prediction API continues to return `not_trained` with null forecast depths, meaning no qualified local deployment is available even though this research model has been trained.

The local rain gauge continues to record real observations at0.7mm/tip. For local water-depth forecasting, its measurements should be paired with the ultrasonic observations and representative local storms; a foreign gauge's datum, catchment response and trained weights cannot be assumed transferable. A rain recorder can supply model inputs, but rainfall alone does not establish a local rainfall-to-water-level relationship. Further qualification needs representative held-out high-water periods, useful performance against baselines and local transfer/calibration evidence. No85% claim is made.
