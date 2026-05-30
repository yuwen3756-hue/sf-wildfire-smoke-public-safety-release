# Quality Gate Checklist: Orange Sky Micro-Dynamics

This checklist defines the strict quality gates that must be satisfied before escalation to Codex for final audit.

- [ ] **Privacy Gates**
  - [ ] Zero raw 911/CAD notes exported in output files, reports, logs, notebooks, plots, or prompts.
  - [ ] No raw note columns (`call_type_original_notes`, `call_type_final_notes`) exist in processed outputs.
  - [ ] No exact addresses or unredacted narrative details exposed in reports, dashboards, or notebooks.

- [ ] **Data Integrity Gates**
  - [ ] Total panel row count remains exactly $43,222$ unless a deviation is explicitly justified.
  - [ ] No duplicate record ID hashes in the processed CSV.
  - [ ] Zero negative duration values in interval duration fields (received_to_dispatch, dispatch_to_onscene, received_to_close).
  - [ ] Shares and ratios (shares in hourly panels) are strictly within $[0, 1]$ bounds.

- [ ] **Language & Markdown Gates**
  - [ ] Strictly descriptive reported-call terminology used.
  - [ ] Avoided causal terminology: "smoke caused", "treatment effect", "impact estimate", "true DV incidence", "DV incidence".
  - [ ] Markdown documents use Obsidian-compatible dollar-sign delimiters (`$...$` and `$$...$$`) for all LaTeX math formatting.

- [ ] **Consistency & Handoff Gates**
  - [ ] Markdown reports match output CSV datasets and figures exactly.
  - [ ] Manifest `run_manifest.json` contains accurate file paths, file sizes, and SHA-256 hashes for all deliverables.
  - [ ] `audit_sf_orange_sky_micro_dynamics.py` passes successfully.
  - [ ] Project harness (`check_project_harness.py`) checks pass.
  - [ ] Full unit test suite (`pytest`) runs with zero failures.
