# Validation

## Commands

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi\src\run_smoke_aqi_panel_regression.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi\src\check_release_outputs.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv\tests\
rg -n "beland_|Beland|C:\\Users|OneDrive|RA_Topic|file:///|sk-or-v1" pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi
```

## Results

- Regression rerun: PASS.
- Release checker: PASS.
- Project harness: PASS.
- Pytest: 99 passed.
- Legacy naming/local-path/API-key scan: PASS, zero matches in release package.
- Forbidden Obsidian delimiter scan: PASS, zero matches in checked Markdown files.
- Notebook execution outputs: cleared; zero executed code cells and zero outputs.

## Model C Consistency

- `model_c_date`, `total_calls`, `smoke_aqi_unhealthy_plus`: coefficient `-5.939847`, SE `2.612646`, p `0.023782`, weather flag `True`.
- `model_c_area`, `total_calls`, `smoke_aqi_unhealthy_plus`: coefficient `-5.939847`, SE `2.694532`, p `0.052051`, weather flag `True`.
