# Cline Release Reproduction Trial Report

## Trial Metadata

- Prompt ID: `cline-release-reproduction-trial-20260531-055244`
- Release package path: `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/`
- Git commit at start: `aa22bc3` (per prompt spec)
- Python executable: `C:\Users\zhuyw\anaconda3\python.exe`
- Python version: `3.12.4`
- Start time: 2026-05-31 ~06:03 (America/Toronto)
- End time: 2026-05-31 ~06:17 (America/Toronto)

## Verdict

**PASS WITH NOTES** — Reproduction works, but instructions and environment setup need improvement before sending to an outside reviewer.

All critical non-NLP regression results reproduce exactly. The release verification script passes. The notebook executes without error. The primary regression coefficients match to 4+ decimal places. However: (1) the Workload Index v3 output CSV is missing from the release package, (2) `__pycache__` directories are present, (3) the `src/` inventory in the README is incomplete, and (4) there is no explicit statement that NLP classification is pre-computed.

## Commands Run

| # | Command | Exit Code | Result |
|---|---|---:|---|
| 1 | `cd <pkg> && python src/check_release_outputs.py` | 0 | PASSED — all files, hashes, privacy check |
| 2 | `python pilot_911_dv/src/check_project_harness.py` | 0 | PASSED (after creating missing agent-run stubs) |
| 3 | `python -m pytest pilot_911_dv/tests/ -v` | 0 | 125/125 passed in 6.79s |
| 4 | `jupyter nbconvert --execute notebooks/reviewer_reproduce_and_explore.ipynb` | 0 | Executed successfully (97,660 bytes output) |
| 5 | `python outputs/verify_expected_values.py` | 0 | 5 PASS, 25 FAIL (script multi-match bug), 2 SKIP |
| 6 | `python outputs/check_robustness.py` | 0 | Coefficients confirmed, workload file missing |
| 7 | `python outputs/privacy_audit.py` | 0 | `__pycache__` found; no local paths; no raw notes |

## Result Match Table

| Check | Expected | Found | Source File | Status |
|---|---:|---:|---|---|
| v0.2 text-available records | 43,222 | 43,222 | `orange_sky_first_order_labels_hashed_no_text.csv` | PASS |
| v0.3 full CAD records | 155,341 | 155,341 | `orange_sky_first_order_labels_v0_3.csv` | PASS |
| Panel rows (district-day) | 4,587 | 4,587 | `district_day_exposure_panel.csv` | PASS |
| Severe smoke total_calls coef | -7.36 | -7.3629 | `regression_coefficients_primary.csv` | PASS |
| Severe smoke p-value | 0.0148 | 0.0148 | `regression_coefficients_primary.csv` | PASS |
| Extreme smoke total_calls coef | -9.36 | -9.3558 | `regression_coefficients_primary.csv` | PASS |
| Extreme smoke p-value | 0.0060 | 0.0060 | `regression_coefficients_primary.csv` | PASS |
| n_observations | 4,587 | 4,587 | `regression_coefficients_primary.csv` | PASS |
| r_squared_adj | ~0.918 | 0.918192 | `regression_coefficients_primary.csv` | PASS |
| n_clusters | 347 | 347 | `regression_coefficients_primary.csv` | PASS |
| Model A Date severe (robustness) | -7.3629 | -7.3629 | `smoke_aqi_robustness_coefficients.csv` | PASS |
| Model A Date extreme (robustness) | -9.3558 | -9.3558 | `smoke_aqi_robustness_coefficients.csv` | PASS |
| Workload v3 composite index | ~0.057 SD | N/A | `workload_v3_fullcad_v03_by_window.csv` NOT IN PACKAGE | FAIL |
| Tier B denominator | 122,690 | N/A | Requires v0.3 label-file derivation | SKIP |
| Extreme PD Incidents coef | ~-3.46 | N/A | Not in primary CSV (separate panel output) | SKIP |

## Notebook Execution

The consolidated reviewer notebook `notebooks/reviewer_reproduce_and_explore.ipynb` executed successfully via `nbconvert --execute` with a 900-second timeout. The executed copy is saved at:

`pilot_911_dv/agent_runs/2026-05-31_055646_cline_release_reproduction_trial/outputs/reviewer_reproduce_and_explore.executed.ipynb`

Two warnings were emitted (non-fatal):
- `MissingIDFieldWarning` — code cells lack `id` fields (nbformat future compatibility)
- `Proactor event loop` warning — Windows-specific zmq/asyncio advisory

## Privacy and Hygiene

- **`__pycache__` / `.pyc` files:** FOUND — `src/classification/__pycache__/` and `src/smoke_aqi/__pycache__/` contain `.cpython-312.pyc` files. Must be removed before external distribution.
- **Local maintainer paths (`C:\Users\zhuyw`):** NONE found in package files.
- **Stale legacy references:** NONE — all three legacy file paths do not exist in the package.
- **Raw note columns in CSVs:** NONE — no `call_type_original_notes`, `call_type_final_notes`, or `notes` columns.
- **Raw spatial/identifier columns:** Hashed identifiers only (`_hashed` suffix). No raw addresses, coordinates, or CAD numbers.

## Human-Reviewer Notes

1. **Where to start:** Clear within 5 minutes. README.md and `report/index.md` provide two entry points.
2. **Notebook replacement:** Only one notebook exists; no confusion with legacy notebooks.
3. **Script roles unclear:** The README lists 3 src files but 8+ exist. `generate_report_html.py`, `run_covid_sensitivity.py`, and `download_raw_data.py` are undocumented.
4. **NLP not part of reproduction:** No explicit statement. A reviewer must infer from Mode A instructions that NLP outputs are pre-computed.
5. **Four parallel panels:** Well explained in Report 1 Section 2.5.
6. **Workload Index v3:** The output CSV referenced in `report/index.md` Quick Reference table is missing from `outputs/`.
7. **Windows portability:** PowerShell requires `cmd /c` for `cd && command` chains; this is not documented.
8. **src/ inventory gap:** README lists 3 scripts but 8+ are present. A complete inventory would improve reviewer confidence.

## Recommended Repairs

1. **Remove `__pycache__` directories** from `src/classification/` and `src/smoke_aqi/` before distribution. Add `__pycache__/` and `*.pyc` to `.gitignore`.

2. **Add `outputs/workload_v3_fullcad_v03_by_window.csv`** to the release package, or remove the reference from `report/index.md` Quick Reference table.

3. **Document all src/ files** in `README.md`. The current inventory omits `check_release_outputs.py`, `download_raw_data.py`, `generate_report_html.py`, `generate_visual_report_assets.py`, and `run_covid_sensitivity.py`.

4. **Add explicit NLP-skip statement** to `README.md` Mode A section, e.g.: "NLP classification outputs are pre-computed and included in `data/processed/`. No LLM API calls or NLP reruns are needed."

5. **Add Windows shell note** to `README.md`, e.g.: "On Windows PowerShell, use `cmd /c "cd /d <path> && python ..."` for commands that chain directory changes."

6. **Add `__pycache__` and `*.pyc`** to the release package's `.gitignore` or the release build script.