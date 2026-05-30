# Validation Log

## Tests
All 22 tests (15 baseline tests and 7 newly activated 2020 wildfire-smoke panel tests) passed successfully.
Run command:
`C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/`

Output log:
```
============================= test session starts =============================
platform win32 -- Python 3.12.4, pytest-7.4.4, pluggy-1.0.0
rootdir: C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic
plugins: anyio-4.13.0
collected 22 items

pilot_911_dv\tests\test_2020_smoke_panel.py .......                      [ 31%]
pilot_911_dv\tests\test_classifier.py ........                           [ 68%]
pilot_911_dv\tests\test_daily_panel.py ...                               [ 81%]
pilot_911_dv\tests\test_no_sensitive_outputs.py ..                       [ 90%]
pilot_911_dv\tests\test_schema.py ..                                     [100%]

============================= 22 passed in 1.97s ==============================
```

## Audits
The 2020 output auditor completed with 0 warnings.
Run command:
`C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_2020_smoke_outputs.py`

Output log:
```json
{
  "audit_timestamp_utc": "2026-05-21T18:06:03.541435+00:00",
  "experiment_root": "C:\\Users\\zhuyw\\OneDrive - Carleton University\\RA_Topic\\pilot_911_dv\\experiments\\sf_2020-08-01_2020-10-15_wildfire_smoke",
  "files_present": {
    "sf_2020_smoke_daily_panel": true,
    "sf_2020_smoke_calls_classified": true,
    "download_log": true,
    "schema_report": true,
    "run_manifest": true,
    "memo": true
  },
  "diagnostics": {
    "n_rows_sf_2020_window": 128437,
    "date_min_sf_2020_window": "2020-08-01",
    "date_max_sf_2020_window": "2020-10-15",
    "notes_nonmissing_rate": 0.21310837219804263,
    "notes_redacted_rate": 0.028434173952988626,
    "structured_dv_count": 1040,
    "notes_dv_count": 168,
    "combined_dv_count": 1208,
    "notes_only_dv_count": 168,
    "structured_only_dv_count": 1040,
    "n_days_daily_panel": 76,
    "aqi_merge_rate": 1.0,
    "max_aqi_window": 223.0,
    "n_pm25_moderate_plus_days": 48,
    "n_pm25_unhealthy_days": 8,
    "mean_combined_dv_pre_event": 15.35,
    "mean_combined_dv_event_window": 14.4,
    "mean_combined_dv_post_event": 16.838709677419356,
    "mean_total_calls_pre_event": 1675.375,
    "mean_total_calls_event_window": 1613.0,
    "mean_total_calls_post_event": 1721.1935483870968
  },
  "warnings": []
}
```
