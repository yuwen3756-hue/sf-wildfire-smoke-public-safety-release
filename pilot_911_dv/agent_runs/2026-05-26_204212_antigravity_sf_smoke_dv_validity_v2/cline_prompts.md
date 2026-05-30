# Cline Workhorse Prompts: SF Smoke-DV Measurement Validity Pack v2

Execute these 6 narrow tasks in sequence. Do not combine tasks or perform broad refactors. Maintain strict compliance with all privacy and language rules.

---

## Subtask 1: Initialize Experiment and Rebuild Event Registry with Text Diagnostics

### Role
You are Cline, the workhorse implementer. Execute only the narrow task below. Use the existing project structure and avoid broad refactors.

### Task
Initialize the v2 experiment directory and implement text availability diagnostics.

### Inputs
- EPA daily PM2.5 AQI cache: `pilot_911_dv/source_data/epa_aqi/daily_aqi_by_county_{year}.zip` (2017-2024)
- Socrata CAD JSON cache: `pilot_911_dv/source_data/socrata/sf_2zdj-bwza/{year}/calls_*.json` (continuous CAD windows)
- Reference config: `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/config.json`

### Outputs
- Compliant Experiment Directory: `pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/` with subdirectories `data/raw`, `data/interim`, `data/processed`, `plots`, `notebooks`, `metadata`
- Basic configurations: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/config.json` and `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/README.md`
- Source file: `pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py` (updated to include text diagnostics logic)
- Text diagnostics file: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/text_availability_diagnostics.csv`

### Exact Columns & Schema for `text_availability_diagnostics.csv`
- `event_label` (string, e.g. `"September 2020 Orange Sky"`)
- `event_start` (string, YYYY-MM-DD)
- `event_end` (string, YYYY-MM-DD)
- `pre_text_available_rate` (float, `non_missing_notes_count / total_calls` in the 30-day pre-event window)
- `event_text_available_rate` (float, rate during the event window)
- `post_text_available_rate` (float, rate in the 30-day post-event window)
- `pre_suppressed_note_rate` (float, `redacted_notes_count / total_calls` in pre-window)
- `event_suppressed_note_rate` (float, rate during event window)
- `post_suppressed_note_rate` (float, rate in post-window)
- `pre_notes_dv_rate_given_text` (float, `notes_dv_calls / non_missing_notes_count` in pre-window)
- `event_notes_dv_rate_given_text` (float, rate during event window)
- `post_notes_dv_rate_given_text` (float, rate in post-window)

### Privacy Constraints
- **CRITICAL:** Do not copy or store raw CAD notes (`call_type_original_notes` or `call_type_final_notes`) in intermediate or final output files. Drop all string notes columns entirely.

### Test Expectations
- `text_available_rate` + `suppressed_note_rate` must be less than or equal to 1.0.
- All rates must be bounded in $[0, 1]$.

### Validation Command
Run the unit test suite and verify the check harness passes:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```

---

## Subtask 2: Outcome Decomposition & Share Calculations

### Role
You are Cline, the workhorse implementer. Execute only the narrow task below.

### Task
Decompose reported call outcomes and compute share variables in the daily panels.

### Inputs
- Socrata CAD JSON cache files.
- `pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py`

### Outputs
- Processed Daily Panels: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/event_daily_panels.csv`
- Processed Registry: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/historical_event_registry.csv`

### Exact Columns & Schema for `event_daily_panels.csv`
- `date` (string, YYYY-MM-DD)
- `total_calls` (int)
- `direct_dv_calls` (int, sum of rows where structured dispatch code ends with `" DV"`)
- `notes_only_dv_calls` (int, sum of rows where notes-based classifier flag is `1` and structured code is NOT DV)
- `combined_dv_calls` (int, sum of rows where structured DV is `1` OR notes DV is `1`)
- `ro_calls` (int, sum of rows where notes restraining order flag is `1`)
- `dv_share_total` (float, `combined_dv_calls / total_calls`)
- `direct_dv_share_total` (float, `direct_dv_calls / total_calls`)
- `ro_share_total` (float, `ro_calls / total_calls`)
- Negative controls: `traffic_calls`, `theft_calls`, `alarm_calls`, `noise_calls`, `suspicious_calls`, `welfare_calls` (all int)

### Notes Selection Handling
- **CRITICAL:** Missing or blank notes must NOT be coded as non-DV. If `text_available_flag == 0`, notes-only classifier flag must evaluate to null or be handled separately, rather than treating missing notes as "no DV language found".

### Privacy Constraints
- No raw notes columns.

### Test Expectations
- `direct_dv_calls` + `notes_only_dv_calls` must exactly equal `combined_dv_calls`.
- All share rates must be bounded in $[0, 1]$.

### Validation Command
Run the unit test suite:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

---

## Subtask 3: Matched Placebos & Same-Calendar Date Controls

### Role
You are Cline, the workhorse implementer. Execute only the narrow task below.

### Task
Implement matched day-of-week placebo windows and same-calendar-date controls to calculate empirical V-score percentiles.

### Inputs
- `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/event_daily_panels.csv`
- `pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py`

### Outputs
- Matched Placebos Distribution: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/matched_placebo_distributions.csv`
- Calendar Placebo Panel: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/calendar_placebo_panel.csv`

### Exact Columns & Schema
- `matched_placebo_distributions.csv`:
  - `event_label` (string)
  - `placebo_start_date` (string, YYYY-MM-DD)
  - `placebo_end_date` (string, YYYY-MM-DD)
  - `placebo_duration` (int, number of days)
  - `placebo_v_score` (float)
  - `is_weekend_match` (boolean)
- `calendar_placebo_panel.csv`:
  - `event_label` (string)
  - `year` (int)
  - `control_start_date` (string, YYYY-MM-DD)
  - `control_end_date` (string, YYYY-MM-DD)
  - `control_v_score` (float)

### Placebo Matching Logic
- **Matched Placebos:** Placebo windows must match the duration and day-of-week composition of each real event. Slide these windows within the wildfire season (August 1 to October 15) across all years, excluding real smoke days and holidays (Labor Day, Thanksgiving-adjacent, etc.).
- **Calendar Placebos:** Compare each real event against the same calendar dates in all other non-smoke years.
- Calculate empirical p-values (the fraction of placebo V-scores exceeding the real event V-score) for both approaches and append them to `data/processed/historical_event_registry.csv`.

### Validation Command
Run the unit test suite:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

---

## Subtask 4: Stacked Specificity & Cumulative Event-Plus-Post Totals

### Role
You are Cline, the workhorse implementer. Execute only the narrow task below.

### Task
Implement stacked specificity regressions using statsmodels and compute cumulative event-plus-post totals.

### Inputs
- `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/event_daily_panels.csv`
- `pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py`

### Outputs
- Regression Metrics: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/metadata/specificity_regression.json`
- Cumulative Outcomes: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/cumulative_outcomes.csv`

### Regression Specification
Using `statsmodels.api.OLS` or formula `smf.ols`, estimate:
$$Y_{ct} = \beta Smoke_t \times Domestic_c + \alpha_c + \delta_t + \epsilon_{ct}$$
where:
- $c$ denotes call category (Domestic: DV, RO; Controls: Traffic, Theft, Alarm, Noise, Suspicious, Welfare)
- $t$ denotes day
- $Domestic_c$ is a dummy for domestic categories
- $Smoke_t$ is an indicator for the event window
- $\alpha_c$ are category fixed effects
- $\delta_t$ are date fixed effects

### Exact Columns & Schema
- `specificity_regression.json`:
  - `event_label` (string)
  - `beta_coefficient` (float)
  - `standard_error` (float)
  - `p_value` (float)
  - `n_observations` (int)
- `cumulative_outcomes.csv`:
  - `event_label` (string)
  - `outcome_name` (string)
  - `pre_window_cumulative` (int, cumulative sum over 30 days pre)
  - `event_window_cumulative` (int, cumulative sum over event)
  - `post_window_cumulative` (int, cumulative sum over 30 days post)
  - `event_plus_post14_cumulative` (int, cumulative sum over event window + 14 days post)
  - `event_plus_post30_cumulative` (int, cumulative sum over event window + 30 days post)

### Constraints
- Same as Subtask 1.
- Statsmodels (version 0.14.2) is environment-provided in the Anaconda environment. Treat it as environment-provided; do not modify pilot_911_dv/requirements.txt.

### Validation Command
Run the unit test suite:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```


---

## Subtask 5: V-Score Specification Sensitivity Matrix

### Role
You are Cline, the workhorse implementer. Execute only the narrow task below.

### Task
Implement a multidimensional sensitivity grid for the V-score.

### Inputs
- `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/event_daily_panels.csv`
- `pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py`

### Outputs
- Sensitivity Grid: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/vscore_sensitivity_grid.csv`

### Exact Columns & Schema for `vscore_sensitivity_grid.csv`
- `event_label` (string)
- `pre_days` (int: 7, 14, 21, 30 days)
- `post_days` (int: 3, 7, 14, 30 days)
- `smoothing_window` (int: 1 [none], 3 [3-day centered], 7 [7-day centered])
- `aqi_threshold` (int: 75, 100, 150)
- `outcome_name` (string: levels, normalized levels, share of total CAD)
- `v_score` (float)

### Test Expectations
- Grid contains all combinations of parameters ($4 \times 4 \times 3 \times 3 \times 3 = 432$ rows per event).

### Validation Command
Run the unit test suite:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

---

## Subtask 6: Report Generation, Notebook, and Auditor Checks

### Role
You are Cline, the workhorse implementer. Execute only the narrow task below.

### Task
Write final experiment reports, memo, notebooks, and verification tests.

### Inputs
- All processed tables from Subtasks 1–5.
- Reference auditor: `pilot_911_dv/src/audit_sf_smoke_recurrence.py`

### Outputs
- Memo: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/memo.md`
- README: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/README.md`
- Notebook: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/notebooks/07_sf_smoke_dv_validity_v2.ipynb`
- Audit script: `pilot_911_dv/src/audit_sf_smoke_dv_validity_v2.py`
- Audit report: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/metadata/audit_report.json`

### Required Contents
- Write a unified "minimum credible evidence" summary table in `memo.md` and `README.md` containing:
  - Event name
  - Baseline V-score
  - Matched placebo p-value/percentile
  - Calendar placebo V-score (mean and percentile)
  - Domestic-specificity stacked coefficient ($\beta$) and p-value
  - Text-availability change during event (coefficient and p-value)
  - Window sensitivity range (min/max V-score)
- Generate overlays plots in `plots/` and notebook `notebooks/07_sf_smoke_dv_validity_v2.ipynb` replicating the tables and figures.
- The auditor script `audit_sf_smoke_dv_validity_v2.py` must check for v2-specific file outputs, zero raw notes, and strict non-causal language constraints.

### Constraints
- Zero raw notes columns.
- Math blocks must use dollar-sign delimiters only.
- Descriptive language only (no causal terms).

### Validation Command
Run the build auditor and check project harness:
```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_dv_validity_v2.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```
