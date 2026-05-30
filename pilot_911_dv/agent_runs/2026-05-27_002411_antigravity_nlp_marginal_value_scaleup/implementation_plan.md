# Implementation Plan: SF NLP Marginal-Value Scale-Up Coordination

This plan coordinates the scale-up (150-250 records) of the SF NLP marginal-value measurement supplement using a stratified sampling design.

## User Review Required

> [!IMPORTANT]
> - Large-scale OpenRouter classification (150-250 records) using DeepSeek V4 Flash will be executed by Cline *only after* this coordination plan is approved.
> - The API key `OpenrouterAPI` will be provided at runtime only and must not be written to any files, logs, or prompt files.

## Proposed Changes

We will split the implementation into three distinct stages:
1. **Stratified Sampling Implementation**: Modify [build_sf_nlp_marginal_value_trial.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py) to support advanced CLI arguments and stratified sampling.
2. **Audit Verification Script**: Create a new audit script [audit_sf_nlp_marginal_value_trial.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_nlp_marginal_value_trial.py) to automatically verify privacy constraints, label schema validity, and Markdown math compliance.
3. **Scale-Up Execution**: Run the scale-up with 200 records using OpenRouter.

---

### Component: build_sf_nlp_marginal_value_trial.py

#### [MODIFY] [build_sf_nlp_marginal_value_trial.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py)
- Support CLI options:
  - `--sample-size` (alias/replacement for `--max-llm-records`, default: 40; this is a deliberate small-trial default value change from 80 to 40)
  - `--negative-control-share` (default: 0.1)
  - `--event-window-share` (default: 0.5)
  - `--random-seed` (default: 42)
- Re-architect `sample_for_nlp` to:
  - Separate eligible records into Event Window (dates of wildfire smoke events) and Matched Non-Event Window.
  - **Matched Non-Event Window Rules**: Draw controls from the same calendar year, strictly outside event windows and post-event windows (exclude event days and the 30-day post-event recovery window). Control pools should match the seasonal envelope (August-October) and maintain a similar day-of-week composition where feasible.
  - Target positive sampling weight on: Leslie-Wilson hits, expanded-dictionary hits, welfare/assist, assault/threat/fight, civil standby, suspicious/trespass, and noise.
  - Downweight `traffic_vehicle` calls so they are only included up to the specified negative control share.
  - Save `control_call_class` as a structured operational category, keeping it strictly separate from `dv_nlp_label`.

---

### Component: audit_sf_nlp_marginal_value_trial.py

#### [NEW] [audit_sf_nlp_marginal_value_trial.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_nlp_marginal_value_trial.py)
Create a validator to perform the following checks and write the result to `outputs/nlp_trial_external_audit.json`:
- **Required Outputs Check (Manifest Scope)**: Verify that all files listed in the experiment run manifest exist under their respective experiment paths (relative to the experiment root, encompassing `reports/`, `plots/`, `metadata/`, `data/`, etc.).
- **No Raw Note Export**: Assert no columns like `call_type_original_notes` or `call_type_final_notes` exist in any output CSV/JSON, and verify that the manifest/hashed labels contain no plaintext note snippets.
- **Salted Hashing**: Check that record IDs are hashed and match the safe hash length.
- **Label Schema Validity**: NLP labels must only belong to `{"positive", "negative", "uncertain", "not_classifiable"}`.
- **Strict Negative Accounting**: Verify that missing notes and `not_classifiable` records are *not* treated as negative labels.
- **Controlled Vocab**: `control_call_class` values must fall within the allowed set (`traffic_vehicle`, `noise`, `property_theft`, `welfare_mental_health`, `civil_standby`, `assault_threat_fight`, `suspicious_trespass`, `alarm`, `other`).
- **Obsidian Delimiters**: Check that no backslash-bracket or backslash-parenthesis math delimiters are used in Markdown files.

## Verification Plan

### Automated Tests
- Run compilation:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py
  ```
- Run standard audit check:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_nlp_marginal_value_trial.py
  ```
- Run project harness checks:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
  ```
