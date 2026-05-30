# 2026-05-28 Beland Regression Verification and Findings Milestone

## Stage
Estimation and verification of the pooled supervisor district-day exposure-bin panel regression model.

## Source Outputs
- Experiment validity folder: `pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/`
- Primary regression coefficients: `outputs/regression_coefficients_primary.csv`
- Appendix regression coefficients: `outputs/regression_coefficients_appendix.csv`
- Agent Run: `pilot_911_dv/agent_runs/2026-05-28_172503_antigravity_beland_regression_verification/`

## Key Empirical Findings

1. **Safety-Production Workload Decreases**:
   - On severe smoke days ($\text{AQI} \ge 151$), reported call volume decreases by **-7.36** calls per supervisor district-day ($p = 0.0148$).
   - On extreme smoke days ($\text{AQI} > 200$), reported call volume decreases by **-9.36** calls per supervisor district-day ($p = 0.0060$).
   - This indicates system load reduction rather than elevation on heavy smoke days, consistent with reduced overall mobility.

2. **Dispatcher Congestion Eases**:
   - Median received-to-dispatch delays decrease by **-1.24** minutes on severe days ($p = 0.0163$) and **-1.98** minutes on extreme days ($p = 0.0001$).
   - Winsorized received-to-dispatch delays decrease by **-3.19** minutes on severe days ($p = 0.2081$, not sig) and **-7.85** minutes on extreme days ($p = 0.0195$, sig).
   - Median received-to-close durations decrease by **-1.07** minutes on severe days ($p = 0.4050$, not sig) and **-3.82** minutes on extreme days ($p = 0.0096$, sig).
   - Winsorized received-to-close durations decrease by **-3.84** minutes on severe days ($p = 0.1947$, not sig) and **-8.72** minutes on extreme days ($p = 0.0677$, marginally sig).

3. **On-View Flag Rates Rise**:
   - The share of calls initiated directly by officers on-scene (on-view rate) increases by **+2.60%** on severe days ($p = 0.0327$) and **+4.16%** on extreme days ($p = 0.0125$).
   - This suggests that as dispatch call volume drops, officer discretion/on-view activity rises relatively.

4. **DV Location Redaction Caveat**:
   - District-level DV coefficients are not substantively interpretable because public Socrata CAD suppresses spatial identifiers for sensitive calls; zeros reflect panel construction under privacy suppression, not zero reported DV activity.
   - Socrata's public CAD dataset redacts all spatial identifiers (supervisor district, police district, neighborhood, street intersection) for sensitive/DV calls to protect victim privacy. Because they default to `district_id == "UNKNOWN"`, they are excluded from the supervisor district-day panel.
   - This is a critical methodological limitation showing that supervisor district-day panel regressions cannot evaluate DV patterns in the public CAD data.

## Collinearity and Rank Diagnostics
- Under OLS estimation of the daily supervisor-district panel regression model, three month-year fixed effect dummies are mathematically dropped due to perfect collinearity with the event-by-supervisor-district fixed effects: `my_2018-12`, `my_2020-11`, and `my_2021-10`.
- The collinearity occurs because the pre/event/post windows for Event 3 (November 2018 Camp Fire), Event 5 (October 2020 Re-burn), and Event 6 (Dixie/Caldor) are the only data segments containing December 2018, November 2020, and October 2021 respectively.
- Because these month-year blocks do not overlap with other events, their dummy variables are linear combinations of the respective event-district fixed effects. Statsmodels successfully handles this rank deficiency and estimates the remaining 13 month-year fixed effects correctly without affecting the exposure coefficients.

## Schema/Taxonomy Updates
- Added `"CITIZEN STANDBY": "civil_standby"` to the `FIRST_ORDER_CLASS_MAP` in `build_historical_exposure_bins.py` to capture these calls.

## Validation
- Project harness validation passed.
- All LaTeX equations utilize Obsidian-compatible standard dollar-sign delimiters.
- No raw notes or private details are stored.
- Standardized all panel regression terminology to "daily supervisor-district panel" (11 numbered districts) to prevent confusion with the named police district cells.
