# Project Memory

This file is the entry point for project memory. The active memory system now lives in:

`pilot_911_dv/memory/`

Start here:

- [Memory README](memory/README.md)
- [Knowledge Graph](memory/knowledge_graph.md)
- [Shared WebAI Memory Layer](memory/shared_webai_memory.md)
- [Beland Police Workload Anchor](memory/anchors/beland_police_workload_anchor.md)
- [Milestone Index](memory/milestones/INDEX.md)

## Current Research Direction

The project is moving from a narrow smoke-DV reported-call result toward a broader **operational stress and measurement friction** design.

The main idea:

> Wildfire-smoke days may change the emergency-response environment in which reported DV-related calls are made, documented, classified, and handled.

This keeps the NLP work central, but it changes its role. NLP is not only a way to rescue a weak event result. It is a way to audit how structured dispatch codes, public note availability, broad call types, and emergency-response workload shape reported-call measurement.

## Current Anchor

The primary external anchor is the Beland police-workload deck:

- [Beland Police Workload Anchor](memory/anchors/beland_police_workload_anchor.md)

The key takeaway is that pollution can be studied through police activity, deployment, geographic coverage, response time, and public-safety production. That is directly useful for interpreting the SF Orange Sky smoke event.

## Current Milestone

- [2026-05-30 WebAI Current-Status Compact Pack Milestone](memory/milestones/2026-05-30_webai_current_status_compact_pack_milestone.md)
- [2026-05-31 Cline Release Reproduction Trial Prompt Milestone](memory/milestones/2026-05-31_cline_release_reproduction_trial_prompt_milestone.md)
- [2026-05-30 Weather-Context Appendix Integration Milestone](memory/milestones/2026-05-30_weather_context_appendix_integration_milestone.md)
- [2026-05-30 SFFD/EMS Diagnostics Extension Milestone](memory/milestones/2026-05-30_sffd_ems_diagnostics_extension_milestone.md)
- [2026-05-29 v0.3 Full CAD Scale-Up Milestone](memory/milestones/2026-05-29_v03_fullcad_scaleup_milestone.md)

Summary:

- Created a compact, privacy-safe WebAI context pack at `pilot_911_dv/briefings/webai_context_packs/2026-05-30_current_status_compact/`.
- Created an external Cline reproduction-trial prompt that asks a workhorse agent to behave like a first-time reviewer, verify non-NLP release results, and avoid all NLP/API classification reruns.
- Integrated the SFFD/EMS reconciliation and weather-context appendix into the current professor-facing interpretation.
- Current SFFD/EMS evidence supports cross-stream reported-call contraction and ground-cooling context, not a proven EMS surge, proven switchboard saturation, or proven solar-shield mechanism.
- Scaled up the Orange Sky micro-dynamics panel and Workload Index v3 to utilize the full v0.3 hybrid classification dataset ($N = 155,341$).
- Confirmed that the prior null composite workload finding is stable (+0.059 SD in v0.3 vs +0.108 SD in v0.2).
- Established that differences between v0.2 and v0.3 are dominantly denominator-driven (selection bias in text availability) rather than NLP-driven: timing medians drop dramatically and geographic reporting skews are corrected.
- Implemented the `v0.3` hybrid pipeline combining reviewed v0.2 text labels with deterministic Call Types dictionary fallback for missing, redacted, or unclassifiable records, saving 155,341 eligible target-window records to `orange_sky_first_order_labels_v0_3.csv`.

## Agent Memory Rules

- Read `memory/knowledge_graph.md` before major planning, implementation, or audit work.
- Add a milestone note when a run changes the research direction, not only when it changes code.
- Keep memory notes aggregate and privacy-safe.
- Never store raw CAD notes in memory files.
- Use reported-call language and avoid unsupported causal claims.
