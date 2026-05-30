# Reviewer Package Checklist

Use this before sending outputs to web AIs, professors, or external reviewers.

## Data Integrity

- Canonical registry has no missing event statistics.
- Narrative numbers match the registry after rounding.
- Source data cache paths and manifests are recorded.
- Row counts, hashes, and query parameters are saved.

## Privacy

- Processed CSVs do not include raw note columns.
- Markdown, notebooks, HTML, plots, and logs do not show full raw note text.
- Exact addresses are not exposed.

## Research Language

- Counts are described as reported calls or observed call records.
- Causal claims are avoided unless the design supports them.
- Limitations cover weather, holidays, seasonality, reporting behavior,
  redaction, and source-data coarseness.

## Reviewer Readiness

- Report, memo, notebook, plots, and metadata agree.
- Plots do not imply stronger conclusions than the text.
- Audit status and warnings are visible.
- All commands used for validation are recorded.

## Required Commands

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```
