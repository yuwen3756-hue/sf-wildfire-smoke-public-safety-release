# Validation and Auditing Results

## Automated Tests

- **Project Harness**: **PASS**
  - Command: `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py`
  - Output: `Project harness check: PASS`

- **Pytest Suite**: **PASS**
  - Command: `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/`
  - Output: `99 passed in 4.99s`

## Markdown Formatting Checks

- **Obsidian LaTeX Math Delimiters Scan**: **PASS**
  - All mathematical equations and statistics in updated Markdown files (`shared_webai_memory.md`, `knowledge_graph.md`, `INDEX.md`, and `2026-05-28_beland_regression_verification_milestone.md`) utilize only standard dollar-sign delimiters (`$...$` and `$$...$$`).
  - No `\(` or `\[` syntax was introduced.

## Privacy Check

- **Raw CAD Notes Leak Check**: **PASS**
  - Checked `district_day_exposure_panel.csv` and all outputs in `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/outputs/`.
  - No notes columns (`call_type_original_notes`, `call_type_final_notes`, etc.) are present in any compiled files.
  - Hashed/redacted structures are strictly preserved.
