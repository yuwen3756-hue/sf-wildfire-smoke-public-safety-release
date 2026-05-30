# Plan: Antigravity Data-Integrity Gate for September 2020 Smoke Experiment

## Purpose

The next Antigravity task is not another descriptive extension. It is a forensic data-integrity gate for the September 2020 San Francisco wildfire-smoke result.

The core question is:

> Did the smoke event really change observed emergency-call behavior, or did our data construction create that pattern?

The existing plots show that reported DV calls and total CAD calls fall during the high-smoke window. That is counter-intuitive only if we treat 911 calls as true incidence. The better interpretation may be reporting suppression, mobility changes, service-use changes, or delayed reporting. Before developing that theory, Antigravity must rule out pipeline artifacts.

## Evidence From Brainstorm PDF

The brainstorm PDF argues that:

- The 2024 AQI pilot is useful for feasibility but has weak pollution variation.
- The 2020 wildfire-smoke extension has a real exposure shock: max AQI 223 and multiple PM2.5-heavy days.
- The key empirical anomaly is that reported combined DV calls fall during the smoke event while total CAD calls also fall.
- This pattern should be framed as a measurement/reporting problem, not evidence that smoke reduced true DV incidence.
- The best immediate path is a paper about wildfire smoke as a shock to 911 observability/reporting of DV.
- The next task must confirm that the CAD/DV dip is not a pipeline artifact.

## Required Antigravity Objective

Antigravity must produce an audit-ready experiment:

```text
pilot_911_dv/experiments/sf_2020_smoke_data_integrity_gate/
```

The experiment must end with one of three status labels:

- `pass_real_pattern`: no major construction artifact found; the observed-call pattern appears real.
- `fail_artifact_likely`: extraction, dating, filtering, redaction, classification, or merge issues likely explain the pattern.
- `inconclusive_needs_more_data`: evidence is insufficient to decide.

## Required Workflow

### 1. Create Agent-Run Log

Create:

```text
pilot_911_dv/agent_runs/<CURRENT_TIMESTAMP>_antigravity_data_integrity_gate/
```

Required files:

- `prompt.md`
- `actions.md`
- `files_changed.md`
- `validation.md`
- `open_questions.md`

Log every major command, output file, warning, test result, and interpretation choice.

### 2. Enforce Source Cache

Before downloading anything:

- inspect `pilot_911_dv/source_data/`;
- inspect existing experiment raw files;
- create or update source manifests;
- compute hashes for source files;
- create `metadata/source_references.json` in the new experiment.

Do not re-download if a matching source cache file exists for the same query signature.

Socrata cache signature:

```text
dataset_id + where clause + order clause + selected columns + row limit policy
```

EPA cache signature:

```text
source URL + year + file hash
```

### 3. CAD Extraction Forensics

For every date from `2020-08-01` through `2020-10-15`, compute:

- total CAD rows;
- unique CAD numbers;
- duplicate CAD numbers;
- missing `received_datetime`;
- parsed local-date row count;
- UTC/date-shift sensitivity if timezone data permit;
- sensitive-call row count and rate;
- notes-nonmissing row count and rate;
- top structured call categories;
- public-initiated vs officer/on-view rows if fields exist.

If possible, verify local daily counts against Socrata aggregate count queries. If not possible, document why.

### 4. Exposure Verification

Separate:

- `orange_sky_day`: `2020-09-09`;
- `event_window`: `2020-09-10` through `2020-09-14`.

Verify the exposure using county AQI and, if feasible, one independent source:

- EPA monitor-level PM2.5;
- AirNow/AQS monitor data;
- NOAA HMS smoke plume;
- documented local weather/visibility data.

If independent exposure verification is not implemented in this pass, create a clear placeholder and mark it as an open issue.

### 5. Outcome Family

Build daily outcomes for:

- total CAD calls;
- combined DV calls;
- structured DV calls;
- notes-only DV calls;
- DV share of all CAD calls;
- DV share of non-DV CAD calls;
- RO/restraining-order-related calls separately.

Keep RO separate from direct violence. It is DV-related legal activity, not necessarily physical violence.

### 6. Negative Controls

Create daily series and event-window diagnostics for interpretable non-DV categories:

- traffic/outdoor;
- theft/property;
- alarms;
- noise complaints;
- suspicious person/disturbance;
- welfare, mental-health, or public-assist if identifiable;
- officer-initiated/on-view if identifiable.

The purpose is to test whether the smoke period broadly suppresses reported calls, especially outdoor/mobility-related calls.

### 7. Calendar Placebo

Compare the post-Labor-Day timing in other years where SF CAD data are available.

Preferred years:

```text
2018, 2019, 2021, 2022, 2023, 2024
```

If full years are too large, use windows from Labor Day minus 30 days through Labor Day plus 45 days.

Report whether the same post-Labor-Day window normally shows a comparable fall in total CAD and DV calls.

### 8. Lag And Rebound

Create event-time diagnostics around `2020-09-10`:

- same-day response;
- 1-3 day lag;
- 4-7 day rebound;
- post-event rebound.

Report whether observed calls appear suppressed, displaced, or rebounding.

## Required Outputs

Inside `pilot_911_dv/experiments/sf_2020_smoke_data_integrity_gate/`, produce:

```text
README.md
config.json
metadata/source_references.json
metadata/source_manifest_audit.json
metadata/cad_extraction_diagnostics.json
metadata/audit_report.json
processed/daily_integrity_panel.csv
processed/cad_daily_forensics.csv
processed/negative_control_daily_panel.csv
processed/calendar_placebo_panel.csv
processed/event_time_panel.csv
plots/
notebooks/05_2020_smoke_data_integrity_gate.ipynb
memo.md
```

The memo must be aggregate-only and strictly descriptive.

## Required Validation

Run:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

Also run the new audit script that Antigravity creates for this gate.

Validation must check:

- source cache is used when possible;
- each experiment has `metadata/source_references.json`;
- source hashes and row counts are recorded;
- dates are continuous;
- total calls are greater than or equal to subcategory counts;
- shares are between 0 and 1;
- RO is separate from direct DV;
- no raw note columns appear in processed outputs;
- no raw note text appears in memos, HTML, notebooks, or logs.

## Non-Negotiable Guardrails

- Do not claim causal effects.
- Do not expose raw call notes.
- Do not re-download cached source data unnecessarily.
- Do not treat DV share as the only primary outcome because the denominator is affected by smoke.
- Do not collapse orange-sky salience and PM2.5 ground exposure without evidence.
- Do not continue to theory-building until the artifact audit status is assigned.
