# Current Status Brief

## Status Date
2026-05-30

## One-Sentence State
The project has moved from a narrow smoke-DV event-window question toward a public-safety measurement-system design, with the latest SFFD/EMS reconciliation showing cross-stream reported-call contraction and a weather-context denominator explanation rather than a simple EMS surge or proven dispatch saturation mechanism.

## Current Source-of-Record Reports
- Professor-facing release report: `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/01_full_cad_classification_and_workload_report.md`
- SFFD/EMS diagnostics report: `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_sffd-ems-reconciliation/reports/sffd_ems_diagnostics_report.md`
- Shared memory: `pilot_911_dv/memory/shared_webai_memory.md`

## Main Empirical Backbone
1. Orange Sky first-order NLP dataset v0.3:
   - Full eligible target-window records: 155,341.
   - Text-available records with reviewed labels: 43,222.
   - Missing/redacted text handled through deterministic CAD dictionary fallback for operational classes only.
   - DV labels are not created from dictionary fallback.

2. Workload Index v3 full CAD scale-up:
   - The v0.3 full CAD denominator corrects text-only selection bias.
   - Composite workload elevation during Orange Sky is small and not robustly elevated.
   - Current interpretation: valid null or mixed-component workload result, not a failed analysis.

3. Historical AQI panel:
   - Severe and extreme smoke days show descriptive public-safety production changes, including total-call contractions and higher on-view shares.
   - DV district-level coefficients are not substantively interpretable because public CAD suppresses sensitive-call spatial identifiers.

4. SFFD/EMS reconciliation:
   - Adds DataSF Fire/EMS dispatched calls (`nuek-vuh3`) as a parallel administrative dispatch stream.
   - `nuek-vuh3` is response-level, so call-level outcomes must de-duplicate by DEM `call_number`.
   - September 10-14, 2020 event-window counts do not show a Fire/EMS reported-call surge.

## Latest SFFD/EMS and Weather Findings
Using the September 10-14 event window:

- Police reported calls: 1,675.4 pre-event, 1,613.0 event, 1,721.2 post-event.
- Fire/EMS reported calls: 378.9 pre-event, 348.0 event, 384.2 post-event.
- Broad medical/respiratory proxy: 319.4 pre-event, 299.4 event, 327.3 post-event.
- Fire/EMS response rows per unique call number: 2.033 pre-event, 2.037 event, 2.029 post-event.
- Combined hourly CAD-created rows: 102.0 pre-event, 96.7 event, 104.2 post-event.
- SFO mean daily maximum temperature: 87.4 F in September 5-9 heat reference, 70.6 F in September 10-14 event window.

## Current Interpretation
The strongest internally supported explanation is denominator sensitivity tied to ground-weather context: the Orange Sky event coincided with a sharp SFO ground-temperature drop and cross-stream contraction in reported administrative dispatch records. The evidence does not support claiming a proven EMS surge, proven incident bundling, or proven switchboard saturation.

The "solar shield" idea should be treated as descriptive shorthand for a plausible weather-context mechanism. The public data verify the timing of the ground-temperature drop and administrative call contraction. They do not directly observe vertical smoke profile, surface radiation, private mobility, unanswered 911 calls, or underlying incidence.

## Near-Term Useful Questions
- Does the September 10-15 window materially change SFFD/EMS conclusions?
- Do Fire/EMS severity, transport, hospital destination, or timing fields reveal acuity changes hidden by call counts?
- Can external meteorological data validate the aloft-smoke / reduced-radiation mechanism?
- Can mobility or transport data support the reduced-mobility denominator interpretation?
- Can external ED, OEHHA, or hospital aggregates support a health-burden positive-control stream?

