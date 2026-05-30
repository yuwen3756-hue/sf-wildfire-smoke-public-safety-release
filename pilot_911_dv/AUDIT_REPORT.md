# Audit Report

## 2026-05-20 Plan Audit

### Files reviewed
- `implementation_plan.md`

### Status
Revise before implementation proceeds too far.

### Overall assessment
The plan is implementable with revisions. It correctly identifies a focused proof of concept, the main candidate text fields, and a simple sequential workflow. However, it is not yet audit-ready because it does not fully specify unbiased Socrata sampling, live schema evidence, reproducibility metadata, automated tests, or privacy-safe output checks. Claims depending on actual field availability and text usability remain unresolved until live schema and missingness checks are run.

### Critical issues
- San Francisco sampling can be biased if the API request relies on default Socrata ordering. Use `$order=received_datetime` with pagination or a documented random/paginated strategy.
- The plan must confirm `call_type_original_notes` exists, is non-empty, and is not mostly redacted before treating it as usable.
- The worker must not expose full raw 911/CAD notes in notebooks, logs, examples, plots, or the memo.
- Austin must be described from schema evidence, not expectation alone.
- Dallas must be framed as archived police/offense narrative data unless proven suitable as a high-frequency CAD panel.
- The memo must not make causal claims from this pilot.

### Recommended fixes before implementation
- Add `data/metadata/download_log.json`, `data/metadata/schema_report.json`, and `data/metadata/run_manifest.json`.
- Log source URLs, Socrata query parameters, download timestamps, row counts, and package/runtime versions.
- Add cache mode and graceful failure handling for downloads.
- Add explicit flags: `dv_structured_flag`, `dv_notes_flag`, `dv_combined_flag`, `dv_negation_flag`, `dv_keyword_hit`, `text_available_flag`, and `text_redacted_flag`.
- Add synthetic classifier tests covering true DV, negated DV, restraining-order cases, roommate disputes, and civil standby.
- Add daily panel consistency tests and AQI merge duplication checks.
- Report diagnostics: `n_rows_sf`, `date_min_sf`, `date_max_sf`, `notes_nonmissing_rate`, `notes_redacted_rate`, `structured_dv_count`, `notes_dv_count`, `combined_dv_count`, `notes_only_dv_count`, `structured_only_dv_count`, `n_days_daily_panel`, and `aqi_merge_rate`.

### Proceed recommendation
Proceed only after minor but concrete revisions are added to the implementation plan. The project is feasible as a pilot, but currently risky for reproducibility and research validity.

## 2026-05-20 Post-Implementation Audit

### Files reviewed
- `pilot_911_dv/src/download.py`
- `pilot_911_dv/src/clean.py`
- `pilot_911_dv/src/classify_dv.py`
- `pilot_911_dv/src/build_daily_panel.py`
- `pilot_911_dv/data/metadata/download_log.json`
- `pilot_911_dv/data/metadata/schema_report.json`
- `pilot_911_dv/data/metadata/run_manifest.json`
- `pilot_911_dv/data/metadata/audit_outputs_report.json`
- `pilot_911_dv/data/processed/sf_calls_classified.csv`
- `pilot_911_dv/data/processed/sf_daily_dv_aqi_panel.csv`
- `pilot_911_dv/research_memo.md`

### Status
Pass with caveats.

### Execution status
- Contract tests passed: 15 passed.
- Output audit script completed with zero warnings.
- Pipeline artifacts exist for raw downloads, interim data, processed data, metadata, notebooks, plot, and memo.

### Data validity
- San Francisco processed sample contains 100,000 calls from 2024-01-01 through 2024-03-04.
- The sample is deterministic and paginated, ordered by `received_datetime ASC`. It is not a full-year random sample; it represents the first 100,000 calls of 2024.
- `call_type_original_notes` exists in the cleaned San Francisco data.
- Notes are available in 17.45% of San Francisco records and redacted/suppressed in 2.61%.
- Dallas has `offensenarrative`, but remains archived offense narrative data rather than a high-frequency CAD panel.
- Austin schema review found no raw unstructured text fields.

### Classifier validity
- Synthetic classifier tests passed.
- Required flags are present: `dv_structured_flag`, `dv_notes_flag`, `dv_combined_flag`, `dv_negation_flag`, `dv_keyword_hit`, `text_available_flag`, and `text_redacted_flag`.
- Notes-based matches currently come from restraining-order style keywords, especially `ro`.
- Raw note columns were dropped from `sf_calls_classified.csv`.
- Remaining caution: the `ro` keyword is broad and should be manually validated before any empirical use.

### Daily panel validity
- Daily panel has 64 continuous dates.
- Count consistency tests passed.
- AQI merge rate is 100%.
- `run_manifest.json` reports 7 PM2.5 AQI > 50 smoke-proxy days and 0 extreme-pollution days.

### Research usefulness
- San Francisco is feasible for a public-data pilot.
- The notes field adds 106 DV-related calls beyond structured DV codes in this sample, but mainly as an expander for non-sensitive records.
- Dallas is useful as a text corpus, not as the main panel.
- Austin is not useful for raw-note analysis based on current public schema.
- Next shock work should prioritize heat/weather controls and station-level PM2.5 or smoke plume measures.

### Required fixes
- Critical blockers: none for pilot demonstration.
- Important improvements: manually validate a notes-only sample, especially `ro` matches; revise sampling if the target is full-year representativeness; add holidays, weekday, seasonality, and temperature controls.
- Optional polish: render notebooks and expand plots with overlap and missingness diagnostics.

## 2026-05-21 Coordination Note: 2020 Smoke Extension

### Files created
- `pilot_911_dv/ANTIGRAVITY_2020_SMOKE_TASK.md`
- `pilot_911_dv/tests/test_2020_smoke_panel.py`

### Status
Task allocated to Antigravity.

### Rationale
The 2024 AQI merge is technically successful but substantively weak because the sample contains only 7 PM2.5 AQI > 50 days and 0 AQI > 100 days. Preliminary checks show the 2020 San Francisco public CAD data are available and the September 2020 wildfire-smoke episode contains a much stronger PM2.5 shock, with AQI above 100 from 2020-09-10 through 2020-09-14 and a peak AQI of 223 on 2020-09-11.

### Expectations
Antigravity should implement a parameterized 2020 smoke window without breaking the existing 2024 pilot. The output must remain descriptive, privacy-safe, reproducible, and explicit about COVID-era and weather/reporting confounders.

## 2026-05-21 Plan Review: Renewed Implementation Plan

### Files reviewed
- `implementation_plan.md`
- `pilot_911_dv/agent_runs/2026-05-21_135753_antigravity_2020_smoke_implementation/README.md`
- `pilot_911_dv/agent_runs/2026-05-21_135753_antigravity_2020_smoke_implementation/actions.md`
- `pilot_911_dv/agent_runs/2026-05-21_135753_antigravity_2020_smoke_implementation/files_changed.md`
- `pilot_911_dv/agent_runs/2026-05-21_135753_antigravity_2020_smoke_implementation/validation.md`

### Status
Fail / not renewed.

### Finding
The root `implementation_plan.md` is still the original 2024/Dallas/Austin AQI pilot plan. It does not describe the September 2020 wildfire-smoke extension, the `experiments/` output structure, the `agent_runs/` logging requirement, the 2020 event window, or the new 2020 validation harness.

The Antigravity agent-run folder exists and correctly records that the agent initialized its work log, but it does not contain a renewed implementation plan. Its `actions.md` says only that planning is in progress, and `files_changed.md` says no files have been created or modified.

### Required fix
Before implementation, Antigravity should write a new 2020-specific plan, preferably at:

```text
pilot_911_dv/agent_runs/2026-05-21_135753_antigravity_2020_smoke_implementation/implementation_plan.md
```

or update the root `implementation_plan.md` to clearly supersede the old 2024 plan.

The plan must include:
- the 2020-08-01 to 2020-10-15 CAD/AQI window;
- Orange Skies Day and 2020-09-10 to 2020-09-14 event-window definitions;
- experiment outputs under `experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/`;
- agent-run logging under `agent_runs/`;
- required diagnostics and plots;
- privacy rules;
- non-causal language;
- validation commands and expected test outcomes.

## 2026-05-21 Plan Re-Review: Updated Root Plan

### Files reviewed
- `implementation_plan.md`
- `pilot_911_dv/ANTIGRAVITY_2020_SMOKE_TASK.md`
- `pilot_911_dv/tests/test_2020_smoke_panel.py`

### Status
Implementable with minor revisions.

### What improved
- The plan now targets the correct 2020 wildfire-smoke extension.
- It uses the required 2020-08-01 to 2020-10-15 CAD/AQI window.
- It identifies the correct SF CAD dataset `2zdj-bwza` and EPA 2020 AQI file.
- It specifies deterministic Socrata ordering and pagination.
- It routes generated artifacts into `experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/`.
- It preserves the existing 2024 pilot outputs.
- It includes privacy, non-causal language, confounder, audit-script, and pytest requirements.

### Required minor revisions before coding
- Add the `agent_runs/` logging requirement explicitly. Antigravity must continue updating `agent_runs/2026-05-21_135753_antigravity_2020_smoke_implementation/` with actions, changed files, validation, and open questions.
- Explicitly list all required daily-panel columns from `tests/test_2020_smoke_panel.py`, especially `aqi_category`, `pm25_aqi`, and `day_of_week`.
- Explicitly list all required diagnostics from the test harness, especially `notes_only_dv_count`, `structured_only_dv_count`, `n_pm25_moderate_plus_days`, `n_pm25_unhealthy_days`, and the pre/event/post means for both combined DV and total calls.
- Specify exact plot output paths under the experiment folder's `plots/` directory, not root `data/processed/`.
- Specify `sf_2020_smoke_event_study.csv` under `data/processed/` as an expected output.
- Clarify that `audit_report.json`, `run_manifest.json`, `schema_report.json`, and `download_log.json` live in the experiment folder's `metadata/`, matching the tests and folder convention.
- Include the exact Python command with the Anaconda interpreter used in this workspace for validation.

### Proceed recommendation
Revise lightly, then implement. The plan is now directionally correct and should not require another major redesign.

## 2026-05-21 Post-Implementation Note: 2020 Smoke Results and Data Cache

### Files reviewed
- `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/metadata/run_manifest.json`
- `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/metadata/audit_report.json`
- `pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/memo.md`
- `pilot_911_dv/src/download_2020_smoke.py`

### Status
Mechanically passed; methodological and architecture revisions recommended.

### Findings
- The 2020 extension passes the full test suite: 22 passed.
- The 2020 audit report has zero warnings.
- The severe smoke event is present: maximum AQI is 223 and there are 8 PM2.5 AQI > 100 days in the experiment window.
- Unadjusted mean combined DV calls decrease during the event window: 15.35 pre-event, 14.40 during, and 16.84 post-event.
- Total CAD calls also decrease during the event window: 1675.38 pre-event, 1613.00 during, and 1721.19 post-event.

### Interpretation
The counter-intuitive dip is plausible as a reporting or mobility response rather than an incidence response. Severe smoke may reduce outdoor activity, suppress calls, change policing/dispatch patterns, or shift reporting thresholds. The graph should be framed as evidence that raw 911 call counts are a reporting measure, not a direct incidence measure.

### Data-management issue
The 2020 downloader writes raw source files into the experiment folder. This is traceable for one experiment but inefficient for repeated sensitivity analyses. Future work should use a shared `source_data/` cache and write experiment-level source pointers.

### Coordinator action
Added `SOURCE_DATA.md`, `source_data/README.md`, and `source_data/INDEX.md` to define a reusable source-data cache convention.

## 2026-05-21 Project Rules and Harness Streamlining

### Files created or changed
- `AGENTS.md`
- `pilot_911_dv/tests/test_project_conventions.py`
- `pilot_911_dv/tests/conftest.py`
- `pilot_911_dv/tests/test_no_sensitive_outputs.py`

### Status
Completed.

### Summary
Codex consolidated the project's expected behavior into a root-level `AGENTS.md` file and streamlined the harness to protect the conventions now used by the project:
- source data lives in `source_data/`;
- empirical outputs live in `experiments/`;
- agent/subagent work logs live in `agent_runs/`;
- processed outputs and public-facing docs must not expose raw note columns or long sensitive examples.

### Validation
The expanded test suite now includes project-convention checks in addition to schema, classifier, daily-panel, 2020 smoke, and privacy checks.
