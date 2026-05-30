# Prompt / Task Instructions

- **Goal:** Estimate daily supervisor-district panel regressions using the new panels:
  - `incidents_district_day_panel.csv` (12,067 rows, 2018-2021)
  - `stops_district_day_panel.csv` (12,056 rows, 2018-2021)
  - `uof_district_day_panel.csv` (16,830 rows, 2017-2021)
- **Specification:** Model C specification: OLS fixed effects (event-by-district FE, DOW FE, month-year FE) with SFO weather controls and date-clustered standard errors.
- **Constraints:**
  - Drop 2017 events from Incidents and Stops panels.
  - Retain 2017 events for Use of Force.
  - Drop row-level coordinates/text notes from all outputs.
  - Obsidian-safe math delimiters only.
