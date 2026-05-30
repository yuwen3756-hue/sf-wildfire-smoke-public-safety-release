# Implementation Plan: Workload Index Methodology Repair

This plan repairs the workload index calculations so that z-scores and composite metrics are derived from daily or hourly normalized units instead of raw window totals. It reframes the professor-facing reports to present an honest evaluation of the Beland mechanism on SF Orange Sky.

## Agent Roles and Responsibility Boundaries
* **Codex (Senior Auditor)**: Final approval of methodology and the descriptive report.
* **Antigravity (Mid Coordinator)**: Decomposes tasks, designs subagent prompts, and validates deliverables.
* **DeepSeek V4 Flash Implementation Subagent (OpenRouter-powered)**: Executes mathematical adjustments, rebuilds CSV metrics, and designs new plots.
* **DeepSeek V4 Pro Synthesis Subagent (OpenRouter-powered)**: Rewrites report markdown text and dashboard content to focus on honest Beland comparison.

---

## Proposed Changes

### Component 1: Build Script Refactor (`build_sf_orange_sky_micro_dynamics.py`)
- **Files**:
  - `[MODIFY] [build_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py)`
- **Task**:
  - Rebuild the workload index using hourly or daily normalized units first:
    - Compute component metrics (volume, entropy, discretion share, violence share, delays, note length, not-classifiable rate, dispersion) *at the daily and hourly level first*.
    - Standardize (compute z-scores) daily and hourly metrics relative to the seasonal control or pre-event windows.
    - Average standardized daily/hourly metrics to compute window summaries.
  - Generate required v2 CSVs:
    - `outputs/workload_index_hourly_v2.csv`
    - `outputs/workload_index_daily_v2.csv`
    - `outputs/workload_index_derivation_components.csv`
    - `outputs/workload_index_by_window_v2.csv`
  - Re-generate plots:
    - `plots/workload_index_daily_v2.png`
    - `plots/workload_components_window_v2.png`
    - `plots/beland_mechanism_diagnostic.png`

### Component 2: Dashboard and Reports Updates
- **Files**:
  - `[MODIFY] [generate_micro_dynamics_dashboard.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/generate_micro_dynamics_dashboard.py)`
  - `[MODIFY] [professor_micro_dynamics_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/professor_micro_dynamics_report.md)`
- **Task**:
  - Remove DV/non-DV charts from the main body of the report and dashboard, placing them only in a dedicated secondary overlay/appendix.
  - Rearrange dashboard layout:
    1. PM2.5 / smoke timing.
    2. Daily/hourly call volumes.
    3. Operational call composition.
    4. Discretion / complexity share.
    5. Timing/delay distributions.
    6. Text observability / documentation friction.
    7. Secondary reported-DV overlays.
  - Discuss the Beland mechanism directly: acknowledge if total call volume did not rise during the event window and interpret that descriptive difference.

### Component 3: Audit Script Hardening (`audit_sf_orange_sky_micro_dynamics.py`)
- **Files**:
  - `[MODIFY] [audit_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py)`
- **Task**:
  - Update required files lists to audit v2 outputs, plots, and manifest mappings.
  - Verify total row sums reconcile to exactly 43,222.
