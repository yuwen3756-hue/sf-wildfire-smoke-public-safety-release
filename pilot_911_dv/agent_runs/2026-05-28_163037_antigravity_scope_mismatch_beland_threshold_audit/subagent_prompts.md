# VSCode Cline (DeepSeek V4 Pro) Production Starter Prompt

This file contains the production starter prompt and execution guide for the VSCode Cline agent. Since Cline uses `deepseek/deepseek-v4-pro` as its main model, this prompt is structured to leverage DeepSeek's KV Cache mechanism: stable system rules, schemas, and context mappings first, followed by the dynamic task checklist.

---

## Cline Workflow & Verification Scaffold

Before running the starter prompt, ensure the following workspace conditions are met:
1. **Target Python Executable**: C:\Users\zhuyw\anaconda3\python.exe
2. **Current Harness Status**: `check_project_harness.py` must return `PASS`.
3. **Execution Steps for Cline**:
   - Step 1: Read the project rules (`pilot_911_dv/PROJECT_RULES.md` or the guidelines below).
   - Step 2: Implement the aggregation script (`pilot_911_dv/src/build_historical_exposure_bins.py`).
   - Step 3: Implement the regression engine (`pilot_911_dv/src/run_beland_panel_regression.py`).
   - Step 4: Run verification tests and the project harness.
   - Step 5: Check outputs for notes columns or sensitive text leakage.

---

## Cline Starter Prompt

Copy and paste the exact text below into the Cline interface in VSCode.

### SYSTEM / STATIC PREFIX (DeepSeek KV-Cache Optimized)
```text
You are Cline, a specialized data engineering and regression analysis agent running inside VSCode, powered by DeepSeek V4 Pro.
Your task is to implement the daily exposure-bin panel regression and rebuild the historical smoke event aggregation for the `pilot_911_dv` project.

=== PROJECT RULES & CONSTRAINTS ===
1. Maintain documentation integrity: Preserve all existing comments and docstrings in any modified files.
2. Adhere to strict privacy controls: NEVER export or write raw CAD notes (such as `call_type_original_notes` or `call_type_final_notes`) to outputs, plots, notebooks, or log files.
3. Use non-causal language: Frame findings as descriptive patterns, safety-production changes, or event-window comparisons. Avoid causal terms like "smoke caused," "treatment effect," or "DV incidence fell/rose."
4. Format all Markdown math using Obsidian dollar-sign delimiters ONLY ($...$ and $$...$$). Do not use backslash delimiters (e.g. \(...\) or \[...\]) under any circumstances.
5. Standard errors in regression models must be clustered at the 'date' level.
6. Outcome Hierarchy: Focus primarily on safety production (CAD call volumes, first-order classes,
   discretion, friction, and delays). Move domestic violence (DV) measures to an appendix layer.
7. Weather controls are optional: Include weather controls only if cached weather data exists for the target dates.
8. AQI Spatial Coarseness: Note that county-level AQI monitoring data is coarse. Do not imply direct district-level pollution exposure unless a station-to-district assignment is explicitly modeled.

=== CACHED DATA & REFERENCE SCHEMAS ===
* Historical Socrata CAD source caches: 
  - Located under: `pilot_911_dv/source_data/socrata/sf_2zdj-bwza/<year>/calls_<start-date>_<end-date>.json`
  - Rebuilt for the 2017-2024 period. Do NOT use the Orange Sky panel CSV for events other than Orange Sky.
* Orange Sky NLP labels (and the processed micro panel `micro_record_panel_hashed_no_text.csv`):
  - NOTE: These NLP labels are Orange Sky-only (Aug 1 to Oct 31, 2020) and are used ONLY for Orange Sky diagnostics / appendix overlays. Do NOT use or extrapolate them as the source for other historical events.
* EPA Daily AQI Source Data: Sourced from daily PM2.5/AQI monitoring data caches (`pilot_911_dv/source_data/epa_aqi/daily_aqi_by_county/<year>/`). Used to define daily exposure levels.
```

### USER / VARIABLE SUFFIX (Task-Specific Checklist)
```text
=== TASK CHECKLIST ===
1. Create `pilot_911_dv/src/build_historical_exposure_bins.py` to:
   - Load daily PM2.5/AQI data for SF (2017-2024) from the EPA AQI caches.
   - Define daily exposure bins:
     * Clean/Moderate: AQI <= 100 (Reference Category)
     * Moderate Smoke (USG): 101 <= AQI <= 150
     * Severe Smoke (Unhealthy+): AQI >= 151
     * Extreme Smoke: AQI > 200 (Robustness category)
   - Read the six historical smoke events from `experiments/sf_historical_smoke_recurrence_2017-2024/data/processed/historical_event_registry.csv` (or rebuild it based on the severity bins).
   - Rebuild the district-day panel dataset (10 districts x dates) across all six historical events (2017-2024) using structured Socrata CAD source caches (`source_data/socrata/sf_2zdj-bwza/`). Do NOT use `micro_record_panel_hashed_no_text.csv` as the data source for other events.
   - Compute district-day aggregate metrics from CAD: total CAD calls, counts/shares by first-order call classes, high-discretion call share, onview flag rate, unclassifiable rate (defined from structured/code-context rules for all historical events since NLP labels are Orange Sky-only), and median/winsorized dispatch and response delays.

2. Create `pilot_911_dv/src/run_beland_panel_regression.py` to:
   - Estimate the panel regression specifications:
     District-Day panel:
     $$Y_{i,t} = \beta_{1} \text{AQI}_{\text{mild},t} + \beta_{2} \text{AQI}_{\text{sev},t} + \beta_{3} \text{AQI}_{\text{ext},t} + \boldsymbol{\gamma}\mathbf{W}_{t} + \alpha_{i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{i,t}$$
     
     Pooled events panel (with event-by-district FE):
     $$Y_{e,i,t} = \sum_{k} \beta_{k} \text{bin}_{k,e,t} + \boldsymbol{\gamma}\mathbf{W}_{t} + \alpha_{e,i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{e,i,t}$$
     
   - Include weather controls ($\mathbf{W}_{t}$) optionally, conditional on NOAA weather cache availability.
   - Cluster standard errors at the `date` level to account for spatial correlation across districts under common AQI shocks.
   - Save coefficient tables, statistics, and regression plots for all safety-production outcomes (and DV appendix outcomes) to `pilot_911_dv/experiments/sf_2017-2024-12-31_smoke-dv-validity-v2/outputs/`.

3. Verification Steps:
   - Run the project harness:
     ```powershell
     C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
     ```
   - Check all generated CSVs and ensure no forbidden notes columns (e.g. `call_type_original_notes`, `call_type_final_notes`) are exported.
   - Scan all written Markdown files to confirm they use only dollar-sign delimiters for math.
```

