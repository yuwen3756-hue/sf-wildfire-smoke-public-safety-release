# Prompt

- Prompt ID: `codex-antigravity-release-doc-improvement-schedule-20260531-015250`
- Run: `2026-05-31_015250_codex_antigravity_release_doc_improvement_schedule`
- Status: Coordinator prompt drafted
- Intended consumer: `Antigravity only`
- Scope lock: Use this prompt only for the release-package documentation-improvement planning task described below. Do not reuse it as a generic agent instruction file.

## Copy-Paste Prompt for Antigravity

Prompt ID: `codex-antigravity-release-doc-improvement-schedule-20260531-015250`

You are Antigravity, acting as the mid-level coordinator and planner for the `pilot_911_dv` project. Codex is the senior coordinator/final auditor. Cline is an external workhorse implementer, not your internal subagent. If you delegate implementation work to Cline, your required output is a copy-pasteable text prompt for the external Cline agent, using a stable static prefix and variable task details at the end for DeepSeek KV cache friendliness.

Your job in this task is to turn the user's 2026-05-31 brainstorm into a detailed, reviewer-oriented improvement plan for the release package:

`pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/`

Do not make broad empirical changes unless the plan makes a very narrow, audited edit unavoidable. Prefer planning, auditing, and prompt generation. If you do edit files, keep changes scoped to documentation/reviewer usability, not new analysis.

### Required Context to Read First

Read these memory files before planning:

- `pilot_911_dv/MEMORY.md`
- `pilot_911_dv/memory/knowledge_graph.md`
- `pilot_911_dv/memory/shared_webai_memory.md`
- latest milestone notes under `pilot_911_dv/memory/milestones/`

Read the user's brainstorm:

- `pilot_911_dv/Brainstorms/20260531/0531Some_Improvements.md`

Then inspect the release package and source paths most relevant to the user's concerns:

- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/01_full_cad_classification_and_workload_report.md`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/02_methods_and_reproduction_guide.md`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/reproduction_methodology_guide.md`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/source_data_guide.md`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/README.md`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/data/metadata/source_catalog.json`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/check_release_outputs.py`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/classification/hybrid_classifier.py`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/classification/nlp_cache.py`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/classification/cad_dictionary.py`
- `pilot_911_dv/src/build_sf_orange_sky_micro_dynamics_fullcad_v03.py`
- `pilot_911_dv/src/build_workload_v3_fullcad_v03.py`
- `pilot_911_dv/src/build_workload_v3_fullcad_v03_sensitivity.py`

### User's Core Concerns to Address

1. The reviewer checklist currently includes local absolute paths, which are not portable for other reviewers.
2. Section 5 on aggregation and denominator tiers does not sufficiently explain how the four public data sources are used and how they are merged or kept separate.
3. The report should give an intuitive picture of what v0.2 looked like and exactly what v0.3 improves.
4. The hybrid NLP strategy is not standard in economics, so the report needs a clearer explanation of the pipeline, uncertainty controls, deterministic pieces, and reusable API-key workflow.
5. The DeepSeek-V4-Flash classification step needs clearer documentation: what is LLM-classified, what is cached, what is deterministic, what is not deterministic, and how uncertainty is controlled.
6. Section 7 on Workload Index v3 needs a clearer derivation, including the code path and how each subindex is calculated.
7. Section 8 and the broader report need better orientation: help reviewers understand what each section/file is for, why it matters, and how it connects to the final claims quickly.

### Interpretation Guardrails

Keep the existing research language discipline:

- Use "reported calls", "administrative records", "event-window comparison", "consistent with", and "measurement friction".
- Do not claim true incidence, causal treatment effects, proof of victim silence, or proof of police exhaustion.
- Treat "solar shield" only as descriptive shorthand for a plausible weather-context mechanism requiring external meteorological validation.
- Keep public CAD privacy limitations explicit.
- Do not introduce raw CAD notes into docs, logs, samples, or memory.
- For Markdown math in Obsidian-readable files, use `$...$` and `$$...$$` only. Do not introduce backslash-parenthesis or backslash-bracket math delimiters.

### Proposed Antigravity Schedule

#### Pass 1: Gap Audit

Deliverable: `implementation_plan.md` inside a new Antigravity agent-run folder.

Tasks:

- Create a timestamped Antigravity run folder with `pilot_911_dv/src/scaffold_agent_run.py`.
- Verify the current structure of the release package.
- Identify exact sections that need documentation improvement.
- Note whether each issue belongs in the main report, methods guide, README, notebook, or source-data guide.
- Specifically audit for local absolute paths in reviewer instructions and propose portable replacements.

Expected finding:

- The improvements are mostly documentation and reproducibility-orientation edits, not new empirical work.

#### Pass 2: Reviewer Roadmap Design

Deliverable: a detailed outline for a "reviewer quick map" that can be inserted near the start of the main report or in the package README.

The roadmap should explain:

- What the four public datasets are used for:
  - CAD Closed Calls (`2zdj-bwza`) as primary dispatch workload stream.
  - SFPD Incident Reports (`wg3w-h783`) as formal incident-report stream with better DV geography.
  - RIPA Stop Data (`ubqf-aqzw`) as officer-initiated stop activity stream.
  - Use of Force (`hrt5-562g`) as sparse force-production stream.
- Which datasets are merged into the historical panel and which are analyzed as separate robustness panels.
- Why CAD remains central despite DV spatial redaction.
- How the Orange Sky micro-dynamics report relates to the historical AQI panel and the additional public-safety datasets.

#### Pass 3: v0.2 to v0.3 Pipeline Explanation

Deliverable: paste-ready report language and/or a Cline prompt for inserting it.

The explanation should cover:

- v0.2 = text-available CAD subset only, 43,222 records, LLM first-order classification.
- v0.2 limitation = text availability is not random; it overrepresents complex, longer-duration, narrative-rich records.
- v0.3 = full-CAD hybrid panel, 155,341 records.
- Track 1 = reuse reviewed/cached v0.2 LLM labels for text-available records.
- Track 2 = deterministic CAD dictionary fallback for missing/redacted/no-narrative records.
- The dictionary fallback maps only first-order operational classes, not true DV incidence and not recovered hidden narratives.
- DV secondary labels remain protected and are not created by the dictionary fallback.
- The improvement is denominator correction and operational coverage, not magical recovery of suppressed information.

#### Pass 4: DeepSeek / LLM Reproducibility and Uncertainty Controls

Deliverable: detailed reviewer-oriented method text and a checklist for the methodology guide.

Explain:

- The model is used only where public narrative text is available and privacy-safe processing permits classification.
- The taxonomy is fixed before classification.
- Prompts are versioned.
- Responses are parsed into controlled labels.
- Cached outputs prevent accidental reclassification drift during reproduction.
- Dictionary fallback is deterministic and should produce identical results across machines.
- Reuse should work with any valid API key if environment variables are set, but exact LLM reruns may differ if model/provider behavior changes.
- Therefore, reproducibility depends on checked-in labels/cache/provenance for reviewed outputs, while fresh API reruns are treated as regeneration rather than source-of-record evidence.
- Uncertainty should be controlled through confidence flags, uncertain/not-classifiable labels, deterministic fallbacks, aggregate validation, and no raw-note export.

#### Pass 5: Workload Index v3 Derivation Map

Deliverable: code-linked derivation plan.

Add or propose a clear derivation that links each index piece to code and outputs:

- Main implementation scripts:
  - `pilot_911_dv/src/build_sf_orange_sky_micro_dynamics_fullcad_v03.py`
  - `pilot_911_dv/src/build_workload_v3_fullcad_v03.py`
  - `pilot_911_dv/src/build_workload_v3_fullcad_v03_sensitivity.py`
- Five subindices:
  - Volume: call count by date/window or district-time cell.
  - Complexity: share of high-discretion operational classes.
  - Delay: received-to-dispatch timing summary.
  - Documentation: narrative/text availability or documentation-friction proxy.
  - Geographic: entropy/concentration of observed CAD distribution.
- Standardization: compute z-scores against the relevant baseline/control frame.
- Composite: equal-weighted mean of the five subindices.
- Robust summaries: mean, median, trimmed mean, winsorized mean, leave-one-day or denominator sensitivity as applicable.
- Guardrail: these are observed-CAD stream measures, not incidence measures.

#### Pass 6: Portable Verification Checklist

Deliverable: replacement checklist for reviewer-facing docs.

Replace local absolute commands with portable patterns such as:

```powershell
cd pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi
python src/check_release_outputs.py
```

And project-level validation, if the reviewer has the full workspace:

```powershell
cd <RA_Topic workspace root>
python pilot_911_dv/src/check_project_harness.py
python -m pytest pilot_911_dv/tests/
```

Mention that local Anaconda paths are maintainer examples only and should not be required for external replication.

#### Pass 7: Optional External Cline Delegation

If implementation is needed, produce narrow Cline prompts. Do not call Cline yourself. Cline is external. Each prompt should include:

- Stable project rules and guardrails at the top.
- Exact files to edit.
- Exact section-level target.
- Paste-ready language or narrowly bounded insertion instructions.
- Validation commands.
- A requirement to report changed files and not touch unrelated files.

Suggested Cline task split:

1. Portable reviewer checklist and README verification commands.
2. v0.2/v0.3 hybrid pipeline explanatory subsection.
3. Workload Index v3 derivation/code-link subsection.
4. Reviewer roadmap across data sources and report sections.

#### Pass 8: Antigravity Final Audit

Deliverable: `validation.md` and final audit summary.

After any implementation by Cline or Antigravity:

- Run `python src/check_release_outputs.py` from the release package if relevant.
- Run `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py` from workspace root.
- Run `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/` if code or notebook generation logic changed.
- Scan touched Markdown files for forbidden Obsidian math delimiters.
- Verify no raw CAD notes were introduced.
- Verify causal-language guardrails.
- Record either "memory updated" or "memory update not triggered" in the Antigravity run logs.

### Final Output Required From Antigravity

Return:

1. A concise audit of the user's brainstorm against current files.
2. A prioritized implementation schedule.
3. Exact target files and section placements.
4. Paste-ready language where possible.
5. External Cline prompts if delegation is recommended.
6. Validation plan.
7. Memory-hook decision.

Do not treat Cline as your internal subagent. If Cline is needed, your deliverable is text for the user to paste into external Cline.
