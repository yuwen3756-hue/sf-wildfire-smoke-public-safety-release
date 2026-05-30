# Validation

- Run: `2026-05-27_150545_antigravity_orange_sky_first_order_nlp`
- Status: Completed & Verified

## Verification Commands & Outputs
1. **Harness Verification**:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
   ```
   - Result: `Project harness check: PASS`

2. **Standalone Audit script**:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_orange_sky_first_order_nlp.py
   ```
   - Result: `[PASS] All audit checks passed successfully!` (Verified 43,222 records in processed dataset, zero raw notes leaked, taxonomy compliant, Obsidian math delimiters compliant).

3. **Pytest Run**:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
   ```
   - Result: `90 passed in 4.83s`


