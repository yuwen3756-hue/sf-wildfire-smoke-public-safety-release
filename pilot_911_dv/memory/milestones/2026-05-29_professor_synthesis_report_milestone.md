# Milestone: Professor Handoff & Synthesis Report

## Date
2026-05-29

## Stage
Professor Handoff and Evidence Synthesis

## Key Outputs
- [professor_synthesis_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/professor_synthesis_report.md)

## Interpretation
We have synthesized the entire empirical cycle of the `pilot_911_dv` workspace into a final professor-facing package:
- **v0.3 Hybrid Classification**: Establishes the 155,341 record panel using DeepSeek-V4-Flash for text-available records and deterministic CAD dictionary fallback for missing/redacted records.
- **Orange Sky Workload**: Corrects the v0.2 text-only selection bias, showing that the apparent v0.2 event workload surge was an artifact of text availability. The v0.3 preferred Tier B workload index is a non-significant +0.057 SD.
- **Historical AQI Panel (2017–2021)**: Confirms that reported call counts contract by -7.36 (severe) and -9.36 (extreme) on smoke days. Eased queue congestion is reflected in shorter dispatch delays, and officer-initiated rates rise by +2.60% (severe) and +4.16% (extreme) due to a compositional denominator shift.
- **Data Limitations**: Highlights spatial suppression of sensitive calls in CAD, making district-day DV panel regressions non-interpretable (which is bypassed by Incident Reports).

## Remaining Risks
- COVID-era mobility/policing shifts in 2020–2021 events cannot be cleanly separated from smoke exposure.
- County-level AQI coarseness ignores district-level smoke variation.
- Primary CAD regressions lack weather controls due to historical NOAA data availability.

## Next Action
Present the completed synthesis report to the professor for feedback on research direction and future metered administrative data studies.
