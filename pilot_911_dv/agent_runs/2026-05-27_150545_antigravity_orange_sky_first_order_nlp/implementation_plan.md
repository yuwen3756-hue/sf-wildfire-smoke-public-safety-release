# Implementation Plan - September 2020 Orange Sky First-Order NLP Classification

Coordinate the scale-up of the September 2020 Orange Sky event NLP classification. Shift from a DV-first model to a dataset-building model that classifies CAD records into a 15-class controlled operational taxonomy, with a secondary DV layer.

## User Review Required

- Shifting the pipeline to a two-step classification model:
  Step 1 assigns a first-order operational class (e.g. `domestic_family_conflict`, `assault_threat_fight`, etc.).
  Step 2 layers secondary DV indicators (`dv_nlp_label`, `domestic_relation_signal`, etc.).
- We will implement this in a new dedicated script `build_sf_orange_sky_first_order_nlp.py` and a standalone audit script `audit_sf_orange_sky_first_order_nlp.py`.
- Strict privacy controls are maintained: raw notes are read in memory only; all saved files use hashed record IDs and contain no raw notes or sensitive texts.

## Target Windows & Eligibility

Exact dates and definitions for classification and reporting windows:
1. **Event Window (6 days)**: September 10, 2020 to September 15, 2020 (inclusive).
2. **Pre-Event Window (30 days)**: August 11, 2020 to September 9, 2020 (inclusive).
3. **Post-Event Window (30 days)**: September 16, 2020 to October 15, 2020 (inclusive).
4. **Matched Control Window**: August 1 to October 31, 2020, excluding September 10 to October 15, matched to the 6-day event DOW composition where feasible.
5. **Eligibility**: All text-available CAD records (`text_available == 1`) within the above event and comparison windows.
6. **Classifications Reuse**: Classification data must be freshly queried for the new taxonomy (the old cache does not contain first-order classes), but Cline's script should cache its new first-order classifications to allow idempotent run execution without duplicate API bills.

## Output Schema & Provenance Columns

Output files `orange_sky_first_order_labels_hashed_no_text.csv` and `orange_sky_first_order_classification_cache_no_text.jsonl` must contain the following columns:
- `record_id_hash`: Salted SHA-256 hash of the CAD number.
- `source_window`: `event` | `pre_30` | `post_30` | `matched_control`
- `call_date`: Call date in `YYYY-MM-DD` format.
- `call_type_original_desc`: Original call type description.
- `call_type_final_desc`: Final call type description.
- `control_call_class`: Rule-mapped call class (e.g. `assault_threat_fight`).
- `text_available`: An integer flag (0 or 1).
- `first_order_class`: Assigned operational class from the 15-class controlled taxonomy.
- `dv_nlp_label`: `positive` | `negative` | `uncertain` | `not_classifiable`
- `domestic_relation_signal`: boolean or null.
- `legal_protection_signal`: boolean or null.
- `violence_or_threat_signal`: boolean or null.
- `classification_reason_code`: Reason code.
- `parse_status`: `success` | `fallback_default` | `parse_error`
- `retry_count`: Integer retry count.
- `model_version`: API model identifier used.
- `prompt_version`: Prompt schema version.
- `classified_at_utc`: Classification timestamp.

## Proposed Changes

### Build & Audit Pipeline

#### [NEW] `pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py`
A script to handle sampling, OpenRouter API interactions, cache management, dataset building, and report generation for the September 2020 event envelope.

#### [NEW] `pilot_911_dv/src/audit_sf_orange_sky_first_order_nlp.py`
A standalone script that asserts:
- Zero raw notes exported.
- Valid taxonomy fields.
- Complete provenance columns.
- Correct coverage statistics.
- Valid Markdown math delimiters.

### Classification Monitoring

The builder should write privacy-safe stage monitoring files so progress can be inspected before the full run finishes:

- `metadata/classification_progress.json`: cumulative counts by stage, source window, first-order class, DV label, parse status, retry count, estimated remaining records, and last update time.
- `outputs/intermediate_first_order_class_counts_by_stage.csv`: aggregate class counts after the small batch and after each scale-up checkpoint.
- `outputs/intermediate_classification_coverage_by_stage.csv`: aggregate coverage by source window after each checkpoint.

Monitoring files must not contain raw note text, addresses, API keys, or prompts containing row text. They should be updated after the small batch and after each checkpoint chunk during scale-up.

## Verification Plan

### Automated Tests
- Run audit script:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_orange_sky_first_order_nlp.py
  ```
- Run tests:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```

### Manual Verification
- Coordinate with Cline to perform:
  1. A small-batch smoke test (n=20) to audit prompt and classification outputs.
  2. Scale up remaining eligible records only after confirming the small-batch audit passes.
  3. Inspect monitoring outputs after each checkpoint before continuing if parse errors, retry counts, or class distributions look abnormal.
