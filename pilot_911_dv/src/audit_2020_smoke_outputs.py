from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_ROOT = PROJECT_ROOT / "experiments" / "sf_2020-08-01_2020-10-15_wildfire_smoke"
PROCESSED_DIR = EXPERIMENT_ROOT / "data" / "processed"
METADATA_DIR = EXPERIMENT_ROOT / "metadata"

def _safe_read_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return pd.read_csv(path, low_memory=False)

def audit() -> dict[str, Any]:
    panel = _safe_read_csv(PROCESSED_DIR / "sf_2020_smoke_daily_panel.csv")
    classified = _safe_read_csv(PROCESSED_DIR / "sf_2020_smoke_calls_classified.csv")
    manifest_path = METADATA_DIR / "run_manifest.json"
    
    report: dict[str, Any] = {
        "audit_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "experiment_root": str(EXPERIMENT_ROOT),
        "files_present": {
            "sf_2020_smoke_daily_panel": (PROCESSED_DIR / "sf_2020_smoke_daily_panel.csv").exists(),
            "sf_2020_smoke_calls_classified": (PROCESSED_DIR / "sf_2020_smoke_calls_classified.csv").exists(),
            "download_log": (METADATA_DIR / "download_log.json").exists(),
            "schema_report": (METADATA_DIR / "schema_report.json").exists(),
            "run_manifest": manifest_path.exists(),
            "memo": (EXPERIMENT_ROOT / "memo.md").exists(),
        },
        "diagnostics": {},
        "warnings": [],
    }
    
    # Load diagnostics from run_manifest.json if available
    if manifest_path.exists():
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)
            report["diagnostics"] = manifest.get("diagnostics", {})
        except Exception as e:
            report["warnings"].append(f"Could not load run_manifest.json: {e}")
            
    # Independent validation
    if classified is not None:
        # Check raw notes are NOT present
        forbidden = {"call_type_original_notes", "call_type_final_notes"}
        found_forbidden = forbidden & set(classified.columns)
        if found_forbidden:
            report["warnings"].append(f"Forbidden raw note columns exposed: {found_forbidden}")
            
        required_flags = {
            "dv_structured_flag", "dv_notes_flag", "dv_combined_flag",
            "dv_negation_flag", "dv_keyword_hit", "text_available_flag",
            "text_redacted_flag"
        }
        missing_flags = required_flags - set(classified.columns)
        if missing_flags:
            report["warnings"].append(f"Missing required classifier flags: {missing_flags}")
            
    if panel is not None:
        # Check continuity and length
        if len(panel) != 76:
            report["warnings"].append(f"Daily panel length is {len(panel)}, expected 76.")
            
        if "date" in panel.columns:
            if panel["date"].duplicated().any():
                report["warnings"].append("Daily panel contains duplicate dates.")
                
        # Check AQI merge rate
        if "aqi" in panel.columns:
            aqi_rate = float(panel["aqi"].notna().mean())
            if aqi_rate < 0.95:
                report["warnings"].append(f"AQI merge rate is too low: {aqi_rate:.2%}")
        else:
            report["warnings"].append("No AQI column found in daily panel.")
            
        # Check that we have unhealthy smoke days
        if "smoke_unhealthy_day" in panel.columns:
            unhealthy_days = int(panel["smoke_unhealthy_day"].sum())
            if unhealthy_days < 5:
                report["warnings"].append(f"Too few unhealthy smoke days: {unhealthy_days}")
                
    # Check for empty/missing diagnostics
    required_diagnostics = {
        "n_rows_sf_2020_window", "date_min_sf_2020_window", "date_max_sf_2020_window",
        "notes_nonmissing_rate", "notes_redacted_rate", "structured_dv_count",
        "notes_dv_count", "combined_dv_count", "notes_only_dv_count",
        "structured_only_dv_count", "n_days_daily_panel", "aqi_merge_rate",
        "max_aqi_window", "n_pm25_moderate_plus_days", "n_pm25_unhealthy_days",
        "mean_combined_dv_pre_event", "mean_combined_dv_event_window",
        "mean_combined_dv_post_event", "mean_total_calls_pre_event",
        "mean_total_calls_event_window", "mean_total_calls_post_event"
    }
    
    missing_diagnostics = required_diagnostics - set(report["diagnostics"].keys())
    if missing_diagnostics:
        report["warnings"].append(f"Missing required diagnostics in manifest: {sorted(missing_diagnostics)}")
        
    for k, v in report["diagnostics"].items():
        if v in (None, "", 0, 0.0):
            # Check if this is normal (e.g. structured_only_dv_count could potentially be 0, but total calls shouldn't)
            if k in ["n_rows_sf_2020_window", "n_days_daily_panel", "max_aqi_window"]:
                report["warnings"].append(f"Critical diagnostic is zero or empty: {k}")
                
    return report

def main() -> None:
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    report = audit()
    output_path = METADATA_DIR / "audit_report.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"Audit report saved to {output_path}")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
