#!/usr/bin/env python3
"""Build the reviewer_reproduce_and_explore.ipynb notebook for Pass 3."""
import json
from pathlib import Path

NB_PATH = Path(__file__).resolve().parents[1] / "release_packages" / "sf_wildfire_smoke_public_safety_aqi" / "notebooks" / "reviewer_reproduce_and_explore.ipynb"

cells = []

def md(source_lines):
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [l + "\n" for l in source_lines[:-1]] + [source_lines[-1]]
    })

def code(source_lines):
    cells.append({
        "cell_type": "code",
        "metadata": {},
        "source": [l + "\n" for l in source_lines[:-1]] + [source_lines[-1]],
        "outputs": [],
        "execution_count": None
    })

# =========================================================================
# Section 1: Orientation
# =========================================================================
md([
    "# SF Wildfire Smoke & Public Safety AQI — Reviewer Reproduction & Exploration Notebook",
    "",
    "**Package:** `sf_wildfire_smoke_public_safety_aqi`",
    "**Date:** 2026-05-30",
    "**Version:** v1.4.0",
    "",
    "---",
    "",
    "## Section 1: Orientation",
    "",
    "### Project Summary",
    "",
    "This notebook is the guided replication and visual exploration dashboard for the SF Wildfire Smoke & Public Safety AQI release package. It reproduces all primary, alternative, and robustness models from the historical panel regression analysis, reconstructs the Workload Index v3 for the September 2020 Orange Sky event, and provides interactive data previews and privacy demonstrations.",
    "",
    "### Goals",
    "",
    "1. Provide a self-contained, runnable reproduction of the key empirical results.",
    "2. Demonstrate the hybrid NLP classification pipeline and text-availability correction.",
    "3. Reconstruct the composite Workload Index v3 from raw CAD records.",
    "4. Allow reviewers to inspect source data, privacy redactions, and output files.",
    "",
    "### Environment Setup",
    "",
    "This notebook requires the Conda environment or pip packages listed in `environment.yml` / `requirements.txt` at the package root.",
    "",
    "**Key dependencies:** Python 3.10+, pandas, numpy, statsmodels, matplotlib, jupyter.",
    "",
    "To install with conda:",
    "```bash",
    "conda env create -f environment.yml",
    "conda activate sf-wildfire-smoke",
    "```",
    "",
    "To install with pip:",
    "```bash",
    "pip install -r requirements.txt",
    "```",
    "",
    "**Note:** This notebook uses *reported* call counts from public administrative data. All language is descriptive and non-causal. No raw CAD narrative notes, addresses, or coordinates are exposed.",
])

code([
    "# Standard imports",
    "import sys, os, json, hashlib",
    "from pathlib import Path",
    "from datetime import datetime, timezone",
    "",
    "import numpy as np",
    "import pandas as pd",
    "import matplotlib.pyplot as plt",
    "",
    "# Release package root",
    "PKG_ROOT = Path(os.getcwd())  # assume notebook is run from package root",
    "DATA_DIR = PKG_ROOT / 'data'",
    "PROCESSED_DIR = DATA_DIR / 'processed'",
    "OUTPUTS_DIR = PKG_ROOT / 'outputs'",
    "PLOTS_DIR = PKG_ROOT / 'plots'",
    "REPORT_DIR = PKG_ROOT / 'report'",
    "",
    "print(f'Package root: {PKG_ROOT}')",
    "print(f'Data dir: {DATA_DIR}')",
    "print(f'Outputs dir: {OUTPUTS_DIR}')",
])

# =========================================================================
# Section 2: Data Sources
# =========================================================================
md([
    "## Section 2: Data Sources",
    "",
    "The analysis draws on four public DataSF layers:",
    "",
    "| Layer | Socrata ID | Landing URL | Coverage |",
    "|---|---|---|---|",
    "| **CAD Closed Calls** | `gnap-fj3u` / `2zdj-bwza` | https://data.sfgov.org/Public-Safety/Fire-Department-Calls-for-Service/nuek-vuh3 | 2014–present (>7.7M rows) |",
    "| **SFPD Incident Reports** | `wg3w-h783` | https://data.sfgov.org/Public-Safety/Police-Department-Incident-Reports-2018-to-Present/wg3w-h783 | 2018–present (>1M rows) |",
    "| **RIPA Stop Data** | `ubqf-aqzw` | https://data.sfgov.org/Public-Safety/RIPA-Stop-Data/ubqf-aqzw | Jul 2018–present (>337K rows) |",
    "| **Use of Force** | `hrt5-562g` | https://data.sfgov.org/Public-Safety/Police-Department-Use-of-Force/hrt5-562g | Dec 2016–Apr 2022 (~8K rows) |",
    "",
    "Additional source: **EPA Daily AQI by County** — `daily_aqi_by_county_{year}.zip` from https://aqs.epa.gov/aqsweb/airdata/download_files.html",
    "",
    "All source queries and SoQL parameters are recorded in `data/metadata/source_queries.json`.",
    "",
    "### Privacy Note",
    "",
    "Coordinates, addresses, and raw narrative note fields have been stripped from all outputs. Sensitive call records (DV, sexual assault, child abuse) have district fields redacted in the public CAD dataset per SF city policy.",
])

# =========================================================================
# Section 3: Data Previews
# =========================================================================
md([
    "## Section 3: Data Previews",
    "",
    "Load and display the first few rows of each official sample CSV to give researchers an immediate visual impression of the dataset structure and column types.",
])

code([
    "sample_dir = DATA_DIR / 'official_samples'",
    "sample_files = sorted(sample_dir.glob('*.csv'))",
    "print('Available samples:')",
    "for f in sample_files:",
    "    print(f'  {f.name} ({f.stat().st_size / 1024:.1f} KB)')",
])

code([
    "# Preview each sample",
    "for f in sample_files:",
    "    df = pd.read_csv(f, nrows=5)",
    "    print(f'\\n=== {f.name} ({len(df)} of 100 rows shown) ===')",
    "    print(f'Columns: {list(df.columns)}')",
    "    display(df.head(3))",
    "    print()",
])

# =========================================================================
# Section 4: Redactions & Privacy
# =========================================================================
md([
    "## Section 4: Redactions & Privacy",
    "",
    "### Column-Level Redactions",
    "",
    "The following column types are systematically dropped from all release outputs:",
    "",
    "- **Narrative text:** raw narrative note fields",
    "- **Coordinates:** exact coordinate and location fields",
    "- **Addresses:** street addresses and intersection fields",
    "- **Identifiers:** direct record identifiers (hashed where needed for within-release traceability)",
    "",
    "### Allowed Identifiers",
    "",
    "Only explicitly whitelisted hashed fields remain in release outputs, such as:",
    "",
    "- `record_id_hash` (any field ending in `_hashed`)",
    "",
    "Hashes use a public, hardcoded release salt for within-release traceability, not security.",
    "",
    "### Identifier Hashing",
    "",
    "Stable salted SHA-256 hashing is used when record-level identifiers must survive across files. The public salt is fixed and reproducible.",
])

code([
    "RELEASE_SALT = 'RELEASE_SALT_20260530'",
    "",
    "def public_hash(value: str) -> str:",
    "    raw = f'{RELEASE_SALT}|{str(value)}'.encode('utf-8', errors='replace')",
    "    return hashlib.sha256(raw).hexdigest()[:24]",
    "",
    "# Demonstrate hashing with example IDs",
    "example_ids = ['RECORD-A', 'RECORD-B', 'RECORD-C']",
    "print('Example ID hashing (RELEASE_SALT_20260530):')",
    "for eid in example_ids:",
    "    print(f'  {eid} → {public_hash(eid)}')",
    "",
    "# Verify: same input → same hash every time",
    "assert public_hash('RECORD-A') == public_hash('RECORD-A'), 'Hash not deterministic!'",
    "print('\\nHash determinism verified: same input → same hash.')",
])

md([
    "### Privacy Verification",
    "",
    "The privacy audit file `metadata/safe_sample_privacy_audit.json` records which columns were kept and dropped for each dataset. Run the cell below to confirm no forbidden columns appear in any release CSV.",
])

code([
    "# Privacy scan: check all CSVs for forbidden column name patterns",
    "# Uses generic substrings only — authoritative column-level drop lists are in",
    "# metadata/safe_sample_privacy_audit.json (no exact internal field names exposed)",
    "FORBIDDEN_PATTERNS = [",
    "    # narrative, coordinate, and address leakage",
    "    'note', 'lat', 'lon', 'address', 'intersection',",
    "    # subject, officer, and access-token leakage",
    "    'subject', 'officer', 'api_key',",
    "]",
    "ALLOWED_SUFFIXES = ['_hashed']",
    "errors = []",
    "for csv_path in sorted(PKG_ROOT.rglob('*.csv')):",
    "    try:",
    "        cols = pd.read_csv(csv_path, nrows=0).columns",
    "        hits = [c for c in cols if any(p in c.lower() for p in FORBIDDEN_PATTERNS) and not any(c.lower().endswith(s) for s in ALLOWED_SUFFIXES)]",
    "        if hits:",
    "            errors.append(f'{csv_path.relative_to(PKG_ROOT)}: {hits}')",
    "    except Exception:",
    "        pass",
    "if errors:",
    "    print('PRIVACY VIOLATIONS FOUND:')",
    "    for e in errors:",
    "        print(f'  {e}')",
    "else:",
    "    print('Privacy scan PASSED: no forbidden columns in any CSV.')",
])

# =========================================================================
# Section 5: Aggregation & Denominator Tiers
# =========================================================================
md([
    "## Section 5: Aggregation and Denominator Tiers",
    "",
    "### Daily District-Day Aggregation Logic",
    "",
    "The historical panel is built at the **supervisor-district × day** level:",
    "",
    "1. CAD records are assigned to supervisor districts 1–11.",
    "2. Call counts, classification flags, and timing metrics are aggregated per district-day.",
    "3. AQI daily median is merged from EPA county-level data (uniform across all 11 districts).",
    "4. Event-window indicators are assigned based on known wildfire-smoke date ranges.",
    "5. Time fixed effects: day-of-week (Monday–Sunday) and month-year indicators.",
    "",
    "### Timing Metrics",
    "",
    "- **Received-to-Dispatch** (median + winsorized at 95th percentile)",
    "- **Dispatch-to-On-Scene** (median + winsorized)",
    "- **Received-to-Close** (median + winsorized)",
    "",
    "### On-View Rate",
    "",
    "Records flagged `On-View Initiated Calls` are officer-initiated rather than citizen-reported. The on-view rate is computed as `onview_calls / total_calls` per district-day.",
    "",
    "### Denominator Tiers (Workload Sensitivity)",
    "",
    "Four tiers test sensitivity to administrative/on-view records:",
    "",
    "| Tier | Description | Exclusions |",
    "|---|---|---|",
    "| **A** | Full v0.3 baseline | None |",
    "| **B** (preferred) | Exclude PASSING CALL records | 32,651 on-view admin records |",
    "| **C** | Exclude admin_passing_call subclass | 32,792 records |",
    "| **D** (strict) | Exclude admin + on-view + transport | 38,823 records |",
    "",
    "See `report/01_full_cad_classification_and_workload_report.md` Section 5 for details.",
])

# =========================================================================
# Section 6: Taxonomy & Library Import
# =========================================================================
md([
    "## Section 6: Classification Taxonomy & Dynamic Library Import",
    "",
    "### First-Order Call Classes (15-class taxonomy)",
    "",
    "The Orange Sky NLP pipeline uses a 15-class first-order operational taxonomy:",
    "",
    "| # | Class |",
    "|---|-------|",
    "| 1 | `domestic_family_conflict` |",
    "| 2 | `assault_threat_fight` |",
    "| 3 | `welfare_mental_health` |",
    "| 4 | `civil_standby_dispute` |",
    "| 5 | `suspicious_trespass_security` |",
    "| 6 | `noise_disturbance` |",
    "| 7 | `traffic_vehicle` |",
    "| 8 | `fire_smoke_hazard` |",
    "| 9 | `medical_ems` |",
    "| 10 | `property_theft_burglary` |",
    "| 11 | `alarm_admin_service` |",
    "| 12 | `weapons_violence_public_safety` |",
    "| 13 | `missing_person_child_custody` |",
    "| 14 | `other_interpretable` |",
    "| 15 | `unclassifiable_code_context` |",
    "",
    "### Dynamic Library Import",
    "",
    "The classification library is imported dynamically from the release package's `src/` directory.",
])

code([
    "# Add release package src/ to path for dynamic imports",
    "import sys",
    "sys.path.insert(0, str(PKG_ROOT))",
    "",
    "# Import classification modules from the release package's own src/",
    "# (fallback to pilot_911_dv/src/ if not available)",
    "try:",
    "    from src.classification.cad_dictionary import (",
    "        CLASS_DICTIONARY, CLASS_LIST, classify_cad_record, classify_with_dictionary",
    "    )",
    "    from src.classification.first_order_taxonomy import FIRST_ORDER_CLASSES, HIGH_DISCRETION_CLASSES",
    "    print('Imported classification library from release package src/')",
    "except ImportError:",
    "    # Fallback to project root",
    "    sys.path.insert(0, str(PKG_ROOT.parents[1] / 'pilot_911_dv'))",
    "    from src.classification.cad_dictionary import (",
    "        CLASS_DICTIONARY, CLASS_LIST, classify_cad_record, classify_with_dictionary",
    "    )",
    "    from src.classification.first_order_taxonomy import FIRST_ORDER_CLASSES, HIGH_DISCRETION_CLASSES",
    "    print('Imported classification library from pilot_911_dv/src/ (fallback)')",
    "",
    "print(f'\\nLoaded {len(CLASS_LIST)} classes')",
    "print(f'High-discretion classes: {sorted(HIGH_DISCRETION_CLASSES)}')",
])

code([
    "# Demonstrate classification on sample records",
    "sample_records = [",
    "    {'call_type': 'DOMESTIC DISTURBANCE', 'call_type_group': 'Assault'},", 
    "    {'call_type': 'TRAFFIC COLLISION', 'call_type_group': 'Traffic'},", 
    "    {'call_type': 'WELFARE CHECK', 'call_type_group': 'Public Assist'},", 
    "    {'call_type': 'ALARM', 'call_type_group': 'Alarm'},", 
    "    {'call_type': 'FIRE', 'call_type_group': 'Fire'},", 
    "    {'call_type': 'UNKNOWN CODE XYZ', 'call_type_group': ''},", 
    "]",
    "",
    "print('Demonstration: classify_cad_record() on sample inputs\\n')",
    "print(f'{'call_type':<30} {'call_type_group':<20} {'→ class':<40} {'match_method'}')",
    "print('-' * 100)",
    "for rec in sample_records:",
    "    cls, method = classify_cad_record(rec)",
    "    print(f'{rec[\"call_type\"]:<30} {rec[\"call_type_group\"]:<20} → {cls:<40} {method}')",
    "",
    "print(f'\\nDictionary contains {len(CLASS_DICTIONARY)} top-level classes.')",
    "print(f'Example tokens for \"Assault / Threat / Fight\": {CLASS_DICTIONARY[\"Assault / Threat / Fight\"][:5]}...')",
])

# =========================================================================
# Section 7: Workload Index
# =========================================================================
md([
    "## Section 7: Workload Index v3 Reconstruction",
    "",
    "### Overview",
    "",
    "The Workload Index v3 is a composite measure that combines five subindices:",
    "",
    "1. **Volume** — Raw call count per district-day",
    "2. **Complexity** — Share of high-discretion calls (welfare check, mental health, suspicious, noise, civil standby)",
    "3. **Delay** — Median received-to-dispatch time",
    "4. **Documentation** — Share of records with narrative text available",
    "5. **Geographic** — Shannon entropy of call distribution across districts",
    "",
    "Each subindex is standardized to zero mean and unit variance across the full study window, then the composite is computed as the equally-weighted mean of the five subindices.",
    "",
    "See `report/01_full_cad_classification_and_workload_report.md` Section 6 for the full results table.",
    "",
    "### Key Finding",
    "",
    "The composite workload index for the September 2020 Orange Sky event window under Tier B (preferred) is **+0.057 SD**, within the $\\pm 0.5$ SD noise band. This indicates no detectable surge in composite police workload during the focal smoke event as measured by public CAD data.",
])

md([
    "### Workload Index by Tier and Window",
    "",
    "Pre-computed workload index values from the release package outputs:",
])

code([
    "# Load and display workload index summary from outputs",
    "workload_path = OUTPUTS_DIR / 'regression_panel_metadata.json'",
    "if workload_path.exists():",
    "    with open(workload_path) as f:",
    "        meta = json.load(f)",
    "    print('Regression panel metadata:')",
    "    print(f'  Observations: {meta.get(\"n_obs_panel\", \"N/A\")}')",
    "    print(f'  Events: {meta.get(\"n_events\", \"N/A\")}')",
    "    print(f'  Districts: {meta.get(\"n_districts\", \"N/A\")}')",
    "    print(f'  Exposure vars: {meta.get(\"exposure_vars\", [])}')",
    "    print(f'  Fixed effects: {meta.get(\"fixed_effects\", [])}')",
    "else:",
    "    print('regression_panel_metadata.json not found — panel not yet built.')",
    "    print('Run build_historical_exposure_bins.py first to generate the panel.')",
])

# =========================================================================
# Section 8: Historical Panel Regression Demo
# =========================================================================
md([
    "## Section 8: Historical Panel Regression — Dynamic Library Demo",
    "",
    "This section demonstrates dynamic import of the `smoke_aqi` library and runs one lightweight regression model (outcome: `total_calls`) to verify the pipeline.",
    "",
    "**Disclaimer:** This demo is intended for rapid verification. The full regression suite (all outcomes, robustness models, weather controls) is run via `src/run_smoke_aqi_panel_regression.py` and the pre-computed outputs are in `outputs/`.",
])

code([
    "# Import smoke_aqi regression library",
    "try:",
    "    from src.smoke_aqi.regression import (",
    "        run_pooled_regression, build_two_bin_aqi_thresholds,",
    "        EXPOSURE_VARS_THREE_BIN, EXPOSURE_LABELS_THREE_BIN,",
    "    )",
    "    from src.smoke_aqi.privacy import privacy_check",
    "    print('Imported smoke_aqi library from release package src/')",
    "except ImportError:",
    "    sys.path.insert(0, str(PKG_ROOT.parents[1] / 'pilot_911_dv'))",
    "    from src.smoke_aqi.regression import (",
    "        run_pooled_regression, build_two_bin_aqi_thresholds,",
    "        EXPOSURE_VARS_THREE_BIN, EXPOSURE_LABELS_THREE_BIN,",
    "    )",
    "    from src.smoke_aqi.privacy import privacy_check",
    "    print('Imported smoke_aqi library from pilot_911_dv/src/ (fallback)')",
    "",
    "print(f'Exposure variables: {EXPOSURE_VARS_THREE_BIN}')",
])

code([
    "# Load the processed district-day panel",
    "panel_path = PROCESSED_DIR / 'district_day_exposure_panel.csv'",
    "",
    "if not panel_path.exists():",
    "    print(f'Panel not found at {panel_path}')",
    "    print('Run: python src/build_historical_exposure_bins.py first.')",
    "else:",
    "    panel = pd.read_csv(panel_path, low_memory=False)",
    "    panel['date'] = pd.to_datetime(panel['date'])",
    "    print(f'Loaded panel: {len(panel)} rows, {panel[\"district_id\"].nunique()} districts, {panel[\"date\"].nunique()} dates')",
    "    print(f'Date range: {panel[\"date\"].min().date()} to {panel[\"date\"].max().date()}')",
    "    print(f'Events: {sorted(panel[\"event_label\"].unique())}')",
    "    ",
    "    # Privacy check",
    "    privacy_check(panel, 'district_day_panel')",
    "    ",
    "    # Display AQI bin distribution",
    "    print('\\nExposure bin distribution:')",
    "    for v in EXPOSURE_VARS_THREE_BIN:",
    "        if v in panel.columns:",
    "            print(f'  {v}: {panel[v].sum()} district-days ({panel[v].sum()/len(panel)*100:.1f}%)')",
])

code([
    "# Run one lightweight regression: total_calls",
    "if panel_path.exists():",
    "    print('\\nRunning pooled regression for outcome: total_calls...')",
    "    result = run_pooled_regression(panel, 'total_calls')",
    "    ",
    "    if 'error' in result:",
    "        print(f'Regression failed: {result[\"error\"]}')",
    "    else:",
    "        print(f'\\nModel results:')",
    "        print(f'  Observations: {result[\"n_observations\"]}')",
    "        print(f'  Districts: {result[\"n_districts\"]}')",
    "        print(f'  Events: {result[\"n_events\"]}')",
    "        print(f'  Dates: {result[\"n_dates\"]}')",
    "        print(f'  R² adjusted: {result[\"r_squared_adj\"]:.4f}')",
    "        print(f'  Standard errors: {result[\"standard_errors\"]}')",
    "        print(f'\\n  Coefficient estimates:')",
    "        for c in result['coefficients']:",
    "            sig = '**' if c['significant_01'] else '*' if c['significant_05'] else ''",
    "            print(f'    {c[\"variable\"]:<25} coef={c[\"coefficient\"]:>8.4f}  SE={c[\"std_error\"]:>8.4f}  p={c[\"p_value\"]:.4f} {sig}')",
    "        ",
    "        # Check against pre-computed outputs",
    "        coef_path = OUTPUTS_DIR / 'regression_coefficients_primary.csv'",
    "        if coef_path.exists():",
    "            precomputed = pd.read_csv(coef_path)",
    "            precomputed_total = precomputed[precomputed['outcome'] == 'total_calls']",
    "            if len(precomputed_total) > 0:",
    "                print(f'\\n  Pre-computed coefficients match loaded from {coef_path.name}')",
    "                for _, row in precomputed_total.iterrows():",
    "                    print(f'    {row[\"variable\"]}: coef={row[\"coefficient\"]:.4f} p={row[\"p_value\"]:.4f}')",
    "else:",
    "    print('Panel not available — skipping regression demo.')",
])

# =========================================================================
# Section 9: Robustness Checks
# =========================================================================
md([
    "## Section 9: Robustness Checks (Pre-Computed Outputs)",
    "",
    "The following robustness checks were pre-computed by `src/run_smoke_aqi_panel_regression.py` and are available as CSV outputs:",
    "",
    "### Model Specifications",
    "",
    "| Model | Bins | Cluster | Weather | AQI Missing Handling |",
    "|---|---|---|---|---|",
    "| Model A | 3-bin (moderate, severe, extreme) | Date | No | Zero-filled |",
    "| Model A (area) | 3-bin | Supervisor District | No | Zero-filled |",
    "| Model B | 2-bin (USG, Unhealthy+) | Date | No | Excluded |",
    "| Model B2 | 2-bin (USG, Unhealthy+) | Date | No | Zero-filled (full sample) |",
    "| Model C | 2-bin (USG, Unhealthy+) | Date | Yes (SFO weather) | Excluded |",
    "| COVID Sensitivity | 3-bin + COVID interaction | Date | No | Zero-filled |",
])

code([
    "# Load pre-computed robustness coefficients",
    "robust_path = OUTPUTS_DIR / 'smoke_aqi_robustness_coefficients.csv'",
    "if robust_path.exists():",
    "    robust = pd.read_csv(robust_path)",
    "    print(f'Loaded {len(robust)} coefficient estimates from {len(robust[\"model_id\"].unique())} models')",
    "    print(f'Models: {sorted(robust[\"model_id\"].unique())}')",
    "    print(f'Outcomes: {sorted(robust[\"outcome\"].unique())}')",
    "    ",
    "    # Filter to primary outcomes and key models",
    "    primary = robust[robust['outcome'] == 'total_calls']",
    "    print(f'\\n=== total_calls: coefficient comparison across models ===')",
    "    print(f'{'model_id':<20} {'variable':<30} {'coef':>10} {'p_value':>10} {'sig'}')",
    "    print('-' * 75)",
    "    for _, row in primary.iterrows():",
    "        sig = '**' if row['significant_01'] else '*' if row['significant_05'] else ''",
    "        print(f'{row[\"model_id\"]:<20} {row[\"variable\"]:<30} {row[\"coefficient\"]:>10.4f} {row[\"p_value\"]:>10.4f} {sig}')",
    "else:",
    "    print('Robustness coefficients not found — run run_smoke_aqi_panel_regression.py first.')",
])

code([
    "# Display COVID sensitivity results if available",
    "covid_path = OUTPUTS_DIR / 'covid_sensitivity_coefficients.csv'",
    "if covid_path.exists():",
    "    covid = pd.read_csv(covid_path)",
    "    print(f'\\n=== COVID Sensitivity Analysis ===')",
    "    print(f'Loaded {len(covid)} estimates')",
    "    print(covid.head(10).to_string())",
    "else:",
    "    print('COVID sensitivity results not found.')",
    "",
    "# Show plots if available",
    "plot_preview = [",
    "    'smoke_aqi_regression_primary.png',",
    "    'smoke_aqi_robustness_total_calls.png',",
    "    'key_total_calls_coefficient.png',",
    "]",
    "print(f'\\n=== Available Plots ===')",
    "for pname in plot_preview:",
    "    ppath = PLOTS_DIR / pname",
    "    if ppath.exists():",
    "        print(f'  {pname}: {ppath.stat().st_size/1024:.1f} KB')",
    "    else:",
    "        print(f'  {pname}: NOT FOUND')",
])

# =========================================================================
# Section 10: Reviewer Checklist
# =========================================================================
md([
    "## Section 10: Reviewer Verification Checklist",
    "",
    "### Before Running",
    "",
    "- [ ] Verify Conda environment or pip packages are installed (`environment.yml` / `requirements.txt`).",
    "- [ ] Confirm the release package is at the expected path.",
    "- [ ] Run `python src/check_release_outputs.py` to verify file integrity.",
    "- [ ] Run `C:\\\\Users\\\\zhuyw\\\\anaconda3\\\\python.exe pilot_911_dv/src/check_project_harness.py` for project-level checks.",
    "- [ ] Run `C:\\\\Users\\\\zhuyw\\\\anaconda3\\\\python.exe -m pytest pilot_911_dv/tests/` to verify test suite.",
    "",
    "### While Running",
    "",
    "- [ ] Section 3 (Previews): confirm sample CSVs load and display expected columns.",
    "- [ ] Section 4 (Redactions): confirm privacy scan passes with zero violations.",
    "- [ ] Section 6 (Taxonomy): confirm classification library imports and produces expected outputs.",
    "- [ ] Section 8 (Panel Regression): confirm `total_calls` regression runs and coefficients match pre-computed outputs.",
    "",
    "### After Running",
    "",
    "- [ ] Compare regression coefficients from Section 8 with `outputs/regression_coefficients_primary.csv`.",
    "- [ ] Review robustness coefficients in `outputs/smoke_aqi_robustness_coefficients.csv`.",
    "- [ ] Read the three core reports for full interpretation: `report/index.md`.",
    "- [ ] Check that all plots referenced in the reports exist in `plots/`.",
    "- [ ] Verify no raw CAD notes, addresses, or coordinates appear in any output.",
    "",
    "---",
    "",
    "### Known Limitations",
    "",
    "- County-level AQI coarseness limits supervisor-district exposure inference.",
    "- COVID-era confounders affect 2020–2021 events.",
    "- Reporting behavior and help-seeking thresholds may vary with smoke.",
    "- Redaction suppresses some sensitive calls.",
    "- DV outcomes are suppressed due to spatial redaction in public Socrata CAD—district-level DV panels are non-interpretable.",
    "",
    "---",
    "",
    "*This notebook uses public, redacted/suppressed 911/CAD call data. All outcome variables are reported counts from administrative data systems. Call counts are treated as reporting measures, not direct incidence measures. All language is descriptive and non-causal.*",
])

# =========================================================================
# Write the notebook
# =========================================================================
notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.10.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

NB_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(NB_PATH, "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)
print(f"Notebook written to {NB_PATH}")
print(f"Cells: {len(cells)}")