### CACHE_VERSION: v1.0.0 ###

# Task Definition: Implement v0.3 Hybrid Classification Pipeline

## 1. Static Context & Objectives
You are Cline, the workhorse implementer for `pilot_911_dv`.
Your objective is to implement the **v0.3 Hybrid Classification Pipeline** for the September 2020 Orange Sky event window. This represents a versioned upgrade from the current `v0.2` pipeline.

The key design principle is to build a hybrid classifier that combines LLM classification of narrative text
with deterministic dictionary-backed lookups for missing, redacted, or LLM-unclassifiable records,
updating the operational class layer without overclaiming domestic violence signals.

---

## 2. Technical Specifications & Requirements

### A. Code Versioning & Output Paths
* **New Script**: Create [build_sf_orange_sky_first_order_nlp_v3.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_first_order_nlp_v3.py) by copying the structure of [build_sf_orange_sky_first_order_nlp.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py) (the `v0.2` builder).
* **Output Path**: Save the final processed dataset to `experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/data/processed/orange_sky_first_order_labels_v0_3.csv`.

### B. Hybrid Classification Logic
1. **Primary LLM Stage**: Run LLM classification (using `deepseek/deepseek-v4-flash` via OpenRouter) for records that have public narrative text.
2. **Fallback Dictionary Match**:
   - For records where the LLM returns `first_order_class == "unclassifiable_code_context"`, or when narrative text is missing/NaN (redacted), perform a fallback join to the CAD Call Types dictionary: [Police_Call_Types_20260529.csv](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/source_data/socrata/Code_Dictionary/Police_Call_Types_20260529.csv).
   - Match the record's `call_type_original` code (falling back to `call_type_final` if unmatched) to retrieve the official dictionary description.
   - Pass the description through `map_fallback_class(desc)` to update the `first_order_class`.
3. **DV Signal Constraints**:
   - The dictionary fallback must **only** update the operational first-order class layer.
   - Do **NOT** assign positive or negative DV evidence based on dictionary fallback; if a record fails LLM text-classification, keep its `dv_nlp_label` as `not_classifiable`.
4. **Handling Redactions**:
   - For redacted calls (where text is missing/NaN), set `first_order_class` using the fallback CAD dictionary match, and set the reason metadata to record `possibly_sensitive_suppressed` (with reason code `"insufficient_text"`).

### C. DeepSeek KV Cache Optimization Rules
When configuring requests to the LLM within `build_sf_orange_sky_first_order_nlp_v3.py`:
* Place the system instructions and formatting rules at the **very beginning** of the payload prompt.
* Group variable parts (the specific CAD record IDs and notes) at the **very end** of the payload prompt.
* Add `"provider": {"order": ["DeepSeek"], "allow_fallbacks": false}` to the OpenRouter request options to pin the provider.

---

## 3. Verification & Validation Checklist

1. **Verify Output Paths**: Confirm that the script writes output to `orange_sky_first_order_labels_v0_3.csv`.
2. **Unit Tests**: Create a test file `pilot_911_dv/tests/test_sf_orange_sky_first_order_nlp_v3.py` to verify:
   - Operational unclassifiable calls correctly fall back to dictionary classes.
   - Redacted (`NaN` text) calls are mapped to fallback classes and flagged in the metadata.
   - `dv_nlp_label` remains `not_classifiable` for fallback records.
3. **Harness Checks**: Run `python pilot_911_dv/src/check_project_harness.py` and `pytest pilot_911_dv/tests/` to ensure all tests pass.
4. **Privacy Audit**: Ensure no raw text notes, geocoding variables, or public `doj_record_id` columns are written to the processed CSV file.

---

## 4. Inputs & Variables
* Existing builder script: [build_sf_orange_sky_first_order_nlp.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py)
* Secondary analysis script: [run_unclassifiable_secondary_analysis.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/run_unclassifiable_secondary_analysis.py)
* CAD Dictionary: [Police_Call_Types_20260529.csv](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/source_data/socrata/Code_Dictionary/Police_Call_Types_20260529.csv)
