# Knowledge Graph

## Central Research Frame

[[anchors/beland_police_workload_anchor|Beland Police Workload Anchor]] reframes the project from a narrow smoke-DV reported-call question into a broader emergency-response measurement question:

> Wildfire-smoke days may change the emergency-response environment in which reported DV-related calls are made, documented, classified, and handled.

This creates a useful bridge between environmental exposure, police workload, call documentation, and reported DV measurement.

## Main Nodes

### External Literature Anchor

- [[anchors/beland_police_workload_anchor|Beland Police Workload Anchor]]
  - Focuses on air pollution and police activity, resource deployment, geographic coverage, response time, and public-safety production.
  - Relevant because SF wildfire-smoke events may stress dispatch and police systems, not only household reporting behavior.
  - LLM-assisted synthesis: [[llm_extractions/2026-05-27_beland_workload_openrouter_deepseek_v4_pro|DeepSeek V4 Pro extraction]]

### Measurement System

- [[Structured Code DV Measure]]
  - Uses structured dispatch descriptions.
  - Transparent and reproducible.
  - Likely misses DV-related context hidden inside broad call types.

- [[Keyword DV Measure]]
  - Leslie-Wilson-style city-specific keywords.
  - Useful benchmark against prior literature.
  - Sensitive to negation, broad terms, and city-specific wording.

- [[NLP-Assisted DV Measure]]
  - Uses model-assisted labels conditional on public text availability.
  - Must never export raw notes.
  - Adds measurement value mostly through hidden domestic, custody, or legal-protection context.

- [[Control Call Class Layer]]
  - Operational call-type buckets such as `traffic_vehicle`, `welfare_mental_health`, `assault_threat_fight`, `civil_standby`, and `suspicious_trespass`.
  - Separate from `dv_nlp_label`.
  - Useful for not-classifiable records and sampling strategy.

- [[First-Order Operational Classification Layer]]
  - Primary label for the next Orange Sky NLP dataset-building stage.
  - Uses controlled operational classes before any DV-specific label is assigned.
  - Keeps `unclassifiable_code_context` separate from negative controls when official call codes or public text are not semantically interpretable.

- [[shared_webai_memory|Shared WebAI Memory Layer]]
  - Compact, privacy-safe project context for WebAI projects and local agents.
  - Summarizes verified dataset counts, current interpretation guardrails, and next questions without raw text.
  - Should be uploaded with WebAI analysis packs before external critique.

### Current Experiments

- [[SF 2024 AQI Pilot]]
  - Initial proof of concept.
  - Established source-data and privacy conventions.

- [[SF 2020 Orange Sky Pilot]]
  - Focused event-window analysis for September 2020.
  - Produced the first counter-intuitive dip/rebound reported-call pattern.

- [[SF 2017-2024 Smoke-DV Validity Pack v2]]
  - Multi-event descriptive recurrence and validity matrix.
  - Found mixed cross-event patterns and strong placebo concerns.

- [[milestones/2026-05-27_nlp_orange_sky_measurement_milestone|2026-05-27 NLP Orange Sky Measurement Milestone]]
  - Large Orange Sky NLP supplement.
  - Shows structured-code under-detection exists, but NLP augmentation does not by itself settle the mixed event-window pattern.

- [[milestones/2026-05-27_orange_sky_first_order_classification_milestone|2026-05-27 Orange Sky First-Order Classification Milestone]]
  - Reorients the next NLP stage around first-order operational classes.
  - DV-related classification becomes a secondary layer built on the first-order dataset.

- [[milestones/2026-05-28_webai_unclassifiable_pack_milestone|2026-05-28 WebAI Unclassifiable Pack Milestone]]
  - Packages the full Orange Sky v0.2 dataset's `not_classifiable` slice for privacy-safe WebAI review.
  - Frames unclassifiable records as a measurement-friction object rather than mere failed classification.
  - Uses hashed IDs, structured descriptions, aggregate summaries, and controlled proxy reasons only.

- [[milestones/2026-05-28_common_memory_layer_update_milestone|2026-05-28 Common Memory Layer Update Milestone]]
  - Incorporates the full Orange Sky v0.2 scale-up, authenticity repair, and WebAI unclassifiable pack into durable memory.
  - Establishes `shared_webai_memory.md` as the common context layer for Codex, Antigravity, Cline, Obsidian, and WebAI.

- [[milestones/2026-05-28_deterministic_memory_hook_milestone|2026-05-28 Deterministic Memory Hook Milestone]]
  - Makes memory maintenance a required workflow decision for major Codex and Antigravity runs.
  - Adds the shared WebAI memory file to the project harness requirements.

- [[milestones/2026-05-28_orange_sky_micro_dynamics_architecture_milestone|2026-05-28 Orange Sky Micro-Dynamics Architecture Milestone]]
  - Implements the first professor-facing workload and measurement-friction pack from the `20280528` WebAI brainstorm.
  - Joins verified Orange Sky v0.2 NLP labels to cached SF CAD timing and district metadata without exporting raw notes.
  - Produces hourly workload, classification coverage, denominator sensitivity, district, delay, plot, notebook, Markdown, and HTML outputs.

- [[milestones/2026-05-28_workload_index_repair_milestone|2026-05-28 Workload Index Repair Milestone]]
  - Repairs the workload-index logic after identifying raw-window-total bias in earlier index summaries.
  - Adds separate Strategy A district-day and Strategy B district-hour workload specifications.
  - Makes the normalized district-hour Strategy B the preferred professor-facing workload proxy and moves DV to an appendix layer.

- [[milestones/2026-05-28_robust_workload_sensitivity_milestone|2026-05-28 Robust Workload Sensitivity Milestone]]
  - Uses an external DeepSeek V4 Pro workhorse through OpenRouter to critique spike sensitivity in the workload proxy.
  - Adds winsorized, median, trimmed-mean, leave-one-day-out, and spike-diagnostic workload outputs.
  - Finds the event-window mean is high-leverage-day sensitive, especially to `2020-09-15`.

- [[milestones/2026-05-28_workload_index_v3_milestone|2026-05-28 Workload Index v3 Milestone]]
  - Implements a district-hour workload framework with volume, complexity, delay, documentation-friction, and geographic-concentration subindices.
  - Uses seasonal non-event controls and hierarchical baseline fallback rather than raw window totals.
  - Finds no robust composite workload elevation during Orange Sky: the event-control difference is small and robust summaries are near zero.
  - Records that the DeepSeek V4 Pro methodology response was truncated after the formula/baseline sections, so future external-methods calls should be split into smaller staged prompts.
  - Leaves visual report polish as the current deliverable gap.

- [[milestones/2026-05-28_beland_threshold_audit_milestone|2026-05-28 Beland Threshold Audit Milestone]]
  - Audits the loose $AQI > 100$ event definition against Beland's $AQI \ge 151$ threshold.
  - Confirms row-level classifications are uncontaminated and reusable.
  - Proposes a daily district-day exposure-bin panel regression pooled across 2017–2024 recurrence events to address signal dilution and sample size limitations.

- [[milestones/2026-05-28_beland_regression_verification_milestone|2026-05-28 Beland Regression Verification and Findings Milestone]]
  - Implements the daily supervisor district-day panel regression pooled across six historical smoke events.
  - Finds highly significant safety-production descriptive patterns on severe and extreme smoke days (total calls drop by -7.36 and -9.36; winsorized dispatch delays fall by -3.19 and -7.85 minutes; on-view rate increases by +2.60% and +4.16%).
  - Clarifies that three month-year fixed effect dummies are dropped due to expected time-localized collinearity (`my_2018-12`, `my_2020-11`, `my_2021-10`).
  - Documents the DV location redaction caveat, noting that district-level DV coefficients are not substantively interpretable because public Socrata CAD suppresses spatial identifiers for sensitive calls; zeros reflect panel construction under privacy suppression, not zero reported DV activity.

- [[milestones/2026-05-29_source_adequacy_audit_milestone|2026-05-29 Source Adequacy Audit Milestone]]
  - Outlines a systematic audit comparing Socrata CAD Calls for Service (`2zdj-bwza`) against Incident Reports (`wg3w-h783`), RIPA Stop Data (`ubqf-aqzw`), and Use of Force Data (`hrt5-562g`).
  - Explains the spatial geocoding breakthrough of Incident Reports for Domestic Violence and the temporal feasibility constraints across events.

- [[milestones/2026-05-29_additional_event_regressions_milestone|2026-05-29 Additional Event Regressions Milestone]]
  - Estimates daily supervisor-district Model C panel regressions with SFO NOAA weather controls for PD Incidents, RIPA Stops, and Police Use of Force.
  - Drops non-event window dates to resolve singular covariance matrix issues and standard error inflation.
  - Finds that extreme wildfire smoke ($AQI > 200$) is associated with a statistically significant drop in reported crime reports (total PD incidents, assaults, and burglaries), supporting the CAD mobility suppression hypothesis.

- [[milestones/2026-05-29_unclassifiable_secondary_analysis_milestone|2026-05-29 Unclassifiable Secondary Analysis Milestone]]
  - Integrates CAD Police Call Types dictionary and parallel RIPA stop SDCS lookup.
  - Resolves 100.0% of operational unclassifiable calls to fallback classes, supporting the hybrid pipeline.
  - Documents that sensitive calls have missing public narrative text, so the dictionary provides code fallback without recovering suppressed text.

- [[milestones/2026-05-29_v03_hybrid_classification_pipeline_milestone|2026-05-29 v0.3 Hybrid Classification Pipeline Milestone]]
  - Implements the v0.3 hybrid pipeline combining LLM (DeepSeek-V4-Flash) and deterministic dictionary fallback for missing/unclassifiable records.
  - Restricts dictionary mapping to the operational class layer and preserves DV not_classifiable labels.
  - Validated with 26 unit tests and the full pytest suite.

- [[milestones/2026-05-29_v03_fullcad_scaleup_milestone|2026-05-29 v0.3 Full CAD Scale-Up Milestone]]
  - Scales up the Orange Sky micro-dynamics and Workload Index v3 to utilize the full v0.3 dataset ($N = 155,341$).
  - Corrects selection bias in the text-only subset, showing dramatic shifts in timing medians and neutral geographic reporting patterns.
  - Confirms the prior null composite workload finding is stable.

- [[milestones/2026-05-29_professor_synthesis_report_milestone|2026-05-29 Professor Handoff & Synthesis Report Milestone]]
  - Integrates the entire empirical cycle (v0.3 classification, workload sensitivity, historical smoke panel, and additional safety datasets) into a final professor-facing report.
  - Documents the main workload findings and public-data measurement limitations.

- [[milestones/2026-05-30_sffd_ems_reconciliation_trial_milestone|2026-05-30 SFFD/EMS Reconciliation Trial Milestone]]
  - Adds DataSF Fire/EMS dispatched calls (`nuek-vuh3`) as a parallel administrative dispatch stream for the September 2020 Orange Sky window.
  - Confirms that `nuek-vuh3` is response-level and requires de-duplication by DEM `call_number` for call-level outcomes.
  - First-pass September 10-14 daily city-level counts do not show an SFFD/EMS reported-call surge; Fire/EMS reported calls and the broad medical/respiratory proxy both dip relative to pre- and post-event means.
  - Reframes the infrastructure-control task as a sensitivity problem: test event-window alignment, unit-response burden, severity/transport timing, and external health evidence before claiming an EMS surge.

- [[milestones/2026-05-30_sffd_ems_diagnostics_extension_milestone|2026-05-30 SFFD/EMS Diagnostics Extension Milestone]]
  - Adds incident-bundling, hourly saturation-shape, and SFO NOAA weather-context diagnostics to the SFFD/EMS reconciliation trial.
  - Finds no strong average Fire/EMS bundling signal: response rows per DEM `call_number` are almost flat across pre-event, event, and post-event windows.
  - Finds no clean CAD-visible hourly ceiling pattern; actual 911 switchboard saturation remains untestable without DEM telephony data.
  - Shows a sharp SFO ground-temperature drop from the September 5-9 heat-reference period to September 10-14, making the ground-cooling context the strongest internally supported explanation for lower Fire/EMS reported-call volumes. Treat "solar shield" only as shorthand for a plausible mechanism requiring external meteorological validation.

- [[milestones/2026-05-30_weather_context_appendix_integration_milestone|2026-05-30 Weather-Context Appendix Integration Milestone]]
  - Integrates the SFFD/EMS cross-stream contraction and SFO weather-context diagnostics into the professor-facing release report.
  - Explicitly treats "solar shield" as a descriptive shorthand for a plausible weather-context mechanism, not as an identified causal mechanism.
  - Sets the current evidence boundary: the project verifies a sharp SFO ground-temperature drop and cross-stream reported-call contraction, but does not directly observe vertical smoke profile, surface radiation, private mobility, unanswered 911 calls, or underlying incidence.

- [[milestones/2026-05-30_webai_current_status_compact_pack_milestone|2026-05-30 WebAI Current-Status Compact Pack Milestone]]
  - Creates an independent WebAI upload pack under `briefings/webai_context_packs/2026-05-30_current_status_compact/`.
  - Bundles compact status, method guardrails, evidence manifest, shared-memory snapshot, SFFD/EMS aggregate tables, and key report snapshots.
  - Frames the next WebAI task as methodological critique of the current appendix and prioritization of narrow follow-up trials.




- [[llm_extractions/2026-05-27_previous_trials_synthesis_deepseek_v4_pro|DeepSeek V4 Pro Previous-Trials Synthesis]]
  - Secondary synthesis across privacy-safe prior reports, memos, audit JSON, and aggregate CSVs.
  - Use as a map of lessons learned, not as source-of-record evidence.

### Emerging Hypotheses

- [[Operational Stress Hypothesis]]
  - Severe smoke may increase public-safety workload, shift call composition, lengthen response or closure times, and reduce documentation richness.
  - This is a system-capacity and measurement hypothesis, not a claim about true DV incidence.

- [[Measurement Friction Hypothesis]]
  - Reported DV-related calls are filtered through caller ability, dispatcher documentation, police workload, structured coding, public text availability, and redaction.
  - NLP helps diagnose this measurement process.

- [[Call-Type Substitution Hypothesis]]
  - Some DV-related context may appear under broad call types such as `FIGHT NO WEAPON`.
  - The Orange Sky NLP supplement suggests this is a promising, cost-effective classification target.

- [[Not-Classifiable Measurement-Friction Hypothesis]]
  - The large not-classifiable share reflects sparse public CAD text, administrative status language, internal-code context, and public-safety ambiguity.
  - This layer may be useful for workload and data-quality analysis even when it cannot support a positive reported-DV label.

## Recommended Next Experiment

First, run a not-classifiable secondary development pass using the WebAI upload
pack:

`sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/webai_uploads/2026-05-28_unclassifiable_analysis_pack/`

Core questions:

- Which not-classifiable records can be safely reallocated to operational classes?
- Which records should remain explicitly not classifiable?
- Are not-classifiable proxy reasons stable across event and comparison windows?
- Does the not-classifiable share itself support the measurement-friction story?

Then create a workload-and-measurement pack for Orange Sky:

`sf_2020-09-10_2020-09-15_orange-sky-police-workload-measurement`

Core outcomes:

- total CAD calls;
- police/fire/EMS agency mix where available;
- priority mix;
- received-to-dispatch delay;
- dispatch-to-onscene delay;
- received-to-close duration;
- text availability;
- note-length proxy without exporting raw notes;
- structured, keyword, expanded-dictionary, and NLP-added reported DV-related calls;
- `FIGHT NO WEAPON` and other call-type substitution diagnostics.

An initial version now exists as:

`sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload`

The repaired version should use `outputs/workload_index_by_window_v2.csv`,
`outputs/workload_strategy_comparison_by_window.csv`, and
`outputs/workload_index_derivation_components.csv` as workload-index sources of
record. Legacy raw-window workload tables should be treated as diagnostics only.

After the robust sensitivity pass, use
`outputs/workload_index_robust_by_window.csv` and
`outputs/workload_index_leave_one_day_out.csv` as the main interpretation layer.
The raw daily line is useful for diagnostics but should not by itself support a
professor-facing workload claim.

After Workload Index v3, use the v3 outputs as the current workload source of
record:

- `outputs/workload_v3_district_hour_panel.csv`
- `outputs/workload_v3_by_window.csv`
- `outputs/workload_v3_robust_by_window.csv`
- `outputs/workload_v3_leave_one_event_day_out.csv`
- `outputs/workload_v3_beland_comparison_matrix.csv`
- `reports/professor_workload_index_v3_report.md`

For the v0.3 Full CAD scale-up, use the `_v03_fullcad` and `_fullcad_v03` counterparts:

- `outputs/workload_v3_fullcad_v03_district_hour_panel.csv`
- `outputs/workload_v3_fullcad_v03_by_window.csv`
- `outputs/workload_v3_fullcad_v03_robust_by_window.csv`
- `outputs/workload_v3_fullcad_v03_leave_one_event_day_out.csv`
- `outputs/workload_v3_fullcad_v03_beland_comparison_matrix.csv`
- `reports/professor_workload_index_v3_fullcad_v03_report.md`

The current v3 interpretation is that Orange Sky does not show a robust
composite workload elevation in the modeled panel. Treat this as a valid null
or mixed-component result, not as a failed analysis.

Recommended next trials:

- matched-control and block-permutation diagnostics for the v3 composite and
  each subindex;
- v3 replication across other 2017-2024 smoke events;
- a documentation-friction-only dashboard for not-classifiable and short-text
  records;
- professor-facing visual polish for the v3 report and HTML dashboard.
- SFFD/EMS reconciliation sensitivities for September 10-15, Fire/EMS unit-response
  burden, `call_type_group` severity, transport/hospital timing fields, and
  external OEHHA or hospital/ED aggregate evidence.
- For the SFFD/EMS appendix, use `reports/sffd_ems_diagnostics_report.md` as the current
  source of record and avoid claiming an EMS surge, proven incident bundling, or proven
  switchboard saturation from CAD records alone.
- For professor-facing language, use "ground-cooling context" rather than treating
  "solar shield" as a proven mechanism.

## Current NLP Stage

The immediate empirical task remains NLP classification for event-related public text under the current pipeline. This should proceed as a measurement task:

- classify text-available records in event and comparison windows;
- assign first-order operational classes before DV-specific labels;
- preserve model output provenance with hashed IDs, labels, confidence, and reason codes;
- keep missing and not-classifiable records separate from negatives;
- report classification coverage by window;
- treat NLP-added positives as conditional on classified text;
- do not claim all hidden DV-related calls were recovered.

## Required Interpretation Guardrail

Use this language:

- reported DV-related calls;
- event-window comparison;
- operational stress;
- measurement friction;
- text-augmented reported-call measure;
- consistent with, not consistent with, or does not resolve.

Avoid:

- true DV incidence;
- smoke caused DV;
- proof of victim silence;
- proof of police exhaustion;
- ruling out measurement error completely.
