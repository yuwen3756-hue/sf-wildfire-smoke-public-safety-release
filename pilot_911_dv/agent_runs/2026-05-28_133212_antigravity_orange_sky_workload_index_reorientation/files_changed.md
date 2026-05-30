# Files Changed

- Run: `2026-05-28_133212_antigravity_orange_sky_workload_index_reorientation`
- Status: Completed

## Modified Scripts & Reports
- [build_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py): Calculated composite workload/strain index and generated new CSVs/plots.
- [generate_micro_dynamics_dashboard.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/generate_micro_dynamics_dashboard.py): Added workload index components to the live dashboard.
- [audit_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py): Added audit checks for workload CSV files, plots, and totals.
- [professor_micro_dynamics_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/professor_micro_dynamics_report.md) (and HTML): Pivoted narrative to focus on police operational workload.

## New Workload CSV Outputs
All files are under `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/`:
- `outputs/workload_index_hourly.csv`
- `outputs/workload_index_daily.csv`
- `outputs/workload_index_by_window.csv`
- `outputs/workload_components_by_window.csv`
- `outputs/workload_dv_overlay.csv`

## New Workload Plots
- `plots/workload_index_daily.png`
- `plots/workload_components_by_window.png`
- `plots/workload_vs_dv_overlay.png`
- `plots/workload_vs_not_classifiable.png`

## Updated Live Dashboard Reports
- `reports/micro_dynamics_live_dashboard.md`
- `reports/micro_dynamics_live_dashboard.html`
- `metadata/micro_dynamics_dashboard_status.json`
- `metadata/run_manifest.json`
