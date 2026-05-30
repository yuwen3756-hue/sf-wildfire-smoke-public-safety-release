# Files Changed

- Run: `2026-05-28_130553_antigravity_orange_sky_micro_dynamics_coordination`
- Status: Completed

## Modified Source Code & Configurations
- [build_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py): Added reallocation provenance, new v0.3 outputs, updated report text, and manifest generation logic.
- [audit_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py): Added v0.3 validation, reallocation bounds check, distribution count checks, and live dashboard checks.
- [requirements.txt](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/requirements.txt): Declared `Markdown>=3.6` dependency.

## New Source Code & Dashboard Scripts
- [generate_micro_dynamics_dashboard.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/generate_micro_dynamics_dashboard.py): Live real-time update dashboard CLI tool (`--once`, `--watch`, `--interval-seconds`).

## New Output CSVs (in Experiment Directory)
All files are under `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/`:
- `outputs/reallocation_crosswalk_v03.csv`: Reallocation rule metadata and moved counts.
- `outputs/reallocated_first_order_distribution_v03.csv`: Before/after operational call counts.
- `outputs/not_classifiable_secondary_reason_by_window.csv`: Reasons for not-classifiable calls.
- `outputs/not_classifiable_secondary_reason_by_structured_desc_top100.csv`: Top descriptions of unclassifiable calls.
- `outputs/dv_denominator_sensitivity_v03.csv`: DV positive share sensitivities under new v0.3 denominators.

## New Live Dashboard Reports
- `reports/micro_dynamics_live_dashboard.md`
- `reports/micro_dynamics_live_dashboard.html`
- `metadata/micro_dynamics_dashboard_status.json`

## Modified Experiment Reports
- `reports/professor_micro_dynamics_report.md`
- `reports/professor_micro_dynamics_report.html`
- `metadata/run_manifest.json`
