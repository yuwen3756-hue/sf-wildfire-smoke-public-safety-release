# 2026-05-28 Workload Index v3 Milestone

## Stage

Orange Sky operational workload measurement repair.

## Source Outputs

- Experiment: `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/`
- Main script: `pilot_911_dv/src/build_workload_v3.py`
- Main report: `reports/professor_workload_index_v3_report.md`
- Main audit: `pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py`
- Agent run: `pilot_911_dv/agent_runs/2026-05-28_143917_cline_orange_sky_workload_index_v3/`

## What Changed

Workload Index v3 replaced the earlier spike-sensitive workload proxy with a district-hour framework. The index uses five subindices:

- volume;
- task complexity;
- processing delay;
- documentation friction;
- geographic concentration.

Baselines are calculated from the seasonal non-event control window only, with a five-level fallback hierarchy from district by hour by day-of-week down to a global fallback. The composite is an equal-weight mean of available subindices.

## DeepSeek Methodology Provenance

DeepSeek V4 Pro was used through OpenRouter as an external quantitative-methods advisor. The saved response reached an 8,000 completion-token limit, with most visible budget consumed by reasoning tokens. The completed external-advisor portion covers unit of observation, subindex formulas, and baseline construction. Later sections on robust aggregation, dashboard design, and interpretation were filled from the brainstorm and implemented workflow.

This does not invalidate the implemented formulas, but it means future external-methods calls should be split into smaller staged prompts.

## Key Empirical Result

The v3 result is an honest null or mixed-component workload finding, not a Beland-style broad workload surge.

- Event composite v3: about `0.108`.
- Seasonal-control composite v3: about `-0.003`.
- Event-control difference: about `0.111` standard-deviation units.
- Event robust summaries are near zero: median about `0.008`, trimmed mean about `0.015`, and winsorized mean about `0.031`.
- Event window has cell-level volatility but no event day dominates the aggregate.

## Interpretation

Evidence supports:

- a transparent workload measurement framework;
- small and mixed component movement during Orange Sky;
- a reusable way to compare smoke windows against seasonal non-event baselines.

Evidence does not support:

- a robust composite workload elevation;
- a broad Beland-style operational surge in this SF Orange Sky panel;
- claims that police were exhausted;
- claims about true DV incidence.

## Current Caveat

The methodology report content now passes audit, but the visual HTML presentation still needs polish. The current priority is to improve layout, table readability, plot placement, and professor-facing visual hierarchy without changing empirical logic.

## Next Ideas

1. Run a matched-control/permutation diagnostic on the v3 composite and each subindex to estimate how unusual the Orange Sky window is among comparable six-day windows.
2. Decompose the delay subindex into received-to-dispatch, dispatch-to-onscene, and received-to-close components in the main report.
3. Apply v3 to other wildfire-smoke events from the 2017-2024 recurrence set to check whether Orange Sky is an exception or part of a broader null pattern.
4. Build a small mechanism dashboard around documentation friction and not-classifiable records as a separate data-quality outcome.
5. Keep reported DV-related calls as an appendix layer only unless a later design gives stronger identification.
