# Implementation Plan: SF Smoke-DV Measurement Validity Pack v2

Establish an airtight, reproducible measurement validity framework to test whether
wildfire-smoke exposure is associated with changes in reported domestic-violence-related
calls for service in San Francisco, and whether unstructured notes reveal reported calls
that standard dispatch categories miss.

## User Review Required

> [!IMPORTANT]
> - **Experiment Folder Name:** Compiles with the project rules as `pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/`.
> - **OLS Linear Regressions:** Uses `statsmodels` (which is present as version 0.14.2 in the Anaconda python environment) to run the stacked OLS regression.
> - **Field Mapping definitions:** Specifies exact Socrata CAD field names for note classification, text missingness, and DV flags.

## Open Questions

> [!NOTE]
> - **Weather and Visibility data:** Currently, weather data under `source_data/noaa_weather/USW00023234` is only cached for 2020. This v2 validity pack focuses on internal validity and will defer continuous weather and visibility controls until SFO Socrata/NOAA caches are fully populated for 2017-2024.

## Proposed Changes

We will create a new experiment folder, write new builder and auditor scripts, and execute them via Cline.

### 1. File Field Mapping definitions

To avoid ambiguity, the following field names and indicators are mapped from Socrata CAD data:
- **Text availability indicator (`text_available_flag`):** `1` if `call_type_original_notes` is not null/blank/nan, `0` otherwise.
- **Suppressed/redacted indicator (`text_redacted_flag`):** `1` if `sensitive_call` is `True`, `0` otherwise.
- **Direct DV (`dv_structured_flag`):** `1` if `call_type_original_desc` ends with `" DV"`, `0` otherwise.
- **Notes-only DV:** `1` if notes keyword hit matches DV pattern and structured code is NOT DV, `0` otherwise.
- **Combined DV (`dv_combined_flag`):** `1` if `dv_structured_flag == 1` or notes keyword hit matches DV pattern and is not negated, `0` otherwise.
- **RO / legal protection:** `1` if restraining order keyword is hit in notes and not negated, `0` otherwise.
- **Augmented DV (Full Sample):** Equivalent to `dv_combined_flag` across the full sample (evaluates to `dv_structured_flag` when notes are missing/blank).

### 2. Shared Source Code

#### [NEW] [build_sf_smoke_dv_validity_v2.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py)
Replaces the legacy build script. Orchestrates the v2 validity build in 6 sequential phases.

#### [NEW] [audit_sf_smoke_dv_validity_v2.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_smoke_dv_validity_v2.py)
Validates completeness, structural bounds, zero raw notes leakages, and descriptive language compliance.

### 3. Experiment Directory: `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2`

The new experiment folder will follow standard structure:
- `README.md`
- `config.json`
- `data/raw/` (reused/linked to cache)
- `data/interim/`
- `data/processed/`
- `metadata/`
- `plots/`
- `notebooks/`
- `memo.md`

## Verification Plan

### Automated Tests
- Run `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/` to verify that all existing tests pass.
- Run `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py` to verify harness checks.
- Run the new audit script `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_dv_validity_v2.py` to verify validation constraints.
