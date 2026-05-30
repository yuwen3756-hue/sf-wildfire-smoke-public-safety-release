# 2026-05-29 v0.3 Hybrid Classification Pipeline Milestone

- **Date:** 2026-05-29
- **Stage:** v0.3 Hybrid Classification Pipeline Implementation
- **Key Outputs:**
  - Implemented [build_sf_orange_sky_first_order_nlp_v3.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_first_order_nlp_v3.py) to execute the new versioned pipeline.
  - Implemented unit tests in [test_sf_orange_sky_first_order_nlp_v3.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/tests/test_sf_orange_sky_first_order_nlp_v3.py) verifying fallback, redaction, and DV signal integrity logic.
  - Output processed labels saved to `experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/data/processed/orange_sky_first_order_labels_v0_3.csv`.
- **Interpretation:**
  - **Hybrid Classification**: The production output was built in API-saving reuse mode: reviewed v0.2 text labels are reused for text-available records, and deterministic joins to [Police_Call_Types_20260529.csv](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/source_data/socrata/Code_Dictionary/Police_Call_Types_20260529.csv) provide fallback operational classes for unclassifiable or redacted/missing narrative calls.
  - **Full v0.3 Coverage**: The processed v0.3 file contains 155,341 eligible target-window CAD records: 43,222 text-available records from the v0.2 classification layer and 112,119 missing-text records handled through dictionary fallback.
  - **DV Signal Constraints**: The CAD dictionary mapping updates the operational `first_order_class` layer but does **not** generate positive/negative DV labels. The `dv_nlp_label` remains `not_classifiable` for all dictionary-fallback calls.
  - **Redacted Calls**: Records with missing/NaN narrative text are included in eligibility (so they flow through the fallback pipeline), mapped to fallback classes, and flagged as `possibly_sensitive_suppressed` with reason code `insufficient_text` in metadata.
- **Verification:**
  - 26/26 unit tests PASS.
  - Full pytest suite (125/125 tests) passes cleanly.
  - Privacy and geocoding controls verified: output columns exclude raw dispatch text notes, narrative text, and direct coordinates.
- **Next Action:** Treat `orange_sky_first_order_labels_v0_3.csv` as the current operational-classification source of record for Orange Sky diagnostics, while retaining v0.2 for text-conditioned NLP-only comparisons.
