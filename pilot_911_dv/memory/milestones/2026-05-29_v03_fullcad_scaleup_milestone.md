# 2026-05-29 v0.3 Full CAD Scale-Up Milestone

- **Date:** 2026-05-29
- **Stage:** v0.3 Full CAD Scale-Up Implementation
- **Key Outputs:**
  - Scaled up the micro-dynamics builder in [build_sf_orange_sky_micro_dynamics_fullcad_v03.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/build_sf_orange_sky_micro_dynamics_fullcad_v03.py) to generate the full panel ($N = 155,341$ rows).
  - Scaled up the Workload Index v3 composite in [build_workload_v3_fullcad_v03.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/build_workload_v3_fullcad_v03.py) and outputted v3 workload index panels (`workload_v3_fullcad_v03_...`).
  - Drafted and executed the final audit checklist in [audit_sf_orange_sky_micro_dynamics_fullcad_v03.py](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics_fullcad_v03.py) (all audits pass).
  - Added a comparative delta report [v02_vs_v03_fullcad_delta_report.md](file:///c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/v02_vs_v03_fullcad_delta_report.md) contrasting denominator-driven selection bias.
- **Interpretation:**
  - **Denominator Expansion**: The study window expands from 43,222 text-available records to 155,341 total records, incorporating 112,119 missing-text records classified using deterministic structured CAD-code fallback dictionary joins.
  - **Correction of Selection Bias**: Including the missing-text CAD records dramatically shifts call medians (e.g., event dispatch times drop from 21.3 to 3.8 minutes) and corrects geographic reporting skews (event geographic subindex drops from +0.320 SD to a neutral -0.027 SD). The v0.2 text-only subset was heavily biased toward long-duration, complex, and spatially clustered calls.
  - **Stability of Null Finding**: The prior null composite workload finding is reinforced. The event-window composite workload index is +0.059 SD in v0.3 (down from +0.108 SD in v0.2) and remains lower than the post-30 window (+0.094 SD), showing no robust composite workload surge.
  - **DV Signal Constraints**: Fallback CAD joins update the operational classification layer but do not generate DV labels. The overall `not_classifiable` DV rate rises mechanically from 44.7% to 85.7% due to the non-text records.
- **Verification:**
  - `check_project_harness.py`: PASS.
  - Full pytest suite (125/125 tests): PASS.
- **Next Action:** Treat `_v03_fullcad` and `_fullcad_v03` files as the descriptive empirical benchmark for Orange Sky.
