# Validation Log

- Run: `2026-05-28_133212_antigravity_orange_sky_workload_index_reorientation`
- Status: Pass

## Verification Commands & Outputs

### 1. Hardened Micro-Dynamics & Workload Audit
Command:
```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
```
Output:
```text
--- Running Orange Sky Micro-Dynamics Audit ---
Checking: Required files presence and non-emptiness...
[PASS] All required files exist and are non-empty.
Checking: Sum of row counts across the generated panels matches the 43,222 limit...
[PASS] micro_record_panel_hashed_no_text.csv row count matches 43,222.
[PASS] hourly_window_panel.csv sum of calls matches 43,222.
[PASS] district_window_panel.csv sum of calls matches 43,222.
[PASS] workload_index_hourly.csv sum of calls matches 43,222.
[PASS] workload_index_daily.csv sum of calls matches 43,222.
[PASS] workload_index_by_window.csv sum of calls matches 43,222.
[PASS] workload_dv_overlay.csv sum of calls matches 43,222.
Checking: Absence of duplicate record ID hashes...
[PASS] Absence of duplicate record ID hashes verified.
Checking: Zero occurrences of forbidden raw note and location columns in CSV files...
[PASS] Zero occurrences of forbidden columns in all CSV outputs.
Checking: Non-negativity of operational durations...
[PASS] Operational durations checks passed.
Checking: Share bounds check in outputs...
[PASS] Share bounds check in outputs passed.
Checking: v0.3 reallocation provenance columns in panel...
[PASS] All required v0.3 reallocation columns are present in panel.
Checking: reallocation_applied column bounds...
[PASS] reallocation_applied column is bounded 0/1.
Checking: No DV labels changed by reallocation...
[PASS] Verified that no DV labels were changed by reallocation.
Checking: Reallocated first-order distribution file reconciles to 43,222...
[PASS] Reallocated first-order distribution row counts reconcile to 43,222.
Checking: Sensitivity row counts reconcile to 43,222...
[PASS] Sensitivity row counts reconcile to 43,222.
Checking: Run manifest path existence...
[PASS] Run manifest outputs verified.
Checking: Markdown and HTML files compliance (Obsidian math, non-causal language, note columns)...
[PASS] Markdown files compliance verified.
Checking: Report table and CSV output consistency...
[PASS] Report status metrics match CSV actuals.
[PASS] Table row for window 'event' is consistent with CSV actuals.
[PASS] Table row for window 'post_30' is consistent with CSV actuals.
[PASS] Table row for window 'pre_30' is consistent with CSV actuals.
[PASS] Table row for window 'seasonal_non_event_control' is consistent with CSV actuals.
[PASS] Report table and CSV output consistency verified.

[PASS] Orange Sky micro-dynamics audit passed.
  - Verified rows: 43,222
  - No raw note columns exported.
  - Required outputs, plots, reports, and manifest present.
```

### 2. Project Harness Check
Command:
```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```
Output:
```text
Project harness check: PASS
```

### 3. Unit Test Suite (pytest)
Command:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```
Output:
```text
============================= 99 passed in 5.21s ==============================
```

## Validation Verdict
All validation checks have passed successfully. Reallocation rules, dashboard styles, notebook executions, and metadata manifests are fully integrated.
