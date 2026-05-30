# Prompt

You are Antigravity acting as Mid-Level Coordinator / Planner / Quality Gate for the `pilot_911_dv` project.

Workspace root:
C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic

Read this Codex plan first:
pilot_911_dv/plans/2026-05-26_203439_codex_beland_dv_measure_plan.md

Also inspect the PDF extraction bundle:
pilot_911_dv/Brainstorms/20260526/pdf_extract_RA_2026_DV_Measure_vs_Beland/

Current anchor experiment:
pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/

Your task is to operationalize the next research stage as `SF Smoke-DV Measurement Validity Pack v2`.

Do not run large downloads or new empirical expansions. First check what already exists in the current recurrence experiment and source-data cache. Then create:
1. an implementation_plan.md;
2. a task.md checklist;
3. narrow Cline implementation prompts;
4. a quality-gate checklist.

The v2 plan must prioritize:
- text availability and redaction selection diagnostics;
- outcome decomposition: direct/code-only DV, notes-only DV conditional on text, code-or-text DV conditional on text, augmented full-sample DV, RO/legal-protection calls, total CAD, DV share, and negative controls;
- matched day-of-week placebo windows;
- same-calendar-date placebo windows;
- V-score sensitivity over window lengths, smoothing, AQI thresholds, and outcome scales;
- stacked negative-control/domestic-specificity tests;
- cumulative event-plus-post totals;
- a minimum credible evidence table.

Maintain project rules:
- no raw 911/CAD notes in processed outputs, reports, memos, or agent-run files;
- report calls as reported calls, not true DV incidence;
- avoid causal language;
- keep reusable raw data in source_data/;
- use experiments/ for empirical outputs;
- use agent_runs/ for logs;
- use dollar-sign math delimiters in Markdown only.

Before handoff, run:
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py

Do not implement the full empirical package yourself unless explicitly asked. Your job is planning, decomposition, and quality gate design for Cline.
