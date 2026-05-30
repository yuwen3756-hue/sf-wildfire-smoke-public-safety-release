# Implementation Plan: Additional Event Regressions

Estimate daily supervisor-district panel fixed-effects regressions using the newly constructed panels: SFPD Incident Reports, RIPA Stop Data, and Police Use of Force Data.

## User Review Required

> [!IMPORTANT]
> **Dataset-Specific Temporal Gaps:**
> - SFPD Incident Reports (`wg3w-h783`) and RIPA Stop Data (`ubqf-aqzw`) start in 2018. The regressions on these datasets must explicitly drop 2017 events ("September 2017 Local Fires" and "October 2017 North Bay Fires") to avoid zero-variance or missing data bias.
> - Police Use of Force (`hrt5-562g`) covers 2016-2022 and will span all six historical smoke events (2017-2021).
>
> **Model C Specification & Weather Controls:**
> - Regressions will incorporate SFO airport daily weather summaries (TMAX, TMIN, precipitation, wind speed, and mean temperature) as controls.
> - Observations with missing weather values will be omitted from the OLS model estimation.
>
> **Privacy Constraints:**
> - Outputs will contain only aggregate regression coefficients and model fit statistics.
> - No row-level coordinates or sensitive note text will be stored or exported.

## Open Questions

- The panels are usable, but the implementation must include a pre-regression feasibility screen before estimating every outcome. DV incident outcomes and Use of Force outcomes are sparse, so some specifications may need to be marked `not_estimated_sparse_outcome` rather than forced through OLS.
- Weather controls are required for the preferred Model C-style specification, but the newly created panels do not currently contain weather columns. The regression script must load/merge the NOAA SFO weather cache directly, and must record exact weather coverage and any rows dropped due to missing weather.

## Proposed Changes

We will introduce a new python script to run these regressions, save outputs, generate coefficient plots, and compile a regression memo.

### 1. Regression Script

#### [NEW] [run_additional_event_regressions.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/run_additional_event_regressions.py)
This script will:
1. Load NOAA weather cache from `pilot_911_dv/source_data/noaa_weather/USW00023234/` and aggregate daily weather values.
2. Load the three panel CSVs:
   - `incidents_district_day_panel.csv`
   - `stops_district_day_panel.csv`
   - `uof_district_day_panel.csv`
3. Merge weather controls with each panel on `date`. Do not assume weather columns already exist in the panel CSVs.
4. Apply sample filters:
   - Drop 2017 events for Incident Reports and Stops.
   - Keep all events for Use of Force.
   - Preserve the original event-window coverage metadata in the output so a reader can see which datasets cover four events versus six events.
5. Run a pre-regression feasibility screen for each dataset/outcome/specification:
   - `n_obs`
   - `n_dates`
   - `n_date_clusters`
   - `n_event_labels`
   - number and share of nonzero outcome cells
   - exposure-bin support for moderate, severe, and extreme smoke
   - whether the outcome varies within event-by-supervisor-district cells
   - a status flag: `estimated`, `not_estimated_all_zero`, `not_estimated_sparse_outcome`, `not_estimated_collinear`, or `error`
6. Estimate daily supervisor-district panel regressions using `statsmodels.api.OLS` for feasible outcomes. Treat all listed measures as outcomes, not controls:
   - **Incidents**: `total_incidents`, `distinct_incidents`, `dv_incidents`, `distinct_dv_incidents`, `larceny_theft`, `assault`, `burglary`, `motor_vehicle_theft`.
   - **Stops**: `total_stops`, `distinct_stops`, `discretionary_stops`, `citation_count`, `arrest_count`, `warning_count`.
   - **Use of Force**: outcomes: `total_uof_rows`, `distinct_uof_incidents`.
7. Use exposure variables: `is_moderate_smoke`, `is_severe_smoke`, `is_extreme_smoke` (reference: clean/moderate days, AQI <= 100).
8. Apply fixed effects: event-by-supervisor-district FE, day-of-week DOW FE, month-year MY FE.
9. Cluster standard errors at the date level. If date-clustered covariance fails or is numerically unstable, write an explicit `standard_error_method` and `warning` field; do not silently substitute another method.
10. Save outputs:
   - CSV coefficients: `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/outputs/additional_regression_coefficients.csv`
   - CSV feasibility/model summary: `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/outputs/additional_regression_model_summary.csv`
   - JSON metadata: `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/outputs/additional_regression_metadata.json`
11. Generate coefficient plots:
    - `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/plots/additional_regression_incidents.png`
    - `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/plots/additional_regression_stops.png`
    - `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/plots/additional_regression_uof.png`

### 2. Documentation and Reports

#### [NEW] [additional_regression_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/additional_regression_report.md)
Write a comprehensive report explaining:
1. Executive summary of regression results for each panel.
2. Model C specifications and fixed effects construction.
3. Tabular coefficient estimates, standard errors, p-values, t-stats, and R-squared values.
4. Discussion of findings using descriptive non-causal language.
5. Interpretation of the geocoded DV incident reports results bypassing the CAD spatial redaction wall.
6. A clearly labeled feasibility section that distinguishes strong outcomes (high support), sparse outcomes (interpret cautiously), and outcomes not estimated.
7. A dataset-scope warning: Incident Reports and Stop Data are 2018-2021 only in this event design, while Use of Force spans 2017-2021.

---

## Verification Plan

### Automated Tests
- Run the new regression script:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/run_additional_event_regressions.py
  ```
- Run the project harness validation to verify Obsidian formatting, privacy compliance, and check for credentials leak:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
  ```
- Run pytest suite:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```

### Manual Verification
- Review the generated report and plots to verify clarity, correctness of standard error clustering, and ensure only Obsidian-safe math delimiters (`$...$`, `$$...$$`) are used.
- Confirm `additional_regression_coefficients.csv`, plots, and report contain no raw coordinates, raw notes, API credentials, or local absolute source-data paths.
- Confirm sparse/null outcomes are not overinterpreted as substantive null evidence.
