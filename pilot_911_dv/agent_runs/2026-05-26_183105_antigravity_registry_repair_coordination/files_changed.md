# Files Changed

## Source Code Modifications (Antigravity Coordinator Cleanup Pass)
- [build_sf_smoke_recurrence.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_smoke_recurrence.py)
  - Replaced overconfident rarity language with descriptive equivalents inside document templates.
- [audit_sf_smoke_recurrence.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_smoke_recurrence.py)
  - Extended Check 5 to verify `report.md` and `06_sf_historical_smoke_recurrence.ipynb` for raw note references.
  - Extended Check 13 to verify `report.md` and the notebook for causal language.
  - Prepended `HARD FAIL` to notes and language-related warnings.
  - Added `report.md` and `report.html` to `REQUIRED_OUTPUTS`.
  - Modified status verification to enforce overall status `FAIL` if any warning contains "HARD FAIL".
- [test_sf_smoke_recurrence.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/tests/test_sf_smoke_recurrence.py)
  - Added `TestReviewerPackageCompliance` test class verifying report and notebook privacy and research language compliance.
  - Added `report.md` and `report.html` to required test output lists.
- [generate_report_html.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/generate_report_html.py) (New HTML compiler)
  - Compiles `report.md` to `report.html` using the `markdown` library, wrapping it in premium custom styling, MathJax formatting, and dark/light theme switching capability.

## Document Cleanups
- [report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/report.md)
  - Replaced en-dash Mojibake `2017 鈥?2024` with hyphen `2017 - 2024`.
  - Replaced "raw dispatcher notes" and "raw CAD notes" with "redacted/suppressed note-derived fields".
  - Replaced overconfident phrases ("statistically rare", "confirms", "highly unusual", "can cause") with descriptive and non-causal alternatives.
- [memo.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/memo.md) (Regenerated)
  - Replaced overconfident/causal wording.
- [06_sf_historical_smoke_recurrence.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/notebooks/06_sf_historical_smoke_recurrence.ipynb) (Regenerated)
  - Replaced overconfident wording in cells.

## Newly Generated Reviewer Deliverables
- [report.html](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/report.html)
  - Fully formatted, premium, interactive HTML version of the clean report.
