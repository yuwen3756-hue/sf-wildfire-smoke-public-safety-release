# Implementation Plan: Orange Sky Micro-Dynamics Production Polishing

This plan decomposes the productionization and polishing of the Orange Sky micro-dynamics and workload pack into narrow, testable tasks for workhorse agents, under the supervision of Antigravity (mid-level coordinator) and Codex (senior auditor).

## Agent Roles and Responsibility Boundaries

```mermaid
graph TD
    Codex[Codex: Senior Auditor / Approval] -->|Handoff / Design| Antigravity[Antigravity: Coordinator / Planner]
    Antigravity -->|Narrow Tasks / Gates| Cline[Cline: DeepSeek V4 Flash Implementer]
    Antigravity -->|Synthesis / Polish| DSPro[DeepSeek V4 Pro: Narrative Polish]
    Antigravity -->|Verification| Harness[Project Harness & Audit Scripts]
    Harness -->|Audit PASS| Codex
```

1. **Codex (Senior Coordinator / Auditor)**
   - Governance of macro research design and non-causal language.
   - Final approval of the reviewer package and professor report.
2. **Antigravity (Mid-level Coordinator / Gatekeeper)**
   - Inspect workspace, refine plans, and write checklists.
   - Design KV Cache-optimized prompts for Cline/subagents.
   - Verify outputs using tests, audits, and checks.
3. **Cline (Workhorse Implementer via `deepseek/deepseek-v4-flash`)**
   - Implement v0.3 deterministic reallocation crosswalk for `not_classifiable` records.
   - Add expanded audit checks to `audit_sf_orange_sky_micro_dynamics.py`.
   - Polish HTML dashboard (premium CSS, layout, responsiveness).
   - Generate package manifest with file sizes and SHA-256 hashes.
   - Verify notebook execution and reproduction of tables/numbers.

---

## Proposed Changes

### Component 1: v0.3 Reallocation Crosswalk and Dataset Generation
- **Files**:
  - `[MODIFY] [build_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py)`
- **Task**:
  - Define v0.3 classification. Introduce a secondary taxonomy and a deterministic reallocation crosswalk that moves specific classifiable CAD types out of `not_classifiable` based on their structured description/code context.
  - Maintain the row count of the output panel exactly at $43,222$.

### Component 2: Hardening the Audit Script
- **Files**:
  - `[MODIFY] [audit_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py)`
- **Task**:
  - Extend the audit script to check:
    - Sum of row counts across components matches the $43,222$ total.
    - Zero occurrences of forbidden raw note columns (`call_type_original_notes`, `call_type_final_notes`).
    - Absence of duplicate record IDs.
    - Non-causal research language audit across all generated Markdown files.
    - Numerical consistency between CSV, JSON, and reports.

### Component 3: HTML Dashboard Premium Polish
- **Files**:
  - `[MODIFY] [build_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py)`
- **Task**:
  - Polish the HTML dashboard writer in `build_sf_orange_sky_micro_dynamics.py` to use premium vanilla CSS, harmonized colors, modern typography (Inter/Outfit), clean layout, responsive spacing, and a single professor-facing entry point.
  - Ensure zero raw CAD notes are exported or leaked in the HTML report.

### Component 4: Notebook Verification and Manifest Generation
- **Files**:
  - `[NEW] [orange_sky_micro_dynamics_overview.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/notebooks/orange_sky_micro_dynamics_overview.ipynb)`
  - `[MODIFY] [build_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py)`
- **Task**:
  - Verify notebook runs from top-to-bottom and reproduces reports and plots exactly.
  - Build/update the manifest `run_manifest.json` with file paths, sizes, and SHA-256 hashes.

---

## Verification Plan

### Automated Tests
- Run `pytest` to ensure all existing tests pass:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```
- Run the project harness:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
  ```
- Run the updated audit script:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
  ```

### Manual Verification
- Visually inspect the generated HTML dashboard in a browser.
- Double-check that no raw text fields or location columns are exposed.
