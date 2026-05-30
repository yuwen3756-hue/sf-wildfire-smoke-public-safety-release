from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _safe_read_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return pd.read_csv(path, low_memory=False)


def _rate(series: pd.Series) -> float:
    if len(series) == 0:
        return 0.0
    return float(series.mean())


def audit() -> dict[str, Any]:
    processed = PROJECT_ROOT / "data" / "processed"
    metadata = PROJECT_ROOT / "data" / "metadata"
    panel = _safe_read_csv(processed / "sf_daily_dv_aqi_panel.csv")
    classified = _safe_read_csv(processed / "sf_calls_classified.csv")

    report: dict[str, Any] = {
        "audit_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "project_root": str(PROJECT_ROOT),
        "files_present": {
            "sf_daily_dv_aqi_panel": (processed / "sf_daily_dv_aqi_panel.csv").exists(),
            "sf_calls_classified": (processed / "sf_calls_classified.csv").exists(),
            "download_log": (metadata / "download_log.json").exists(),
            "schema_report": (metadata / "schema_report.json").exists(),
            "run_manifest": (metadata / "run_manifest.json").exists(),
            "research_memo": (PROJECT_ROOT / "research_memo.md").exists(),
        },
        "diagnostics": {},
        "warnings": [],
    }

    if classified is not None:
        diagnostics = report["diagnostics"]
        diagnostics["n_rows_sf"] = int(len(classified))
        if "date" in classified.columns:
            dates = pd.to_datetime(classified["date"], errors="coerce")
            diagnostics["date_min_sf"] = str(dates.min().date()) if dates.notna().any() else None
            diagnostics["date_max_sf"] = str(dates.max().date()) if dates.notna().any() else None
        if "text_available_flag" in classified.columns:
            diagnostics["notes_nonmissing_rate"] = _rate(classified["text_available_flag"].fillna(False).astype(bool))
        if "text_redacted_flag" in classified.columns:
            diagnostics["notes_redacted_rate"] = _rate(classified["text_redacted_flag"].fillna(False).astype(bool))
        for column, key in [
            ("dv_structured_flag", "structured_dv_count"),
            ("dv_notes_flag", "notes_dv_count"),
            ("dv_combined_flag", "combined_dv_count"),
        ]:
            if column in classified.columns:
                diagnostics[key] = int(classified[column].fillna(False).astype(bool).sum())
        if {"dv_notes_flag", "dv_structured_flag"}.issubset(classified.columns):
            notes = classified["dv_notes_flag"].fillna(False).astype(bool)
            structured = classified["dv_structured_flag"].fillna(False).astype(bool)
            diagnostics["notes_only_dv_count"] = int((notes & ~structured).sum())
            diagnostics["structured_only_dv_count"] = int((structured & ~notes).sum())

    if panel is not None:
        diagnostics = report["diagnostics"]
        diagnostics["n_days_daily_panel"] = int(len(panel))
        if "date" in panel.columns and panel["date"].duplicated().any():
            report["warnings"].append("Daily panel contains duplicate dates.")
        aqi_columns = [column for column in panel.columns if "aqi" in column.lower()]
        if aqi_columns:
            diagnostics["aqi_merge_rate"] = _rate(panel[aqi_columns].notna().any(axis=1))
        else:
            report["warnings"].append("No AQI columns found in daily panel.")

    for key, value in report["diagnostics"].items():
        if value in (None, 0, 0.0, ""):
            report["warnings"].append(f"Diagnostic is zero or missing and needs explanation: {key}")

    return report


def main() -> None:
    output_dir = PROJECT_ROOT / "data" / "metadata"
    output_dir.mkdir(parents=True, exist_ok=True)
    report = audit()
    output_path = output_dir / "audit_outputs_report.json"
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
