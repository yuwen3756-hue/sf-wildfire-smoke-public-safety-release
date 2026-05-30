# Implementation Plan: Workload Index Reorientation

This plan reorients the Orange Sky micro-dynamics and workload pack from a simple classification accounting design to a Beland-style operational workload and cognitive/administrative strain design. 

We define a measurable **Police Operational/Cognitive Workload Index** and integrate it across all panel datasets, tables, plots, and dashboards.

## Agent Roles and Responsibility Boundaries

```mermaid
graph TD
    Codex[Codex: Senior Auditor / Approval] -->|Handoff / Design| Antigravity[Antigravity: Coordinator / Planner]
    Antigravity -->|Tasks / Gates| DSFlash[DeepSeek V4 Flash: Implementation Subagent]
    Antigravity -->|Narrative Polish| DSPro[DeepSeek V4 Pro: Synthesis Subagent]
    Antigravity -->|Verification| Harness[Project Harness & Audit Scripts]
    Harness -->|Audit PASS| Codex
```

1. **Codex (Senior Coordinator / Auditor)**
   - Governance of research design, final quality audits, and professor-facing report approval.
2. **Antigravity (Mid-level Coordinator / Gatekeeper)**
   - Refines plans, designs subagent prompts, and operates quality verification gates.
3. **DeepSeek V4 Flash Implementation Subagent (OpenRouter-powered)**
   - Implements script modifications, updates data schemas, calculates the workload index, and generates plots and CSV tables.
4. **DeepSeek V4 Pro Synthesis Subagent (OpenRouter-powered)**
   - Refines the narrative in report markdown and dashboard text to pivot fully to the workload/stress story.
5. **Owl Alpha Critique Subagent (OpenRouter-powered)**
   - Performs optional external review/storyboard critiques.

---

## Proposed Changes

### Component 1: Build Script Refactor (`build_sf_orange_sky_micro_dynamics.py`)
- **Files**:
  - `[MODIFY] [build_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py)`
- **Task**:
  - Implement a **police operational/cognitive workload index** computed by hour, day, and window.
  - The index is a standardized score combining:
    1. Total call volume.
    2. Call-type diversity/entropy: $H = -\sum p_i \log p_i$ where $p_i$ is the share of calls in first-order operational class $i$.
    3. Share of high-discretion calls.
    4. Share of violence/threat/fight/suspicious/welfare/noise calls.
    5. Median and p75 received-to-dispatch delay.
    6. Median and p75 received-to-close duration.
    7. Note sparsity / text length proxy (mean characters).
    8. Not-classifiable rate (observability limit).
    9. District dispersion (e.g. number of unique districts receiving calls).
  - Standardize components (z-score relative to control periods) to emit a clean composite index.
  - Write output CSV tables:
    - `outputs/workload_index_hourly.csv`
    - `outputs/workload_index_daily.csv`
    - `outputs/workload_index_by_window.csv`
    - `outputs/workload_components_by_window.csv`
    - `outputs/workload_dv_overlay.csv`
  - Write updated plots:
    - `plots/workload_index_daily.png`
    - `plots/workload_components_by_window.png`
    - `plots/workload_vs_dv_overlay.png`
    - `plots/workload_vs_not_classifiable.png`

### Component 2: Dashboard CLI Script Update (`generate_micro_dynamics_dashboard.py`)
- **Files**:
  - `[MODIFY] [generate_micro_dynamics_dashboard.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/generate_micro_dynamics_dashboard.py)`
- **Task**:
  - Update the dashboard script to parse and display the new workload index and its components across windows.
  - Display checks for row-sum counts, first-order distribution entropy, and delay summaries.

### Component 3: Report Language Update (`reports/professor_micro_dynamics_report.md`)
- **Files**:
  - `[MODIFY] [professor_micro_dynamics_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/professor_micro_dynamics_report.md)`
- **Task**:
  - Pivot the executive summary and main narrative to focus on the Beland-style workload/cognitive strain hypothesis.
  - Treat reported DV-related calls as a secondary layer conditional on observability.
  - Use Obsidian-compatible math delimiters ($...$ and $$...$$).

### Component 4: Audit Script Hardening (`audit_sf_orange_sky_micro_dynamics.py`)
- **Files**:
  - `[MODIFY] [audit_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py)`
- **Task**:
  - Validate that the new workload output CSVs and plots are present in the manifest and files directory.
  - Verify that the row counts in all workload indexes reconcile to the 43,222 limit.

---

## Verification Plan
- Run the build and dashboard generator scripts.
- Run the audit check:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
  ```
- Run the project harness:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
  ```
- Run unit tests:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```
