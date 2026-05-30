# Validation

- Run: `2026-05-27_002411_antigravity_nlp_marginal_value_scaleup`
- Status: Scale-Up Completed & Checked

## Pre-Planning Code Verification
We verified that the existing workspace is compile-safe and matches the current project requirements.

### Commands Executed

1. Python compilation check:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py
   ```
   *Result*: Success (no syntax or compilation errors).

2. Project harness validation:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
   ```
   *Result*: PASS.

## Post-Implementation Verification

1. External audit script verification:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_nlp_marginal_value_trial.py
   ```
   *Result*: PASS. All 7 checks (manifest files present, no raw notes, record ids hashed, nlp label vocabulary, not classifiable not negative, control call class vocabulary, obsidian math delimiters) passed successfully.

## Scale-Up Run Verification (Prompt 3)
- Scale-up run executed with `--sample-size 200`.
- API key was successfully injected at runtime and cleared post-run.
- NLP Label Counts:
  - `not_classifiable`: 127
  - `negative`: 31
  - `positive`: 27
  - `uncertain`: 15
- Decision Rule Result: **Preliminary Case B** (NLP adds cases, but the small trial does not visibly change the event-pattern direction).
- Run Audit and Project Harness check command:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_nlp_marginal_value_trial.py
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
  ```
  *Result*: PASS.
