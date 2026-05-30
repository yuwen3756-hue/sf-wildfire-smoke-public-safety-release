# Milestone: SFFD/EMS Diagnostics Extension

## Date
2026-05-30

## Stage
Internal diagnostic extension for the SFFD/EMS reconciliation trial

## Key Outputs
- `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_sffd-ems-reconciliation/reports/sffd_ems_diagnostics_report.md`
- `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_sffd-ems-reconciliation/outputs/tables/ems_bundling_window_summary.csv`
- `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_sffd-ems-reconciliation/outputs/tables/hourly_saturation_summary.csv`
- `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_sffd-ems-reconciliation/outputs/tables/weather_context_summary.csv`

## Interpretation
The SFFD/EMS trial now includes internal diagnostics suggested by the external critique:
- Incident bundling / unit burden: Fire/EMS mean response rows per unique DEM `call_number` is nearly flat across windows (2.033 pre-event, 2.037 event, 2.029 post-event). This does not support a strong average bundling explanation, although the event window contains the largest single bundled call in the 76-day envelope (35 unit-response rows).
- Hourly saturation shape: Combined hourly administrative records are lower in the event window and do not show a clean rigid ceiling in CAD-created records. True switchboard saturation cannot be verified from CAD alone because unanswered or dropped calls do not create CAD rows.
- Weather context: The cached SFO NOAA weather data show a sharp ground-temperature drop. Mean daily maximum temperature falls from 87.4 F during September 5-9 to 70.6 F during September 10-14, consistent with the proposed cooling / solar-shield context for lower reported Fire/EMS call volumes.

## Remaining Risks
- Mobility-freeze claims require external mobility data and remain untested in this diagnostic extension.
- OEHHA, emergency-department, or hospital-utilization claims require external health data and remain untested here.
- Fire/EMS call-level and unit-response-row outcomes must remain separate.

## Next Action
Use the diagnostics report as the appendix-facing version of the SFFD/EMS reconciliation trial, emphasizing that the strongest internal support is the weather-context explanation, not a proven EMS surge or proven switchboard saturation.
