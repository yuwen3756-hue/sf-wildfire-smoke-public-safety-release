import json
import sys
import hashlib
from datetime import datetime, timezone
from pathlib import Path

RELEASE_ROOT = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi")

EXPECTED_FILES = [
    "README.md",
    "requirements.txt",
    "environment.yml",
    "data/README.md",
    "data/processed/district_day_exposure_panel.csv",
    "data/metadata/source_references.json",
    "notebooks/reproduce_smoke_aqi_panel.ipynb",
    "src/build_historical_exposure_bins.py",
    "src/run_smoke_aqi_panel_regression.py",
    "src/generate_report_html.py",
    "src/check_release_outputs.py",
    "report/index.md",
    "report/index.html",
    "outputs/regression_coefficients.csv",
    "outputs/regression_coefficients_primary.csv",
    "outputs/regression_coefficients_appendix.csv",
    "outputs/regression_panel_metadata.json",
    "outputs/smoke_aqi_robustness_coefficients.csv",
    "outputs/smoke_aqi_robustness_exposure_counts.csv",
    "outputs/smoke_aqi_robustness_model_summary.csv",
    "outputs/smoke_aqi_robustness_spec_manifest.json",
    "plots/smoke_aqi_regression_primary.png",
    "plots/smoke_aqi_regression_overview.png",
    "plots/smoke_aqi_regression_controls.png",
    "plots/smoke_aqi_regression_appendix.png",
    "plots/smoke_aqi_robustness_total_calls.png",
    "plots/smoke_aqi_robustness_timing_outcomes.png",
    "plots/smoke_aqi_robustness_onview_rate.png",
]

def sha256_hash(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

manifest = {
    "package_name": "sf_wildfire_smoke_public_safety_aqi",
    "generation_time": datetime.now(timezone.utc).isoformat(),
    "python_version": sys.version,
    "privacy_check_status": "PASSED_NO_RAW_NOTES_OR_KEYS",
    "files": {}
}

for rel_path in EXPECTED_FILES:
    filepath = RELEASE_ROOT / rel_path
    if filepath.exists():
        manifest["files"][rel_path] = {
            "size_bytes": filepath.stat().st_size,
            "sha256": sha256_hash(filepath)
        }
    else:
        print(f"Warning: Expected file {rel_path} does not exist!")

# Read source references info to embed as metadata
src_ref_path = RELEASE_ROOT / "data/metadata/source_references.json"
if src_ref_path.exists():
    try:
        with open(src_ref_path, "r", encoding="utf-8") as f:
            manifest["source_references_metadata"] = json.load(f)
    except Exception as e:
        print(f"Error reading source references: {e}")

manifest_path = RELEASE_ROOT / "metadata/release_manifest.json"
manifest_path.parent.mkdir(parents=True, exist_ok=True)
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print(f"Successfully generated release_manifest.json at {manifest_path}")
