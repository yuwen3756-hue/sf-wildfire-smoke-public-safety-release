# Codex Handoff & Pass 3 Quality Checkpoints

**Handoff Date:** 2026-05-30
**From:** Antigravity (Mid-Level Coordinator)
**To:** Codex (Senior Coordinator & Final Auditor)
**Status:** Pass 2 (Library Refactor) Complete & Verified; Pass 3 (Notebook & Report Overhaul) Scheduled.

---

## 1. Pass 2 Audit & Verification Report

The library refactoring has been completed successfully by the workhorse agent and audited by Antigravity.

### Refactored Libraries Under `pilot_911_dv/src/` and `release_packages/sf_wildfire_smoke_public_safety_aqi/src/`:
1.  **`src/smoke_aqi/`** (8 modules): Contains the exposure bin definitions, panel aggregation, socrata cache-first client, plotting, regression runner, registry, and privacy scanning code.
2.  **`src/classification/`** (6 modules): Contains the deterministic CAD dictionary mapping, taxonomy classes, hybrid classifier, caching system, and validation audits.

### Verification Matrix:
*   **Module Imports:** Checked and confirmed that all 14 new modules import cleanly with `C:\Users\zhuyw\anaconda3\python.exe`.
*   **Project Harness Check (`check_project_harness.py`):** **PASS**
    *   Verifies that no forbidden Obsidian LaTeX math delimiters exist in markdown notes.
    *   Confirms research language is descriptive/non-causal.
*   **Unit Tests (`pytest`):** **125/125 PASS** (execution time: 5.63s).
    *   Covers the new modular classification layers, regression routines, cache integrity, and schema compliance.
*   **Release Verification (`check_release_outputs.py`):** **PASS**
    *   Audited all 26 required and 24 optional release assets.
    *   Column-level privacy scan returned completely clean.
*   **Backward Compatibility:** Original CLI scripts (`run_smoke_aqi_panel_regression.py`, `build_historical_exposure_bins.py`, etc.) remain in place as lightweight wrappers and continue to function unchanged.

---

## 2. Pass 3 Implementation Roadmap

The target for the next phase is to overhaul the notebook and integrate it directly into the report structure.

### Key Deliverables:
1.  **New Reproducibility Notebook (`notebooks/reviewer_reproduce_and_explore.ipynb`):**
    *   Organized into 10 explicit sections (Orientation, Sources, Previews, Redactions, Aggregation, Taxonomy, Workload Index, Historical Panel, Robustness, Checklist).
    *   Incorporates **dynamic library imports** from `src/classification/` and `src/smoke_aqi/` to demonstrate how researchers can run custom taxonomies or regressions on the fly.
2.  **Backward Compatibility Redirect (`notebooks/reproduce_smoke_aqi_panel.ipynb`):**
    *   Maintains a stub notebook pointing to the new notebook path.
3.  **Specific Section-Level Report Links:**
    *   Adds anchors to cross-link the three sub-reports (`01_full_cad_classification_and_workload_report.md`, `02_methods_and_reproduction_guide.md`, `03_historical_aqi_panel_and_robustness.md`) to relevant notebook sections.
4.  **Landing HTML Page (`report/index.html`):**
    *   Recompiled from `report/index.md` after updating links and the Quick Reference Table.

---

## 3. Key Points for Codex to Check

During the final macro audit, Codex should verify the following points to ensure high quality and compliance:

### A. Privacy Boundaries (Rule 911)
*   [ ] **No raw narrative notes:** Ensure that neither the new notebook cells nor their executed outputs contain columns like `call_type_original_notes` or `call_type_final_notes`.
*   [ ] **No sensitive identifiers or coordinates:** Ensure `cad_number` and `incident_number` are entirely hashed (using `RELEASE_SALT_20260530`) or dropped, and no raw coordinates/addresses appear.
*   [ ] **Check the generated audit json:** Confirm `metadata/safe_sample_privacy_audit.json` correctly logs all kept/dropped columns.

### B. Standard Error / Estimation Divergence
*   [ ] **Model B standard error warning:** Verify that the notebook correctly warns users about the numerical instability (sandwich estimator rank deficiency) when running Model B with strict missing-AQI exclusion on a reduced sample.
*   [ ] **Model B2 standard error validation:** Ensure Model B2 (two-bin, zero-filled missing AQI) is correctly presented as the stable robustness model for plotting.
*   [ ] **Date vs Area clustering differences:** Verify that the wider confidence intervals under supervisor-district clustering are explained in terms of low cluster count (11 districts).

### C. Redirect & Navigation Usability
*   [ ] **Redirect stub functionality:** Open `reproduce_smoke_aqi_panel.ipynb` and verify it clearly guides researchers to run `reviewer_reproduce_and_explore.ipynb`.
*   [ ] **HTML links compilation:** Verify that compiling `index.md` via `src/generate_report_html.py` runs without errors and all links are functional in local browsers.

---

## 4. Mitigation of Stale Plan Confusion

To prevent subsequent agents (like Cline) from getting confused by historical plans, the following measures have been completed:
1.  **Archived Old Plans:** All previous plan and task files (`2026-05-21_*`, `2026-05-26_*`, `2026-05-29_*`, and the Pass 1/2 notebook plan `2026-05-30_051500_*`) have been moved out of the active plans directory to `pilot_911_dv/plans/completed/`.
2.  **Isolated Active Files:** Only the current Pass 3 plan and task checklist (`2026-05-30_073000_antigravity_...`) remain in the active `plans/` folder.
