# 2026-05-28 Beland Threshold Audit and Redesign Milestone

## Stage
Beland scope-mismatch audit and daily exposure-bin panel regression redesign.

## Source Outputs
- Experiment Registry: `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/`
- Validity Analysis: `pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/`
- Hashed NLP Labels: `orange_sky_first_order_labels_hashed_no_text.csv`
- Agent Run: `pilot_911_dv/agent_runs/2026-05-28_163037_antigravity_scope_mismatch_beland_threshold_audit/`

## Key Audit Decisions

1. **Classifications Preserved**: The row-level NLP and first-order classifications are fully uncontaminated by the event-window definitions. They are preserved and will be reused without modification.
2. **Methodological Mismatch Confirmed**: Pooling moderate smoke days ($101 \le \text{AQI} \le 150$) with severe smoke days ($\text{AQI} \ge 151$) dilutes the safety-production workload signal. Literature benchmarks (Beland, 2021) indicate significant police operational stress is concentrated in severe ranges ($\text{AQI} \ge 151$).
3. **Transition to Daily Panel Regression**: We transition from binary event-window averages to a daily district-day exposure-bin panel regression model:
   
   $$Y_{i,t} = \beta_{1} \text{AQI}_{\text{mild},t} + \beta_{2} \text{AQI}_{\text{sev},t} + \beta_{3} \text{AQI}_{\text{ext},t} + \boldsymbol{\gamma}\mathbf{W}_{t} + \alpha_{i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{i,t}$$
   
   with standard errors clustered at the `date` level.
4. **Cross-Event Pooling Required**: The Orange Sky event alone has only 2–3 days with $\text{AQI} \ge 151$ (approx. 20–30 district-day observations), which is insufficient for estimation. We will pool all six historical smoke events (2017–2024) to achieve statistical power, incorporating event-by-district fixed effects.
5. **Outcome Hierarchy**: Safety-production measures (call volumes, discretion, friction, delays, subindices) remain primary; reported domestic violence (DV) measures are relegated to an appendix.

## Validation
- Project harness validation passed.
- Scan confirmed all Markdown math delimiters use standard Obsidian dollar-sign delimiters.
