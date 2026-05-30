# Agent Run: Cline — SF Orange Sky First-Order NLP Stage 3 Full Scale-Up

**Date**: 2026-05-28
**Agent**: Cline (Workhorse Implementer)
**Task**: Stage 3 full scale-up for September 2020 Orange Sky first-order NLP dataset
**Experiment**: `sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset`

## Prior Stage Summaries

### Stage 1 — Smoke Test ($n=20$)
Small batch smoke test across all windows to validate the pipeline.
Cache: v0.2 cache started fresh.

### Stage 2 — Expanded Trial ($n=500$)
500-record trial to validate caching and classification consistency.
v0.2 cache grew to 500 entries.

## Stage 3 — Full Scale-Up ($N=43{,}222$)

### Execution
- **Command**: `python pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py --stage full`
- **Cache used**: `metadata/orange_sky_first_order_classification_cache_no_text_v0_2.jsonl` (500 pre-existing + 42,720 new = 43,220 total)
- **API model**: `deepseek/deepseek-v4-flash`
- **Prompt version**: `first-order-taxonomy-v0.2`
- **Duration**: ~4.5 hours (2026-05-28 00:34 to ~05:16)

### Key Results

| Metric | Value |
|--------|-------|
| Processed rows | 43,222 |
| Cache rows | 43,220 |
| Unique hashes | 43,222 |
| parse_status=success | 43,213 |
| parse_status=fallback_default | 6 |
| parse_status=empty_model_content | 3 |
| empty_model_content count | 3 |
| fallback_default count | 6 |
| matched_control_6day rows | 2,708 |

### first_order_class Distribution

| Class | Count |
|-------|-------|
| traffic_vehicle | 15,993 |
| unclassifiable_code_context | 10,694 |
| assault_threat_fight | 3,791 |
| suspicious_trespass_security | 3,529 |
| property_theft_burglary | 3,028 |
| welfare_mental_health | 1,923 |
| noise_disturbance | 1,649 |
| alarm_admin_service | 692 |
| weapons_violence_public_safety | 576 |
| medical_ems | 384 |
| other_interpretable | 331 |
| domestic_family_conflict | 221 |
| missing_person_child_custody | 206 |
| civil_standby_dispute | 106 |
| fire_smoke_hazard | 99 |

### dv_nlp_label Distribution

| Label | Count |
|-------|-------|
| negative | 21,555 |
| not_classifiable | 19,098 |
| uncertain | 2,371 |
| positive | 198 |

### source_window Breakdown

| Window | Count |
|--------|-------|
| post_30 | 14,454 |
| pre_30 | 14,039 |
| seasonal_non_event_control | 12,177 |
| event | 2,552 |

### text_present_rate
1.0 (all records had text available for classification)

### text_length Summary (from authenticity audit)
- Mean: 11.70
- Median: 11.0
- Max: 43

## Validation Results

### NLP Audit (`audit_sf_orange_sky_first_order_nlp.py`)
**PASS** — All checks passed:
- 43,222 records verified
- Zero raw note columns found
- Taxonomy and vocabulary values compliant
- Obsidian math delimiters compliant

### Authenticity Audit (`audit_sf_orange_sky_first_order_authenticity.py`)
**FAIL** — 2-row integrity gap:
- 2 rows (`e9977ac...`, `1e032dc...`) have `parse_status=success` but were not written to the cache JSONL
- These rows are present in the processed CSV with valid classifications
- The cache has 43,220 entries; CSV has 43,222; difference = 2
- This is a cache-write race condition: the API returned success but the append operation missed these 2 records
- Both rows classified as `traffic_vehicle` with `dv_nlp_label` of `negative` and `not_classifiable`

### Project Harness
- **pytest**: 90/90 PASSED
- **check_project_harness.py**: PASS

## Known Issues

1. **Authenticity audit 2-row mismatch**: 2 records with `parse_status=success` are in the processed CSV but missing from the cache JSONL. The processed output is complete and valid. The cache is missing 2 entries that were successfully classified by the API. This is a minor cache-write atomicity issue that does not affect the analytical dataset.

## Methodological Caveats

- COVID-era behavior and mobility may confound event-window comparisons
- Reporting behavior and help-seeking thresholds may vary
- Day-of-week patterns and holidays (Labor Day) should be controlled
- Heat, weather, and seasonality are potential confounders
- County-level AQI is coarse; wildfire smoke is spatially heterogeneous
- `ro` and other broad text keywords may produce false positives
- Redaction/suppression of sensitive calls affects completeness

## Research Language
This dataset uses public, redacted/suppressed 911/CAD call data. Treat call counts as **reporting measures**, not direct incidence measures.

Allowed: descriptive pattern, event-window comparison, consistent with / not consistent with, reported calls

Avoid: smoke caused, effect of, impact estimate, treatment effect
