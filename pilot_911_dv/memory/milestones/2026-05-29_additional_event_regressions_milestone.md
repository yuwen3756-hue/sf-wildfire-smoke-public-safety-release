# 2026-05-29 Additional Event Regressions Milestone

- **Date:** 2026-05-29
- **Stage:** Alternative Dataset Panel Regressions (Model C with Weather Controls)
- **Key Outputs:**
  - Estimated 15 outcomes across PD Incidents, RIPA Stops, and Use of Force (UOF) daily panels.
  - Generated [additional_regression_report.md](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/additional_regression_report.md).
  - Saved coefficients, model summaries, and metadata JSON under the `outputs/` folder.
  - Created coefficient plots under `plots/`.
- **Interpretation:**
  - **Date Filter Breakthrough:** Explicitly dropping non-event window dates (where `event_label` is null) resolved the singular covariance and standard error inflation issues, yielding normal standard errors clustered at the date level.
  - **Collinearity Resolution:** Setting the QR tolerance to $10^{-10}$ successfully identified and dropped perfectly collinear columns (such as the redundant `temperature` control, which is a linear combination of max and min temperatures), restoring full-rank estimation.
  - **PD Incidents Findings:** Extreme smoke ($AQI > 200$) is associated with a statistically significant drop in reported crime reports: total PD incidents fall by $-3.46$ calls ($p = 0.0013$), assaults fall by $-0.41$ calls ($p = 0.0062$), and burglaries fall by $-0.75$ calls ($p = 0.0002$). This is highly consistent with the CAD closed-calls finding of reduced public call demand and civilian mobility during severe smoke days.
  - **RIPA Stops & UOF:** No significant policing shifts were detected at the $p < 0.05$ level, except for a marginal decrease in stops resulting in warnings under moderate smoke ($-1.01$, $p = 0.0072$). Use of force displays no significant smoke-related patterns.
- **Remaining Risks:**
  - Standard errors for sparse outcomes (like DV and UOF) remain sensitive to small sample sizes.
  - Analysis overlaps with the COVID-19 era for 2020-2021 events.
- **Next Action:** Review regression findings with Codex and assemble WebAI presentation packages for external critique.
