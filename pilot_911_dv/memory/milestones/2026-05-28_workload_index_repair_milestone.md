# 2026-05-28 Workload Index Repair Milestone

## Stage

Codex repaired the Orange Sky micro-dynamics workload pack after audit found that
the prior workload index could pass technical checks while comparing unequal raw
window totals.

## Key Outputs

- Experiment:
  `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/`
- Builder:
  `pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py`
- Audit:
  `pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py`
- Dashboard:
  `pilot_911_dv/src/generate_micro_dynamics_dashboard.py`

New workload outputs:

- `outputs/workload_strategy_a_district_day.csv`
- `outputs/workload_strategy_a_by_window.csv`
- `outputs/workload_strategy_b_district_hour.csv`
- `outputs/workload_strategy_b_by_window.csv`
- `outputs/workload_strategy_comparison_by_window.csv`
- `outputs/workload_index_hourly_v2.csv`
- `outputs/workload_index_daily_v2.csv`
- `outputs/workload_index_by_window_v2.csv`
- `outputs/workload_index_derivation_components.csv`

## Interpretation

The main research object is now a Beland-style public-safety production question:
whether Orange Sky coincides with changes in reported-call demand, operational
composition, timing burden, and public-data observability.

The repair separates two workload specifications:

- **Strategy A:** district-day algebraic index using seasonal non-event district
  baselines.
- **Strategy B:** district-hour matched index using district, hour-of-day, and
  day-of-week baseline cells. This is the preferred professor-facing
  specification.

DV labels are not components of either workload index. They remain a secondary
appendix layer.

## Current Empirical Signal

The preferred v2 window summary does not support a simple total-call demand
surge during Orange Sky. The event window has lower mean daily calls than the
pre/post windows but a higher timing subindex in the district-hour matched
strategy. This is more consistent with a descriptive timing-burden or
operational-processing question than with a raw demand-increase story.

## Remaining Risks

- The workload proxy is descriptive and should not be presented as a causal
  estimate.
- Timing intervals may reflect call composition, routing, and data recording
  conventions, not directly measured cognitive strain.
- Legacy workload outputs remain for compatibility but should not anchor the
  professor-facing narrative.

## Next Action

Use the normalized v2 workload tables and derivation registry as the source of
record for professor-facing discussion. Treat the dashboard as a component-first
diagnostic, with DV denominator sensitivity in an appendix.
