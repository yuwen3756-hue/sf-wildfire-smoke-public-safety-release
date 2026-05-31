# Confusions and Blockers

## Step 1: Orientation (read-only entry points)

### What appears to be the main report?

The **reviewer landing page** is `report/index.md` (with an HTML copy at `report/index.html`). It links to three sub-reports:

1. `report/01_full_cad_classification_and_workload_report.md` — Full CAD classification, workload, NLP pipeline
2. `report/02_methods_and_reproduction_guide.md` — Econometric design and reproduction pathways
3. `report/03_historical_aqi_panel_and_robustness.md` — 2017–2021 panel regression results and robustness

The landing page is the navigational hub. For a reviewer focused on non-NLP reproduction, **Report 3** (Historical AQI Panel) is the most directly relevant.

### What appears to be the main reproduction notebook?

`notebooks/reviewer_reproduce_and_explore.ipynb`

This is a consolidated notebook covering: panel loading, AQI timelines, coefficient inspection, workload index v3 reconstruction, robustness checks, and sensitivity analyses. It is the sole notebook referenced in the landing page's "Quick Reference" table.

### What command appears to verify the release?

```bash
python src/check_release_outputs.py
```

Run from the release package root (`sf_wildfire_smoke_public_safety_aqi/`). This verifies file integrity, schemas, and SHA-256 hashes.

### What are the reproduction pathways?

**Mode A (Recommended):** Use included processed panel CSV directly:
```bash
python src/run_smoke_aqi_panel_regression.py
jupyter notebook notebooks/reviewer_reproduce_and_explore.ipynb
```

**Mode B (Raw-cache rebuild):** Download raw Socrata CAD JSON and EPA AQI ZIP archives, then:
```bash
python src/build_historical_exposure_bins.py
python src/run_smoke_aqi_panel_regression.py
```

### Are there any stale links or references to missing files?

**Resolved.** File existence check (verified 2026-05-31):

- [x] `report/01_full_cad_classification_and_workload_report.md` — EXISTS
- [x] `report/02_methods_and_reproduction_guide.md` — EXISTS
- [x] `report/03_historical_aqi_panel_and_robustness.md` — EXISTS
- [x] `notebooks/reviewer_reproduce_and_explore.ipynb` — EXISTS
- [x] `src/run_smoke_aqi_panel_regression.py` — EXISTS
- [x] `src/build_historical_exposure_bins.py` — EXISTS (release version)
- [x] `src/download_raw_data.py` — EXISTS (referenced in data/README.md Mode B)
- [x] `data/processed/district_day_exposure_panel.csv` — EXISTS
- [x] `data/processed/orange_sky_first_order_labels_hashed_no_text.csv` — EXISTS
- [x] `data/processed/orange_sky_first_order_labels_v0_3.csv` — EXISTS
- [x] `environment.yml` — EXISTS
- [x] `requirements.txt` — EXISTS
- [x] `outputs/regression_coefficients_primary.csv` — EXISTS
- [x] `outputs/smoke_aqi_robustness_coefficients.csv` — EXISTS
- [x] `outputs/covid_sensitivity_coefficients.csv` — EXISTS
- [x] `metadata/release_manifest.json` — EXISTS

Stale legacy references check:
- [x] `notebooks/reproduce_smoke_aqi_panel.ipynb` — NOT FOUND (good, no stale reference)
- [x] `report/professor_synthesis_report.md` — NOT FOUND (good, no stale reference)
- [x] `report/reproduction_methodology_guide.md` — NOT FOUND (good, no stale reference)

Additional src/ files found beyond README inventory: `check_release_outputs.py`, `download_raw_data.py`, `generate_report_html.py`, `generate_visual_report_assets.py`, `run_covid_sensitivity.py`, plus `classification/` and `smoke_aqi/` subdirs.

### Step 7: Human-Reviewer Usability Notes

**Did you know where to start within 5 minutes?**
Yes. The README.md immediately lists Environment Setup and Running Replications with two clear pathways. `report/index.md` provides a fast navigation map.

**Was it clear which notebook replaced older notebooks?**
Yes. Only one notebook exists (`reviewer_reproduce_and_explore.ipynb`), and the landing page references it exclusively. No legacy notebooks were found.

**Was it clear which scripts are validation-only versus rebuild scripts?**
Partially. `check_release_outputs.py` is clearly validation. `run_smoke_aqi_panel_regression.py` is clearly reproduction. But `build_historical_exposure_bins.py`, `build_reviewer_sample_data.py`, `download_raw_data.py`, `generate_report_html.py`, `generate_visual_report_assets.py`, and `run_covid_sensitivity.py` are not described in the README's `src/` inventory. A reviewer would need to inspect each to understand its role.

**Was it clear that NLP classification is not part of the reproduction trial?**
Not from the package alone. The README's Mode A pathway implicitly skips NLP, but there is no explicit statement like "NLP classification outputs are pre-computed and included; you do not need to rerun them." A non-NLP reviewer must infer this from context.

**Was it clear where the four public-safety datasets enter the analysis?**
Yes. `data/README.md` explains the panel structure, and `data/event_window_extracts/` and `data/official_samples/` provide the raw-layer previews. The report's source data guide is helpful.

**Was it clear why CAD, PD Incidents, RIPA Stops, and Use of Force are parallel panels rather than one merged database?**
Yes. Report 1 Section 2.5 and the landing page explain this. The spatial redaction issue for sensitive calls is a clear justification.

**Was the Workload Index v3 derivation understandable?**
Partially. The notebook Section 7 reconstructs it, but the expected output file `workload_v3_fullcad_v03_by_window.csv` is not in the release package outputs directory, making it impossible to verify the published workload values without re-running that notebook section.

**Were any links stale?**
No. All referenced files exist. No legacy file references found.

**Were any commands nonportable?**
The README uses `source venv/bin/activate` (Unix) but correctly notes the Windows alternative. The `cd` + `&&` pattern in PowerShell requires `cmd /c` wrapping on Windows, which is not documented.

### Initial observations / potential confusions

1. **Two reproducibility modes** — The README describes Mode A (processed-panel) and Mode B (raw-cache rebuild). The data/README.md also describes the same two modes but mentions `src/download_raw_data.py` — this script is *not* listed in the main README.md's `src/` inventory. Need to verify whether this file exists.

2. **Environment setup unclear** — The README mentions `environment.yml` and `requirements.txt` for environment setup, but these are at the release package level. Need to verify they exist.

3. **src/ directory** — The README lists only three files: `build_historical_exposure_bins.py`, `run_smoke_aqi_panel_regression.py`, `build_reviewer_sample_data.py`. But the workspace also has `check_release_outputs.py` and `classification/` subdir. Need to confirm the full inventory.

4. **Workload Index v3** — The landing page references `outputs/workload_v3_fullcad_v03_by_window.csv` for the Workload Index. This is not listed in the "Key Output Files" table in the landing page but is referenced in the Quick Reference table. Potential gap.

5. **No explicit "this is the reproduction path for non-NLP" instruction** — A reviewer who wants to skip NLP would need to infer from the data/README.md that Mode A with `run_smoke_aqi_panel_regression.py` is the right path. This could be stated more explicitly.