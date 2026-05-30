# Implementation Plan: SF Historical Smoke Recurrence and Rarity Test

**Experiment ID:** `sf_historical_smoke_recurrence_2017_2024`  
**Agent Run Folder:** `pilot_911_dv/agent_runs/2026-05-21_200728_antigravity_sf_smoke_recurrence/`

## Goal Description
The objective of this experiment is to test whether the September 10–14, 2020 drop-then-rebound pattern in reported San Francisco CAD/DV calls is rare, recurring after other historical wildfire-smoke episodes, or explainable by ordinary calendar and holiday volatility.

This is a measurement and observability study focusing on reported calls, not a causal incidence study of true domestic violence (DV) incidence.

We will:
1. Compile EPA daily AQI data for SF from 2017 to 2024 to identify wildfire smoke events based on a threshold-based registry.
2. Download or reuse Socrata CAD calls for identified event windows ($event\_start - 30$ to $event\_end + 30$).
3. Merge SFO airport daily weather summaries from NOAA to verify independent exposure metrics (temperature drops, wind speed stagnation, haze flags).
4. Compute daily outcome counts (total calls, structured DV calls, notes-only DV calls, combined DV calls, direct DV calls, restraining order (RO) calls, shares, negative control categories).
5. Compute recurrence diagnostics (V-score drop-then-rebound metrics, rolling placebo distributions, and calendar placebo comparisons).
6. Generate required plots, metadata, a reproducibility Jupyter notebook, and a descriptive research memo.
7. Implement `audit_sf_smoke_recurrence.py` and run a custom audit and pytest validation.

---

## User Review Required
> [!IMPORTANT]
> **No Overwriting 2020 Gate**: The existing 2020 smoke data-integrity gate results and folder must remain untouched.
>
> **Source Cache Reuse**: Socrata JSON files will be downloaded only if they are not already cached under `pilot_911_dv/source_data/socrata/sf_2zdj-bwza/<year>/`.
>
> **Privacy Enforced**: No raw CAD notes columns (`call_type_original_notes`, `call_type_final_notes`) or raw note text will be exposed in any public logs, processed CSVs, plots, memos, or notebooks. Only aggregate measures and redacted/hashed data will be preserved.
>
> **Descriptive Language**: All interpretations must refer to "reported calls", "observed emergency reporting", or "reporting suppression". Causal phrases like "smoke caused DV" are strictly forbidden.

---

## Proposed Changes

### 1. Source Data & Caching
- **EPA Daily AQI (2017-2024)**: Download `daily_aqi_by_county_<year>.zip` from EPA for all years 2017-2024 if missing, and store in `source_data/epa_aqi/daily_aqi_by_county/<year>/`.
- **NOAA Weather (2017-2024)**: Download SFO daily weather summaries for USW00023234 from 2017-01-01 to 2024-12-31 and store in `source_data/noaa_weather/USW00023234/sfo_weather_2017_2024.json`.
- **Socrata CAD Data**: For each identified smoke event, download closed CAD calls for the window $[event\_start - 30, event\_end + 30]$ from Socrata dataset `2zdj-bwza` if not already cached. Save in `source_data/socrata/sf_2zdj-bwza/<year>/calls_event_<start>_<end>.json`.

### 2. Experiment Setup
- Create `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/`.
- Create subdirectories: `data/raw/`, `data/interim/`, `data/processed/`, `metadata/`, `plots/`, `notebooks/`.
- Create `config.json` detailing the experiment configuration.

### 3. Pipeline Scripts (in `pilot_911_dv/src/`)
- Create `build_sf_smoke_recurrence.py`:
  - Parses EPA AQI data for SF (County Code 75, State Code 6) to build the `historical_event_registry.csv` using the specified consecutive-day and gap definitions.
  - Downloads missing CAD segments for identified event windows.
  - Merges CAD, AQI, and NOAA weather data to build `event_daily_panels.csv`.
  - Computes daily outcomes, negative controls, and relative event-time panels (`event_time_panel.csv`).
  - Computes the V-shape score for events:
    $$V = \text{Mean}_{\text{post}} - \text{Mean}_{\text{event}}$$
    or a normalized drop-rebound metric.
  - Generates the rolling 5-day placebo V-score distribution in the Aug 1–Oct 15 windows across years to compute percentile ranks.
  - Generates `plots/` and `notebooks/06_sf_historical_smoke_recurrence.ipynb`.
  - Writes `memo.md` describing findings with descriptive language.

### 4. Audit & Testing
- Create `pilot_911_dv/src/audit_sf_smoke_recurrence.py`:
  - Checks output CSV schemas, bounding of shares in $[0, 1]$, separate reporting of direct DV and RO, nonnegative counts, manifest integrity, presence of the 2020 discovery event, and lack of sensitive raw notes.
- Create `pilot_911_dv/tests/test_sf_smoke_recurrence.py` to add pytest coverage for:
  - Experiment directory structure.
  - Event registry schemas.
  - V-score validity.
  - Zero sensitive notes in outputs.
  - Integrity of memo statistics.

---

## Verification Plan

### Automated Tests
- Run the new custom auditor script:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_recurrence.py
  ```
- Run the pytest test suite:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```

### Manual Verification
- Review the generated `memo.md` to ensure only descriptive language and dollar-sign math delimiters are used, and that it discusses COVID-19, holiday confounders, and other limitations.
- Review all generated plots.
