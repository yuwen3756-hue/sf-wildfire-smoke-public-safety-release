# Milestone: SFFD/EMS Reconciliation Trial

## Date
2026-05-30

## Stage
Cross-stream infrastructure-control trial

## Key Outputs
- `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_sffd-ems-reconciliation/`
- `pilot_911_dv/src/build_sffd_ems_reconciliation_trial.py`

## Interpretation
The project added DataSF Fire/EMS dispatched calls (`nuek-vuh3`) as a parallel administrative dispatch stream for the September 2020 Orange Sky window. The trial pairs the existing cached police CAD stream (`2zdj-bwza`) with a minimal cached SFFD/EMS extract and aggregates both to daily city-level reported calls for service.

The SFFD/EMS source is response-level: multiple unit rows may share one DEM `call_number`. The trial therefore uses call-level de-duplicated counts as the main outcomes and retains unit-response row counts as diagnostics.

First-pass window means using the incoming framework's September 10-14, 2020 event window:
- Police reported calls: 1,675.4 pre-event, 1,613.0 event, 1,721.2 post-event.
- Fire/EMS reported calls: 378.9 pre-event, 348.0 event, 384.2 post-event.
- Medical/respiratory proxy calls: 319.4 pre-event, 299.4 event, 327.3 post-event.

This first pass does not show an SFFD/EMS reported-call surge during September 10-14. It instead suggests that the infrastructure-control hypothesis needs a more refined Fire/EMS outcome, a different event-window alignment, row-level unit-burden specifications, or linkage to external health/emergency-department evidence before it can support a positive EMS surge claim.

## Remaining Risks
- `Respiratory Distress` is not a common standalone SFFD `call_type` in the cached extract; the current medical/respiratory proxy is dominated by `Medical Incident` and `Alarms`.
- The new framework uses September 10-14, while older Orange Sky code often used September 10-15.
- Daily city-level Fire/EMS counts may miss acuity, transport, hospital, or triage intensity.
- Fire/EMS rows are unit responses, so call-level and unit-response interpretations must remain separate.

## Next Action
Add sensitivity trials for September 10-15, unit-response burden, `call_type_group` severity, transport/hospital timing fields, and external OEHHA or hospital/ED aggregate evidence before using the SFFD/EMS stream as a positive infrastructure-control claim.
