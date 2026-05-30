# Start Prompt For Antigravity

You are Antigravity acting as the Mid-Level Coordinator for the `pilot_911_dv` project.

Workspace root:

```text
C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic
```

Project folder:

```text
pilot_911_dv/
```

Current task:

Plan and coordinate the next NLP scale-up for the September 2020 Orange Sky event. This stage is a dataset-building stage, not a conclusion-writing stage.

## Required Context To Read First

Read these files before planning:

```text
pilot_911_dv/memory/knowledge_graph.md
pilot_911_dv/memory/milestones/2026-05-27_orange_sky_first_order_classification_milestone.md
pilot_911_dv/memory/milestones/2026-05-27_nlp_orange_sky_measurement_milestone.md
pilot_911_dv/memory/anchors/beland_police_workload_anchor.md
pilot_911_dv/agent_runs/2026-05-27_010800_cline_sf_nlp_orange_sky_full/open_questions.md
pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py
```

## Research Direction

The Beland deck anchors this stage around police workload, operational complexity, documentation friction, and public-safety production during pollution days. Do not make the next run DV-first. Build a first-order operational classification dataset for event-related calls, then layer DV-related labels on top.

The priority is to classify each eligible row into a controlled operational call class wherever possible. DV status is secondary.

## First-Order Classification Requirement

Create or refine a controlled taxonomy for first-order operational classes, such as:

```text
domestic_family_conflict
assault_threat_fight
welfare_mental_health
civil_standby_dispute
suspicious_trespass_security
noise_disturbance
traffic_vehicle
fire_smoke_hazard
medical_ems
property_theft_burglary
alarm_admin_service
weapons_violence_public_safety
missing_person_child_custody
other_interpretable
unclassifiable_code_context
```

If a row has no official interpretable code and only an internal/non-semantic code, classify it as `unclassifiable_code_context` unless public text gives enough privacy-safe semantic context to assign a controlled class. Missing notes are not negative DV evidence.

## Secondary DV Layer

After first-order class assignment, add secondary labels:

```text
dv_nlp_label = positive | negative | uncertain | not_classifiable
domestic_relation_signal = true | false | null
legal_protection_signal = true | false | null
violence_or_threat_signal = true | false | null
dv_reason_code = controlled reason code
```

Keep `uncertain` distinct from `negative`.

## DeepSeek V4 Flash / OpenRouter Guidance

Cline should use DeepSeek V4 Flash through OpenRouter for workhorse classification.

Use prompt caching efficiently:

- Put the invariant system instructions, taxonomy, schema, and examples in a stable prefix.
- Keep key order and wording stable across batches.
- Use deterministic JSON output.
- Use small to medium batches with hashed record IDs.
- Do not repeat the same input texts merely to increase cache hits. Repeating texts increases token cost and can distort outputs. The stable rubric is the cache-friendly part.

Do not print or save the API key. Read it from `OpenrouterAPI`, `OPENROUTER_API_KEY`, or the project `.env` only.

## Privacy Requirements

Do not expose raw CAD notes in:

```text
processed CSVs
reports
plots
memory files
agent-run logs
prompts saved in the repo
classification audit files
```

It is acceptable for the classifier to read local public text internally when needed, but outputs must store only hashed IDs, controlled labels, confidence scores, reason codes, structured non-sensitive fields, and aggregate counts.

Raw first-order model output should be preserved for manual review only as privacy-safe JSONL: hashed record ID, model label, confidence, reason codes, parse status, model version, prompt version, and timestamp. No raw note text.

## Desired Experiment Folder

Use or extend the existing NLP experiment if that is cleaner:

```text
pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial/
```

If a new event-specific folder is needed, use:

```text
pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/
```

Do not duplicate raw source archives. Reference existing `source_data/` caches.

## Deliverables To Plan For Cline

Ask Cline to implement narrowly scoped tasks:

1. Audit current Orange Sky NLP outputs and identify remaining unclassified or weakly classified eligible records.
2. Add or repair first-order taxonomy support in the builder.
3. Run a small batch smoke test using DeepSeek V4 Flash.
4. Scale up remaining eligible records only after the small batch audit passes.
5. Produce privacy-safe outputs:

```text
data/processed/orange_sky_first_order_labels_hashed_no_text.csv
metadata/orange_sky_first_order_classification_cache_no_text.jsonl
outputs/orange_sky_first_order_class_counts.csv
outputs/orange_sky_first_order_by_window.csv
outputs/orange_sky_first_order_dv_crosswalk.csv
outputs/orange_sky_classification_coverage.csv
outputs/orange_sky_first_order_audit.json
reports/orange_sky_first_order_dataset_memo.md
```

## Audit Requirements

The audit must verify:

- no raw note columns or raw note text in outputs;
- all hashed IDs are stable and unique where expected;
- first-order labels are inside the controlled taxonomy;
- missing/not-classifiable records are not counted as negative DV;
- every model output has parse status, model version, prompt version, and source window;
- classification coverage is reported separately for pre, event, post, and matched comparison windows;
- outputs are aggregate or hashed-row level only;
- Markdown uses dollar-sign math delimiters only;
- language is descriptive and non-causal.

## Validation Commands

Run lightweight validation after planning and after implementation:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py
```

Run the full test suite only after code changes are stable:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv\tests\
```

## Final Antigravity Output

Create an implementation plan and Cline prompts in a new agent-run folder. Do not run a large classification job until the small batch design and audit checks are explicit.
