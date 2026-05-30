# Actions Taken

- **Run ID**: `2026-05-28_172503_antigravity_beland_regression_verification`
- **Date**: 2026-05-28

## Detailed Actions

1. **Inspected Deliverables**:
   - Reviewed `build_historical_exposure_bins.py` and `run_beland_panel_regression.py` to check data aggregator structures and regression definitions.
   - Identified that `"CITIZEN STANDBY"` calls (405 occurrences in 2020) were not classified under any first-order operational class mapping and defaulted to `unclassifiable`.

2. **Code Repair**:
   - Edited `pilot_911_dv/src/build_historical_exposure_bins.py` to add `"CITIZEN STANDBY": "civil_standby"` to `FIRST_ORDER_CLASS_MAP`.

3. **Re-aggregation and Regression Run**:
   - Executed `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/build_historical_exposure_bins.py` to regenerate the daily panel dataset `district_day_exposure_panel.csv`.
   - Executed `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/run_beland_panel_regression.py` to estimate coefficients across primary, negative control, and appendix outcomes.

4. **Results Verification**:
   - Verified that the regression models run successfully with non-null estimates for all 11 safety-production outcomes and 12 negative controls.
   - Confirmed that domestic violence (DV) outcomes are exactly `0.0` with null standard errors due to supervisor district redaction in public Socrata CAD data.

5. **Project Memory Update**:
   - Created a new milestone file: `pilot_911_dv/memory/milestones/2026-05-28_beland_regression_verification_milestone.md`.
   - Appended the milestone link to `pilot_911_dv/memory/milestones/INDEX.md`.
   - Updated the central knowledge graph in `pilot_911_dv/memory/knowledge_graph.md` with links and regression results summary.
   - Updated the shared WebAI layer in `pilot_911_dv/memory/shared_webai_memory.md` to reflect the corrected findings and the redaction constraint.

## Deterministic Memory Hook Log
- **Decision**: memory updated
