# Validation

- Run: `2026-05-29_042420_antigravity_unclassifiable_analysis`
- Status: Execution Verified

## Validation Status

- **Project Harness Validation:** `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py` executed successfully and returns **PASS**.
- **Pytest Suite:** `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/` passes cleanly with **125/125 passed** (including the 26 new v0.3 tests).
- **Privacy Audit:** Verified that no raw call notes, credentials, coordinates, or public `doj_record_id` and exact stop timestamps are exposed in outputs. All local paths are relative in reports.
- **Obsidian Delimiters Check:** Verified that all markdown formulas in outputs, reports, and milestones use only dollar-sign delimiters (`$...$`).
- **Severity Resolution**: Confirmed that RIPA CJIS codes are successfully mapped to Felony, Misdemeanor, and Infraction categories in `ripa_offense_severity.csv` and summarized in the report.
- **v0.3 Pipeline Validation**:
  - Confirmed CAD dictionary maps to fallback classes successfully (e.g. `585` to `traffic_vehicle`, `916` to `suspicious_trespass_security`).
  - Confirmed redacted calls (missing text / `NaN`) map to fallback classes and are logged in metadata with reason code `insufficient_text` and flag `possibly_sensitive_suppressed`.
  - Confirmed `dv_nlp_label` remains `not_classifiable` for all dictionary fallback records, ensuring no false positives or signal contamination.
  - Codex final audit generated the full v0.3 output with `--stage full --reuse-v02-labels`: 155,341 unique hashed records, including 43,222 text-available v0.2-reused records and 112,119 missing-text dictionary-fallback records.
