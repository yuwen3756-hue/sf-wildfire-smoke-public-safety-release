# Antigravity Prompt: SF Historical Smoke Recurrence And Rarity Test

You are Antigravity implementing the next experiment for `pilot_911_dv`.

## Objective

Build a San Francisco historical wildfire-smoke recurrence and rarity test.

Start from the validated September 2020 SF data-integrity gate, but do not
overwrite it. The goal is to test whether the Sept. 10-14, 2020
drop-then-rebound pattern in reported SF CAD/DV calls is rare, recurring after
historical wildfire-smoke episodes, or explainable by ordinary
calendar/placebo volatility.

This is a measurement and observability experiment, not a causal incidence
study.

## Required New Experiment

Create:

```text
pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/
```

Create a timestamped agent-run folder:

```text
pilot_911_dv/agent_runs/YYYY-MM-DD_HHMMSS_antigravity_sf_smoke_recurrence/
```

Create a written implementation plan before coding:

```text
pilot_911_dv/plans/YYYY-MM-DD_HHMMSS_antigravity_sf_smoke_recurrence_plan.md
```

## Rules To Follow

Read and follow:

```text
pilot_911_dv/PROJECT_RULES.md
pilot_911_dv/SOURCE_DATA.md
pilot_911_dv/DATA_INTEGRITY_GATE.md
AGENTS.md
```

Keep layers separate:

```text
pilot_911_dv/source_data/   canonical reusable raw downloads
pilot_911_dv/experiments/   empirical outputs
pilot_911_dv/agent_runs/    agent work logs
```

Do not duplicate raw archives inside experiment folders if a matching cache
exists.

Do not expose raw 911/CAD notes in processed outputs, notebooks, memos, HTML,
plots, or logs.

Use descriptive language only. Treat all outcomes as reported/observed calls,
not true DV incidence.

## Scope

This pass is San Francisco-only.

Use EPA daily AQI plus NOAA/METAR-style weather checks only.

Defer multi-city expansion, HMS smoke polygons, HRRR-Smoke, PurpleAir, and
hourly monitor data to later phases.

## Event Registry

Build a historical SF smoke-event registry using EPA daily AQI and
NOAA/METAR-style weather checks.

Required event candidates:

- September 2020 orange-sky/smoke event
- November 2018 Camp Fire smoke event
- October 2017 North Bay firestorm smoke event
- August-September 2021 Dixie/Caldor smoke period
- any additional SF daily PM2.5 AQI episodes from 2017-2024 with AQI above
  100

Event definitions:

- `pm25_moderate_plus_day`: PM2.5 AQI > 50
- `pm25_unhealthy_day`: PM2.5 AQI > 100
- `pm25_severe_day`: PM2.5 AQI > 150
- `smoke_event`: at least 2 consecutive PM2.5 AQI > 100 days, allowing a
  1-day gap
- `event_start`: first threshold-crossing day after at least 7 clean days
- `event_end`: first day after threshold falls below threshold and stays below
  for 2 days

Include NOAA visibility, haze, wind, and temperature fields when available.
Missing NOAA fields should be documented, not silently ignored.

## CAD Panels

For each event, build a local CAD panel from:

```text
event_start - 30 days
event_end + 30 days
```

If matching cached source files exist, reuse them. If not, download only the
needed window into:

```text
pilot_911_dv/source_data/socrata/sf_2zdj-bwza/<year>/
```

Every source file must have a manifest with:

- source URL
- query parameters
- download timestamp
- row count
- byte size
- SHA256 hash

## Required Daily Outcomes

Compute:

- `total_calls`
- `structured_dv_calls`
- `notes_dv_calls`
- `combined_dv_calls`
- `direct_dv_calls`
- `ro_calls`
- `dv_share_total`
- `direct_dv_share_total`
- `ro_share_total`
- `notes_nonmissing_rate`
- `notes_redacted_rate`
- `public_initiated_calls` if inferable
- `officer_initiated_calls` if inferable

Negative-control categories:

- traffic
- theft
- alarm
- noise
- suspicious person
- welfare/public assist

## Recurrence Diagnostics

For each event, compute:

- pre/event/post means
- drop metrics
- rebound metrics
- V-shape score
- event-time panel from at least relative day -14 to +21
- same-calendar placebo windows for 2018, 2019, 2021, 2022, 2023, and 2024
- rolling 5-day placebo windows within Aug. 1-Oct. 15 for each available year
- matched placebo windows with same day-of-week composition where feasible
- percentile rank of each real smoke-event V-score against placebo
  distributions

A V-shape pattern means reported calls are lower during the event and higher
after the event.

## Required Outputs

Create:

```text
config.json
README.md
metadata/source_references.json
metadata/event_registry.json
metadata/run_manifest.json
metadata/audit_report.json
data/processed/historical_event_registry.csv
data/processed/event_daily_panels.csv
data/processed/event_time_panel.csv
data/processed/rolling_placebo_vscore_distribution.csv
data/processed/calendar_placebo_panel.csv
data/processed/negative_control_panel.csv
plots/event_overlay_total_dv.png
plots/vscore_distribution.png
plots/direct_dv_vs_ro_event_time.png
plots/negative_controls_event_time.png
notebooks/06_sf_historical_smoke_recurrence.ipynb
memo.md
```

## Required Audit Script

Create:

```text
pilot_911_dv/src/audit_sf_smoke_recurrence.py
```

The audit must verify:

- all outputs trace to source cache paths
- source manifests contain hashes, query parameters, timestamps, and row counts
- date windows are continuous
- no raw note columns appear in processed outputs, notebooks, memos, HTML, or
  agent logs
- all count variables are nonnegative
- DV subcounts do not exceed total calls
- shares are bounded in $[0,1]$
- direct DV and RO are reported separately
- event registry contains the 2020 discovery event
- event registry contains at least one historical non-2020 smoke event if data
  availability permits
- placebo distribution exists and contains at least 100 valid placebo windows
  unless constrained by cached data
- memo uses descriptive language only
- memo avoids causal phrases such as "smoke caused," "treatment effect," and
  "DV incidence fell"

## Required Tests

Add recurrence-specific pytest coverage under:

```text
pilot_911_dv/tests/
```

Test:

- recurrence experiment folder conventions
- event registry schema
- V-score distribution validity
- no sensitive raw notes in outputs
- memo narrative statistics match CSV-computed statistics

## Required Validation Commands

Run:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_recurrence.py
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

Final handoff must report:

- custom audit status
- number of audit warnings
- pytest result
- files created/modified
- unresolved limitations

## Interpretation Rules

Allowed language:

- reported calls
- observed emergency reporting
- descriptive pattern
- rare relative to placebo windows
- consistent with reporting suppression or delayed reporting

Disallowed language:

- smoke reduced DV
- effect of smoke on DV incidence
- treatment effect
- causal impact

The memo must distinguish these possible findings:

- total CAD and DV both drop, then rebound: general reporting suppression
- DV drops more than total CAD: stronger private-harm observability pattern
- direct DV drops while RO rebounds later: delayed legal-protection channel
- pattern appears in normal placebo windows: anomaly is weaker and likely
  calendar/reporting rhythm
- pattern does not replicate historically: Sept. 2020 may be
  COVID-era/orange-sky-specific

If historical CAD windows are unavailable or schema-incompatible, mark the
result `inconclusive_needs_more_data` rather than forcing a positive finding.

## Copy-Paste Start Prompt

Please implement the plan in:

```text
pilot_911_dv/ANTIGRAVITY_SF_SMOKE_RECURRENCE_PROMPT.md
```

Start by reading `AGENTS.md`, `pilot_911_dv/PROJECT_RULES.md`,
`pilot_911_dv/SOURCE_DATA.md`, and `pilot_911_dv/DATA_INTEGRITY_GATE.md`.

Before coding, create a timestamped agent-run folder and a written plan under
`pilot_911_dv/plans/`. Then implement the SF historical smoke recurrence and
rarity experiment exactly as specified.

Do not overwrite the existing 2020 smoke data-integrity gate. Do not duplicate
raw archives into experiment folders if source-data cache files exist. Do not
expose raw 911/CAD notes anywhere.

At the end, run:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_recurrence.py
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

Return the audit result, pytest result, files changed, and any unresolved
limitations. Use descriptive measurement language only; do not make causal
claims about true DV incidence.
