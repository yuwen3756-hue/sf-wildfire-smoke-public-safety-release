# Quality Gate Checklist: Workload Index Reorientation

- [ ] **Workload Construct Gates**
  - [ ] Workload index includes: total call volume, call-type entropy, share of high-discretion calls, share of violence/threat/fight/suspicious/welfare/noise calls, delays (received-to-dispatch, dispatch-to-onscene, received-to-close), note length proxy, not-classifiable rate, and district dispersion.
  - [ ] Standardization (z-scoring) of components uses seasonal control or pre-event windows as baseline.

- [ ] **Privacy & Integrity Gates**
  - [ ] Zero raw notes or address details exposed in index tables, plots, report, or dashboards.
  - [ ] Row counts reconcile to exactly $43,222$ records.
  - [ ] Original vs reallocated label provenance preserved.

- [ ] **Language & Markdown Gates**
  - [ ] Pivot narrative to focus on police operational workload and cognitive/administrative strain.
  - [ ] Strictly non-causal reported-call terminology used.
  - [ ] Obsidian-compatible dollar-sign delimiters (`$...$` and `$$...$$`) for math format.

- [ ] **Consistency Gates**
  - [ ] `audit_sf_orange_sky_micro_dynamics.py` checks pass.
  - [ ] `check_project_harness.py` checks pass.
  - [ ] `pytest` passes.
  - [ ] Manifest `run_manifest.json` lists all new workload index outputs, plots, and dashboards with correct SHA-256 hashes.
