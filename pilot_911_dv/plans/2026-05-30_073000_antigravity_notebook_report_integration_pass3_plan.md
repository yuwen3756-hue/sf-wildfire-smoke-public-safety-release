# Pass 3 Implementation Plan: Reviewer Notebook and Report Integration (Approved with Fixes)

Rework the public-safety wildfire-smoke exposure release package (`pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/`) from a static report bundle into a reviewer-facing reproducibility and data-exploration package.

This plan details the implementation of **Pass 3: Reviewer Notebook and Report Integration**.

## Context & Objective
*   **Completed Work:** Pass 1 (Data Samples and Source Catalog) and Pass 2 (Mini-Library Refactoring) are fully completed and verified.
*   **Goal of Pass 3:** Transition the replication notebook `notebooks/reproduce_smoke_aqi_panel.ipynb` to the new comprehensive `notebooks/reviewer_reproduce_and_explore.ipynb` to act as a data-exploration tool, while keeping the legacy notebook as a backward-compatibility redirect stub. Integrate this notebook into the three core reports via specific section-level cross-links, compile the final landing HTML, and run full validations.

## Proposed Changes

### 1. Notebooks

#### [NEW] [reviewer_reproduce_and_explore.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb)
Create a new premium reproducibility notebook containing 10 key sections:
1.  **Orientation:** Project summary, goals, Conda/Pip environment instructions.
2.  **Sources:** Details on the 4 DataSF layers (CAD Calls, Incidents, RIPA Stops, Use of Force) and URLs.
3.  **Previews:** Loading and printing raw rows from `data/official_samples/` to give researchers a first impression of the data structure.
4.  **Redactions:** Reviewing privacy boundaries (dropped narrative text, coordinates) and demonstrating the stable public salt hashing (`RELEASE_SALT_20260530`) for identifiers.
5.  **Aggregation and Denominator Tiers:** Explaining the daily supervisor-district aggregation logic, timing metrics, and on-view rates. Explaining the denominator tiers (Tiers A, B, C, D) and workload sensitivity testing.
6.  **Taxonomy & Library Imports:** *Dynamic Library Demo.* Import `src/classification/` and run `cad_dictionary.classify_cad_record` on sample records to demonstrate taxonomy mapping. Imports should be local to the release package `release_packages/sf_wildfire_smoke_public_safety_aqi/src/` rather than project root `pilot_911_dv/src/`.
7.  **Workload Index:** Reconstructing the v3 workload index for the September 2020 Orange Sky event window.
8.  **Historical Panel & Library Imports:** *Dynamic Library Demo.* Import `src/smoke_aqi/` and execute `run_pooled_regression` dynamically. The demo should run only one lightweight model (e.g. primary outcome `total_calls`).
9.  **Robustness:** Presenting pre-computed robustness checks (2-bin vs 3-bin, Date vs Area clustering, daily weather controls, COVID sensitivity models) using precomputed CSV outputs.
10. **Checklist:** Validation steps for reviewers.

#### [MODIFY] [reproduce_smoke_aqi_panel.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reproduce_smoke_aqi_panel.ipynb)
Rewrite the legacy notebook to serve as a backward-compatibility redirect stub pointing to `notebooks/reviewer_reproduce_and_explore.ipynb`.

### 2. Reports & Landing Page

#### [MODIFY] [index.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/index.md)
Update the navigation map to link to the new notebook path and add anchors to specific notebook sections using both path and human-readable section labels in the Quick Reference Table.

#### [MODIFY] [01_full_cad_classification_and_workload_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/01_full_cad_classification_and_workload_report.md)
Link to notebook Section 7 (Workload Index) and Section 5 (Aggregation and Denominator Tiers) using path + human-readable labels.

#### [MODIFY] [02_methods_and_reproduction_guide.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/02_methods_and_reproduction_guide.md)
Link to notebook Section 8 (Historical Panel) and Section 9 (Robustness) using path + human-readable labels.

#### [MODIFY] [03_historical_aqi_panel_and_robustness.md](file:///c:/Users/zhuyw%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/03_historical_aqi_panel_and_robustness.md)
Link to notebook Section 8 (Historical Panel) and Section 9 (Robustness, clustering, COVID models) using path + human-readable labels.

### 3. Registry and Verification

#### [MODIFY] [release_manifest.json](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/metadata/release_manifest.json)
Update size and hash specifications.

#### [MODIFY] [check_release_outputs.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/check_release_outputs.py)
Include the new notebook in `REQUIRED_FILES`.

---

## Verification Plan

### Automated Verification
1. Run the new notebook using `nbconvert`.
2. Scan the executed notebook JSON for forbidden privacy fields: `call_type_original_notes`, `call_type_final_notes`, coordinates, addresses, credentials, and API tokens.
3. Delete the executed validation file.
4. Run `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py`.
5. Run `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/check_release_outputs.py`.
6. Run `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/`.
