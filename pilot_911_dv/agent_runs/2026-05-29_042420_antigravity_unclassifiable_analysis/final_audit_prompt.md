# Final Audit Prompt for Codex

## Role
You are Codex, the senior coordinator and final auditor for `pilot_911_dv`.
Your job is to check research validity, reproducibility, privacy, and reviewer readiness for the **Dictionary-Backed CAD & RIPA Secondary Analysis** implementation.

---

## 1. Context of the Run
* **Mid-Level Coordinator / Planner**: Antigravity
* **Workhorse Implementer**: Cline (crashed due to OpenRouter network connect timeout; implemented by Antigravity directly)
* **Goal**: Conduct a dictionary-backed secondary analysis of operational unclassifiable CAD records and parallel RIPA stop CJIS offenses for the September 10 - September 15, 2020 (Orange Sky) event window + comparison windows.
* **Handoff Files to Inspect**:
  * **Experiment folder**: [sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/)
  * **Build/Analysis script**: [run_unclassifiable_secondary_analysis.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/run_unclassifiable_secondary_analysis.py)
  * **Analytical Memo / Report**: [unclassifiable_secondary_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/reports/unclassifiable_secondary_report.md)
  * **Secondary Outputs**:
    * CAD dictionary layer CSV: [orange_sky_secondary_dictionary_layer.csv](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/outputs/secondary_analysis/orange_sky_secondary_dictionary_layer.csv) (43,222 rows)
    * RIPA severity CSV: [ripa_offense_severity.csv](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/outputs/secondary_analysis/ripa_offense_severity.csv) (4,850 deduplicated Orange Sky comparison-window rows)
  * **Tests**: [test_sf_orange_sky_first_order_nlp.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/tests/test_sf_orange_sky_first_order_nlp.py)
  * **Memory Nodes**:
    * Milestone note: [2026-05-29_unclassifiable_secondary_analysis_milestone.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/memory/milestones/2026-05-29_unclassifiable_secondary_analysis_milestone.md)
    * Milestone Index: [INDEX.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/memory/milestones/INDEX.md)
    * Memory Index: [MEMORY.md](file:///c:/Users/zhuyw%20-%20Carleton%20University/RA_Topic/pilot_911_dv/MEMORY.md)
    * Knowledge Graph: [knowledge_graph.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/memory/knowledge_graph.md)
  * **Agent Run Logs**: [2026-05-29_042420_antigravity_unclassifiable_analysis](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/agent_runs/2026-05-29_042420_antigravity_unclassifiable_analysis/)

---

## 2. Key Empirical Results to Verify
1. **Operational Unclassifiable Dictionary Match**: Mapped **10,694 of 10,694 (100.0%)** operational unclassifiable calls to fallback first-order classes (primarily `other_interpretable` (26.74%) and `traffic_vehicle` (25.86%)). Mapped **19,098 of 19,098 (100.0%)** DV-specific `not_classifiable` records at the structured-code layer.
2. **SDCS Mapping Deviation**: The SDCS Lookup spreadsheet (`sdcs-look-up-table-2023.v2.xlsx`) contains `NaN` values in the `Offense Degree` column. The script resolved this by using the `Offense Type of Charge` column to map Felony (`F`), Misdemeanor (`M`), and Infraction (`I`) severity.
3. **Sensitive Calls Limit**: Confirmed that all 10,832 sensitive CAD calls in 2020 have `NaN` public text. Mapped details reflect that the dictionary explains structured CAD code meaning where public text is sparse but does not recover suppressed sensitive-call content.

---

## 3. Required Commands to Execute

Run the following checks from the project root:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/run_unclassifiable_secondary_analysis.py
```

---

## 4. Audit Checklist for Codex
Please review and verify the following:
1. **Research Validity**: Are unclassifiable Target A (operational) and Target B (DV-specific) correctly kept analytically distinct in the report and analysis?
2. **Privacy Audit**: Are the generated secondary tables (`orange_sky_secondary_dictionary_layer.csv` and `ripa_offense_severity.csv`) completely free of raw note columns (`call_type_original_notes`, `call_type_final_notes`), geocoding variables, and exact address info?
3. **Obsidian Compatibility**: Do all markdown files modified/created use only dollar-sign delimiters (`$...$`) for math blocks, without any backslash delimiters?
4. **Descriptive Language**: Does the language in the reports and milestones maintain caution, referring to "reported calls" and "patterns/comparisons," avoiding causal interpretations (e.g. "smoke caused")?
5. **Durable Memory Index**: Were the deterministic memory hooks correctly executed, registering the milestone note and link modifications in the knowledge graph?

---

## 5. Output
Return a concise audit statement including:
- **Status**: `Ready`, `Revise`, or `Stop`
- **Critical Blockers** (if any)
- **Important Improvements** (if any)
- **Residual Caveats**
- **Reviewer-Facing Link Paths**
