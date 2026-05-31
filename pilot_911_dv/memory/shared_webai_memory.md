# Shared WebAI Memory Layer

This note is the compact, privacy-safe memory layer that can be shared with
WebAI projects and research agents. It summarizes the current state of the
`pilot_911_dv` project without raw CAD notes, addresses, request payloads, API
keys, or sensitive examples.

## Research Frame

The project studies public reported-call data as a measurement system. The main
question is no longer only whether wildfire smoke aligns with changes in
reported DV-related calls. The broader question is how environmental stress,
dispatch workload, call documentation, structured coding, public text sparsity,
and redaction shape what becomes measurable in public CAD data.

The external anchor is:

- [[anchors/beland_police_workload_anchor|Beland Police Workload Anchor]]

Use this anchor to keep analysis connected to police workload, public-safety
production, response capacity, and documentation friction.

## Current Empirical Backbone

### SF Smoke-DV Validity Pack v2

- Folder: `pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/`
- Result status: descriptive validity pack and daily exposure-bin panel regressions completed.
- Main lessons & findings:
  - Contrary to early nulls from buggy district aggregations, the corrected panel regression shows highly significant descriptive patterns: reported call volume drops by -7.36 calls on severe days ($\text{AQI} \ge 151$) and -9.36 calls on extreme days ($\text{AQI} > 200$).
  - Dispatch response times improve (winsorized received-to-dispatch delays fall by -3.19 mins on severe days [not sig], -7.85 mins on extreme days [sig]), indicating system congestion eases.
  - Officer-initiated on-view rates increase (+2.60% on severe days [sig], +4.16% on extreme days [sig]).
  - District-level DV coefficients are not substantively interpretable because public Socrata CAD suppresses spatial identifiers for sensitive calls; zeros reflect panel construction under privacy suppression, not zero reported DV activity.
- Research language: use descriptive patterns, event-window/exposure-bin comparisons, and reported-call measures rather than causal or incidence language.


### Orange Sky First-Order NLP Dataset

- Folder: `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/`
- Current verified dataset size: $155,341$ records in the v0.3 hybrid dataset.
- Dataset purpose: assign first-order operational call classes before applying the secondary reported-DV label.
- Privacy design: row identifiers are hashed; raw text is not exported; caches contain labels and provenance only.

Verified full v0.3 hybrid counts:

- Total eligible records in target windows: $155,341$
- Text-available records (reusing reviewed v0.2 labels): $43,222$
- Missing-text/redacted records (handled by deterministic CAD dictionary fallback): $112,119$
- Total hybrid fallback records (dictionary-mapped): $122,813$ (includes the 10,694 operational unclassifiable records from the v0.2 text layer plus 112,119 redacted records)
- DV labels remain protected: dictionary fallback does **not** create DV positive/negative labels. The DV label counts remain identical to v0.2 (198 positive, 2,371 uncertain, 19,098 not_classifiable, 21,555 negative).

Operational class distribution v0.3:
- The CAD dictionary lookup successfully resolved 100.0% of fallback-mapped records to fallback operational classes, updating the operational first-order class layer without overclaiming domestic violence signals. Redacted calls are flagged as `possibly_sensitive_suppressed` with reason code `insufficient_text` in metadata.

## Not-Classifiable Development

The not-classifiable slice is now a research object, not just model failure.
The WebAI upload pack for this slice is:

`pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/webai_uploads/2026-05-28_unclassifiable_analysis_pack/`

Key aggregate facts:

- Total records: $43,222$
- Not-classifiable records: $19,098$
- Not-classifiable rate: $0.4419$
- The rate is similar across pre-event, event, post-event, and seasonal
  comparison windows.

Current proxy taxonomy for not-classifiable records:

- `administrative_status`
- `ambiguous_public_safety`
- `too_short_generic`
- `code_only_no_semantic_text`
- `location_or_unit_only`
- `model_failed_or_empty`

These proxy reasons are derived from privacy-safe exported fields and should be
treated as a starting point for critique, not as final ground truth.

## Interpretation Guardrails

Allowed language:

- reported calls;
- reported DV-related calls;
- event-window comparison;
- operational stress;
- measurement friction;
- text-augmented reported-call measure;
- public CAD text sparsity;
- consistent with / not consistent with.

Avoid:

- true DV incidence;
- proof of victim silence;
- proof of police exhaustion;
- smoke caused DV;
- causal impact claims;
- claiming NLP recovers all hidden DV-related calls.

## Current Next Question

For WebAI and future agents, the next useful question is:

> Can the not-classifiable layer be split into interpretable measurement-friction
> categories that improve workload and data-quality analysis without forcing
> sparse public text into false operational or reported-DV labels?

## Orange Sky Micro-Dynamics Pack

The first professor-facing implementation of the Beland-style workload frame is:

`pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/`

It includes two main iterations:
1. **v0.2 Text-Only Subset**: Reuses the verified Orange Sky v0.2 NLP labels ($N = 43,222$ records).
2. **v0.3 Full CAD Dataset**: Integrates all records ($N = 155,341$), using CAD fallback dictionary mappings for the 112,119 records without narrative text.

Both versions produce privacy-safe outputs:
- hourly reported-call workload by first-order operational class;
- hourly classification coverage and note-length proxies;
- reported-DV denominator sensitivity by hour;
- district-by-window call composition;
- operational timing summaries, including received-to-dispatch, dispatch-to-onscene, and received-to-close intervals;
- plots, reports (Markdown and HTML) for professor review.

Key Findings from v0.3 Scale-up:
- **Denominator Expansion**: Expands from 43,222 to 155,341 records, eliminating selection bias in text availability.
- **Timing and Geographic Corrections**: Medians are dramatically shorter (event dispatch time falls from 21.3 to 3.8 minutes) and geographic reporting skews are corrected (geographic subindex drops from +0.320 SD to -0.027 SD).
- **Stability of Null Finding**: Workload Index v3 event composite workload is +0.059 SD in v0.3 (down from +0.108 SD in v0.2) and remains lower than the post-30 window (+0.094 SD).

## Professor Synthesis Report Package

The final synthesized professor-facing report is located at:
`pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/professor_synthesis_report.md`

It synthesizes the entire empirical cycle:
- **v0.3 Hybrid Classification**: Integrates the 155,341 records panel combining DeepSeek-V4-Flash and CAD dictionary fallbacks.
- **PASSING CALL / Sensitivity Tiers**: Analyzes Tiers A (155,341), B (122,690, preferred), C (122,549), and D (116,518) and confirms that results are not driven by admin/on-view activity.
- **Historical AQI Panel**: Outlines call volume contractions (-7.36 severe, -9.36 extreme calls) and officer-initiated compositional increases (+2.60% / +4.16% on-view rates).
- **PD Incident Reports**: Show a significant drop (-3.46 reports) on extreme smoke days.
- **Measurement Caveats**: Documents CAD spatial DV redaction, county AQI coarseness, COVID confounders, and weather constraints.

## SFFD/EMS Reconciliation Trial

Folder:
`pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_sffd-ems-reconciliation/`

Purpose:
Adds DataSF Fire/EMS dispatched calls (`nuek-vuh3`) as a parallel administrative dispatch stream to evaluate whether medical-dispatch activity can serve as a positive infrastructure-control stream for the September 2020 Orange Sky window.

Important source detail:
`nuek-vuh3` is response-level. Multiple unit rows can share one DEM `call_number`, so call-level outcomes must de-duplicate by `call_number`; unit-response rows are a separate burden diagnostic.

First-pass result using the incoming framework's September 10-14, 2020 event window:
- Police reported calls dip from 1,675.4 pre-event to 1,613.0 during the event.
- Fire/EMS reported calls also dip from 378.9 pre-event to 348.0 during the event.
- The broad medical/respiratory proxy (`Medical Incident`, `Respiratory Distress`, `Alarms`) dips from 319.4 pre-event to 299.4 during the event.

Interpretation guardrail:
This first pass does not support a simple SFFD/EMS reported-call surge claim. Treat the SFFD/EMS mechanism as an open sensitivity question requiring event-window checks, unit-response burden specifications, severity/transport timing, and external health/ED evidence.

Diagnostics extension:
The current source of record is `reports/sffd_ems_diagnostics_report.md` inside the same experiment folder. It adds three internal checks:
- Incident bundling / unit burden: mean Fire/EMS response rows per unique DEM `call_number` are nearly flat across windows (2.033 pre-event, 2.037 event, 2.029 post-event), so average bundling is not strongly supported. The event window does contain the largest single bundled Fire/EMS call in the 76-day envelope.
- Hourly saturation shape: combined hourly CAD-created records are lower during the event and do not show a clean rigid ceiling. CAD records cannot verify unanswered, dropped, or busy-signal calls.
- Weather context: cached SFO NOAA temperatures show mean daily maximum temperature falling from 87.4 F in September 5-9 to 70.6 F in September 10-14, making the ground-cooling / solar-shield context the strongest internally supported explanation for the parallel reported-call contraction.

Release-package integration:
`report/01_full_cad_classification_and_workload_report.md` now includes the SFFD/EMS and weather-context appendix. Professor-facing language should treat "solar shield" as shorthand for a plausible weather-context mechanism only. The current public-data evidence verifies a sharp SFO ground-temperature drop and a cross-stream contraction in reported administrative dispatch records; it does not directly verify vertical smoke structure, surface radiation, private mobility, unanswered 911 calls, or underlying incidence.

## Current WebAI Context Pack

The latest compact upload pack for WebAI is:

`pilot_911_dv/briefings/webai_context_packs/2026-05-30_current_status_compact/`

Use this pack when WebAI needs the current full-picture status rather than a narrow single-experiment upload. It contains:
- `START_PROMPT.md` for the WebAI review task;
- `CURRENT_STATUS_BRIEF.md` for the current empirical and interpretation state;
- `METHOD_AND_LANGUAGE_GUARDRAILS.md` for privacy and causal-language rules;
- `EVIDENCE_MANIFEST.md` for table/report provenance;
- snapshots of this shared memory and the knowledge graph;
- SFFD/EMS aggregate CSV summaries;
- key report snapshots for the diagnostics appendix and professor-facing report.

The pack asks WebAI to critique whether the current appendix framing is defensible, identify wording that should be softened, prioritize the next empirical trials, and propose paste-ready report language if needed.

## Current External Cline Reproduction Trial

The latest external workhorse prompt for release-package reproduction is:

`pilot_911_dv/agent_runs/2026-05-31_055244_codex_cline_release_reproduction_trial_prompt/cline_prompt_release_reproduction_trial_20260531-055244.md`

Purpose:
Ask Cline to behave like a first-time external reviewer and test whether the release package can reproduce or verify the main non-NLP results from the documented entry points, validation scripts, notebook, reports, and included CSV outputs.

Important guardrail:
This trial must not rerun NLP classification or call external LLM APIs. It should not request API keys, regenerate first-order labels, regenerate DV labels, or rebuild LLM caches. It should verify non-NLP outputs only and report reviewer friction without repairing the package.

## Memory Hook

For local agents, WebAI package builders, and external-review preparation, this
shared memory file should be refreshed whenever a run changes the research
direction, changes taxonomy/schema, creates a new experiment, creates a WebAI or
professor package, or discovers a validity problem.
