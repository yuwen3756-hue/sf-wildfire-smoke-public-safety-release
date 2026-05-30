# Implementation Plan - Orange Sky NLP Authenticity Repair (v0.2)

Audit, repair, and authenticate the September 2020 Orange Sky first-order classification dataset.

## Critical Finding & Cache Invalidation

**Complete Cache Invalidation (v0.1):**
Because the first run of the builder script sent empty note text to the OpenRouter API for all records, the entire existing cache (`orange_sky_first_order_classification_cache_no_text.jsonl`) is contaminated.
- **We will invalidate the entire v0.1 cache** (`prompt_version = first-order-taxonomy-v0.1` / `schema_version = orange-sky-first-order-v0.1`).
- We will create a **new cache file** at:
  `metadata/orange_sky_first_order_classification_cache_no_text_v0_2.jsonl`
- We will use:
  `prompt_version = first-order-taxonomy-v0.2`
  `schema_version = orange-sky-first-order-v0.2`

## User Review Required

- **Staged Gates:** Rerunning the API will proceed in 3 strict stages:
  1. Smoke test: `n=20` records.
  2. Validation batch: `n=500` records.
  3. Full remaining eligible records scale-up.
  Execution will pause for audit checks after each gate (stop after `n=20` and `n=500` until audit outputs are reviewed).
- **Control Window Structure:**
  - `source_window` will take mutually exclusive values: `event` | `pre_30` | `post_30` | `seasonal_non_event_control`
  - A separate binary column `matched_control_6day` (0 or 1) will mark the DOW-matched control days subset. This is an overlapping indicator, NOT a mutually exclusive `source_window` (it can overlap with `pre_30` dates Aug 11, Aug 13-16). Reports must not double-count `matched_control_6day` as an additional `source_window`.
- **Deterministic Matched Dates:** Recorded in the config:
  - Mon: Aug 10, Tue: Aug 11, Thu: Aug 13, Fri: Aug 14, Sat: Aug 15, Sun: Aug 16, 2020.
- **Dry-Run Payload Check:** The builder will include a `--dry-run-check` option. It must print no raw text or full payload. It should print only:
  ```text
  record_id_hash
  text_present = true/false
  text_length
  text_sha256_12
  payload_has_public_call_text = true/false
  ```
  No note snippets, no full payload.
- **Robust Parser Fallback:**
  - If the model response content is `None` or empty, retry the classification request once.
  - If it still fails, catch the error and assign `parse_status = empty_model_content` to prevent unhandled AttributeError / NoneType errors from raising.
- **Matched-Control Dates & Overlap:**
  - `source_window` is mutually exclusive (`event` | `pre_30` | `post_30` | `seasonal_non_event_control`).
  - `matched_control_6day` is a separate overlapping indicator (0 or 1), NOT a mutually exclusive `source_window`.
  - The audit report must distinguish between `source_matched_control_dates` (checked against the full CAD source cache) and `processed_sample_matched_control_dates` (checked against the sampled output).
- **Diagnostic Stratified Sampling for n=500:**
  - To ensure the validation batch is informative, oversample the following critical classes (based on rule-based local first-order classification) and matched control records:
    - `assault_threat_fight`
    - `domestic_family_conflict`
    - `civil_standby_dispute`
    - `welfare_mental_health`
    - `suspicious_trespass_security`
    - `unclassifiable_code_context`
    - `matched_control_6day == 1`
  - Target 125 records per source window, allocating up to 100 slots in each window for high-value/matched-control records, filling the rest with standard records.
- **Quality Gate Check:**
  - `v0.1` cache is never used as valid classification input.
  - `v0.2` cache path is used for all new classifications.
  - dry-run check prints no raw text.
  - `matched_control_6day` is an overlapping indicator, not a mutually exclusive `source_window`.
  - stop after `n=20` and `n=500` until audit outputs are reviewed.



## Open Questions

None.

## Proposed Changes

### Audit & Authenticity

#### [NEW] `pilot_911_dv/src/audit_sf_orange_sky_first_order_authenticity.py`
A script to audit the dataset and cache integrity. It will produce:
- `outputs/orange_sky_first_order_authenticity_audit.json`
- `reports/orange_sky_first_order_authenticity_audit.md`
Required checks:
- Verifying total eligible source records, processed output rows, and new v0.2 cache rows.
- Verifying the count of successful model classifications vs fallback defaults.
- Verifying that every processed hash maps correctly to either cache success, cache fallback, or merge fallback.
- Asserting no duplicate hashes and no raw notes.
- Computing and asserting aggregate `classification_text_present_rate` (must be 100% since text-available only is selected) and `classification_text_length_summary` (mean, median, max notes length).
- Verifying `matched_control_6day` has exactly 6 days DOW matched.

### Build Script changes

#### [MODIFY] `pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py`
- **Fix text bug:** Map `out["classification_text"] = text` to the dataframe in `add_measure_flags`.
- **Target Windows:** Rename the broad control to `seasonal_non_event_control`.
- **Matched Control Indicator:** Add binary indicator `matched_control_6day` matching:
  `["2020-08-10", "2020-08-11", "2020-08-13", "2020-08-14", "2020-08-15", "2020-08-16"]`.
- **Staged execution:** Support `--sample-size 20`, `--sample-size 500`, and `--stage full`.
- **Dry-run check:** Add a `--dry-run-check` option.
- **Cache Path:** Update to `orange_sky_first_order_classification_cache_no_text_v0_2.jsonl`.
- **Versions:** Update to `first-order-taxonomy-v0.2` and `orange-sky-first-order-v0.2`.
- **Intermediate Logs:** Save clean stages (`smoke_test_n20`, `validation_n500`, `full_scaleup_n43222`).

#### [MODIFY] `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/config.json`
Update event windows, matched control dates, prompt version, schema version, and cache path definitions.

## Verification Plan

### Automated Tests
- Run compiler checks:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py
  C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv/src/audit_sf_orange_sky_first_order_authenticity.py
  ```
- Run unit tests:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```
