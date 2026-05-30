Role: Antigravity as Mid-Level Coordinator / Technical Reviewer

You are coordinating Cline as the workhorse. Your task is to diagnose and repair a reproducibility failure in the San Francisco historical wildfire-smoke recurrence experiment.

This is a hard stop issue. Do not redesign the model yet. Do not broaden the empirical strategy. First fix the canonical source-of-truth artifact.

Project root:
C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic

Experiment folder:
pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/

Hard stop issue:
Codex’s senior audit found that:

1. `data/processed/historical_event_registry.csv` is supposed to be the canonical event registry.
2. It has missing values for five of six events in these required fields:
   - `pre_event_mean`
   - `event_mean`
   - `post_event_mean`
   - `drop_pct`
   - `rebound_pct`
   - `v_score`
   - `v_score_percentile`
3. The report and memo nevertheless give V-scores and diagnostics for all six events.
4. Even if the numbers are recoverable from other files, the registry itself is not reliable.
5. Therefore reviewer-facing outputs are not trustworthy until the registry is complete and verified.

Your job:
First diagnose why Cline produced report-level values while leaving the canonical registry incomplete. Then assign Cline a narrow patch plan and verify the repair.

Files to inspect first:
- `pilot_911_dv/src/build_sf_smoke_recurrence.py`
- `pilot_911_dv/src/audit_sf_smoke_recurrence.py`
- `pilot_911_dv/tests/`
- `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/data/processed/historical_event_registry.csv`
- `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/data/processed/negative_control_panel.csv`
- `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/metadata/run_manifest.json`
- `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/metadata/audit_report.json`
- `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/report.md`
- `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/memo.md`

Diagnosis questions:
1. Where are the six event-level V-scores currently computed?
2. Why are report/memo values populated while `historical_event_registry.csv` is incomplete?
3. Is event-statistics logic duplicated across registry generation, report generation, memo generation, plotting, or manifests?
4. Which artifact is currently treated by code as the source of truth?
5. Are event means, drop percentages, rebound percentages, V-scores, and percentiles computed from one shared function or from separate ad hoc steps?
6. Are missing registry values caused by merge keys, event IDs, date windows, ordering, column naming, or an incomplete write step?
7. Do all six event IDs match across registry, event panels, plots, report text, memo text, and placebo comparisons?

Required repair plan for Cline:
1. Create or refactor one shared event-statistics function.
   - It must compute all required event-level fields for every event.
   - It must be used to write `historical_event_registry.csv`.
   - Report, memo, plots, manifests, HTML, and notebooks must either read from the completed registry or use the same shared function.
   - Do not manually patch numbers into Markdown.

2. Make `historical_event_registry.csv` complete.
   - Every event must have nonmissing values for:
     - `pre_event_mean`
     - `event_mean`
     - `post_event_mean`
     - `drop_pct`
     - `rebound_pct`
     - `v_score`
     - `v_score_percentile`
   - If any value is truly undefined, add an explicit diagnostics field explaining why. Do not leave silent blanks.

3. Add source-of-truth consistency tests.
   Add or update tests so they fail if:
   - any event has missing required registry statistics;
   - report/memo V-scores disagree with the registry after rounding;
   - event IDs differ across registry, event panels, plotting inputs, and manifest outputs;
   - `metadata/run_manifest.json` reports event statistics that do not match `historical_event_registry.csv`;
   - regenerated HTML or notebook uses stale numbers inconsistent with the registry.

4. Update the audit script.
   - `audit_sf_smoke_recurrence.py` must treat missing canonical registry statistics as `FAIL`, not `PASS_WITH_WARNINGS`.
   - A warning about only 38 rolling placebo windows is acceptable, but it must remain separate from source-of-truth completeness.
   - Source-of-truth incompleteness is a blocker.

5. Regenerate downstream artifacts only after the registry is fixed.
   Regenerate:
   - processed event files;
   - `metadata/run_manifest.json`;
   - `metadata/audit_report.json`;
   - `report.md`;
   - `memo.md`;
   - reviewer HTML;
   - reviewer notebook;
   - plots if they consume event statistics.

6. Preserve privacy and language rules.
   - Do not expose raw CAD notes.
   - Do not expose exact addresses.
   - Describe outcomes as “reported calls,” not true DV incidence.
   - Avoid causal language such as:
     - “smoke caused”
     - “effect of smoke”
     - “impact estimate”
     - “treatment effect”
     - “DV incidence fell/rose”

Harness requirements:
Create or update tests under `pilot_911_dv/tests/`, preferably in a recurrence-specific test file such as:

`pilot_911_dv/tests/test_sf_smoke_recurrence_registry.py`

The harness must include checks for:

1. Registry completeness:
   - load `historical_event_registry.csv`;
   - assert exactly six smoke events unless the event registry intentionally changes;
   - assert all required fields are present;
   - assert no required field is null/blank for any event.

2. Cross-artifact consistency:
   - parse or load event statistics from `run_manifest.json`;
   - compare event IDs and rounded V-scores with the registry;
   - verify report/memo contain V-score strings matching the registry values after agreed rounding.

3. Audit strictness:
   - verify the audit report records source-of-truth completeness as a hard pass/fail check;
   - missing registry values must not be downgraded to a warning.

4. Privacy:
   - ensure processed classified files do not contain raw note columns such as:
     - `call_type_original_notes`
     - `call_type_final_notes`
   - ensure report/memo/notebook/HTML do not include full raw CAD note text.

5. Research-language compliance:
   - scan reviewer-facing Markdown/HTML/notebook text for forbidden causal phrases;
   - ensure “reported calls” framing is used.

Required validation commands:
Run these before handing back:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_recurrence.py
```

Also scan touched Markdown files for forbidden Obsidian math delimiters:

```powershell
rg -n "\\\(|\\\)|\\\[|\\\]" pilot_911_dv
```

Agent-run logging:
Create a new timestamped folder:

`pilot_911_dv/agent_runs/YYYY-MM-DD_HHMMSS_antigravity_registry_repair_coordination/`

Include:
- `README.md`
- `prompt.md`
- `actions.md`
- `files_changed.md`
- `validation.md`
- `open_questions.md`

Do not put raw CAD notes in the agent-run folder.
