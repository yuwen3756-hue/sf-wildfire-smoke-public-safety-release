# San Francisco Wildfire-Smoke Public-Safety AQI Panel Analysis

This repository is a self-contained research release package containing the processed panel data, regression code, documentation, and reports to reproduce the analysis of how wildfire smoke events (and the associated Air Quality Index / AQI) relate to public safety outcomes and call-taker production dynamics in San Francisco.

## Package Structure
- `data/processed/`: Primary supervisor district-day aggregate panel data, and row-level classification labels (hashed, no raw text).
- `data/metadata/`: Source catalog and query records (DataSF Socrata IDs, landing URLs, SoQL queries, privacy rules).
- `data/official_samples/`: Privacy-safe 100-row CSV previews for CAD, incidents, RIPA stops, and use-of-force datasets.
- `data/event_window_extracts/`: Complete September 2020 Orange Sky event-window CSVs (2020-08-11 to 2020-10-15) for all four public-safety data layers, with column-level redactions applied. The CAD extract (112,845 rows, ~45 MB) is optional due to its size.
- `notebooks/`: Interactive reproduction notebook to load the panel, visualize AQI timelines, inspect coefficients, and review robustness checks.
- `src/`: Reusable Python code for release checks, raw-cache downloads, panel construction, regressions, report generation, plotting helpers, privacy-safe sample extraction, and classification-library inspection.
- `report/`: Three sub-reports (Full CAD Report, Methods Guide, Historical Panel) plus a reviewer landing page (`index.md`), a source data guide (`source_data_guide.md`), and an HTML rendering of the landing page.
- `outputs/`: Primary and robustness regression coefficient CSV files, model summaries, and manifests.
- `plots/`: Diagnostic dot-and-whisker coefficient plots for all models.
- `metadata/`: Release manifest with verification hashes, privacy audit (`safe_sample_privacy_audit.json`), and execution metadata.

## Slicing with Git Subtree
To extract this release package into its own standalone Git repository (e.g., to host it publicly on GitHub or share with reviewers):

1. **Splitting the Subtree**: Run the following command from the root of the main repository to split the release package folder into a new branch:
   ```bash
   git subtree split --prefix=pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi -b standalone-release
   ```
2. **Pushing to a Standalone Repo**: Push the newly created branch to a separate remote repository:
   ```bash
   git push git@github.com:username/sf-wildfire-smoke-aqi-public-safety.git standalone-release:main
   ```

---

## Getting Started

### 1. Environment Setup

To run the replication package, set up a Python virtual environment:

**Using Conda:**
```bash
conda env create -f environment.yml
conda activate sf_smoke_aqi_public_safety
```

**Using Pip:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Running Replications

This package supports two reproducibility pathways:

#### A. Processed-Panel Reproduction (Recommended)
You can directly reproduce the regression results and coefficient plots using the included pre-built dataset:
```bash
python src/run_smoke_aqi_panel_regression.py
```
This runs the primary three-bin model, the two-bin robustness check, weather-robustness models (if local NOAA data is cached), generates the regression output tables in `outputs/`, and updates the coefficient plots in `plots/`.

NLP classification outputs are pre-computed and included in `data/processed/`. No LLM API calls, API keys, first-order NLP reruns, DV-label regeneration, or LLM-cache rebuilding are needed for the recommended reproduction path.

To interactively explore results, start Jupyter:
```bash
jupyter notebook notebooks/reviewer_reproduce_and_explore.ipynb
```

#### B. Raw-Cache Rebuild
If you have access to the raw Socrata CAD JSON files and daily EPA county-level AQI zip archives (as described in `data/README.md`), you can recompile the panel dataset from scratch:
```bash
python src/build_historical_exposure_bins.py
```
This will rebuild `data/processed/district_day_exposure_panel.csv`. After rebuilding, run `src/run_smoke_aqi_panel_regression.py` to regenerate all tables and plots.

### 3. Auditing the Release Package
To verify file integrity and check schemas and SHA-256 hashes of all generated files:
```bash
python src/check_release_outputs.py
```
This verifies that all expected regression coefficients, plots, and manifests are present and match their recorded specifications.

On Windows PowerShell, run commands one line at a time after `cd` into the package directory. If using `cmd.exe` chaining, use `cmd /c "cd /d <package-path> && python src/check_release_outputs.py"`.

## Source Script Inventory

| Script | Role |
|---|---|
| `src/check_release_outputs.py` | Validates required/optional files and privacy-sensitive column rules. |
| `src/download_raw_data.py` | Optional raw-cache downloader for EPA AQI, DataSF CAD segments, and NOAA weather. |
| `src/build_historical_exposure_bins.py` | Rebuilds the district-day exposure panel from cached raw sources. |
| `src/run_smoke_aqi_panel_regression.py` | Reproduces primary and robustness regression outputs and plots. |
| `src/build_reviewer_sample_data.py` | Builds privacy-safe reviewer sample and event-window extracts from cached raw sources. |
| `src/generate_report_html.py` | Regenerates `report/index.html` from `report/index.md`. |
| `src/generate_visual_report_assets.py` | Regenerates selected visual report assets. |
| `src/run_covid_sensitivity.py` | Reproduces COVID-period sensitivity outputs. |
| `src/classification/*.py` | Classification taxonomy, deterministic dictionary, cache, and validation helpers for inspecting pre-computed label logic. These are not needed for LLM reruns in Mode A. |
| `src/smoke_aqi/*.py` | Shared panel-building, source-registry, plotting, privacy, and regression utilities. |
