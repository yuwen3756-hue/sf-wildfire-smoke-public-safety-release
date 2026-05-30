# Coordination Plan - Report-System Integration Task (Revision 2)

This plan details the report-system integration for the `sf_wildfire_smoke_public_safety_aqi` release package. The goal is to make the newly generated v0.3 synthesis the "spine" of the package, re-naming and re-organizing the legacy reports and overhauling the Jupyter notebook to act as a clean reproduction pipeline and EDA dashboard.

## Folder Architecture

The final report folder structure will be:
```text
report/
|-- index.md (Short navigation page for reviewers)
|-- 01_full_cad_classification_and_workload_report.md (Polished v0.3 classification & workload report)
|-- 02_methods_and_reproduction_guide.md (Econometrics, math, and spec guide)
|-- 03_historical_aqi_panel_and_robustness.md (Legacy visual report, updated with v0.3 results)
`-- index.html (Rendered HTML compiled from index.md)
```

## Migration Schema

| Legacy File Path | Recommended Role | New File Path |
|:---|:---|:---|
| `report/professor_synthesis_report.md` | Main v0.3 narrative | `report/01_full_cad_classification_and_workload_report.md` |
| `report/reproduction_methodology_guide.md` | Methods and math specification | `report/02_methods_and_reproduction_guide.md` |
| `report/index.md` (legacy long visual report) | Visual results and panel robustness | `report/03_historical_aqi_panel_and_robustness.md` |
| `report/index.md` (new) | Reviewer landing & index navigation | `report/index.md` |
| `report/index.html` | Rendered HTML landing page | `report/index.html` (Compiled from the new `index.md`) |
| `notebooks/reproduce_smoke_aqi_panel.ipynb` | Guided reproducing pipeline & EDA tool | `notebooks/reproduce_smoke_aqi_panel.ipynb` (Overhauled) |

---

## Execution Checkpoints

### Checkpoint 1: Report Migration & Landing Page & Manifest
- **Copy Legacy Reports**:
  - Copy `report/professor_synthesis_report.md` to `report/01_full_cad_classification_and_workload_report.md`.
  - **Safety guard**: Before overwriting `report/professor_synthesis_report.md` with a stub, verify that `report/01_full_cad_classification_and_workload_report.md` exists, is non-empty, and contains the full original report content. If the copy fails, stop.
  - Overwrite `report/professor_synthesis_report.md` with a compatibility stub pointing to the new `01` report.
  - Copy `report/reproduction_methodology_guide.md` to `report/02_methods_and_reproduction_guide.md`.
  - Copy `report/index.md` (legacy visual report) to `report/03_historical_aqi_panel_and_robustness.md`.
- **Reviewer Landing Page**:
  - Overwrite `report/index.md` with a short, clean navigation page for reviewers linking to all sub-reports.
- **Manifest Updates**:
  - Create `metadata/report_inventory.json` mapping old files to new files.
  - Update `metadata/release_manifest.json` and `src/check_release_outputs.py` to register the new report files in `REQUIRED_FILES`.
- **Validation Checkpoint**:
  - Validate that harness checks and unit tests pass before touching the notebook.

### Checkpoint 2: Notebook Overhaul
- Rewrite `notebooks/reproduce_smoke_aqi_panel.ipynb` to serve as a clean reproduction pipeline and visual EDA dashboard:
  1. **Setup and Package Paths**: Load `district_day_exposure_panel.csv`, regressions, robustness coefficients, and manifest.
  2. **Quick Data Inventory**: Print observations, events, districts, dates, AQI bin distributions, and missing AQI shares.
  3. **Core Visual EDA**: Code cells displaying AQI timelines by event, exposure bin call volumes, and event-level summary charts.
  4. **Main Regression Results**: Load coefficient CSVs, display the primary CAD result table, plot total-call coefficients, and show Model C weather-control outcomes.
  5. **Robustness Checks**: Displays side-by-side comparisons of 2-bin vs 3-bin, date vs area clustering, COVID sensitivity, and weather controls.
  6. **Interpretation Guardrails**: Markdown cells outlining the descriptive (non-causal) framework, CAD redaction limits, and AQI coarseness.
  7. **Cross-Links**: Direct links to the report markdown files.
- **Notebook Validation**:
  - If Jupyter is available, execute the notebook with nbconvert as a validation check. Do not keep the executed output. If `reproduce_smoke_aqi_panel.executed.ipynb` is written anywhere, delete it after validation:
    `Get-ChildItem -Recurse -Filter reproduce_smoke_aqi_panel.executed.ipynb | Remove-Item -Force`
  - If Jupyter is unavailable, run a Python JSON structure check plus a smoke test of the notebook's core data-loading logic.

### Checkpoint 3: Cross-Linking, HTML Compilation, and Validation
- **Cross-Linking**:
  - Add the cross-reference table to the new `report/index.md` mapping questions to report sections and notebook sections.
  - Add notebook cross-links only to key result sections in the reports, not every section.
- **HTML Compilation**:
  - Compile the new landing page `report/index.html` from `report/index.md` by running `src/generate_report_html.py`.
- **Validation**:
  - Run the full verification suite.
