# Files Created & Modified (Pass 1, 2, & 3)

The complete list of deliverables across all phases of the replication package overhaul.

## Pass 1: Data Samples & Source Catalog

### New Files Created:
*   `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/data/metadata/source_catalog.json` (Socrata landing pages and schemas).
*   `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/data/metadata/source_queries.json` (SoQL queries parameters).
*   `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/source_data_guide.md` (Reviewer source documentation).
*   `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/build_reviewer_sample_data.py` (Safe extraction script).
*   `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/metadata/safe_sample_privacy_audit.json` (Dropped/kept field catalog).

### Generated CSV Outputs:
*   `data/official_samples/cad_100row_sample.csv`
*   `data/official_samples/incidents_100row_sample.csv`
*   `data/official_samples/ripa_100row_sample.csv`
*   `data/official_samples/uof_100row_sample.csv`
*   `data/event_window_extracts/cad_orange_sky_2020.csv`
*   `data/event_window_extracts/incidents_orange_sky_2020.csv`
*   `data/event_window_extracts/ripa_orange_sky_2020.csv`
*   `data/event_window_extracts/uof_orange_sky_2020.csv`

---

## Pass 2: Reusable Mini-Library Refactoring

### New Reusable Packages Created (Project and Release package local versions):
*   **`smoke_aqi/`** (8 modules): `__init__.py`, `socrata_client.py`, `source_registry.py`, `exposure_bins.py`, `panel_building.py`, `regression.py`, `plotting.py`, `privacy.py`.
*   **`classification/`** (6 modules): `__init__.py`, `cad_dictionary.py`, `first_order_taxonomy.py`, `hybrid_classifier.py`, `nlp_cache.py`, `validation.py`.

---

## Pass 3: Notebook and Report Integration

### New Notebooks & Redirects:
*   `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb` (10-section exploration and replication tool).
*   `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reproduce_smoke_aqi_panel.ipynb` (Compatibility redirect stub).

### Modified Report Files (updated with path + human-readable section links):
*   `report/index.md` (Landing page index navigation and Quick Reference Table).
*   `report/index.html` (Compiled interactive HTML rendering).
*   `report/01_full_cad_classification_and_workload_report.md` (Synthesis report).
*   `report/02_methods_and_reproduction_guide.md` (Econometric spec guide).
*   `report/03_historical_aqi_panel_and_robustness.md` (Legacy visual report).

### Modified Manifest & Manifest Verifiers:
*   `metadata/release_manifest.json` (Hashes and sizes updated).
*   `src/check_release_outputs.py` (Registered `reviewer_reproduce_and_explore.ipynb` in `REQUIRED_FILES`).

---

## Pass 4: Narrow Privacy and Manifest Repair Pass (2026-05-30 ~04:00 ET)

### Repaired Files:
*   `src/build_reviewer_sample_data.py` — Tightened REDACTION_RULES with complete forbidden-column lists for all 4 datasets:
    - CAD: added `intersection_id`, `intersection_point`, `point`, `dup_cad_number`
    - Incidents: added `address`, `point`, `cnn`
    - RIPA: added `latitude`, `longitude`, `point`
    - UOF: added `uof_employee_uid`, `supervisor_uid`, `current_employee_uid`, `subject_number`, `subject_age`, `subject_race`, `subject_sex`, `subject_injured`, `subject_death`, `subject_homeless`, `subject_armed`, `charges`, `intersection`, `location`, `point`, `force_desc`, `reason_desc`
*   `src/check_release_outputs.py` — Complete rewrite with:
    - Strict FORBIDDEN_COL_PREFIXES (note, lat, lon, address, intersection, cad_number, incident_number, incident_id, subject, officer, dup_cad, api_key, doj_record, person_number, unique_identifier, cnn)
    - Whitelisted ALLOWED_COL_PREFIXES (cad_number_hashed, incident_number_hashed, incident_id_hashed)
    - Per-CSV privacy column scan
    - Notebook privacy check (forbidden patterns in cell outputs)
    - Markdown math delimiter check (backslash LaTeX) and credential pattern check
    - Removed duplicate `notebooks/reviewer_reproduce_and_explore.ipynb` entry
    - Added all sub-package modules to REQUIRED_FILES
*   `src/_build_pass3_notebook.py` — Replaced internal column names with generic language:
    - "raw narrative note fields" instead of `call_type_original_notes` / `call_type_final_notes`
    - "exact latitude / longitude / location fields" instead of `lat`, `lon`, `latitude`, `longitude`
    - "street addresses and intersection fields" instead of `address`, `intersection`
    - "direct record identifiers (hashed where needed)" instead of `cad_number`, `incident_number`
    - Example ID hashing uses generic labels (`RECORD-A`, `RECORD-B`, `RECORD-C`)
    - Privacy check uses generic `FORBIDDEN_PATTERNS` with `_hashed` suffix allowlist
*   `notebooks/reviewer_reproduce_and_explore.ipynb` — Rebuilt with cleaned language
*   `src/_regenerate_manifest.py` — New manifest regenerator script
*   `metadata/release_manifest.json` — Regenerated with current SHA-256 hashes (88 files)
*   `metadata/safe_sample_privacy_audit.json` — Regenerated with complete drop/keep lists

### Regenerated Data Files (all privacy-clean):
*   `data/official_samples/cad_100row_sample.csv` (25 columns, 100 rows)
*   `data/official_samples/incidents_100row_sample.csv` (22 columns, 100 rows)
*   `data/official_samples/ripa_100row_sample.csv` (75 columns, 100 rows)
*   `data/official_samples/uof_100row_sample.csv` (35 columns, 100 rows)
*   `data/event_window_extracts/cad_orange_sky_2020.csv` (25 columns, 112,845 rows)
*   `data/event_window_extracts/incidents_orange_sky_2020.csv` (22 columns, 19,606 rows)
*   `data/event_window_extracts/ripa_orange_sky_2020.csv` (75 columns, 5,111 rows)
*   `data/event_window_extracts/uof_orange_sky_2020.csv` (35 columns, 163 rows)
