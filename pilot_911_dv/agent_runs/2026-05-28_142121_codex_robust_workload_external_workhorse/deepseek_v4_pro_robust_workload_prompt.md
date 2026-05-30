# DeepSeek V4 Pro External Workhorse Prompt

You are an external research-methods workhorse for the `pilot_911_dv` project.

## Task

Critique and redesign the Orange Sky operational workload proxy so it is robust
to high-leverage spike days. The current daily line chart is spike-sensitive:
one or two edge dates dominate the visual pattern, so the professor-facing
result cannot rely on a simple mean daily composite line.

Use only the aggregate tables included below. Do not request raw CAD notes or
individual call text.

## Project Rules

- Treat all CAD outcomes as reported calls for service, not true incidence.
- Avoid causal claims.
- Do not claim officer cognitive strain is directly measured.
- Use `operational workload proxy`, `timing burden`, `observability friction`,
  and `event-window comparison`.
- Keep DV labels out of the workload index. DV is an appendix overlay only.

## Required Output

Give a concise implementation-ready specification with:

1. Why the current mean daily workload proxy is vulnerable to spike bias.
2. Exact robust formulas for:
   - winsorized daily workload index;
   - median component summary by window;
   - trimmed mean component summary by window;
   - leave-one-event-day-out sensitivity;
   - spike diagnostics table.
3. Which chart should replace the current daily mean line chart.
4. Which tables should be professor-facing and which should be appendix-only.
5. Exact interpretation language for the case where the robust index weakens the
   apparent event signal.

## Aggregate Evidence

### Daily v2 workload table

See `outputs/workload_index_daily_v2.csv` in the project. Key rows show:

- `2020-09-10`: workload index `-0.215`, timing subindex `-0.438`
- `2020-09-11`: workload index `0.117`, timing subindex `0.800`
- `2020-09-12`: workload index `-0.199`, timing subindex `-0.640`
- `2020-09-13`: workload index `0.021`, timing subindex `0.251`
- `2020-09-14`: workload index `-0.005`, timing subindex `-0.075`
- `2020-09-15`: workload index `1.380`, timing subindex `5.585`

The visible spike on `2020-09-15` drives much of the event-window average.

### Preferred v2 window summary

```csv
source_window,days,call_volume,mean_daily_calls,demand_subindex,complexity_subindex,timing_subindex,friction_subindex,workload_index,not_classifiable_rate
event,6,2552,425.333,-0.174,0.001,0.914,-0.009,0.183,0.447
post_30,30,14454,481.800,-0.039,0.033,0.418,-0.022,0.098,0.443
pre_30,30,14039,467.967,-0.064,0.032,0.180,-0.033,0.029,0.442
seasonal_non_event_control,26,12177,468.346,-0.001,0.000,0.006,0.000,0.001,0.442
```

### Strategy comparison

```csv
strategy,source_window,mean_calls_per_cell,demand_subindex,complexity_subindex,timing_subindex,friction_subindex,workload_index
A_district_day_algebraic,event,41.161,-0.560,0.270,-0.356,0.020,-0.156
A_district_day_algebraic,post_30,47.390,0.175,0.093,-0.142,0.033,0.040
A_district_day_algebraic,pre_30,46.797,0.027,-0.008,0.045,0.095,0.040
A_district_day_algebraic,seasonal_non_event_control,45.778,0.000,0.000,0.004,0.000,0.001
B_district_hour_matched,event,2.421,-0.172,0.001,0.970,-0.009,0.197
B_district_hour_matched,post_30,2.619,-0.039,0.033,0.402,-0.022,0.093
B_district_hour_matched,pre_30,2.560,-0.064,0.032,0.183,-0.033,0.029
B_district_hour_matched,seasonal_non_event_control,2.583,0.000,0.000,0.006,0.000,0.001
```

## Desired Style

Be skeptical. If the robust summaries weaken the event signal, say that this is
valuable: it prevents overclaiming and improves the professor-facing credibility.
