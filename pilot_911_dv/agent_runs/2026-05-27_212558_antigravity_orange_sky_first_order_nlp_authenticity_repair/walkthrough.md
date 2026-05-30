# Walkthrough - September 2020 Orange Sky First-Order NLP Dataset Authenticity Repair (Stage 2)

This walkthrough documents the logic repairs and the successful execution of Stage 1 ($n=20$ smoke test) and Stage 2 ($n=500$ validation batch) for the Orange Sky first-order classification dataset.

## Changes Made

### 1. Robust Parser Fallback & Retry (`build_sf_orange_sky_first_order_nlp.py`)
- Inside `classify_with_openrouter`, added a loop to retry the OpenRouter API request exactly once if the response message `content` is `None` or empty.
- If the second attempt still yields `None` or empty content, the code raises a specific `ValueError("empty_model_content: ...")`.
- Modified `_classify_worker` to catch this ValueError and assign `parse_status = "empty_model_content"`, preventing any unhandled `AttributeError` on `NoneType` and logging it gracefully.

### 2. Diagnostic Stratified Sampling (`build_sf_orange_sky_first_order_nlp.py`)
- Implemented a stratified diagnostic sampling strategy for both the validation stage ($n=500$) and smoke stage ($n=20$).
- The total records quota is split equally across the 4 mutually exclusive source windows (125 records per window for validation, 5 per window for smoke).
- Within each window quota, up to 80% is allocated to high-value categories
  (e.g., `domestic_family_conflict`, `assault_threat_fight`, etc., based on local rule-based pre-classification)
  and DOW-matched control records (`matched_control_6day == 1`).
- The remaining slots are filled with standard records from that window. This ensures that the dataset stress-tests the DV-relevant layer on complex call classes.


### 3. Matched-Control Audit Wording (`audit_sf_orange_sky_first_order_authenticity.py`)
- Repaired the authenticity audit report to clearly distinguish between:
  - `source_matched_control_dates`: Checked against the full 2020 Socrata CAD source data (which has exactly 6 unique dates).
  - `processed_sample_matched_control_dates`: Checked against the sampled processed output (which can vary depending on sample size).
- The output report now clearly documents both lists and counts, removing the misleading wording from the previous run.

---

## Verification Results

### 1. Stage 1: Smoke Test Validation ($n=20$)
- **Row Counts**: $20$ processed output rows, $20$ cache JSONL rows.
- **Classification Status**: $20$ successes, $0$ fallbacks (zero error rate).
- **Matched Control Indicator**:
  - Source CAD matched control dates: 6 unique dates (['2020-08-10', '2020-08-11', '2020-08-13', '2020-08-14', '2020-08-15', '2020-08-16'])
  - Processed output matched control dates: 2 unique dates (['2020-08-11', '2020-08-13'])
- **Classifier Text Richness**:
  - Present Rate: $100.00\%$
  - Length stats: Mean $11.25$ chars, Median $9.0$ chars, Max $37$ chars.

### 2. Stage 2: Validation Batch Validation ($n=500$)
- **Row Counts**: $500$ processed output rows, $500$ cache JSONL rows.
- **Classification Status**: $500$ successes, $0$ fallbacks (zero error rate).
- **Matched Control Indicator**:
  - Source CAD matched control dates: 6 unique dates (['2020-08-10', '2020-08-11', '2020-08-13', '2020-08-14', '2020-08-15', '2020-08-16'])
  - Processed output matched control dates: 6 unique dates (['2020-08-10', '2020-08-11', '2020-08-13', '2020-08-14', '2020-08-15', '2020-08-16'])
- **Classifier Text Richness**:
  - Present Rate: $100.00\%$
  - Length stats: Mean $12.35$ chars, Median $11.0$ chars, Max $41$ chars.
- **First-Order Operational Class Distribution ($n=500$)**:
  - `unclassifiable_code_context`: $161$
  - `traffic_vehicle`: $85$
  - `assault_threat_fight`: $78$
  - `suspicious_trespass_security`: $73$
  - `welfare_mental_health`: $43$
  - `property_theft_burglary`: $19$
  - `alarm_admin_service`: $15$
  - `other_interpretable`: $6$
  - `domestic_family_conflict`: $5$
  - `noise_disturbance`: $5$
  - `weapons_violence_public_safety`: $2$
  - `medical_ems`: $2$
  - `civil_standby_dispute`: $2$
  - `missing_person_child_custody`: $2$
  - `fire_smoke_hazard`: $2$
- **DV NLP Label Distribution ($n=500$)**:
  - `not_classifiable`: $234$
  - `negative`: $217$
  - `uncertain`: $46$
  - `positive`: $3$ (wildfire smoky period verified call note text matches)

### 3. Tests and Harness Checks
- `pytest` on `pilot_911_dv/tests/`: **ALL 90 TESTS PASSED**.
- `check_project_harness.py`: **PASS**.
- Markdown math delimiter validation: **PASS** (strictly standard dollar-sign delimiters).
