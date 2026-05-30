# Task Checklist: Orange Sky Micro-Dynamics Coordination

- [ ] **Stage A: Package Inspection & Current Audit**
  - [x] Read AGENTS.md, project rules, coordination rules, skills, and memory anchors.
  - [x] Create agent-run folder.
  - [x] Run baseline verification: `audit_sf_orange_sky_micro_dynamics.py` and project harness check.
  - [x] Run full pytest suite to verify zero baseline regressions.

- [ ] **Stage B: Cline Production Polish**
  - [ ] Delegate **v0.3 not-classifiable secondary taxonomy and reallocation crosswalk** to Cline (`deepseek-v4-flash`).
    - [ ] Reallocate selected `not_classifiable` records to classifiable operational categories deterministically.
    - [ ] Reconcile row counts to exactly $43,222$.
  - [ ] Delegate **expanded audit checks** to Cline (`deepseek-v4-flash`).
    - [ ] Update `audit_sf_orange_sky_micro_dynamics.py` to enforce row sums, duplicate hashes, forbidden raw note columns, and non-causal language constraints.
    - [ ] Run the updated audit script.

- [ ] **Stage C: Report/Dashboard Hardening**
  - [ ] Delegate **HTML dashboard polish** to Cline (`deepseek-v4-flash`).
    - [ ] Add premium vanilla CSS styling, modern typography (Inter/Outfit), clean layout, and responsive styles.
    - [ ] Verify zero raw note leaks or address exposures in HTML output.
  - [ ] Polish figure captions and non-causal descriptions using `deepseek-v4-pro` on reports and memos.

- [ ] **Stage D: Final Reviewer Package & Codex Audit**
  - [ ] Verify notebook reproduction: run notebook from top to bottom and confirm consistency with generated tables and reports.
  - [ ] Generate reviewer package manifest: `run_manifest.json` with file paths, sizes, and SHA-256 hashes.
  - [ ] Run final project harness check and pytest suite.
  - [ ] Run final project memory decision and hook verification.
  - [ ] Escalate to Codex for final review and approval.
