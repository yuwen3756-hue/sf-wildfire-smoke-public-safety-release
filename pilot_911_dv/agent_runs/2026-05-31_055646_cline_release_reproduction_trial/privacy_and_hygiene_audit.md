# Privacy and Hygiene Audit

## 1. Cache / Temporary / Checkpoint Files

**FAIL** — `__pycache__` directories and `.pyc` files found inside the release package:

- `src/classification/__pycache__/` — contains `cad_dictionary.cpython-312.pyc`, `first_order_taxonomy.cpython-312.pyc`, `__init__.cpython-312.pyc`
- `src/smoke_aqi/__pycache__/` — contains `privacy.cpython-312.pyc`, `regression.cpython-312.pyc`, `__init__.cpython-312.pyc`

No `.tmp`, `.bak`, `.log`, or `.ipynb_checkpoints` found.

**Recommendation:** Add `__pycache__` and `*.pyc` to `.gitignore` for the release package, or delete them before distribution. They leak platform-specific bytecode and are unnecessary for reproduction.

## 2. Local Absolute Maintainer Paths

**PASS** — No occurrences of `C:\Users\zhuyw` found in any `.py`, `.md`, `.json`, `.yml`, or `.txt` file inside the release package.

## 3. Stale Legacy References

**PASS** — None of the following legacy files exist:

- `notebooks/reproduce_smoke_aqi_panel.ipynb` — not found
- `report/professor_synthesis_report.md` — not found
- `report/reproduction_methodology_guide.md` — not found

## 4. Raw Note Columns in Released CSVs

**PASS** — No released CSV contains columns named `call_type_original_notes`, `call_type_final_notes`, or `notes`.

## 5. Raw Spatial / Identifier Columns in Row-Level Label Files

**PASS (acceptable)** — Columns `cad_number_hashed` and `incident_number_hashed` were found in:

- `data/event_window_extracts/cad_orange_sky_2020.csv`
- `data/event_window_extracts/incidents_orange_sky_2020.csv`
- `data/official_samples/cad_100row_sample.csv`
- `data/official_samples/incidents_100row_sample.csv`

These are **hashed** identifiers (suffix `_hashed`), not raw CAD/incident numbers. No `address`, `latitude`, `longitude`, or `coordinates` columns found. This is acceptable for review purposes.

## 6. Report File Completeness

**PASS** — All six report files referenced in `report/index.md` exist:

- `report/01_full_cad_classification_and_workload_report.md`
- `report/02_methods_and_reproduction_guide.md`
- `report/03_historical_aqi_panel_and_robustness.md`
- `report/index.md`
- `report/index.html`
- `report/source_data_guide.md`

## Summary

| Check | Status |
|---|---|
| No `__pycache__` / `.pyc` | FAIL |
| No local maintainer paths | PASS |
| No stale legacy references | PASS |
| No raw note columns in CSVs | PASS |
| No raw spatial/ID columns | PASS (hashed OK) |
| All report files present | PASS |

**Overall hygiene: FAIL** — The `__pycache__` directories must be removed before external distribution.