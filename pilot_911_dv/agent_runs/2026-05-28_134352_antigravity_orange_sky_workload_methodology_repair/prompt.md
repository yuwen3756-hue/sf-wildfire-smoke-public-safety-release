You are right. I checked the current report and workload outputs. This is **not professor-final yet**.

The biggest logic flaw is in `outputs/workload_index_by_window.csv`: the index appears to use **raw window totals**, so the 6-day event window is mechanically compared against 30-day pre/post windows. That makes the event’s `z_call_volume = -8.0`, which is not a meaningful workload comparison. The index must be built from **daily/hourly normalized measures**, not raw window totals.

Also, the professor report still foregrounds DV/classification charts. For this stage, those should move to an appendix or “secondary measurement layer.” The main dashboard should be:

1. PM2.5 / smoke event timing.
2. Total calls per day/hour.
3. Operational-call composition.
4. High-discretion / public-safety complexity share.
5. Response / dispatch / closure timing.
6. Text observability / documentation friction.
7. Then, only afterward, DV as a small overlay.

**Core Correction**
Do not force the Beland story if SF data does not show higher total call volume during Orange Sky. The right framing is:

> Beland motivates a police-production/workload mechanism. In SF Orange Sky, we test whether the smoke window shows higher operational workload, altered call composition, documentation friction, or response-timing changes. If total calls do not rise, that is itself an important descriptive difference from the Beland setting.

So the next pass should not be “more polish.” It should be a **methodology repair**.

Give Antigravity this instruction:

```text
Stop treating the current package as final. This is a methodology repair pass, not a polish pass.

Main issue:
The current workload index is not valid because it appears to compare raw 6-day event totals against 30-day pre/post window totals. Rebuild the index using daily or hourly normalized units only.

Required corrections:

1. Rebuild workload index at hourly and daily level first.
   Do not compute z-scores from raw window totals.

2. Derive window summaries only after hourly/daily measures are computed:
   - mean daily calls;
   - mean hourly calls;
   - high-discretion share;
   - violence/threat/fight/suspicious/welfare/noise share;
   - call-type entropy;
   - median/p75 received-to-dispatch;
   - median/p75 dispatch-to-onscene;
   - median/p75 received-to-close;
   - note sparsity;
   - not-classifiable rate.

3. Add a transparent derivation section to the report:
   - define each component;
   - state direction of “higher workload”;
   - state normalization unit;
   - show formula for the composite index;
   - show component table before index score.

4. Remove DV/non-DV charts from the main professor-facing report.
   DV should appear only as a secondary overlay or appendix.

5. The main report should answer:
   - Did total reported-call workload rise during Orange Sky?
   - Did operational composition become more complex?
   - Did response/documentation metrics shift?
   - Is SF consistent with or different from the Beland police-workload mechanism?

6. If the event does not show higher total workload, say so directly.
   Do not force the result into the Beland direction.

7. Keep agent naming clean:
   - Antigravity = mid coordinator.
   - OpenRouter helper agents = DeepSeek/Owl subagents.
   - Cline = separate VSCode implementer, not an Antigravity internal subagent.

Required outputs:
- `outputs/workload_index_hourly_v2.csv`
- `outputs/workload_index_daily_v2.csv`
- `outputs/workload_index_derivation_components.csv`
- `outputs/workload_index_by_window_v2.csv`
- `plots/workload_index_daily_v2.png`
- `plots/workload_components_window_v2.png`
- `plots/beland_mechanism_diagnostic.png`
- updated professor report with DV moved to appendix.

Validation:
Run build, dashboard, audit, harness, and pytest. Report whether the evidence supports:
A. Beland-style higher police workload;
B. altered workload composition without higher total volume;
C. documentation/observability friction;
D. no clear workload-stress pattern in this SF event.
```

My current verdict: **the code package may pass technical audits, but the research object is still wrong**. We need one more repair focused on **valid workload-index construction and honest Beland comparison**.
