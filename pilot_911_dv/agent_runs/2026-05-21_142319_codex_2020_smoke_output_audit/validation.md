# Validation

## Pytest

```text
27 passed
```

The expanded harness now includes:
- 2020 smoke panel checks;
- classifier checks;
- daily panel checks;
- broader privacy scans across root outputs, experiment outputs, and agent-run logs;
- project-convention checks for `source_data/`, `experiments/`, and `agent_runs/`;
- schema checks.

## Briefing validation

- `sf_cad_epa_aqi_big_picture.ipynb` is valid JSON.
- The briefing Markdown files passed the Obsidian delimiter scan.

## Output Auditor

The existing 2020 audit report reports zero warnings.

## Key diagnostics

- `n_rows_sf_2020_window`: 128,437
- `n_days_daily_panel`: 76
- `aqi_merge_rate`: 100%
- `max_aqi_window`: 223
- `n_pm25_unhealthy_days`: 8
- `mean_combined_dv_pre_event`: 15.35
- `mean_combined_dv_event_window`: 14.40
- `mean_combined_dv_post_event`: 16.84
- `mean_total_calls_pre_event`: 1675.38
- `mean_total_calls_event_window`: 1613.00
- `mean_total_calls_post_event`: 1721.19
