# Validation

- Run: `2026-05-30_063921_codex_sffd_ems_reconciliation_trial`
- Status: Completed

- `python pilot_911_dv/src/build_sffd_ems_reconciliation_trial.py` completed successfully.
- Build output: 76 daily panel rows, 58,595 SFFD/EMS source rows, 76 regression observations.
- First-pass result: Fire/EMS reported calls and the medical/respiratory proxy both dip during the September 10-14 event window, so the simple EMS-surge claim is not supported by this call-level trial.
- `python pilot_911_dv/src/check_project_harness.py` passed.
- `python -m pytest pilot_911_dv/tests/` passed: 125 tests.
- Touched Markdown files were scanned for forbidden Obsidian math delimiters; no matches found.
- Memory updated.
