# Cline Workhorse Task: Orange Sky First-Order NLP Dataset - Authenticity Repair (Stage 1)

## Role

You are Cline, the workhorse implementer. Execute only the narrow task below. Use the existing project structure and avoid broad refactors.

## Task

Set up the authenticity repair framework for the September 2020 Orange Sky classification dataset, implement the new standalone audit script, correct the builder's bugs/windows, and run a smoke test.

## Context Files

- pilot_911_dv/memory/knowledge_graph.md
- pilot_911_dv/memory/milestones/2026-05-27_orange_sky_first_order_classification_milestone.md
- pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/config.json
- pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py

## Required Changes

1. **New Script `pilot_911_dv/src/audit_sf_orange_sky_first_order_authenticity.py`**:
   - Create a script that performs the following authenticity checks without API keys:
     - Count eligible source rows from CAD cache.
     - Count processed output rows.
     - Count cache JSONL rows.
     - Count successful model classifications vs fallbacks.
     - Verify every processed hash maps to either cache success, cache fallback, or explicit merge fallback.
     - Verify no duplicate hashes and no raw note columns/text.
     - Verify date ranges and exclusivity: `source_window` must be mutually exclusive (`event`: Sept 10-15, `pre_30`: Aug 11-Sept 9, `post_30`: Sept 16-Oct 15, and `seasonal_non_event_control`: Aug 1 - Oct 31, excluding event, pre_30, post_30).
     - Verify that `matched_control_6day` is a separate overlapping indicator (NOT a mutually exclusive `source_window`) that has exactly 6 unique dates, and reports do not double-count it as an additional `source_window`.
     - Report aggregate `classification_text_present_rate` (percentage of rows with non-empty text) and `classification_text_length_summary` (mean, median, max length of text sent to classifier).
     - Produce outputs:
       - `outputs/orange_sky_first_order_authenticity_audit.json`
       - `reports/orange_sky_first_order_authenticity_audit.md`

2. **Builder Corrections in `pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py`**:
  - **Fix the Notes Bug**: Add `out["classification_text"] = text` inside the `add_measure_flags` function so that notes are actually passed to the classifier.
  - **Rename Control Window**: Rename `matched_control` to `seasonal_non_event_control` inside `source_window` (which must be mutually exclusive with `event`, `pre_30`, and `post_30`).
  - **Matched Control Indicator**: Add a separate binary column/indicator `matched_control_6day` (0 or 1) matching:
    `["2020-08-10", "2020-08-11", "2020-08-13", "2020-08-14", "2020-08-15", "2020-08-16"]` (deterministic matched control days). This is a separate overlapping indicator, NOT a mutually exclusive `source_window` (meaning it can overlap with `pre_30` dates). Reports must not double-count it as a separate window.
  - **Dry-run Check Option**: Add a `--dry-run-check` option. It must not print raw text or full payload. It should print only:
    ```text
    record_id_hash
    text_present = true/false
    text_length
    text_sha256_12
    payload_has_public_call_text = true/false
    ```
    No note snippets, no full payload.
  - **New Cache Path & Version**: Update prompt version to `first-order-taxonomy-v0.2`, schema version to `orange-sky-first-order-v0.2`, and cache path to `metadata/orange_sky_first_order_classification_cache_no_text_v0_2.jsonl` (never use the invalid `v0.1` cache).
  - **Intermediate Logs**: Log clean stages (`smoke_test_n20`, `validation_n500`, `full_scaleup_n43222`). Stop after `n=20` and `n=500` until audit outputs are reviewed.


3. **Config Updates in `config.json`**:
   - Update vocabulary lists, version strings, cache path, and windows to reflect the new DOW-matched control dates and v0.2 configurations.

4. **Stage 1 Execution**:
   - Run the dry-run check and verify notes are present.
   - Run the smoke test:
     ```bash
     python pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py --sample-size 20 --stage smoke
     ```
   - Run the authenticity audit script on the smoke test outputs to confirm everything is correct.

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
