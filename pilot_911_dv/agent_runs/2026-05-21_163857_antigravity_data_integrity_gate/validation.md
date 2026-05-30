# Validation Results

The implementation has been verified using two primary mechanisms:

## 1. Pytest suite
Run command:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```
All $27$ tests passed successfully, including:
- `test_project_rule_documents_exist` (project convention files)
- `test_experiment_folders_have_config_and_metadata_layout` (valid config and folders)
- `test_2020_classified_output_has_flags_and_no_raw_notes` (privacy checks)
- `test_markdown_outputs_do_not_show_long_call_note_examples` (no sensitive notes in any markdown or text files)

## 2. Custom Data-Integrity Gate Auditor Script
Run command:
```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_data_integrity_gate.py
```
Output results:
- **Final Gate Status:** `pass_real_pattern`
- **Warnings Count:** $0$
- **Checks Passed ($18/18$):**
  - all_files_present
  - source_references_valid
  - source_manifest_audit_valid
  - diagnostics_loaded
  - privacy_check_no_raw_notes
  - duplicates_check_clean
  - timezone_check_clean
  - received_datetime_complete
  - subcategory_bounds_valid
  - share_parameters_bounded
  - ro_and_direct_dv_separated
  - exposure_weather_merged
  - exposure_pattern_verified
  - negative_controls_valid
  - negative_controls_no_anomalous_drops
  - placebo_years_present
  - placebos_clean
  - event_time_lags_rebounds_valid

