# Validation Results

## Audit Results

### 1. Authenticity Audit (`audit_sf_orange_sky_first_order_authenticity.py`)
- **Status**: PASSED
- Verified 43,222 processed records match exactly 43,222 cache JSONL entries.
- Uniqueness checks passed with 0 duplicate hashes.
- Exclusivity check for `source_window` verified correct.
- `matched_control_6day` correctly verified with exactly 6 unique dates.
- Privacy checks successfully verified no raw text or long string fields in processed output.

### 2. NLP Audit (`audit_sf_orange_sky_first_order_nlp.py`)
- **Status**: PASSED
- verified taxonomy vocabulary constraints.
- Math delimiters verified as Obsidian-compliant ($...$ and $$...$$).

## Test Results
- **pytest**: 90/90 passed successfully.
- **check_project_harness.py**: PASSED.
