# Antigravity Task: 2020 San Francisco Wildfire-Smoke Extension

## Objective
Extend the current public 911/CAD domestic-violence pilot from the weak 2024 AQI example to a stronger San Francisco wildfire-smoke episode around September 2020.

The goal is still a pilot and diagnostic exercise, not a causal paper. The immediate research question is:

> Can the public San Francisco CAD call log support a descriptive before/during/after analysis of DV-related calls around the September 2020 wildfire-smoke event, using EPA county-level AQI as the first-pass exposure measure?

## Motivation
The 2024 pilot worked technically but was weak substantively:
- Only 64 CAD days were downloaded, from 2024-01-01 to 2024-03-04.
- Only 7 PM2.5 AQI > 50 days appeared in that CAD window.
- No AQI > 100 days appeared in 2024 SF county AQI.

Pre-checks show 2020 is much better:
- SF dataset `2zdj-bwza` contains 649,373 calls in 2020.
- September 2020 contains 51,378 calls.
- September 1-15, 2020 contains 25,115 calls.
- EPA SF county AQI has a severe PM2.5 episode:
  - 2020-09-10: AQI 198, Unhealthy
  - 2020-09-11: AQI 223, Very Unhealthy
  - 2020-09-12: AQI 179, Unhealthy
  - 2020-09-13: AQI 190, Unhealthy
  - 2020-09-14: AQI 190, Unhealthy

## Required implementation

Create a parameterized 2020 extension without breaking the existing 2024 pilot. Put generated experiment artifacts under:

```text
pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/
```

Shared reusable code may remain in `pilot_911_dv/src/`.

Recommended new or modified files:

```text
pilot_911_dv/
  experiments/
    sf_2020-08-01_2020-10-15_wildfire_smoke/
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
  src/
    download_2020_smoke.py
    build_2020_smoke_panel.py
    audit_2020_smoke_outputs.py
```

You may instead refactor existing scripts to accept year/window parameters, but keep the 2024 outputs intact and reproducible.

## Required date windows

Primary CAD download window:
- `2020-08-01T00:00:00` through `2020-10-15T23:59:59`

Event definitions:
- `orange_sky_day`: `date == 2020-09-09`
- `smoke_unhealthy_day`: AQI > 100 and defining parameter is PM2.5
- `smoke_moderate_plus_day`: AQI > 50 and defining parameter is PM2.5
- `event_window`: dates from `2020-09-10` through `2020-09-14`
- `relative_day`: integer days relative to `2020-09-10`

## Required outputs and diagnostics

The daily panel must contain:
- `date`
- `total_calls`
- `structured_dv_calls`
- `notes_dv_calls`
- `combined_dv_calls`
- `non_missing_notes_count`
- `redacted_notes_count`
- `share_non_missing_notes`
- `share_redacted_notes`
- `aqi`
- `aqi_category`
- `defining_parameter`
- `pm25_aqi`
- `orange_sky_day`
- `smoke_moderate_plus_day`
- `smoke_unhealthy_day`
- `event_window`
- `relative_day`
- `day_of_week`

Report these diagnostics in `run_manifest_2020_smoke.json`, `audit_2020_smoke_report.json`, and `research_memo_2020_smoke.md`:
- `n_rows_sf_2020_window`
- `date_min_sf_2020_window`
- `date_max_sf_2020_window`
- `notes_nonmissing_rate`
- `notes_redacted_rate`
- `structured_dv_count`
- `notes_dv_count`
- `combined_dv_count`
- `notes_only_dv_count`
- `structured_only_dv_count`
- `n_days_daily_panel`
- `aqi_merge_rate`
- `max_aqi_window`
- `n_pm25_moderate_plus_days`
- `n_pm25_unhealthy_days`
- `mean_combined_dv_pre_event`
- `mean_combined_dv_event_window`
- `mean_combined_dv_post_event`
- `mean_total_calls_pre_event`
- `mean_total_calls_event_window`
- `mean_total_calls_post_event`

## Analysis expectations

Produce descriptive analysis only:
- Daily line plot of combined DV calls and AQI around 2020-08-01 to 2020-10-15.
- Highlight `2020-09-09` and shade `2020-09-10` to `2020-09-14`.
- Bar or point plot of mean DV calls before, during, and after the smoke event.
- Optional residualized plot after subtracting day-of-week means. This is preferred if simple to implement.

Do not claim causality. Use language like:
- "descriptive pattern"
- "event-window comparison"
- "consistent with / not consistent with"
- "requires controls and stronger design"

Avoid language like:
- "smoke caused"
- "effect of smoke"
- "impact estimate"
- "treatment effect"

## Privacy and sensitivity rules

- Do not print or save full raw call notes in final outputs.
- Do not include raw note examples in the memo.
- Processed classified output should drop raw note columns, as in the 2024 pipeline.
- If examples are necessary, use short redacted snippets or hashed row IDs only.

## Acceptance criteria

The task is complete only if:
- 2020 SF CAD calls are downloaded for the required window.
- 2020 EPA daily AQI is downloaded and filtered to San Francisco county.
- The 2020 schema report confirms `call_type_original_notes` exists or documents any absence.
- The same DV classifier flags are generated.
- The 2020 daily panel is continuous from 2020-08-01 to 2020-10-15.
- AQI merges without duplicate dates and has a merge rate above 95%.
- The panel includes at least one AQI > 100 PM2.5 day.
- The smoke event window includes 2020-09-10 through 2020-09-14.
- Contract tests in `tests/test_2020_smoke_panel.py` pass.
- `audit_2020_smoke_outputs.py` runs and writes zero critical warnings.
- `research_memo_2020_smoke.md` avoids causal claims and raw sensitive notes.

## Coordinator caveats to preserve

- This remains public redacted/suppressed CAD data.
- County-level AQI is still coarse.
- September 2020 overlaps with COVID-era behavior and reporting changes.
- Heat, weekday, holidays, seasonality, mobility, lockdown rules, and enforcement patterns are confounders.
- Manual validation of notes-only DV flags remains necessary, especially broad `ro` matches.
