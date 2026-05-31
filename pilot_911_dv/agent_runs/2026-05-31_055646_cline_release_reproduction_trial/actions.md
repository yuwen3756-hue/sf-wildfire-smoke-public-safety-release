# Actions Log

## 2026-05-31 ~06:03 — Step 1: Orientation

- Read `report/index.md` (reviewer landing page)
- Read `data/README.md` (data directory description)
- Read `README.md` (package root)
- Listed full release package directory tree
- Verified existence of all 16 files referenced in entry-point docs
- Confirmed no stale legacy file references
- Updated `confusions_and_blockers.md` with file-existence resolution

## 2026-05-31 ~06:06 — Step 2: Release Verification

- Ran `src/check_release_outputs.py` from release package root
- Exit code: 0. All 37 required files present with SHA-256 hashes. All optional outputs present. Privacy check passed.

## 2026-05-31 ~06:07 — Step 3: Project-Level Validation

- Ran `check_project_harness.py` — initial FAIL due to missing agent-run stub files
- Created `prompt.md`, `files_changed.md`, `open_questions.md`, `validation.md` stubs
- Re-ran harness — PASSED
- Ran `pytest pilot_911_dv/tests/ -v` — 125/125 passed in 6.79s

## 2026-05-31 ~06:09 — Step 4: Notebook Trial

- Ran `jupyter nbconvert --execute` on `reviewer_reproduce_and_explore.ipynb`
- Executed successfully (97,660 bytes output). Two non-fatal warnings (MissingIDFieldWarning, Proactor event loop).

## 2026-05-31 ~06:10 — Step 5: Non-NLP Result Checks

- Wrote and ran `outputs/verify_expected_values.py`
  - v0.2 records: 43,222 PASS
  - v0.3 records: 155,341 PASS
  - Severe smoke coefficient: -7.3629 PASS
  - Extreme smoke coefficient: -9.3558 PASS
  - Workload v3 output file: NOT FOUND (FAIL)
- Wrote and ran `outputs/check_robustness.py`
  - Model A Date severe/ extreme confirmed
  - 4 model families, 22 outcomes confirmed
  - Workload v3 file confirmed missing from outputs/

## 2026-05-31 ~06:13 — Step 6: Privacy and Hygiene Audit

- Wrote and ran `outputs/privacy_audit.py`
  - `__pycache__` found in `src/classification/` and `src/smoke_aqi/` (FAIL)
  - No local maintainer paths (PASS)
  - No stale legacy references (PASS)
  - No raw note columns (PASS)
  - Hashed identifiers only in event_window_extracts and official_samples (acceptable)

## 2026-05-31 ~06:16 — Step 7: Human-Reviewer Usability Notes

- Updated `confusions_and_blockers.md` with Step 7 answers

## 2026-05-31 ~06:17 — Step 8: Final Report

- Wrote `final_reproduction_report.md`
- Wrote `results_checklist.md`
- Wrote `privacy_and_hygiene_audit.md`
- Wrote `commands.md`
- Wrote `actions.md`
- Updated `validation.md`

## Memory Update

Memory update not triggered — this is a read-only reproduction trial; no research direction changed.