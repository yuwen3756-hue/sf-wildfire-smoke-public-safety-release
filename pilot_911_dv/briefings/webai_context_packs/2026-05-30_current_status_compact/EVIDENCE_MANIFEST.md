# Evidence Manifest

## Pack Contents

### Context
- `context/shared_webai_memory_snapshot.md`: compact privacy-safe project memory as of 2026-05-30.
- `context/knowledge_graph_snapshot.md`: broader milestone and hypothesis graph; use only if needed.

### Tables
- `tables/ems_reconciliation_window_summary.csv`: police, Fire/EMS, and medical/respiratory window means.
- `tables/ems_bundling_window_summary.csv`: Fire/EMS response rows per unique DEM call number.
- `tables/hourly_saturation_summary.csv`: hourly CAD-created administrative row diagnostics.
- `tables/weather_context_summary.csv`: SFO NOAA temperature summary.

### Report Snapshots
- `key_reports/sffd_ems_diagnostics_report.md`: SFFD/EMS diagnostics source of record.
- `key_reports/01_full_cad_classification_and_workload_report.md`: professor-facing report snapshot with the cross-stream appendix.

## Key Source Paths Outside This Pack
- SFFD/EMS build script: `pilot_911_dv/src/build_sffd_ems_reconciliation_trial.py`
- SFFD/EMS experiment folder: `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_sffd-ems-reconciliation/`
- Release package folder: `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/`
- Project memory folder: `pilot_911_dv/memory/`

## Key Results to Preserve
- Event-window Fire/EMS reported calls are lower than pre- and post-event means.
- Average Fire/EMS unit-response bundling is nearly flat across windows.
- Combined hourly administrative rows do not show a clean rigid ceiling.
- SFO mean daily maximum temperature drops from 87.4 F in September 5-9 to 70.6 F in September 10-14.
- The professor-facing interpretation should emphasize denominator sensitivity and ground-cooling context.

## Known Limitations
- CAD records cannot observe unanswered, dropped, or busy-signal 911 calls.
- SFO temperature is a ground-weather proxy, not direct surface-radiation or vertical smoke-profile evidence.
- City-level daily Fire/EMS counts may miss acuity, transport, hospital, triage, and treatment intensity.
- September 10-14 is the incoming SFFD/EMS framework window; older Orange Sky code often used September 10-15.
- COVID-era mobility, Labor Day timing, weather, AQI coarseness, seasonality, and reporting behavior remain important confounders.

