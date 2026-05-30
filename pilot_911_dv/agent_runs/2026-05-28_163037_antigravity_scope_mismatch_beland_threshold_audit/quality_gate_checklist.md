# Quality Gate Checklist for Beland Redesign

This document outlines the strict quality controls and privacy gates that must be satisfied before any data artifacts, scripts, or reports from the Beland-aligned redesign are approved.

---

## 1. Privacy & Redaction Gates

- [ ] **No Raw Notes Columns**: Check all CSV, Parquet, and JSON output schemas. The following columns MUST NOT exist in processed tables:
  - `call_type_original_notes`
  - `call_type_final_notes`
  - `classification_text`
  - `note_text` or any direct textual transcription
- [ ] **No Identifiable Geo Data**: Verify that absolute spatial identifiers (such as `intersection_name` or `intersection_point` coordinates) are dropped. Locations must be aggregated to the `police_district` or `analysis_neighborhood` level.
- [ ] **Hashed Record Identifiers**: Check that any row-level keys are hashes (e.g. `record_id_hash`) rather than raw administrative serial keys.
- [ ] **No Raw Notes in Logs/Plots**: Confirm that no debug printouts in execution logs or text snippets on plot annotations leak raw notes.

---

## 2. Methodology & Language Gates

- [ ] **Strict Non-Causal Language**: Scan the reports, code comments, and memos. The following causal terms are FORBIDDEN:
  - `smoke caused` (or `wildfires caused`)
  - `effect of smoke`
  - `treatment effect`
  - `DV incidence rose / fell`
- [ ] **Approved Reporting Language**: Ensure the findings are framed in terms of:
  - `descriptive patterns`
  - `event-window comparisons`
  - `consistent with` / `not consistent with`
  - `safety production` / `emergency response workload`
  - `reported call counts` / `CAD production measures`
- [ ] **Confounder Discussion**: Memos must explicitly address the following limitations:
  - COVID-era behavioral shifts and mobility patterns.
  - Reporting thresholds (how public willingness to call changes during severe smoke).
  - Normal day-of-week and seasonal baseline variation.
  - Holiday effects (e.g., Labor Day).
  - Spatial coarseness of county-level AQI monitors.

---

## 3. Mathematical Delimiter Gates

- [ ] **Obsidian Compatibility Check**: Verify that all Markdown math delimiters use dollar signs ONLY.
  - Correct inline math: `$...$`
  - Correct display block:
    ```md
    $$
    ...
    $$
    ```
  - Forbidden LaTeX forms: `\( ... \)` or `\[ ... \]`. Scan all files to ensure no backslash forms are present.

---

## 4. Code & Data Integrity Gates

- [ ] **Harness Validation**: Run the validation script to verify project directory structures and rules:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
  ```
- [ ] **Unit Tests**: Run pytest to ensure there are no regressions in core utility functions:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```
- [ ] **Winsorization & Robustness**: Verify that regression specifications have options for winsorized or robust (median-based) aggregates to check if results are driven by outlier days (like September 15, 2020).
- [ ] **Date-Level Standard Error Clustering**: Regression scripts must cluster standard errors at the `date` level to account for spatial correlation across districts under common AQI shocks.
