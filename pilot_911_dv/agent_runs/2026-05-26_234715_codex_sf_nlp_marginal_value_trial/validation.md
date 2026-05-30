# Validation

- Run: `2026-05-26_234715_codex_sf_nlp_marginal_value_trial`
- Status: Completed

## Commands

- `C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py`
- `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py --max-llm-records 40`
- `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py`
- `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv\tests\`

## Results

- Project harness: PASS.
- Pytest: 90 passed.
- Privacy scan of supplement outputs: no raw note-column names or obvious raw CAD identifiers found.
- Obsidian delimiter scan of touched Markdown: no forbidden delimiters found.
- NLP trial audit: raw notes exported false; missing notes treated as non-DV false; aggregate outputs only true; warnings empty.
- Controlled class output created for not-classifiable records using structured call types only.
