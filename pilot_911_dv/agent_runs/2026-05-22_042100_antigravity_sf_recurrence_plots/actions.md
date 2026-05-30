# Actions Taken

1. **Updated Manifest Registry**:
   - Modified `pilot_911_dv/src/build_sf_smoke_recurrence.py` to register all generated `case_*.png` plots in the `run_manifest.json` manifest.

2. **Redesigned Experiment Report**:
   - Updated `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/report.md` to describe the updated relative-day timelines, 3-day centered rolling averages, and tailored plot panels.
   - Embedded all 6 standalone case-study plots (`plots/case_YYYY_MM_DD.png`) with detailed descriptive observations of call trends.
   - Formatted all text with short lines (under 120 characters) in sections discussing domestic violence calls.

3. **Re-executed Build Script**:
   - Executed: `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/build_sf_smoke_recurrence.py`
   - Verified that all CSVs, plots, metadata, and notebook outputs were regenerated successfully.

4. **Validated the Codebase**:
   - Ran `pytest` suite: `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/`
   - Verified that 74/74 unit tests pass successfully.
