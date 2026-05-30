# Validation Log

- Run: `2026-05-26_204212_antigravity_sf_smoke_dv_validity_v2`
- Status: Verified & Completed (Tasks 1, 2, and 3)

## Verifications Run

1. **V2 Experiment Build Run:**
   - Command: `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py`
   - Result: Completed successfully in background task `task-208`
   - Date: 2026-05-27

2. **Task 1: Optimized Socrata downloads:**
   - Non-overlapping envelope strategy verified.
   - Cache downloads for disjoint pre-season (Jul 16 - Jul 31) and post-season (Oct 16 - Dec 23) segments completed and verified for all years 2017–2024.
   - November 2018 Camp Fire calendar placebo exceedance rate populated successfully as `25.0` (instead of `NaN`) due to the availability of November Socrata CAD data.

3. **Task 2: Stacked specificity regression:**
   - Verified that `compute_stacked_specificity_regressions()` successfully fitted OLS using `statsmodels` with category and date fixed effects.
   - Outputs successfully written to `metadata/specificity_regression.json` for all 6 historical events.

4. **Task 3: Cumulative totals:**
   - Verified that `compute_cumulative_outcomes()` successfully calculated pre/event/post/event+14/event+30 cumulative counts across all 10 outcomes.
   - Outputs successfully written to `data/processed/cumulative_outcomes.csv` (60 rows).

5. **Project Check Harness:**
   - Command: `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py`
   - Result: `Project harness check: PASS`
   - Execution Date: 2026-05-27

6. **Pytest Suite:**
   - Command: `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/`
   - Result: `90 passed in 4.46s`
   - Execution Date: 2026-05-27

7. **Obsidian LaTeX Math Delimiters scan:**
   - Scanned all modified and generated markdown files (`memo.md`, `README.md`). Verified that no forbidden backslash-parenthesis or backslash-bracket LaTeX delimiters were used.

