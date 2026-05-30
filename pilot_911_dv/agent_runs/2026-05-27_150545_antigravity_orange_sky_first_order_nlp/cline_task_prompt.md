# Cline Workhorse Task: September 2020 Orange Sky First-Order NLP Dataset

## Role

You are Cline, the workhorse implementer. Execute only the narrow task below. Use the existing project structure and avoid broad refactors.

## Task

Create the September 2020 Orange Sky first-order classification dataset and associated outputs by implementing a new builder script `pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py` and a standalone audit script `pilot_911_dv/src/audit_sf_orange_sky_first_order_nlp.py`.

## Context Files

- [knowledge_graph.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/memory/knowledge_graph.md)
- [2026-05-27_orange_sky_first_order_classification_milestone.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/memory/milestones/2026-05-27_orange_sky_first_order_classification_milestone.md)
- [build_sf_nlp_marginal_value_trial.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py) (Use as reference for sampling, API calling, and caching logic)

## Exact Target Windows & Eligibility

Sample and classify text-available CAD records from the following exact windows:
1. **Event Window (6 days)**: September 10, 2020 to September 15, 2020 (inclusive).
2. **Pre-Event Window (30 days)**: August 11, 2020 to September 9, 2020 (inclusive).
3. **Post-Event Window (30 days)**: September 16, 2020 to October 15, 2020 (inclusive).
4. **Matched Control Window**: August 1 to October 31, 2020, excluding September 10 to October 15, matched to the 6-day event DOW composition where feasible.
5. **Eligibility**: All text-available CAD records (`text_available == 1`) within the above event and comparison windows.
6. **Classifications Reuse**: Classifications must be freshly queried for the new taxonomy (the old cache does not contain first-order classes), but your script should cache its new first-order classifications to allow idempotent run execution without duplicate API bills.

## Required Changes

1. **New Script `pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py`**:
   - Create a clean script or duplicate/adapt the core logic of `build_sf_nlp_marginal_value_trial.py` to target the target windows.
   - Implement the **15-class controlled first-order operational taxonomy**:
     - `domestic_family_conflict`
     - `assault_threat_fight`
     - `welfare_mental_health`
     - `civil_standby_dispute`
     - `suspicious_trespass_security`
     - `noise_disturbance`
     - `traffic_vehicle`
     - `fire_smoke_hazard`
     - `medical_ems`
     - `property_theft_burglary`
     - `alarm_admin_service`
     - `weapons_violence_public_safety`
     - `missing_person_child_custody`
     - `other_interpretable`
     - `unclassifiable_code_context`
     - *Rule*: Assign `unclassifiable_code_context` for rows with non-semantic internal codes and no public notes.
   - Implement the **Secondary DV Layer** in the classifier payload & response parsing:
     - `dv_nlp_label` = positive | negative | uncertain | not_classifiable
     - `domestic_relation_signal` = true | false | null
     - `legal_protection_signal` = true | false | null
     - `violence_or_threat_signal` = true | false | null
     - `dv_reason_code` = controlled reason code (e.g. `structured_domestic`,
       `intimate_partner`, `family_conflict`, `protective_order`, `custody`,
       `negated_dv`, `ambiguous`, `insufficient_text`, `non_domestic`, etc.)
   - Optimize OpenRouter system instructions and batch payloads for prompt caching (stable invariant rubric). Keep `uncertain` distinct from `negative`.

2. **Required Output Schema**:
   All classified output files (both the csv and the cache jsonl) must contain the following provenance columns for review and reproducibility:
   - `record_id_hash` (stable, salted SHA-256 hash of the CAD number)
   - `source_window` (`event` | `pre_30` | `post_30` | `matched_control`)
   - `call_date` (YYYY-MM-DD format)
   - `call_type_original_desc` (original structured call type description)
   - `call_type_final_desc` (final structured call type description)
   - `control_call_class` (rule-mapped call class, e.g. `assault_threat_fight`)
   - `text_available` (0 or 1)
   - `first_order_class` (assigned operational class from the 15-class controlled taxonomy)
   - `dv_nlp_label` (positive | negative | uncertain | not_classifiable)
   - `domestic_relation_signal` (boolean or null)
   - `legal_protection_signal` (boolean or null)
   - `violence_or_threat_signal` (boolean or null)
   - `classification_reason_code` (reason code)
   - `parse_status` (success | fallback_default | parse_error)
   - `retry_count` (integer number of retries)
   - `model_version` (API model identifier used)
   - `prompt_version` (Prompt schema version)
   - `classified_at_utc` (Classification timestamp)

3. **New Standalone Audit Script `pilot_911_dv/src/audit_sf_orange_sky_first_order_nlp.py`**:
   - Write a reusable audit script that asserts:
     - Zero raw notes exported in final outputs.
     - All hashed IDs match the cache and are stable.
     - All provenance columns are present and filled.
     - All `first_order_class` labels are within the 15-class controlled taxonomy.
     - Secondary DV labels match expected allowed values.
     - Markdown uses dollar-sign math delimiters only.
     - The script should print a clear check report and exit with `0` on success or non-zero on failure.

4. **Multi-Stage Execution**:
   - **Stage 1 (Small-Batch Smoke Test)**: Run a small test batch (sample size 20) with DeepSeek V4 Flash through OpenRouter.
   - **Stage 2 (Audit)**: Run your standalone audit script on the small-batch outputs to verify correctness before proceeding.
   - **Stage 3 (Scale-up)**: Scale up to classify all remaining eligible event-envelope records.

5. **Privacy-Safe Progress Monitoring**:
   - Write `metadata/classification_progress.json` after the small batch and after each scale-up checkpoint.
   - Write `outputs/intermediate_first_order_class_counts_by_stage.csv` after each checkpoint with aggregate counts only.
   - Write `outputs/intermediate_classification_coverage_by_stage.csv` after each checkpoint with coverage by source window.
   - Include stage name, completed record count, remaining record count, counts by `source_window`, counts by `first_order_class`, counts by `dv_nlp_label`, counts by `parse_status`, retry summary, and last update time.
   - Do not include raw note text, addresses, API keys, prompts containing row text, or model responses containing row text in monitoring files.

6. **Required Deliverables**:
All outputs must be written under the experiment directory `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/`:
   - `data/processed/orange_sky_first_order_labels_hashed_no_text.csv`
   - `metadata/orange_sky_first_order_classification_cache_no_text.jsonl`
   - `metadata/classification_progress.json`
   - `outputs/orange_sky_first_order_class_counts.csv`
   - `outputs/orange_sky_first_order_by_window.csv`
   - `outputs/orange_sky_first_order_dv_crosswalk.csv`
   - `outputs/orange_sky_classification_coverage.csv`
   - `outputs/intermediate_first_order_class_counts_by_stage.csv`
   - `outputs/intermediate_classification_coverage_by_stage.csv`
   - `outputs/orange_sky_first_order_audit.json`
   - `reports/orange_sky_first_order_dataset_memo.md`

## Constraints

- Do not expose full raw call-note text or exact addresses in any saved files, outputs, reports, logs, or prompt copies.
- Do not duplicate reusable raw data outside `pilot_911_dv/source_data/`.
- Use descriptive language: reported calls, observed counts, consistent with. Avoid unsupported causal phrases such as smoke caused, treatment effect, or DV incidence.
- Use dollar-sign math delimiters in Markdown (`$$ ... $$` and `$...$`).
- Do not edit memory files.

## Validation

Run:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
```

If a test fails, stop and report.
