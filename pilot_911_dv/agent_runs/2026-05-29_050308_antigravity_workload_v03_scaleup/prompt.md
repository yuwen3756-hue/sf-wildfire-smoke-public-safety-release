### CACHE_VERSION: v1.0.0 ###

# Task Definition: Scale Up Workload & Micro-Dynamics to v0.3 Dataset

## 1. Static Context & Objectives
You are Cline, the workhorse implementer for `pilot_911_dv`.
Your objective is to scale up the micro-dynamics and Workload Index v3 pipeline to leverage the full v0.3 hybrid labels (155,341 rows) instead of the text-only v0.2 subset (43,222 rows).

You must keep these changes strictly isolated to prevent version axis confusion. Ensure that the original `v0.2` micro-dynamics and workload outputs remain untouched and fully reproducible.

---

## 2. Technical Specifications & Requirements

### A. File Naming & Paths
* **Scripts**:
  * Copy [build_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py) to [build_sf_orange_sky_micro_dynamics_fullcad_v03.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics_fullcad_v03.py).
  * Copy [build_workload_v3.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/build_workload_v3.py) to [build_workload_v3_fullcad_v03.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/build_workload_v3_fullcad_v03.py).
  * Copy [audit_sf_orange_sky_micro_dynamics.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py) to [audit_sf_orange_sky_micro_dynamics_fullcad_v03.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics_fullcad_v03.py).
* **Outputs**:
  * Save the generated panel to `experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/data/processed/micro_record_panel_hashed_no_text_v03_fullcad.csv`.
  * Ensure all output CSVs, reports, and plots append `_v03_fullcad` or `_fullcad_v03` (e.g. `workload_v3_fullcad_v03_district_hour_panel.csv`, `professor_workload_index_v3_fullcad_v03_report.md`, `professor_workload_index_v3_fullcad_v03_report.html`, etc.).

### B. Micro-Dynamics Scale-up
* Point labels source (`LABEL_CSV`) to [orange_sky_first_order_labels_v0_3.csv](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/data/processed/orange_sky_first_order_labels_v0_3.csv).
* Remove the redundant keyword-reallocation code blocks in the micro-dynamics builder, since the v0.3 dataset already incorporates the official dictionary fallbacks.
* Explicitly distinguish between:
  * 43,222 text-available records inherited from v0.2 labels
  * 112,119 missing-text records classified only by CAD Call Types dictionary fallback
* Framed language must treat the 112,119 fallback rows as "structured CAD-code operational mappings," **never** as "recovered narrative content."
* Keep DV NLP labels separate: do **not** assign new positive or negative DV labels based on code fallback.

### C. Delta Report Implementation
Create the delta report at [v02_vs_v03_fullcad_delta_report.md](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/v02_vs_v03_fullcad_delta_report.md) comparing:
* Denominators (43,222 vs. 155,341)
* First-order class distributions and event/pre/post window totals
* Workload index direction and magnitude
* Whether the prior null composite workload finding changes
* Diagnosis of whether differences are denominator-driven rather than NLP-driven.

### D. Audit Script Scale-up
* Assert row counts of **155,341** (instead of 43,222) for the full-CAD panels and summaries.
* Validate all output files, plots, privacy exclusions, and Obsidian-safe math delimiters.

### E. DeepSeek KV Cache Optimization Rules
For any OpenRouter LLM calls (if needed in tests or scripts):
* System prompt must be placed at the **very beginning** of the prompt payload.
* Variable inputs/diffs must be grouped at the **very end** of the prompt payload.
* Pin DeepSeek as the official provider: `"provider": {"order": ["DeepSeek"], "allow_fallbacks": false}`.

---

## 3. Verification & Validation Checklist

Execute the following verification workflow:
1. Run:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/build_sf_orange_sky_micro_dynamics_fullcad_v03.py
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/build_workload_v3_fullcad_v03.py
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics_fullcad_v03.py
   ```
2. Run project checks and tests:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
   C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
   ```
3. Verify no raw call notes, coordinates, intersection names, or API credentials are leaked.
4. Verify Obsidian delimiter compliance: touched markdown files must use only dollar-sign math delimiters (`$...$`).
