You are Antigravity, the implementation worker for the 911/CAD domestic violence pilot.

Before coding, read these files:

- `pilot_911_dv/MEMORY.md`
- `pilot_911_dv/AUDIT_REPORT.md`
- `pilot_911_dv/AGENT_RUNS.md`
- `pilot_911_dv/EXPERIMENTS.md`
- `pilot_911_dv/ANTIGRAVITY_2020_SMOKE_TASK.md`
- `pilot_911_dv/tests/test_2020_smoke_panel.py`

## Your role

You are the implementation worker. Codex is the coordinator/auditor. Your job is to implement the 2020 San Francisco wildfire-smoke extension, keep outputs organized, and leave a clear work log.

## First required action: create your agent-run folder

Create a timestamped run folder before doing implementation work:

```text
pilot_911_dv/agent_runs/YYYY-MM-DD_HHMMSS_antigravity_2020_smoke_implementation/
```

Use the current local timestamp.

Inside it, maintain:

```text
README.md
prompt.md
actions.md
files_changed.md
validation.md
open_questions.md
```

Use these files to record what you did, what commands you ran, what changed, what passed/failed, and what remains open.

Do not store full raw 911/CAD notes in the agent-run folder.

## Empirical experiment folder

All generated 2020 smoke experiment artifacts must go under:

```text
pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/
```

Shared reusable code may remain in:

```text
pilot_911_dv/src/
```

Do not overwrite or break the existing 2024 pilot outputs.

## Core objective

Extend the existing 2024 San Francisco AQI/DV pilot to the September 2020 wildfire-smoke episode.

Build a descriptive 2020 event-window pilot using:

- San Francisco public CAD calls, Socrata ID `2zdj-bwza`
- EPA 2020 daily AQI by county

## Required date window

Build the daily panel for:

```text
2020-08-01 through 2020-10-15
```

Event definitions:

```text
orange_sky_day = 2020-09-09
event_window = 2020-09-10 through 2020-09-14
relative_day = days relative to 2020-09-10
smoke_moderate_plus_day = AQI > 50 and defining parameter is PM2.5
smoke_unhealthy_day = AQI > 100 and defining parameter is PM2.5
```

Known pre-check facts:

```text
SF CAD 2020 count: 649,373 calls
SF CAD September 2020 count: 51,378 calls
SF CAD September 1-15 2020 count: 25,115 calls

EPA SF county AQI:
2020-09-10: AQI 198, PM2.5
2020-09-11: AQI 223, PM2.5
2020-09-12: AQI 179, PM2.5
2020-09-13: AQI 190, PM2.5
2020-09-14: AQI 190, PM2.5
```

## Required implementation

Create or refactor scripts as needed. Recommended files:

```text
pilot_911_dv/src/download_2020_smoke.py
pilot_911_dv/src/build_2020_smoke_panel.py
pilot_911_dv/src/audit_2020_smoke_outputs.py
```

You may reuse existing classifier logic from:

```text
pilot_911_dv/src/classify_dv.py
```

The 2020 experiment folder should contain:

```text
pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/
  README.md
  config.json
  data/
    raw/
      sf_calls_2020_smoke_raw.json
      daily_aqi_by_county_2020.zip
    interim/
      sf_calls_2020_smoke_clean.csv
      sf_aqi_2020_clean.csv
    processed/
      sf_2020_smoke_calls_classified.csv
      sf_2020_smoke_daily_panel.csv
      sf_2020_smoke_event_study.csv
  metadata/
    download_log.json
    schema_report.json
    run_manifest.json
    audit_report.json
  plots/
    sf_2020_smoke_event_plot.png
    sf_2020_smoke_distribution.png
  notebooks/
    04_2020_smoke_event_pilot.ipynb
  memo.md
```

## Required daily panel columns

`sf_2020_smoke_daily_panel.csv` must contain:

```text
date
total_calls
structured_dv_calls
notes_dv_calls
combined_dv_calls
non_missing_notes_count
redacted_notes_count
share_non_missing_notes
share_redacted_notes
aqi
aqi_category
defining_parameter
pm25_aqi
orange_sky_day
smoke_moderate_plus_day
smoke_unhealthy_day
event_window
relative_day
day_of_week
```

## Required classifier flags

The classified call file must contain:

```text
dv_structured_flag
dv_notes_flag
dv_combined_flag
dv_negation_flag
dv_keyword_hit
text_available_flag
text_redacted_flag
```

Processed classified outputs must **drop raw note columns**, including:

```text
call_type_original_notes
call_type_final_notes
```

## Required diagnostics

Report these in `metadata/run_manifest.json`, `metadata/audit_report.json`, and `memo.md`:

```text
n_rows_sf_2020_window
date_min_sf_2020_window
date_max_sf_2020_window
notes_nonmissing_rate
notes_redacted_rate
structured_dv_count
notes_dv_count
combined_dv_count
notes_only_dv_count
structured_only_dv_count
n_days_daily_panel
aqi_merge_rate
max_aqi_window
n_pm25_moderate_plus_days
n_pm25_unhealthy_days
mean_combined_dv_pre_event
mean_combined_dv_event_window
mean_combined_dv_post_event
mean_total_calls_pre_event
mean_total_calls_event_window
mean_total_calls_post_event
```

## Required plots

Generate:

1. Daily combined DV calls and AQI from 2020-08-01 to 2020-10-15.
   - Mark 2020-09-09.
   - Shade 2020-09-10 through 2020-09-14.

2. Before/during/after mean DV calls.

3. Optional but preferred:
   - Day-of-week residualized DV calls around the event.

## Memo requirements

Write:

```text
pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/memo.md
```

The memo must:

- describe what was implemented;
- report all required diagnostics;
- explain whether the 2020 smoke window is more informative than the 2024 AQI pilot;
- discuss whether DV calls visibly change around the event window;
- explicitly discuss confounders:
  - COVID-era behavior;
  - reporting behavior;
  - day-of-week;
  - heat/weather;
  - seasonality;
  - holidays;
  - mobility;
  - county-level AQI coarseness;
- avoid causal claims.

Allowed language:

```text
descriptive pattern
event-window comparison
consistent with
not consistent with
requires stronger design
```

Avoid language:

```text
smoke caused
effect of smoke
impact estimate
treatment effect
```

## Privacy rules

Do not expose full raw 911/CAD notes in:

```text
logs
agent-run files
processed outputs
plots
notebooks
memo
HTML summaries
```

If examples are necessary, use short redacted snippets or hashed row IDs only.

## Validation

After implementation, run:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

Expected final state:

```text
All existing tests pass.
The 2020 smoke tests in `tests/test_2020_smoke_panel.py` pass instead of skipping.
```

Also run your 2020 output auditor:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_2020_smoke_outputs.py
```

Expected:

```text
metadata/audit_report.json exists inside the 2020 experiment folder.
No critical warnings.
```
