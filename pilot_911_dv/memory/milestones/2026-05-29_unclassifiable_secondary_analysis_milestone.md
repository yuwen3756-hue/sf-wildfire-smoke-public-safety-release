# 2026-05-29 Unclassifiable Secondary Analysis Milestone

- **Date:** 2026-05-29
- **Stage:** Dictionary-Backed CAD & RIPA Secondary Analysis
- **Key Outputs:**
  - Implemented [run_unclassifiable_secondary_analysis.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/run_unclassifiable_secondary_analysis.py).
  - Saved outputs `orange_sky_secondary_dictionary_layer.csv` and `ripa_offense_severity.csv` under `outputs/secondary_analysis/`.
  - Generated [unclassifiable_secondary_report.md](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/reports/unclassifiable_secondary_report.md).
- **Interpretation:**
  - **CAD Unclassifiable Dictionary Match**: Deterministic join matched 100.0% of the operational unclassifiable records (`first_order_class == "unclassifiable_code_context"`) to fallback first-order classes (26.74% `other_interpretable`, 25.86% `traffic_vehicle`, 15.17% `assault_threat_fight`, etc.). Match rate for Target B (`dv_nlp_label == "not_classifiable"`) is also 100.0%.
  - **Sensitive Calls Omission**: Confirmed that all 10,832 sensitive CAD calls in 2020 have no public text notes (`NaN`), which is why the text-conditioned NLP pipeline cannot classify them from public narrative text. The dictionary explains structured CAD code meaning where public text is sparse; it does not recover suppressed sensitive-call content.
  - **v0.3 Hybrid Recommendation**: The high CAD dictionary match rate strongly supports upgrading to a hybrid LLM + official-code fallback classifier (`v0.3`) for text-sparse operational records.
  - **RIPA stops severity**: Parallel CJIS stops matched to SDCS Excel Offense Table (173 code overlap), showing stop severity counts across windows (event, pre_30, post_30) without modifying CAD NLP classifier directly. RIPA exports are deduplicated, hashed, and date-level only.
- **Remaining Risks:** Some RIPA stops or codes remain unmatched (`nan`).
- **Next Action:** Discuss hybrid classifier promotion with Codex and prepare package for external review.
