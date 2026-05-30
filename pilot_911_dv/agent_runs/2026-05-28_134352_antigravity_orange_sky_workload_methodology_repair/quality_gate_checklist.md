# Quality Gate Checklist: Workload Index Methodology Repair

- [ ] **Methodology Gates**
  - [ ] Workload index z-scores are calculated at the daily or hourly normalized unit level first, NOT raw window totals.
  - [ ] Window summaries represent the average of daily or hourly standardized indexes.
  - [ ] Derivation section exists in the report showing definitions, direction, normalization units, and formulas.

- [ ] **Aesthetic & Layout Gates**
  - [ ] DV/non-DV classification charts are removed from the report's main body and placed strictly in the appendix/secondary overlay.
  - [ ] The dashboard order prioritizes PM2.5/smoke timing, total calls, call composition, discretion shares, timing delays, and text observability before DV.
  - [ ] Premium styling,Outfit or Inter Google Fonts typography, responsive panels, and clean CSS styling are maintained.

- [ ] **Integrity & Language Gates**
  - [ ] Row counts reconcile to exactly $43,222$.
  - [ ] The report explicitly addresses whether total calls rose, whether composition changed, and parses consistency with the Beland police-workload mechanism honestly.
  - [ ] Math delimiters use Obsidian-compatible `$...$` and `$$...$$` syntax.

- [ ] **Validation Gates**
  - [ ] `audit_sf_orange_sky_micro_dynamics.py` passes cleanly.
  - [ ] `check_project_harness.py` passes.
  - [ ] `pytest` runs successfully (99 passed).
  - [ ] Manifest `run_manifest.json` correctly maps all new files.
