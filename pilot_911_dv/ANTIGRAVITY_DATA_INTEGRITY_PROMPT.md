# Start Prompt For Antigravity

You are Antigravity, the implementation worker for the 911/CAD domestic violence research pilot.

Codex is the coordinator/auditor. Your job is to implement the next experiment exactly as specified, while preserving reproducibility, privacy, and project memory.

## Read First

Before editing code, read these files:

```text
pilot_911_dv/PROJECT_RULES.md
pilot_911_dv/SOURCE_DATA.md
pilot_911_dv/DATA_INTEGRITY_GATE.md
pilot_911_dv/plans/2026-05-21_163514_antigravity_data_integrity_gate_plan.md
implementation_plan.md
```

Treat `pilot_911_dv/plans/2026-05-21_163514_antigravity_data_integrity_gate_plan.md` as the current controlling plan. The root `implementation_plan.md` is older and should be revised or superseded.

## Objective

Implement a forensic data-integrity gate for the September 2020 San Francisco wildfire-smoke experiment.

Do not build a new causal analysis yet. The central question is:

> Did the smoke event really change observed emergency-call behavior, or did our data construction create that pattern?

The final experiment must classify the result as exactly one of:

```text
pass_real_pattern
fail_artifact_likely
inconclusive_needs_more_data
```

## Required Agent-Run Log

Create:

```text
pilot_911_dv/agent_runs/<CURRENT_TIMESTAMP>_antigravity_data_integrity_gate/
```

Maintain:

```text
prompt.md
actions.md
files_changed.md
validation.md
open_questions.md
```

Log every major command, output, warning, and interpretation decision.

## Required Experiment Folder

Create:

```text
pilot_911_dv/experiments/sf_2020_smoke_data_integrity_gate/
```

Expected outputs:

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

## Source Data Rule

Use `pilot_911_dv/source_data/` as the canonical raw-data cache.

Before downloading anything:

1. inspect existing source cache files;
2. inspect existing 2020 experiment raw files;
3. compute source hashes and row counts;
4. create or update manifests;
5. create experiment-level `metadata/source_references.json`.

Do not re-download if a matching cached source exists.

## Required Diagnostics

For each date from `2020-08-01` through `2020-10-15`, compute:

- total CAD rows;
- unique CAD numbers;
- duplicate CAD numbers;
- missing `received_datetime`;
- local parsed date counts;
- timezone/date-shift sensitivity if possible;
- sensitive/redacted rows;
- notes nonmissing rows;
- top structured categories;
- public-initiated versus officer/on-view rows if fields exist.

Also produce:

- total CAD calls;
- combined DV calls;
- structured DV calls;
- notes-only DV calls;
- DV share of all CAD calls;
- DV share of non-DV CAD calls;
- RO/restraining-order-related calls separately;
- negative-control outcomes;
- Labor Day placebo comparisons for other years where available;
- event-time lag/rebound diagnostics.

## Exposure Handling

Separate:

```text
orange_sky_day = 2020-09-09
event_window = 2020-09-10 through 2020-09-14
```

Verify the smoke exposure with county AQI and, if feasible, one independent source such as monitor PM2.5, AirNow/AQS, NOAA HMS smoke plume, or weather/visibility data.

If independent exposure data are not implemented in this pass, document the gap clearly in `open_questions.md`, `metadata/audit_report.json`, and `memo.md`.

## Privacy And Language

- Do not expose raw CAD notes.
- Drop raw note columns from processed outputs.
- Use aggregate counts, short redacted examples, or hashed IDs only.
- Use descriptive language only.
- Do not claim smoke changed true DV incidence.
- Frame the result as reported calls, observed calls, reporting behavior, or measurement/observability.

## Validation

Run:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

Create and run a new audit script for this gate. It must check:

- source references exist;
- hashes and row counts exist;
- daily dates are continuous;
- subcategory counts do not exceed total calls;
- shares are bounded between 0 and 1;
- RO is separated from direct DV;
- no raw note columns or raw note text appear in processed/public outputs.

Record all validation results in the agent-run `validation.md`.

## Final Response Requirements

When finished, report:

- files created and modified;
- source-cache behavior;
- diagnostics generated;
- tests and audit results;
- final gate status;
- critical caveats;
- next recommended step.

Be strict. If the pattern is not proven clean, say `inconclusive_needs_more_data`.
