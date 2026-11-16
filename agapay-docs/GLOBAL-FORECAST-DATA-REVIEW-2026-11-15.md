# Global forecast-data search and actual acquisition

November15,2026,22:04 PHT. **The search is global.111,213,356 bytes of openly licensed UK river/rain measurements were downloaded and checked; no new model was fitted or published during this search.** AGAPAY's accepted clients and live workflows remained frozen. This follows the earlier USGS experiment and does not replace or reinterpret its failed baseline comparison.

## Sources checked

| Source | Terms and measurements | Actual status and suitability |
| --- | --- | --- |
| [Blue Heart, UK urban catchment](https://zenodo.org/records/20699635), DOI10.5281/zenodo.20699635 | CC BY4.0, confirmed in the publisher's API metadata. Water records, rain, separate quality flags and sensor metadata. | Downloaded both relevant archives. Audited58 water gauges and15 rain gauges.55 water gauges have a modal5-minute cadence,2 one-minute and1 hourly; all rain gauges are15-minute. Promising for sub-hour research, subject to event coverage and source interpretation. |
| [SEPA, Scotland](https://timeseriesdoc.sepa.org.uk/) | Official documentation offers OGL data with basic access without registration; enhanced access has a separate key process. [Measurement definitions](https://timeseriesdoc.sepa.org.uk/api-documentation/before-you-start/what-data-are-available/) document15-minute stage and interval rainfall. | Documentation reviewed; no measurement archive acquired from SEPA in this pass. A further candidate for source-domain30/60/90-minute work, with quota and quality review still required. |
| [USGS, United States](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous) | Public USGS source data; actual stage and rainfall histories depend on the station. | Earlier8,657-pair experiment remains preserved. New historical rain probe around September25–29,2024 at02336300 returned212 rows and a43.5-hour gap, rather than the expected complete quarter-hour series. Missing storm rain was not filled with zeros. This is a finding about that station/interval, not all USGS data. |
| [CAMELS-GB v2](https://catalogue.ceh.ac.uk/documents/9a46d428-958f-4ac1-86eb-94eee70c0955) | OGL; includes hourly water level and rainfall across671 catchments, plus broader hydrological attributes. | Primary catalogue reviewed; measurements not downloaded. Hourly water-level targets do not directly support the current30- and90-minute contract. Do not invent those targets through interpolation. Useful for other horizons or pretraining with an explicit resolution/target review. |

Country is not an exclusion criterion. Rainfall-only archives, daily records and discharge-only targets require a different preparation/target strategy; they are not interchangeable with sub-hour local water depth.

## Blue Heart: acquisition and attribution

Credit: Chris Sweetapple, Tegan Illingworth and Peter Melville-Shreeve (2026), Blue Heart dataset, DOI10.5281/zenodo.20699635, CC BY4.0. Local public research directory, outside OneDrive:

`C:\Users\Asus\AGAPAY-Research\blue-heart-20699635`

| Archive | Bytes | SHA256 |
| --- | ---: | --- |
| `4_fluvial_telemetry_data.zip` | 106,420,664 | `3185dce1104f52fa97f06f91cb9edc56613dc7e935c6854884e85a599df1d1a3` |
| `7_rain_gauge_telemetry_data.zip` | 4,792,692 | `ac66f09f6cf73e3b6462f44bd5bd473eae3955b1f9da2a936f1c0351a24b59c6` |

Both archives, the README and sensor index match the publisher's MD5 checksums; independent SHA256 values are retained. The archived [authors' scripts](https://doi.org/10.5281/zenodo.21390824) were checksum-verified and **read, not executed**. Their rainfall analysis explicitly treats the source amounts as15-minute totals. No rain totals were derived by guessing whether the series was cumulative.

The raw archive has51 water-elevation series in mAOD and7 water-depth series in metres. The audit classifies these separately. Elevation is not silently converted to local inundation depth. Source quality1 Good is required in the preparation;2 Suspect,3 Bad, missing values, ambiguous times and gaps are not relabeled as good. No raw observations were edited. Exact quarter-hour water samples were used; no interpolation or nearest-time fill was introduced. Rain was lagged by a full15minutes in the prepared experiment.

## Coverage findings before another fit

The audit evaluated174 geographically nearby water/rain pairings. Proximity is a candidate-selection aid, not proof of contributing catchment rainfall. The estimated bank elevations in the metadata are **proxies, not verified flood-event labels**.

The first coverage-based preparation selected Mill Ditch Fork with Polegate School rain,1.576km apart. It produced27,484 quality-filtered pairs spanning August2024–May2026. Under the existing chronological60/15/10/15 train/validation/calibration/test protocol with a24-hour history and90-minute future coverage:

| Partition | Complete windows | Targets at/above estimated bank,30/60/90min |
| --- | ---: | --- |
| Train | 5,403 | 94 /94 /94 |
| Validation | 2,290 | 0 /0 /0 |
| Calibration | 2,654 | 56 /58 /60 |
| Test | 2,161 | 0 /0 /0 |

Those are overlapping target counts, not independent storm-event counts. Having many rows did not make the default test period a useful high-water benchmark.

A subsequent **pre-fit** screen checked the first8 distinct elevation-gauge candidates ranked by usable-window coverage. The declared minimum was100 windows per partition and10 estimated-bank target samples per horizon in both train and test. **None passed that screen.** No model predictions or error scores were used for selection, and no new fit was run after the failed coverage screen. This does not establish that the whole dataset is unusable; it means these candidates under this specific protocol have not supplied the requested high-water holdout evidence.

The next benchmark needs a prespecified, event-aware chronological design and review of the quality-filtered peaks/catchment pairing. Any wet-season or historical-event benchmark must state its sampling bias, retain untouched test events and distinguish estimated-bank crossings from confirmed flooding. Do not keep changing the test set after seeing model error to obtain a favorable result. A successful foreign-source benchmark would still require local transfer/calibration evidence before publication for Station1.

## Software and preservation

- The offline trainer now records the actual dataset provider/site/measurement semantics instead of hardcoding USGS identity for every input. It rejects relabeling a foreign public dataset as `STATION_001`. Operational publication remains hard-disabled for this research output.
- Six source, unit, gap, duplicate, temporal-boundary and provider-identity tests passed. The old USGS manifest still resolves to its actual source identity. No new ML runtime dependency or source was installed into the defense API.
- The existing52,608-row Urdaneta ERA5 reanalysis archive was rechecked: all8 recorded file hashes match. It still lacks paired measured river-level targets and is not a replacement for them.
- At22:04 PHT,197 pinned backend files and the7 shelter/client implementation/test files in the prior checkpoint remained hash-identical. API8126 PID38896 remained the sole MQTT1884 owner;8100 was absent. A new genuine depth row was received at22:03:58. Original development database unchanged; shelters2, SOS4, notification deliveries0, forecast deployments0; practice-only SOS and disabled delivery/downlink unchanged.
- No UI edit, source deployment, phone installation, data migration, account/key creation, external request submission, call, dispatch, commit, push or merge occurred during this search. No agency terms were accepted on the user's behalf. No source measurements entered Station1 telemetry or its rain journal.

Evidence: `data/global-hydro-search-20261115/{summary.json,blue-heart-download-manifest.json,blue-heart-audit.json,blue-heart-prepared.json,event-coverage-screen.json,runtime-preservation.json,source-tests.log}`. Public raw files and the prepared source-only experiment are outside OneDrive in the research directory above. Local research files are not an independent recovery backup.
