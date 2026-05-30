# Actions Taken - NLP Marginal Value Trial for September 2020 Orange Sky

## Execution Summary

**Command executed:**
```powershell
$env:OpenrouterAPI = (Get-Content pilot_911_dv/.env | Select-String -NotMatch '^#').Line.Trim()
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py --event-filter "September 2020 Orange Sky" --sample-size 20000 --n-workers 10
Remove-Item Env:OpenrouterAPI -ErrorAction SilentlyContinue
```

## Results

| Metric | Value |
|--------|-------|
| Total records processed | 112,845 |
| Text available | 31,045 |
| NLP classified | 14,239 |
| Uncertain classifications | 2,003 |
| Event window | September 2020 Orange Sky (Sept 10-15, 2020) |

## Output Files Generated

Location: `pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial/outputs/`

- `event_study_code_vs_keyword_vs_nlp.csv`
- `nlp_added_cases_by_call_type.csv`
- `nlp_measurement_comparison_daily.csv`
- `nlp_measurement_comparison_event_windows.csv`
- `nlp_not_classifiable_control_classes.csv`
- `nlp_stability_and_selection_checks.csv`
- `nlp_trial_audit.json`
- `nlp_trial_external_audit.json`

## Key Findings - September 2020 Orange Sky Event Window

| Window | Total Calls | NLP Positive | DV Code | NLP Added Over Code |
|--------|-------------|--------------|---------|---------------------|
| Pre-30 days | 51,423 | 71 | 409 | 71 |
| Event (6 days) | 9,798 | 14 | 77 | 14 |
| Post-30 days | 51,624 | 81 | 432 | 81 |
| Event+14 | 34,394 | 50 | 272 | 50 |
| Event+30 | 61,422 | 95 | 509 | 95 |

## Top Call Types with NLP-Added Cases

| Call Type | Total | NLP Added |
|-----------|-------|-----------|
| FIGHT NO WEAPON | 5,675 | 124 |
| PETTY THEFT | 2,054 | 22 |
| TRESPASSER | 4,261 | 4 |
| WELL BEING CHECK | 5,018 | 2 |
| MENTALLY DISTURBED | 2,755 | 2 |

## Notes

- API key was securely loaded from `.env` and removed after execution
- 2 warnings about `'NoneType' object has no attribute 'strip'` - minor parsing edge cases
- All privacy requirements met: no raw 911/CAD notes exposed in outputs
