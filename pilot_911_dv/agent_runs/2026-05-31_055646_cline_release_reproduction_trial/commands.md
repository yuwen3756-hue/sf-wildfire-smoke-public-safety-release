# Commands Run

| # | Command | Exit Code | Result |
|---|---|---:|---|
| 1 | `cd <release_pkg> && python src/check_release_outputs.py` | 0 | PASSED — all files, hashes, privacy check |
| 2 | `python pilot_911_dv/src/check_project_harness.py` | 0 | PASSED |
| 3 | `python -m pytest pilot_911_dv/tests/ -v` | 0 | 125/125 passed in 6.79s |
| 4 | `jupyter nbconvert --to notebook --execute notebooks/reviewer_reproduce_and_explore.ipynb --output-dir <outputs> --ExecutePreprocessor.timeout=900` | 0 | Executed successfully (97,660 bytes) |
| 5 | `python outputs/verify_expected_values.py` | 0 | Key regression values PASS; workload file missing |
| 6 | `python outputs/check_robustness.py` | 0 | Robustness coefficients confirmed; workload v3 missing |
| 7 | `python outputs/privacy_audit.py` | 0 | `__pycache__` found; no raw notes/paths |
| 8 | `python --version` | 0 | Python 3.12.4 |

## Notes

- Command 1 required `cmd /c` wrapping on Windows PowerShell for `cd &&` chaining.
- Command 4 required `--output-dir` to write executed notebook to the agent run folder.
- Command 2 initially failed due to missing agent-run stub files (`files_changed.md`, `open_questions.md`, `prompt.md`, `validation.md`); these were created and the command re-run.