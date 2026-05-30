# Task Checklist: Workload Index Methodology Repair

- [ ] **Stage A: Package Re-Inspection**
  - [x] Create agent run folder `2026-05-28_134352_antigravity_orange_sky_workload_methodology_repair`.
  - [x] Inspect existing math implementations.

- [ ] **Stage B: Workload Index Re-standardization (DeepSeek V4 Flash Subagent)**
  - [ ] Update `build_sf_orange_sky_micro_dynamics.py` to calculate the workload index using hourly or daily normalized units.
  - [ ] Standardize daily/hourly units (z-score against control or pre-event windows).
  - [ ] Generate v2 CSV outputs:
    - [ ] `outputs/workload_index_hourly_v2.csv`
    - [ ] `outputs/workload_index_daily_v2.csv`
    - [ ] `outputs/workload_index_derivation_components.csv`
    - [ ] `outputs/workload_index_by_window_v2.csv`
  - [ ] Generate v2 Plots:
    - [ ] `plots/workload_index_daily_v2.png`
    - [ ] `plots/workload_components_window_v2.png`
    - [ ] `plots/beland_mechanism_diagnostic.png`

- [ ] **Stage C: Report & Dashboard Refactoring (DeepSeek V4 Pro / Flash Subagents)**
  - [ ] Relocate DV charts to appendix in reports and dashboards.
  - [ ] Add a transparent derivation section explaining workload index components, directions, normalization, and formulas.
  - [ ] Pivot narrative to discuss Beland mechanism consistency honestly (noting if total calls did not rise).
  - [ ] Update `generate_micro_dynamics_dashboard.py` to match the new structure.

- [ ] **Stage D: Audit & Final Validation**
  - [ ] Update `audit_sf_orange_sky_micro_dynamics.py` to check all v2 files, plots, and manifests.
  - [ ] Run build, dashboard generator, audit script, project harness, and pytest suite.
  - [ ] Verify if the evidence supports Beland, altered composition, documentation friction, or no pattern.
  - [ ] Escalate to Codex.
