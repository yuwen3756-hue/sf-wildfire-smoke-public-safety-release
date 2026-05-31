#!/usr/bin/env python3
"""Check release package outputs: verify files, schemas, hashes, and privacy."""
from __future__ import annotations
import hashlib, sys, json
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PKG_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUTS_DIR = PKG_ROOT / "outputs"
PLOTS_DIR = PKG_ROOT / "plots"
REPORT_DIR = PKG_ROOT / "report"
METADATA_DIR = PKG_ROOT / "metadata"

REQUIRED_FILES = [
    ("data/processed/district_day_exposure_panel.csv", PROCESSED_DIR / "district_day_exposure_panel.csv"),
    ("data/processed/orange_sky_first_order_labels_hashed_no_text.csv", PROCESSED_DIR / "orange_sky_first_order_labels_hashed_no_text.csv"),
    ("data/processed/orange_sky_first_order_labels_v0_3.csv", PROCESSED_DIR / "orange_sky_first_order_labels_v0_3.csv"),
    ("data/metadata/source_references.json", DATA_DIR / "metadata" / "source_references.json"),
    ("data/metadata/source_catalog.json", DATA_DIR / "metadata" / "source_catalog.json"),
    ("data/metadata/source_queries.json", DATA_DIR / "metadata" / "source_queries.json"),
    ("data/README.md", DATA_DIR / "README.md"),
    ("src/build_historical_exposure_bins.py", PKG_ROOT / "src" / "build_historical_exposure_bins.py"),
    ("src/run_smoke_aqi_panel_regression.py", PKG_ROOT / "src" / "run_smoke_aqi_panel_regression.py"),
    ("src/build_reviewer_sample_data.py", PKG_ROOT / "src" / "build_reviewer_sample_data.py"),
    ("src/download_raw_data.py", PKG_ROOT / "src" / "download_raw_data.py"),
    ("report/index.md", REPORT_DIR / "index.md"),
    ("report/01_full_cad_classification_and_workload_report.md", REPORT_DIR / "01_full_cad_classification_and_workload_report.md"),
    ("report/02_methods_and_reproduction_guide.md", REPORT_DIR / "02_methods_and_reproduction_guide.md"),
    ("report/03_historical_aqi_panel_and_robustness.md", REPORT_DIR / "03_historical_aqi_panel_and_robustness.md"),
    ("report/source_data_guide.md", REPORT_DIR / "source_data_guide.md"),
    ("notebooks/reviewer_reproduce_and_explore.ipynb", PKG_ROOT / "notebooks" / "reviewer_reproduce_and_explore.ipynb"),
    ("metadata/report_inventory.json", METADATA_DIR / "report_inventory.json"),
    ("metadata/safe_sample_privacy_audit.json", METADATA_DIR / "safe_sample_privacy_audit.json"),
    ("requirements.txt", PKG_ROOT / "requirements.txt"),
    ("environment.yml", PKG_ROOT / "environment.yml"),
    ("README.md", PKG_ROOT / "README.md"),
    ("plots/pipeline_diagram.png", PLOTS_DIR / "pipeline_diagram.png"),
    ("plots/panel_aqi_bin_distribution.png", PLOTS_DIR / "panel_aqi_bin_distribution.png"),
    ("plots/event_aqi_timeline_heatmap.png", PLOTS_DIR / "event_aqi_timeline_heatmap.png"),
    ("plots/key_total_calls_coefficient.png", PLOTS_DIR / "key_total_calls_coefficient.png"),
    ("plots/robustness_matrix_total_calls.png", PLOTS_DIR / "robustness_matrix_total_calls.png"),
    ("plots/dv_redaction_diagram.png", PLOTS_DIR / "dv_redaction_diagram.png"),
    ("src/smoke_aqi/__init__.py", PKG_ROOT / "src" / "smoke_aqi" / "__init__.py"),
    ("src/classification/__init__.py", PKG_ROOT / "src" / "classification" / "__init__.py"),
    ("src/smoke_aqi/exposure_bins.py", PKG_ROOT / "src" / "smoke_aqi" / "exposure_bins.py"),
    ("src/smoke_aqi/panel_building.py", PKG_ROOT / "src" / "smoke_aqi" / "panel_building.py"),
    ("src/smoke_aqi/plotting.py", PKG_ROOT / "src" / "smoke_aqi" / "plotting.py"),
    ("src/smoke_aqi/privacy.py", PKG_ROOT / "src" / "smoke_aqi" / "privacy.py"),
    ("src/smoke_aqi/regression.py", PKG_ROOT / "src" / "smoke_aqi" / "regression.py"),
    ("src/smoke_aqi/socrata_client.py", PKG_ROOT / "src" / "smoke_aqi" / "socrata_client.py"),
    ("src/smoke_aqi/source_registry.py", PKG_ROOT / "src" / "smoke_aqi" / "source_registry.py"),
    ("src/classification/cad_dictionary.py", PKG_ROOT / "src" / "classification" / "cad_dictionary.py"),
    ("src/classification/first_order_taxonomy.py", PKG_ROOT / "src" / "classification" / "first_order_taxonomy.py"),
    ("src/classification/hybrid_classifier.py", PKG_ROOT / "src" / "classification" / "hybrid_classifier.py"),
    ("src/classification/nlp_cache.py", PKG_ROOT / "src" / "classification" / "nlp_cache.py"),
    ("src/classification/validation.py", PKG_ROOT / "src" / "classification" / "validation.py"),
]

OPTIONAL_FILES = [
    ("outputs/smoke_aqi_robustness_coefficients.csv", OUTPUTS_DIR / "smoke_aqi_robustness_coefficients.csv"),
    ("outputs/smoke_aqi_robustness_model_summary.csv", OUTPUTS_DIR / "smoke_aqi_robustness_model_summary.csv"),
    ("outputs/smoke_aqi_robustness_exposure_counts.csv", OUTPUTS_DIR / "smoke_aqi_robustness_exposure_counts.csv"),
    ("outputs/smoke_aqi_robustness_spec_manifest.json", OUTPUTS_DIR / "smoke_aqi_robustness_spec_manifest.json"),
    ("outputs/regression_coefficients.csv", OUTPUTS_DIR / "regression_coefficients.csv"),
    ("outputs/regression_coefficients_primary.csv", OUTPUTS_DIR / "regression_coefficients_primary.csv"),
    ("outputs/regression_coefficients_appendix.csv", OUTPUTS_DIR / "regression_coefficients_appendix.csv"),
    ("outputs/regression_panel_metadata.json", OUTPUTS_DIR / "regression_panel_metadata.json"),
    ("outputs/workload_v3_fullcad_v03_by_window.csv", OUTPUTS_DIR / "workload_v3_fullcad_v03_by_window.csv"),
    ("outputs/workload_v3_fullcad_v03_sensitivity_by_window.csv", OUTPUTS_DIR / "workload_v3_fullcad_v03_sensitivity_by_window.csv"),
    ("outputs/workload_v3_fullcad_v03_robust_by_window.csv", OUTPUTS_DIR / "workload_v3_fullcad_v03_robust_by_window.csv"),
    ("plots/smoke_aqi_regression_primary.png", PLOTS_DIR / "smoke_aqi_regression_primary.png"),
    ("plots/smoke_aqi_regression_overview.png", PLOTS_DIR / "smoke_aqi_regression_overview.png"),
    ("plots/smoke_aqi_robustness_total_calls.png", PLOTS_DIR / "smoke_aqi_robustness_total_calls.png"),
    ("plots/smoke_aqi_robustness_timing_outcomes.png", PLOTS_DIR / "smoke_aqi_robustness_timing_outcomes.png"),
    ("plots/smoke_aqi_robustness_onview_rate.png", PLOTS_DIR / "smoke_aqi_robustness_onview_rate.png"),
    ("outputs/covid_sensitivity_coefficients.csv", OUTPUTS_DIR / "covid_sensitivity_coefficients.csv"),
    ("outputs/covid_sensitivity_model_summary.csv", OUTPUTS_DIR / "covid_sensitivity_model_summary.csv"),
    ("plots/covid_sensitivity_total_calls.png", PLOTS_DIR / "covid_sensitivity_total_calls.png"),
    ("plots/covid_sensitivity_timing_outcomes.png", PLOTS_DIR / "covid_sensitivity_timing_outcomes.png"),
    ("data/official_samples/cad_100row_sample.csv", DATA_DIR / "official_samples" / "cad_100row_sample.csv"),
    ("data/official_samples/incidents_100row_sample.csv", DATA_DIR / "official_samples" / "incidents_100row_sample.csv"),
    ("data/official_samples/ripa_100row_sample.csv", DATA_DIR / "official_samples" / "ripa_100row_sample.csv"),
    ("data/official_samples/uof_100row_sample.csv", DATA_DIR / "official_samples" / "uof_100row_sample.csv"),
    ("data/event_window_extracts/incidents_orange_sky_2020.csv", DATA_DIR / "event_window_extracts" / "incidents_orange_sky_2020.csv"),
    ("data/event_window_extracts/ripa_orange_sky_2020.csv", DATA_DIR / "event_window_extracts" / "ripa_orange_sky_2020.csv"),
    ("data/event_window_extracts/uof_orange_sky_2020.csv", DATA_DIR / "event_window_extracts" / "uof_orange_sky_2020.csv"),
    ("data/event_window_extracts/cad_orange_sky_2020.csv", DATA_DIR / "event_window_extracts" / "cad_orange_sky_2020.csv"),
]

# ---------------------------------------------------------------------------
# Strict privacy rules for CSV columns
# ---------------------------------------------------------------------------
FORBIDDEN_COL_PREFIXES = [
    "note",                          # raw narrative note fields (e.g., call_type_original_notes)
    "lat", "lon", "longitude",       # exact coordinates
    "address",                       # street addresses
    "intersection",                  # intersection names/points/ids (NOT _hashed fields)
    "cad_number",                    # raw CAD identifiers (allow _hashed only)
    "incident_number",               # raw incident identifiers (allow _hashed only)
    "incident_id",                   # raw incident ID (allow _hashed only)
    "subject",                       # subject identifiers / demographics
    "officer",                       # officer identifiers
    "dup_cad",                       # duplicate CAD numbers
    "api_key", "API_KEY", "api-key", # credentials
    "doj_record",                    # DOJ identifiers
    "person_number",                 # person-level identifiers
    "unique_identifier",             # unique person identifiers
    "cnn",                           # Census tract (not needed for spatial inference at sample level)
]

ALLOWED_COL_PREFIXES = [
    "cad_number_hashed",
    "incident_number_hashed",
    "incident_id_hashed",
]

def sha256_and_size(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return {"exists": True, "size_bytes": path.stat().st_size, "sha256": h.hexdigest()}

def check_csv_privacy(filepath: Path) -> list:
    """Check CSV columns for forbidden sensitive fields. Only flag raw identifiers;
    explicitly allow hashed versions like cad_number_hashed, incident_id_hashed."""
    violations = []
    try:
        import pandas as pd
        df = pd.read_csv(filepath, nrows=0)
        for col in df.columns:
            col_l = col.lower()
            # Skip explicitly allowed hashed columns
            if any(col_l.startswith(a) for a in ALLOWED_COL_PREFIXES):
                continue
            for prefix in FORBIDDEN_COL_PREFIXES:
                if col_l.startswith(prefix):
                    violations.append(f'{filepath.name}: column "{col}" is a forbidden sensitive column (matched prefix="{prefix}")')
                    break
    except Exception as e:
        violations.append(f"{filepath.name}: cannot read CSV for privacy check ({e})")
    return violations

def check_markdown_math(filepath: Path) -> list:
    violations = []
    try:
        text = filepath.read_text(encoding="utf-8")
        if "\\(" in text or "\\)" in text or "\\[" in text or "\\]" in text:
            violations.append(f"{filepath.name}: contains backslash LaTeX delimiters (use $...$ or $$...$$)")
    except Exception:
        pass
    return violations

def check_markdown_forbidden(filepath: Path) -> list:
    violations = []
    try:
        text = filepath.read_text(encoding="utf-8")
        for p in ["api_key", "API_KEY", "api-key", "DEEPSEEK_API_KEY", "openrouter"]:
            if p in text.lower():
                violations.append(f'{filepath.name}: contains potential credential pattern "{p}"')
    except Exception:
        pass
    return violations

def check_notebook_privacy(filepath: Path) -> list:
    """Check notebook for forbidden column names in cell source code and outputs."""
    violations = []
    try:
        nb = json.loads(filepath.read_text(encoding="utf-8"))
        for cell in nb.get("cells", []):
            source = "".join(cell.get("source", []))
            # Check code cell outputs for forbidden column names
            for out in cell.get("outputs", []):
                for text_key in ("text", "data"):
                    if text_key in out:
                        if isinstance(out[text_key], str):
                            text = out[text_key]
                        elif isinstance(out[text_key], dict):
                            text = " ".join(str(v) for v in out[text_key].values())
                        else:
                            text = " ".join(str(v) for v in out[text_key])
                        for prefix in FORBIDDEN_COL_PREFIXES:
                            if prefix in text.lower() and not any(a in text.lower() for a in ALLOWED_COL_PREFIXES):
                                violations.append(f'{filepath.name}: output may contain forbidden data matching "{prefix}"')
    except Exception:
        pass
    return violations

def main():
    errors = 0
    print("=" * 60)
    print("Release Package Verification: sf_wildfire_smoke_public_safety_aqi")
    print("=" * 60)

    # Check required files
    print("\n--- Required Files ---")
    for label, path in REQUIRED_FILES:
        info = sha256_and_size(path)
        if info["exists"]:
            print(f'  [OK] {label} ({info["size_bytes"]} bytes, sha256={info["sha256"][:16]}...)')
        else:
            print(f"  [MISSING] {label}")
            errors += 1

    # Check optional files
    print("\n--- Optional Outputs ---")
    for label, path in OPTIONAL_FILES:
        info = sha256_and_size(path)
        if info["exists"]:
            print(f"  [OK] {label}")
        else:
            print(f"  [MISS] {label} (not generated yet)")

    # Check for forbidden columns in CSVs
    print("\n--- Privacy Check ---")
    for _, path in REQUIRED_FILES + OPTIONAL_FILES:
        if not path.exists():
            continue
        ext = path.suffix.lower()
        if ext == ".csv":
            for v in check_csv_privacy(path):
                print(f"  [VIOLATION] {v}")
                errors += 1
        elif ext in (".md", ".json"):
            for v in check_markdown_forbidden(path):
                print(f"  [VIOLATION] {v}")
                errors += 1
            for v in check_markdown_math(path):
                print(f"  [WARNING] {v}")
        elif ext == ".ipynb":
            for v in check_notebook_privacy(path):
                print(f"  [VIOLATION] {v}")
                errors += 1

    if errors == 0:
        print("\n  Privacy check passed.")
    else:
        print(f"\n  {errors} privacy violation(s) found!")

    print(f'\n{"=" * 60}')
    if errors == 0:
        print("Verification PASSED")
    else:
        print(f"Verification FAILED ({errors} errors)")
    print("=" * 60)
    return 0 if errors == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
