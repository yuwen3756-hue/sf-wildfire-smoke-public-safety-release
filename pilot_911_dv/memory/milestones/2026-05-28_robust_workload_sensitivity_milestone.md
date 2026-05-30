# 2026-05-28 Robust Workload Sensitivity Milestone

## Stage

Codex used an external OpenRouter-powered DeepSeek V4 Pro workhorse to critique
the Orange Sky workload proxy after visual inspection showed a high-leverage
daily spike.

## External Workhorse

- Model: `deepseek/deepseek-v4-pro`
- Input: privacy-safe aggregate prompt and workload summary tables only.
- Output:
  `pilot_911_dv/agent_runs/2026-05-28_142121_codex_robust_workload_external_workhorse/deepseek_v4_pro_robust_workload_response.md`

No raw CAD notes, exact addresses, or API keys were written to outputs.

## Implemented Outputs

In `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/`:

- `outputs/workload_index_robust_daily.csv`
- `outputs/workload_index_robust_by_window.csv`
- `outputs/workload_index_leave_one_day_out.csv`
- `outputs/workload_index_spike_diagnostics.csv`
- `plots/workload_index_robust_daily.png`
- `plots/workload_index_robust_by_window.png`
- `plots/workload_index_leave_one_day_out.png`

## Key Finding

The raw event-window workload mean is spike-sensitive. In the preferred v2 daily
series, the event-window raw mean is positive, but the robust summaries weaken
or reverse that pattern:

- raw event mean: `0.183`
- median event workload index: `0.008`
- trimmed event mean: `-0.016`
- winsorized event mean: `-0.018`

Removing `2020-09-15` changes the raw event mean from `0.183` to `-0.056`.

## Interpretation

The current Orange Sky evidence should not be presented as a stable
event-window increase in operational workload. It is better described as a
spike-sensitive timing-burden diagnostic. This strengthens the professor-facing
package by preventing an overclaim and by making the robust sensitivity visible.

## Next Action

Use the robust by-window table and leave-one-day-out sensitivity as the main
workload interpretation layer. Keep the raw daily line as an appendix or
diagnostic.
