# DeepSeek V4 Pro Methodology Prompt

Sent to: `deepseek/deepseek-v4-pro` via OpenRouter
Date: 2026-05-28

## Task

You are acting as a quantitative methods advisor for a public-safety research pilot. Your job is to specify a complete, algebraically clean workload-index framework for a 6-day wildfire smoke event in San Francisco (September 10-15, 2020, the "Orange Sky" period). The dataset comes from public, redacted/suppressed SF Computer-Aided Dispatch (CAD) records.

## Research Context

The pilot uses public, redacted/suppressed 911/CAD call data. All call counts are treated as reporting measures, not direct incidence measures.

The previous workload index construction had a known flaw: it relied on a raw daily normalized workload line (z-score of 13 components then averaged), and one or two extreme spike days dominated the mean. This overstates the event-window signal.

## Data Available

The working panel is at the individual CAD record level, with columns including:

- `record_id_hash` (hashed CAD number)
- `date` (YYYY-MM-DD)
- `received_hour` (datetime hourly floor)
- `hour_of_day` (0-23)
- `day_of_week` (0-6, Monday=0)
- `police_district` (categorical, e.g. "TENDERLOIN", "MISSION", etc.)
- `first_order_class` (operational category after deterministic reallocation, for example:
  assault_threat_fight, weapons_violence_public_safety, welfare_mental_health,
  domestic_family_conflict, traffic_vehicle, alarm_admin_service,
  suspicious_trespass_security, noise_disturbance, unclassifiable_code_context, etc.)
- `received_to_dispatch_minutes` (received-to-dispatch delay)
- `dispatch_to_onscene_minutes` (dispatch-to-onscene travel time)
- `received_to_close_minutes` (total case processing time)
- `note_text_length_proxy` (character length of combined notes, no raw notes exported)
- `dv_nlp_label` (positive/negative/uncertain/not_classifiable)
- `dv_positive` (binary indicator)
- `first_order_classifiable` (binary)
- `dv_classifiable` (binary)
- `source_window` (pre_30, event, post_30, seasonal_non_event_control)
- `matched_control_6day` (binary, 6 matched same-dow control dates)

## Windows

- Event: September 10-15, 2020 (6 days)
- Pre-event: August 11 - September 9, 2020 (30 days)
- Post-event: September 16 - October 15, 2020 (30 days)
- Seasonal non-event control: August 1 - October 31, 2020 excluding event and post-event recovery
- Matched control 6-day: 6 same-day-of-week dates in August 2020

## Beland Police Workload Framework Reference

The Beland et al. framework studies how air pollution can alter the *production of public safety* through:
- changes in officer deployment and availability
- shifts in geographic coverage
- longer response times
- changes in post-stop behavior
- altered observed crime and 911 outcomes

Key insight: reported calls are produced through an emergency-response system. During severe wildfire smoke, the system may face changed call demand, altered agency workload, slower or shifted response, shorter or less informative public notes, and structured-code substitutions.

## Existing Strategy A & B Context

Strategy A: district-day algebraic index. Normalized by district. Components: volume_demand, complexity_mix (complex/(admin+1) ratio), timing_burden (mean of RD and DO z), documentation_friction (not-classifiable rate z). Composite = mean of 4 subindices.

Strategy B: district-hour matched index. Normalized by police district + hour_of_day + day_of_week. Components: demand_volume, complexity (complex count + complex share mean), timing (RD+DO+RC mean), friction (not-classifiable + classification gap + short note mean). Composite = mean of 4 subindices.

Both have the same flaw: daily aggregation of the composite index creates a raw mean that is sensitive to single extreme cells.

## Your Task: Specify Workload Index v3

Please specify a complete, algebraically precise workload-index v3 framework. Be explicit about every formula and decision rule. Cover:

### 1. Unit of Observation
- Preferred: district-hour. Secondary robustness: district-day.
- Specify exactly how cells with zero calls are handled.

### 2. Component Subindices
For each of the five dimensions below, provide exact algebraic formulas. All normalization baselines MUST come only from seasonal non-event control data, never from event or post-event periods.

**a) Volume Subindex** (demand volume)
- Formula for standardizing raw call volume at the district-hour level.
- Should handle zero-call cells gracefully.

**b) Complexity Subindex** (task complexity)
- Should capture the proportion of high-complexity calls:
  assault_threat_fight, weapons_violence_public_safety, welfare_mental_health,
  domestic_family_conflict, medical_ems, missing_person_child_custody,
  fire_smoke_hazard.
- Compare those to low-complexity or administrative calls:
  traffic_vehicle, alarm_admin_service, unclassifiable_code_context,
  other_interpretable.
- Consider both absolute count and share formulations.

**c) Delay Subindex** (processing delay / resource burden)
- Should use received_to_dispatch_minutes (backlog), dispatch_to_onscene_minutes (response constraint), and received_to_close_minutes (total footprint).
- How to handle missing/censored timing data (some records lack dispatch/onscene/close timestamps).

**d) Documentation Friction Subindex** (observability degradation)
- Based on not-classifiable rate (dv_nlp_label == "not_classifiable" share) and note_text_length_proxy.
- How these two signals should be combined.

**e) Geographic Dispersion Subindex** (spatial concentration)
- Based on police_district. How to measure whether calls are concentrated in fewer districts or spread across many.
- Note: this may have limited granularity (SF has ~10 districts).

### 3. Baseline Construction
- Baselines calculated ONLY from seasonal_non_event_control window.
- Preferred matching: police_district + hour_of_day + day_of_week.
- Specify fallback hierarchy when sample size is insufficient.
- What minimum sample size per matching cell is required before falling back?
- Record which fallback level was used for each cell.

### 4. Composite Index Aggregation
- Should it be a simple equal-weight sum of component z-scores?
- Should there be any weighting?
- Specify the exact formula.
- Discuss robustness to component correlation.

### 5. Robust Aggregation Rules
- For each window, compute at minimum:
  a) Winsorized mean (what thresholds? 5th/95th percentile of control distribution?)
  b) Median
  c) Trimmed mean (what trim proportion? 20%?)
  d) Raw mean (for comparison only)
- Specify exactly how each is computed.
- The main result should NOT be a single raw daily mean.

### 6. Event/Control Comparison Design
- How to compare the 6-day event window to the seasonal non-event control window?
- Should we use the matched 6-day control dates as primary or secondary comparison?
- What about pre_30 and post_30 windows?

### 7. Spike and Leave-One-Out Diagnostics
- How to identify high-leverage spike days (threshold: >2 SD in any component)?
- Leave-one-event-day-out sensitivity: recompute event-window composite removing each of the 6 event days one at a time.
- What constitutes a concerning sensitivity result?

### 8. Dashboard Structure
- What plots and tables should the professor-facing dashboard prioritize?
- Order: workload components first, robust window comparison second, spike/leave-one-out diagnostics third, documentation friction fourth, DV-related calls in appendix only.

### 9. Interpretation Guardrails
- Specify allowed language and forbidden language.
- How to describe results when:
  a) Composite index shows consistent elevation in event window
  b) Only some components show elevation (e.g., timing and friction elevated but volume drops)
  c) Spike diagnostics show that results depend on one or two days
  d) All components are within control distribution range

## Allowed Language
- "descriptive workload proxy"
- "operational processing environment"
- "event-window comparison"
- "consistent with / not consistent with"
- "reported-call measures"
- "measurement friction"

## Forbidden Language
- "smoke caused workload"
- "police were exhausted"
- "DV incidence changed"
- "causal effect"
- "treatment effect"

## Output Format

Please provide a structured response with sections matching the 9 areas above. Include exact Python/pseudocode formulas where appropriate. Be specific about edge cases (zero cells, missing timing, single-district days).
