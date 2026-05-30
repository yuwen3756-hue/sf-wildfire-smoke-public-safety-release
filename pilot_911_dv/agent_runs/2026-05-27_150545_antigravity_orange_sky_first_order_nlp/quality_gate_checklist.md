# Quality Gate Checklist

Before handoff to Antigravity and Codex, the following items must be verified:

## 1. Privacy Checks
- [ ] No raw text columns (e.g. `call_type_original_notes`, `call_type_final_notes`) exist in any output CSVs or JSONLs.
- [ ] No raw note snippets, address details, or sensitive keywords are stored in logs, cache files, reports, or memo files.
- [ ] Record IDs are correctly anonymized via the SHA-256 hash using the stable project salt.

## 2. Taxonomy & Schema Alignment
- [ ] All first-order operational labels mapped in the output files belong strictly to the 15-class controlled taxonomy.
- [ ] All secondary DV label outputs (`dv_nlp_label`) belong strictly to `["positive", "negative", "uncertain", "not_classifiable"]`.
- [ ] All provenance columns (`record_id_hash`, `source_window`, `call_date`, `text_available`, `model_version`, `prompt_version`, `parse_status`, `retry_count`) are present and complete in every classified record.

## 3. Window Coverage
- [ ] Classification coverage is computed and reported separately across:
  - Event Window (Sept 10 - Sept 15, 2020)
  - Pre-Event Window (Aug 11 - Sept 9, 2020)
  - Post-Event Window (Sept 16 - Oct 15, 2020)
  - Matched Control Windows (derived from Aug 1 - Oct 31, 2020, excluding Sept 10 - Oct 15, matched to event DOW)
- [ ] No text-available records in the target windows are left unclassified or missing.

## 4. Stage Monitoring
- [ ] `metadata/classification_progress.json` is updated after the small batch and each scale-up checkpoint.
- [ ] `outputs/intermediate_first_order_class_counts_by_stage.csv` reports aggregate first-order class counts by stage.
- [ ] `outputs/intermediate_classification_coverage_by_stage.csv` reports aggregate coverage by source window and stage.
- [ ] Monitoring files contain no raw note text, addresses, API keys, or prompts containing row text.

## 5. Methodological & Verification Harness
- [ ] The audit script `pilot_911_dv/src/audit_sf_orange_sky_first_order_nlp.py` compiles, runs, and reports `PASS`.
- [ ] `check_project_harness.py` passes cleanly.
- [ ] Unit tests (`pytest pilot_911_dv/tests/`) pass without errors.
- [ ] No backslash math delimiters exist in the markdown reports (dollar-sign delimiters only).
