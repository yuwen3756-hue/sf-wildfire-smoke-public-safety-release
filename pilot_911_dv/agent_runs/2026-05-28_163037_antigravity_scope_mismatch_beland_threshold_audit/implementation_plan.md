# Beland-Aligned Workload and Measurement-Friction Regression Redesign

This implementation plan outlines the redesign of the wildfire-smoke police workload analysis for the `pilot_911_dv` project. We transition from a binary event-window design (`AQI > 100`) to a district-day panel regression model using daily exposure bins modeled after Beland (2021) and pooled across historical events (2017-2024).

---

## Goal Description

Our current wildfire-smoke analyses pool moderate smoke days ($100 < \text{AQI} \le 150$) with severe smoke days ($\text{AQI} \ge 151$). However, literature benchmarks (Beland, 2021) demonstrate that significant safety-production and workload-stress impacts are concentrated in severe pollution ranges ($\text{PM}_{2.5} \ge 55.5\,\mu\text{g}\,\text{m}^{-3}$, or $\text{AQI} \ge 151$). By pooling moderate and severe days, our average event-window effects are diluted, potentially yielding false-negative null results.

This redesign reconstructs the analysis layer by:
1. Reusing row-level first-order NLP classifications (which are uncontaminated by the temporal event definitions).
2. Building a district-day (and district-hour) daily exposure-bin panel regression model.
3. Pooling across all six historical wildfire-smoke events (very few severe smoke days).
4. Running robustness tests to isolate non-linear effects and rule out placebo concerns.

---

## User Review Required

> [!IMPORTANT]
> **Preserving NLP Classifications**: The row-level NLP classifications in `orange_sky_first_order_labels_hashed_no_text.csv` are fully reusable. We do not need to rerun classifications. Only the temporal aggregation layer is modified.
> *Note: These NLP labels are Orange Sky-only (Aug 1 to Oct 31, 2020) and are used for Orange Sky diagnostics only. For all other historical events, panels must be built from structured CAD/Socrata source data, not the Orange Sky panel.*

> [!WARNING]
> **Outcome Hierarchy**: Reported domestic violence (DV) outcomes will be moved to an appendix layer.
> The primary focus of the regression model is safety production: total CAD call demand, first-order
> operational classes, high-discretion call shares, documentation friction, and dispatch/response delays.

> [!NOTE]
> **Data Coarseness & Weather Controls**: 
> * Weather controls ($\mathbf{W}_{t}$) are optional, conditional on weather data caching for the historical window.
> * County-level AQI monitoring data is spatially coarse. Do not imply direct district-level pollution exposure unless a station-to-district assignment is explicitly modeled.

---

## Open Questions

There are no major open questions, as the senior-audit directive has established that classifications should be preserved, the analysis layers rebuilt around severity bins, and prior event-window outputs treated as historical diagnostics.

---

## Proposed Changes

### Reusable Code & Analysis Layer
We will modify the event registry and validity analysis scripts, and create a new regression engine.

#### [NEW] [build_historical_exposure_bins.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_historical_exposure_bins.py)
A new script to assemble the daily AQI series and structured CAD/Socrata records for 2017-2024, merge them into a district-day panel (10 districts $\times$ dates), and define the daily exposure bins.
* **Data Sourcing Rules**:
  1. The multi-event historical panel (2017-2024) must be built from raw structured Socrata/CAD source caches (stored under `pilot_911_dv/source_data/socrata/sf_2zdj-bwza/`) and daily county-level AQI data. Do NOT use or merge the Orange Sky-only panel `micro_record_panel_hashed_no_text.csv` for the other five events.
  2. Use Orange Sky NLP labels (and the processed micro panel) ONLY for Orange Sky diagnostics / appendix overlays. Do not extrapolate these labels to other years unless we explicitly classify those years later.
  3. Structured fields to aggregate: priority, call type, received-to-dispatch delays, dispatch-to-close durations, and total call counts.
  4. The unclassifiable rate across historical events must be defined strictly from structured or code-context rules (e.g. missing call types or priority codes), rather than relying on NLP labels (which are Orange Sky-only).
* **Daily Exposure Bins**:
  * **Clean/Moderate**: $\text{AQI} \le 100$ or $\text{PM}_{2.5} < 35.5\,\mu\text{g}\,\text{m}^{-3}$ (Reference Category)
  * **Moderate Smoke (USG)**: $101 \le \text{AQI} \le 150$ or $35.5 \le \text{PM}_{2.5} < 55.5\,\mu\text{g}\,\text{m}^{-3}$
  * **Severe Smoke (Unhealthy+)**: $\text{AQI} \ge 151$ or $\text{PM}_{2.5} \ge 55.5\,\mu\text{g}\,\text{m}^{-3}$

#### [NEW] [run_beland_panel_regression.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/run_beland_panel_regression.py)
A script to estimate the panel regression model. The primary specification is:

$$
Y_{i,t} = \beta_{1} \text{AQI}_{\text{mild},t} + \beta_{2} \text{AQI}_{\text{sev},t} + \beta_{3} \text{AQI}_{\text{ext},t} + \boldsymbol{\gamma}\mathbf{W}_{t} + \alpha_{i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{i,t}
$$

Where:
* $Y_{i,t}$ represents the operational safety-production outcome in district $i$ on date $t$.
* $\text{AQI}_{\text{mild},t}$ is $101 \le \text{AQI} \le 150$.
* $\text{AQI}_{\text{sev},t}$ is $151 \le \text{AQI} \le 200$.
* $\text{AQI}_{\text{ext},t}$ is $\text{AQI} > 200$.
* $\mathbf{W}_{t}$ represents daily weather controls (max temp, precipitation, wind speed, federal holidays), which are optional (conditional on weather data availability for all years).
* $\alpha_{i}$ represents district fixed effects; $\lambda_{\text{dow}(t)}$ represents day-of-week fixed effects; $\theta_{\text{my}(t)}$ represents month-by-year fixed effects.
* County-level AQI monitoring data is spatially coarse; do not imply direct district-level pollution exposure unless district-level pollution assignment is built.
* Standard errors are clustered at the date level.

For pooled events, we use:

$$
Y_{e,i,t} = \sum_{k} \beta_{k} \text{bin}_{k,e,t} + \boldsymbol{\gamma}\mathbf{W}_{t} + \alpha_{e,i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{e,i,t}
$$

Where $\alpha_{e,i}$ is an event-by-district fixed effect.

#### [MODIFY] [build_sf_smoke_dv_validity_v2.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py)
Modify this file to read event definitions from the newly created historical registry instead of using the hardcoded event list, and tag binned exposures for the six recurrence events.

---

### Experiments

#### [MODIFY] [Historical Recurrence Experiment](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017-2024/)
* Rebuild `historical_event_registry.csv` with event-specific AQI severity breakdowns.
* Update `config.json` to store the new exposure thresholds.
* Retain the existing raw outputs as historical diagnostics, but tag them as retired from the final professor-facing narrative.

#### [MODIFY] [Smoke DV Validity Experiment](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2017-2024-12-31_smoke-dv-validity-v2/)
* Update daily aggregated call tables to include columns for daily AQI and exposure-bin assignments.
* Update validity plots and notebooks to reflect the exposure bins.

---

## Verification Plan

### Automated Tests
* Run the project harness check:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
  ```
* Run a privacy audit check to ensure no raw note data (e.g. `call_type_original_notes` or `call_type_final_notes`) is leaked into outputs or logs.
* Verify that all math symbols in Markdown files use standard Obsidian dollar-sign delimiters (`$...$` or `$$...$$`).

### Manual Verification
* Inspect regression coefficient plots and summaries to ensure that standard errors are properly clustered at the date level.
* Confirm that winsorized and robust summaries are computed for the workload composite and delay measures.

