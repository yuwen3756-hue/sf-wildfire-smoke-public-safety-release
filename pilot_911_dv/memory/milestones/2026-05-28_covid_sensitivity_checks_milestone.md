# 2026-05-28 COVID Sensitivity Checks Milestone

**Date:** 2026-05-28  
**Agent:** Cline (Workhorse Implementer)  
**Trigger:** Added COVID-era sensitivity module to SF smoke/AQI release package

## What Happened

Added `src/run_covid_sensitivity.py` to the release package. The script estimates the same 3-bin AQI panel specification across seven sensitivity subsets:

1. Full sample (baseline, all 6 events)
2. Exclude all 2020 observations
3. Exclude Sept-Oct 2020 events only (Orange Sky + Re-burn)
4. Pre-COVID sample (2017-2018 events only)
5a. Leave-one-out: exclude Sep 2020 Orange Sky
5b. Leave-one-out: exclude Oct 2020 Re-burn Smoke
5c. Leave-one-out: exclude Nov 2018 Camp Fire

Generated outputs:
- `outputs/covid_sensitivity_coefficients.csv` — 273 coefficient estimates across 7 models × 13 outcomes × 3 exposure bins
- `outputs/covid_sensitivity_model_summary.csv` — per-model diagnostics
- `plots/covid_sensitivity_total_calls.png` — coefficient comparison plot
- `plots/covid_sensitivity_timing_outcomes.png` — timing comparison plot
- Appended "COVID-Era Sensitivity" section (Section 12) to `report/index.md`

## Technical Note: Cluster SE Fallback

Models 2-5c have too few date-level clusters for stable cluster-robust SEs after dropping events. When cluster SEs produce NaN/Inf (models with 3-5 events), the regression engine falls back to HC1 heteroskedasticity-robust SEs. Model 1 (full sample, 6 events) uses date-clustered SEs as in the primary specification.

## Key Finding

The qualitative pattern of lower reported CAD call volume and shorter dispatch delays on severe/extreme smoke days persists across all seven sensitivity specifications. The full-sample results are not solely driven by COVID-era events. DV spatial outcomes remain 0.0 across all models due to public CAD location suppression.

## Next Steps

- Results can be incorporated into the final write-up
- Additional event windows or finer spatial exposure data would strengthen robustness