# Scope Mismatch and Beland-Threshold Audit Report

This report presents our quantitative audit and redesign plan to address the methodological mismatch between our current wildfire-smoke event definitions ($AQI > 100$) and literature benchmarks (Beland, 2021) which suggest safety-production effects are concentrated in severe pollution ranges ($AQI \ge 151$).

---

## 1. Executive Verdict

1. **Do NOT Undo Classifications**: The row-level NLP and first-order classifications in `orange_sky_first_order_labels_hashed_no_text.csv` are fully valid measurement assets. The classifications are context-free and completely reusable. We must preserve them and avoid wasteful re-classification runs.
very few severe smoke days ($\text{AQI} \ge 151$). We will rebuild the exposure-aggregation layer using daily exposure-bin panel regressions.
3. **Transition to Binned Panel Regression**: The next production runs must be based on daily exposure-bin panel regressions pooled across all six historical wildfire-smoke events (2017-2024) to address statistical power limitations.
4. **Outcome Hierarchy**: The primary outcomes will focus on safety production:
   CAD call demand, first-order operational classes, high-discretion shares, delays, and documentation friction.
   Reported DV-related measures will be moved to an appendix layer.

---

## 2. Classification Reuse and File Inventory

Based on our inventory scan:
* **Reusable Assets**:
  - `orange_sky_first_order_labels_hashed_no_text.csv` (contains ~43k row-level classification labels, Orange Sky-only).
  - The Orange Sky-specific processed micro panel (`micro_record_panel_hashed_no_text.csv`) is uncontaminated because the event window was defined by calendar dates, not an automated AQI filter.
  - *Data Source Correction*: Note that `micro_record_panel_hashed_no_text.csv` is Orange Sky-only (Aug 1 to Oct 31, 2020). For the five other historical smoke events (2017-2024), the district-day panels must be rebuilt from the reusable structured Socrata/CAD source caches (located in `pilot_911_dv/source_data/`), not from the Orange Sky panel. NLP-assisted labels are only added to other events if we classify those years later.
* **Contaminated Files (Aggregation Layer)**:
  - Files under `experiments/sf_historical_smoke_recurrence_2017-2024/` and `experiments/sf_2017-2024-12-31_smoke-dv-validity-v2/` that rely on the automatic $\text{AQI} > 100$ event definition.
* **Key Redesign Caveats**:
  - **Optional Weather Controls**: Weather controls ($\mathbf{W}_{t}$) should be treated as optional, conditional on weather data availability for all years.
  - **Spatially Coarse AQI**: County-level AQI monitors are spatially coarse; do not imply direct district-level pollution exposure.
* **Asset Disposition Plan**:
  - *Keep as Row-Level Source Assets*: Row-level classification panels.
  - *Keep as Historical Diagnostics*: Existing $\text{AQI} > 100$ event-window outputs (labeled as legacy).
  - *Rebuild Aggregation Only*: The recurrence registries, validity panels, and summaries from raw Socrata CAD caches.
  - *Rerun Classifications*: None required.
  - *Retire from Professor-Facing Narrative*: All pooled $\text{AQI} > 100$ binary event-window comparison tables.

---

## 3. Beland Scope Mismatch and Redesign Plan

### 3.1 Mismatch Breakdown

| Dimension | Our Current Design | Beland-Style Design | Consequence |
|---|---|---|---|
| **Exposure Threshold** | Binary event window ($\text{AQI} > 100$) | Daily exposure bins (significant at $\text{AQI} \ge 151$) | Severe smoke signal is diluted by moderate smoke days |
| **Geography** | County-level AQI | Spatial assignment to police districts | Coarser spatial exposure |
| **Outcome** | 911/CAD reported calls, delays | Proactive police stops, officer availability | Measures different sides of safety production |
| **Timing** | Event-window averages | Daily/hourly panel variation | Window averages mask daily peak-day dynamics |

### 3.2 Proposed Panel Specification
We will estimate a district-day panel regression model:

$$
Y_{i,t} = \beta_{1} \text{AQI}_{\text{mild},t} + \beta_{2} \text{AQI}_{\text{sev},t} + \beta_{3} \text{AQI}_{\text{ext},t} + \boldsymbol{\gamma}\mathbf{W}_{t} + \alpha_{i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{i,t}
$$

Where:
* $Y_{i,t}$ represents the operational outcome (demand volume, class counts, delays, or friction) in district $i$ on date $t$.
* $\text{AQI}_{\text{mild},t}$ is $101 \le \text{AQI} \le 150$ (Moderate USG).
* $\text{AQI}_{\text{sev},t}$ is $151 \le \text{AQI} \le 200$ (Severe Unhealthy).
* $\text{AQI}_{\text{ext},t}$ is $\text{AQI} > 200$ (Extreme).
* $\mathbf{W}_{t}$ represents daily weather controls (max temperature, precipitation, wind speed) and holiday indicators.
* $\alpha_{i}$, $\lambda_{\text{dow}(t)}$, and $\theta_{\text{my}(t)}$ represent district, day-of-week, and month-by-year fixed effects.
* $\varepsilon_{i,t}$ is the error term, with standard errors clustered at the **date** level.

For pooled events, we use:

$$
Y_{e,i,t} = \sum_{k} \beta_{k} \text{bin}_{k,e,t} + \boldsymbol{\gamma}\mathbf{W}_{t} + \alpha_{e,i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{e,i,t}
$$

Where $\alpha_{e,i}$ represents event-by-district fixed effects.

---

## 4. Minimal Implementation Path

1. **Step 1 (Data Prep)**: Write `pilot_911_dv/src/build_historical_exposure_bins.py` to compile daily AQI data and join it to district-day aggregated call metrics.
2. **Step 2 (Regression Engine)**: Write `pilot_911_dv/src/run_beland_panel_regression.py` to estimate the specifications, clustering standard errors at the date level.
3. **Step 3 (Robustness Checks)**: Run leave-one-day-out and block permutation specifications to verify coefficient stability.
4. **Step 4 (Validation)**: Execute the privacy audit script to ensure zero raw note leakage, verify Markdown Obsidian math delimiters, and run the project harness:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
   ```

---

## 5. Risks and Limitations

- **Small Sample Size for Severe Days**: The Orange Sky event in isolation has very few days with $\text{AQI} \ge 151$.
  This yields small cell sizes, making separate event-specific estimation noisy.
  Cross-event pooling is required to achieve sufficient statistical power.
- **Outcome Mismatch**: While Beland measures proactive officer behavior (stops), we measure civilian demand (calls) and administrative handling (delays, notes). We must frame our results as reflecting the *production of public safety* under stress, avoiding claims about true behavioral incidence.

---

## 6. Recommended Cline production task prompt

The detailed instructions and KV-cache optimized prompts for delegation have been compiled in [subagent_prompts.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/agent_runs/2026-05-28_163037_antigravity_scope_mismatch_beland_threshold_audit/subagent_prompts.md).
Below is the summary checklist for the production run:
* Use `deepseek/deepseek-v4-flash` or `deepseek/deepseek-v4-pro` to minimize token costs.
* Maintain all existing comments in target files.
* Build the district-day panel regression model using daily exposure bins ($\le 100$, $101\text{--}150$, $\ge 151$).
* Cluster standard errors by date.
* Output results to `experiments/sf_2017-2024-12-31_smoke-dv-validity-v2/outputs/`.
* Confirm zero note leakage and Obsidian math syntax compatibility.

