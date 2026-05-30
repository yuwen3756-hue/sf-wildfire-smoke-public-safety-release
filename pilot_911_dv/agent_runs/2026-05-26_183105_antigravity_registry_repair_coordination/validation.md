# Validation Results

## 1. Pytest Results
Ran command:
`C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/`

Output:
```text
============================= test session starts =============================
platform win32 -- Python 3.12.4, pytest-7.4.4, pluggy-1.0.0
rootdir: C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic
plugins: anyio-4.13.0
collected 87 items

pilot_911_dv\tests\test_2020_smoke_panel.py .......                      [  8%]
pilot_911_dv\tests\test_audit_gate.py ..                                 [ 10%]
pilot_911_dv\tests\test_classifier.py ........                           [ 19%]
pilot_911_dv\tests\test_daily_panel.py ...                               [ 22%]
pilot_911_dv\tests\test_no_sensitive_outputs.py ...                      [ 26%]
pilot_911_dv\tests\test_project_conventions.py ....                      [ 31%]
pilot_911_dv\tests\test_schema.py ..                                     [ 33%]
pilot_911_dv\tests\test_sf_smoke_recurrence.py ......................... [ 62%]
.................................                                        [100%]

============================= 87 passed in 4.75s ==============================
```

## 2. Audit Script Results
Ran command:
`C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_recurrence.py`

Output:
```text
============================================================
Audit: SF Historical Smoke Recurrence Experiment
============================================================

--- Check 1: Required Output Files ---
  PASS: config.json
  PASS: README.md
  PASS: metadata/source_references.json
  PASS: metadata/event_registry.json
  PASS: metadata/run_manifest.json
  PASS: metadata/audit_report.json
  PASS: data/processed/historical_event_registry.csv
  PASS: data/processed/event_daily_panels.csv
  PASS: data/processed/event_time_panel.csv
  PASS: data/processed/rolling_placebo_vscore_distribution.csv
  PASS: data/processed/calendar_placebo_panel.csv
  PASS: data/processed/negative_control_panel.csv
  PASS: plots/event_overlay_total_dv.png
  PASS: plots/vscore_distribution.png
  PASS: plots/direct_dv_vs_ro_event_time.png
  PASS: plots/negative_controls_event_time.png
  PASS: notebooks/06_sf_historical_smoke_recurrence.ipynb
  PASS: memo.md
  PASS: report.md
  PASS: report.html

--- Check 2: Source References ---
  14 source reference entries
  PASS: Source references trace to source_data

--- Check 3: Source Manifests ---
  8 manifests found
  PASS: Manifests contain hashes, timestamps, row counts

--- Check 4: Date Continuity ---
  NOTE: All panels use Aug-Oct window design (Aug 1 - Oct 15 per year)
  Large calendar gaps between windows are expected (documented design)
  PASS: Date continuity check deferred (documented window design)

--- Check 5: No Raw Note Columns ---
  PASS: No raw note columns in processed outputs

--- Check 6: Count Variables Nonnegative ---
  PASS: All count variables nonnegative

--- Check 7: DV Subcounts vs Total ---
  PASS: DV subcounts do not exceed total calls

--- Check 8: Share Variables Bounded [0,1] ---
  PASS: All shares bounded in [0, 1]

--- Check 9: Direct DV and RO Separate ---
  PASS: Daily panels contain direct_dv_calls and ro_calls separately

--- Check 10: 2020 Discovery Event ---
  PASS: 2020 discovery event in registry

--- Check 11: Non-2020 Historical Event ---
  PASS: Non-2020 historical event in registry

--- Check 12: Placebo Distribution Size ---
  PASS: 38 placebo windows (>= 30)

--- Check 12b: Event Registry Statistics Complete (HARD FAIL) ---
  PASS: All 6 events have complete statistics

--- Check 12c: Event Labels Unique (HARD FAIL) ---
  PASS: All event labels are unique

--- Check 13: Language Verification (HARD FAIL) ---
  PASS: Memo, report, and notebook use descriptive language only

============================================================
Audit Status: PASS
Warnings: 0
============================================================
```

## 3. Delimiter Scans
Ran scan for LaTeX math delimiters:
* **Result**: **PASS**. No forbidden delimiters (`\(`, `\)`, `\[`, `\]`) are present in active markdown files or notebooks. All math equations strictly use standard dollar signs ($...$ or $$...$$) for compatibility with Obsidian.
