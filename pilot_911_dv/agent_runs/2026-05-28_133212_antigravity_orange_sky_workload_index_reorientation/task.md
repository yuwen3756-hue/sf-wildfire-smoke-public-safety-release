# Task Checklist: Workload Index Reorientation

- [ ] **Stage A: Package Re-Inspection**
  - [x] Read new correction instructions and pivot constraints.
  - [x] Create agent run folder `2026-05-28_133212_antigravity_orange_sky_workload_index_reorientation`.
  - [x] Verify current baseline audit.

- [ ] **Stage B: Workload Index Implementation (DeepSeek V4 Flash Subagent)**
  - [ ] Update `build_sf_orange_sky_micro_dynamics.py` to calculate composite workload/cognitive-strain indexes.
  - [ ] Implement call-type diversity/entropy calculations.
  - [ ] Output CSV files:
    - [ ] `outputs/workload_index_hourly.csv`
    - [ ] `outputs/workload_index_daily.csv`
    - [ ] `outputs/workload_index_by_window.csv`
    - [ ] `outputs/workload_components_by_window.csv`
    - [ ] `outputs/workload_dv_overlay.csv`
  - [ ] Generate plots:
    - [ ] `plots/workload_index_daily.png`
    - [ ] `plots/workload_components_by_window.png`
    - [ ] `plots/workload_vs_dv_overlay.png`
    - [ ] `plots/workload_vs_not_classifiable.png`

- [ ] **Stage C: Dashboard & Report Reorientation (DeepSeek V4 Pro / Flash Subagents)**
  - [ ] Modify `generate_micro_dynamics_dashboard.py` to incorporate the workload index components and live charts.
  - [ ] Revise `reports/professor_micro_dynamics_report.md` (and HTML) using the synthesis subagent to reframe around Beland-style operational stress and observability.
  - [ ] Verify Obsidian LaTeX delimiters and non-causal language constraints.

- [ ] **Stage D: Expanded Audit & Validation**
  - [ ] Update `audit_sf_orange_sky_micro_dynamics.py` to audit workload indexes and columns.
  - [ ] Verify manifest registration and row counts.
  - [ ] Run audit, project harness, and pytest suite.
  - [ ] Record the memory hook decision in actions log.
  - [ ] Escalate to Codex.
