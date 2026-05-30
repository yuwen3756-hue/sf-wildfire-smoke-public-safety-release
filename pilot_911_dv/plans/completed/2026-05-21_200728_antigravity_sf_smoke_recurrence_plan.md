# Implementation Plan: SF Historical Smoke Recurrence and Rarity Test

**Experiment ID:** `sf_historical_smoke_recurrence_2017_2024`  
**Agent Run Folder:** `pilot_911_dv/agent_runs/2026-05-21_200728_antigravity_sf_smoke_recurrence/`

## Goal Description
The objective of this experiment is to test whether the September 10-14, 2020 drop-then-rebound pattern in reported San Francisco CAD/DV calls is rare, recurring after other historical wildfire-smoke episodes, or explainable by ordinary calendar and holiday volatility.

This is a measurement and observability study focusing on reported calls, not a causal incidence study of true domestic violence (DV) incidence.

We will:
1. Compile EPA daily AQI data for SF from 2017 to 2024 to identify wildfire smoke events based on a threshold-based registry.
2. Download or reuse Socrata CAD calls for identified event windows (event_start - 30 to event_end + 30).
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

## Event Candidates and Definitions
The event registry must explicitly evaluate the following candidates:
- **October 2017**: North Bay fires smoke event.
- **November 2018**: Camp Fire smoke event.
- **September 2020**: Orange-sky smoke event.
- **August-September 2021**: Dixie/Caldor smoke period.
- **Other events**: Any SF daily PM2.5 AQI episodes from 2017-2024 with AQI > 100.

Definitions:
- `pm25_moderate_plus_day`: PM2.5 AQI > 50
- `pm25_unhealthy_day`: PM2.5 AQI > 100
- `pm25_severe_day`: PM2.5 AQI > 150
- `smoke_event`: At least 2 consecutive PM2.5 AQI > 100 days, allowing a 1-day gap.
- `event_start`: First threshold-crossing day (AQI > 100) after at least 7 clean days (AQI <= 100).
- `event_end`: First day after threshold falls below threshold (AQI <= 100) and stays below for 2 days.

---

## Recurrence Diagnostics and V-Score Definition
For each event, pre-event (event_start - 30 to event_start - 1), event (event_start to event_end), and post-event (event_end + 1 to event_end + 30) phases are defined.
For each event and placebo window:
- `drop_pct = (event_mean - pre_mean) / pre_mean`
- `rebound_pct = (post_mean - event_mean) / event_mean`

Across all rolling placebo windows (which contain 5-day windows inside the Aug 1-Oct 15 window for each year 2017-2024), we calculate the mean and standard deviation of `drop_pct` and `rebound_pct`. Let these be $\mu_{drop}, \sigma_{drop}$ and $\mu_{rebound}, \sigma_{rebound}$.
For each window:
- $z(drop\_pct) = (drop\_pct - \mu_{drop}) / \sigma_{drop}$
- $z(rebound\_pct) = (rebound\_pct - \mu_{rebound}) / \sigma_{rebound}$
- $v\_score = -z(drop\_pct) + z(rebound\_pct)$

We will save raw `drop_pct` and `rebound_pct` along with `v_score` in all outputs.

---

## Required Outputs
We will generate exactly the following outputs in `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/`:
- `config.json`
- `README.md`
- `metadata/source_references.json`
- `metadata/event_registry.json`
- `metadata/run_manifest.json`
- `metadata/audit_report.json`
- `data/processed/historical_event_registry.csv`
- `data/processed/event_daily_panels.csv`
- `data/processed/event_time_panel.csv`
- `data/processed/rolling_placebo_vscore_distribution.csv`
- `data/processed/calendar_placebo_panel.csv`
- `data/processed/negative_control_panel.csv`
- `plots/event_overlay_total_dv.png`
- `plots/vscore_distribution.png`
- `plots/direct_dv_vs_ro_event_time.png`
- `plots/negative_controls_event_time.png`
- `notebooks/06_sf_historical_smoke_recurrence.ipynb`
- `memo.md`

---

## Pre-Coding Setup: Agent-Run Folder
Before modifying or running any scripts, we will ensure that the folder `pilot_911_dv/agent_runs/2026-05-21_200728_antigravity_sf_smoke_recurrence/` is fully populated with:
- `README.md`
- `prompt.md`
- `actions.md`
- `files_changed.md`
- `validation.md`
- `open_questions.md`

---

## Strengthened Audit Criteria
The script `pilot_911_dv/src/audit_sf_smoke_recurrence.py` must verify:
1. **Source Traceability**: All outputs trace to correct cache paths in `source_references.json` with hashes, parameters, and row counts.
2. **Date Continuity**: Dates are continuous in all processed daily panels.
3. **No Raw Notes**: Zero raw notes columns (`call_type_original_notes`, `call_type_final_notes`) and zero raw note text are exposed in any processed outputs, Jupyter notebooks, memos, or agent logs.
4. **Descriptive Language Only**: Ensure the memo uses only descriptive terms and avoids causal terminology.
5. **Separation**: Direct DV and RO-related outcomes are separate.
6. **Registry Completeness**: The event registry contains the 2020 discovery event and at least one non-2020 historical smoke event (if data availability permits).
7. **Placebos**: Placebo distribution exists and contains at least 100 valid placebo windows unless constrained by cached data.
8. **Mathematical Bounds**: Counts are nonnegative, subcounts do not exceed total calls, and shares are bounded in [0, 1].

---

## Verification Plan

### Automated Tests
- Run the audit script:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_recurrence.py
  ```
- Run the pytest test suite:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```

### Manual Verification
- Verify the memo's statistical accuracy and LaTeX delimiters.
- Inspect the generated plots.
