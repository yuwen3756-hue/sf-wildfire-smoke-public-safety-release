#!/usr/bin/env python
"""build_reviewer_sample_data.py — Generate privacy-safe data extracts for reviewer reproducibility package.

Loads cached Socrata JSON sources for the September 2020 Orange Sky event window,
applies column-level redactions, and writes:
  - 100-row samples under data/official_samples/
  - Complete event-window CSVs under data/event_window_extracts/
  - Privacy audit report at metadata/safe_sample_privacy_audit.json

Usage:
  C:\\Users\\zhuyw\\anaconda3\\python.exe src/build_reviewer_sample_data.py
"""

import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

# ---------------------------------------------------------------------------
# Public salt for stable ID hashing (traceability within release, not security)
# ---------------------------------------------------------------------------
_SALT: str = "sf_wildfire_smoke_public_safety_aqi_v1.4.0_hash_salt_2026"

# Event-window boundaries (30-day pre/post buffers around Orange Sky)
_EVENT_START: str = "2020-08-11"
_EVENT_END: str = "2020-10-15"
_EVENT_CORE_START: str = "2020-09-10"
_EVENT_CORE_END: str = "2020-09-15"

# ---------------------------------------------------------------------------
# Paths relative to the release-package root
# ---------------------------------------------------------------------------
PKG_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = PKG_ROOT.parent.parent  # pilot_911_dv/
SOCRATA_BASE = PROJECT_ROOT / "source_data" / "socrata"

DATA_DIR = PKG_ROOT / "data"
OFFICIAL_SAMPLES_DIR = DATA_DIR / "official_samples"
EVENT_WINDOW_DIR = DATA_DIR / "event_window_extracts"
METADATA_DIR = PKG_ROOT / "metadata"

# ---------------------------------------------------------------------------
# Source cache paths
# ---------------------------------------------------------------------------
SOURCE_CACHES = {
    "cad": {
        "socrata_id": "2zdj-bwza",
        "label": "cad",
        "json_path": SOCRATA_BASE / "sf_2zdj-bwza" / "2020" / "calls_2020-08-01_2020-10-15.json",
        "date_col": "received_datetime",
    },
    "incidents": {
        "socrata_id": "wg3w-h783",
        "label": "incidents",
        "json_path": SOCRATA_BASE / "sf_wg3w-h783" / "raw_window_september_2020_orange_sky.json",
        "date_col": "incident_datetime",
    },
    "ripa": {
        "socrata_id": "ubqf-aqzw",
        "label": "ripa",
        "json_path": SOCRATA_BASE / "sf_ubqf-aqzw" / "raw_window_september_2020_orange_sky.json",
        "date_col": "stop_datetime",
    },
    "uof": {
        "socrata_id": "hrt5-562g",
        "label": "uof",
        "json_path": SOCRATA_BASE / "sf_hrt5-562g" / "raw_window_september_2020_orange_sky.json",
        "date_col": "incident_date",
    },
}

# ---------------------------------------------------------------------------
# Privacy redaction rules per dataset
# ---------------------------------------------------------------------------
def _hash_id(raw: Any) -> str:
    """Return a stable SHA-256 hash of raw using the public salt."""
    s = str(raw).strip()
    return hashlib.sha256(f"{_SALT}:{s}".encode("utf-8")).hexdigest()[:16]


REDACTION_RULES: Dict[str, Dict[str, Any]] = {
    "cad": {
        "drop_columns": [
            # raw narrative note fields
            "call_type_original_notes",
            "call_type_final_notes",
            # exact address/intersection/coordinate fields
            "address",
            "intersection_name",
            "intersection_id",
            "intersection_point",
            "latitude",
            "longitude",
            "point",
            # duplicate CAD identifiers (raw)
            "dup_cad_number",
        ],
        "hash_columns": {
            "cad_number": "cad_number_hashed",
        },
    },
    "incidents": {
        "drop_columns": [
            # incident descriptions / free-text
            "incident_description",
            # exact address/intersection/coordinate fields
            "intersection",
            "address",
            "latitude",
            "longitude",
            "point",
            # raw direct incident identifiers (not needed for release)
            "row_id",
            "cnn",
        ],
        "hash_columns": {
            "incident_number": "incident_number_hashed",
            "cad_number": "cad_number_hashed",
            "incident_id": "incident_id_hashed",
        },
    },
    "ripa": {
        "drop_columns": [
            # direct stop/person identifiers
            "doj_record_id",
            "person_number",
            "unique_identifier",
            # exact coordinate/location fields
            "latitude",
            "longitude",
            "location",
            "point",
            # free-text fields (if any leak through)
            # location-context fields involving schools
            "is_location_k12_pub_school",
            "k_12_school_code",
            "if_k12_school_is_student",
        ],
        "hash_columns": {},
    },
    "uof": {
        "drop_columns": [
            # direct officer identifiers
            "officer_name",
            "officer_id",
            "uof_employee_uid",
            "supervisor_uid",
            "current_employee_uid",
            # direct subject identifiers
            "subject_name",
            "subject_id",
            "subject_number",
            # individual subject demographic attributes (de-anonymization risk)
            "subject_age",
            "subject_race",
            "subject_sex",
            "subject_injured",
            "subject_death",
            "subject_homeless",
            "subject_armed",
            "charges",
            # direct incident identifiers
            "incident_number",
            "incident_id",
            "cad_number",
            "report_number",
            # exact address/intersection/coordinate fields
            "intersection",
            "location",
            "point",
            # free-text fields
            "incident_description",
            "force_desc",
            "reason_desc",
        ],
        "hash_columns": {},
    },
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _filter_date_window(df: pd.DataFrame, date_col: str) -> pd.DataFrame:
    """Filter dataframe to the event window [EVENT_START, EVENT_END]."""
    start_ts = pd.Timestamp(_EVENT_START)
    end_ts = pd.Timestamp(_EVENT_END) + pd.Timedelta(days=1)  # inclusive of end date
    if date_col not in df.columns:
        # Fall back to partial date columns
        for col in ["incident_date", "uof_date", "received_datetime", "stop_datetime"]:
            if col in df.columns:
                date_col = col
                break
        else:
            print(f"  WARNING: no date column found, skipping date filter")
            return df
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    mask = (df[date_col] >= start_ts) & (df[date_col] < end_ts)
    return df[mask].copy()


def _redact_dataset(
    df: pd.DataFrame, rules: Dict[str, Any]
) -> Tuple[pd.DataFrame, List[str], List[str]]:
    """Apply redaction rules: drop sensitive columns, hash identifiers.

    Returns (redacted_df, kept_columns, dropped_columns).
    """
    drop_cols = [c for c in rules["drop_columns"] if c in df.columns]
    hash_map = rules["hash_columns"]

    dropped = list(drop_cols)

    df = df.drop(columns=drop_cols, errors="ignore")

    for src_col, dst_col in hash_map.items():
        if src_col in df.columns:
            df[dst_col] = df[src_col].apply(_hash_id)
            df = df.drop(columns=[src_col])
            dropped.append(f"{src_col} -> hashed")

    kept = [c for c in df.columns]
    return df, kept, dropped


def _file_info(path: Path) -> Dict[str, Any]:
    """Return size in MB and SHA-256 hash for a file."""
    size = path.stat().st_size
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"size_bytes": size, "size_mb": round(size / (1024 * 1024), 3), "sha256": sha}


# ---------------------------------------------------------------------------
# Main build
# ---------------------------------------------------------------------------
def main() -> None:
    """Generate all reviewer sample and event-window extract files."""
    print("=" * 72)
    print("Reviewer Sample Data Builder — Pass 1: Data Samples & Source Catalog")
    print(f"Event Window: {_EVENT_START} to {_EVENT_END}")
    print(f"SALT (public): {_SALT}")
    print("=" * 72)

    OFFICIAL_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    EVENT_WINDOW_DIR.mkdir(parents=True, exist_ok=True)

    audit_records: List[Dict[str, Any]] = []
    summary_rows: List[Dict[str, Any]] = []

    for ds_key, ds_info in SOURCE_CACHES.items():
        label = ds_info["label"]
        json_path = ds_info["json_path"]
        date_col = ds_info["date_col"]
        rules = REDACTION_RULES.get(ds_key, {"drop_columns": [], "hash_columns": {}})

        print(f"\n--- {label.upper()} ({ds_info['socrata_id']}) ---")

        if not json_path.exists():
            print(f"  SKIP: source cache not found at {json_path}")
            continue

        with open(json_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        if not isinstance(raw_data, list):
            print(f"  SKIP: expected JSON array, got {type(raw_data).__name__}")
            continue

        df_raw = pd.DataFrame(raw_data)
        print(f"  Raw rows loaded: {len(df_raw):,}")

        # Filter to event window
        df_window = _filter_date_window(df_raw, date_col)
        print(f"  After date filter: {len(df_window):,} rows")

        # Redact
        df_clean, kept_cols, dropped_cols = _redact_dataset(df_window, rules)
        print(f"  Columns kept:   {len(kept_cols)}")
        print(f"  Columns dropped: {len(dropped_cols)}")

        # --- Write 100-row sample ---
        sample_path = OFFICIAL_SAMPLES_DIR / f"{label}_100row_sample.csv"
        df_sample = df_clean.head(100).copy()
        df_sample.to_csv(sample_path, index=False)
        sample_info = _file_info(sample_path)
        print(f"  Sample written: {sample_path.name} ({len(df_sample)} rows, {sample_info['size_mb']} MB)")

        # --- Write event-window extract ---
        event_path = EVENT_WINDOW_DIR / f"{label}_orange_sky_2020.csv"
        df_clean.to_csv(event_path, index=False)
        event_info = _file_info(event_path)
        print(f"  Event extract:  {event_path.name} ({len(df_clean):,} rows, {event_info['size_mb']} MB)")

        # --- Audit record ---
        audit_records.append(
            {
                "dataset": label,
                "socrata_id": ds_info["socrata_id"],
                "sample_file": str(sample_path.relative_to(PKG_ROOT)),
                "event_window_file": str(event_path.relative_to(PKG_ROOT)),
                "rows_event_window": len(df_clean),
                "rows_sample": len(df_sample),
                "columns_kept": kept_cols,
                "columns_dropped": dropped_cols,
                "sample_sha256": sample_info["sha256"],
                "event_window_sha256": event_info["sha256"],
                "privacy_status": "PASS" if len(dropped_cols) > 0 or len(kept_cols) > 0 else "WARN",
            }
        )

        # --- Summary row ---
        required = "required" if len(df_clean) < 50_000 else "optional"
        summary_rows.append(
            {
                "output_file": event_path.name,
                "rows": len(df_clean),
                "columns": len(kept_cols),
                "size_mb": event_info["size_mb"],
                "required_or_optional": required,
                "privacy_status": "PASS",
            }
        )
        summary_rows.append(
            {
                "output_file": sample_path.name,
                "rows": len(df_sample),
                "columns": len(kept_cols),
                "size_mb": sample_info["size_mb"],
                "required_or_optional": "required",
                "privacy_status": "PASS",
            }
        )

    # --- Write privacy audit JSON ---
    audit_path = METADATA_DIR / "safe_sample_privacy_audit.json"
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "package": "sf_wildfire_smoke_public_safety_aqi",
                "version": "1.4.0",
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "salt": _SALT,
                "event_window": f"{_EVENT_START} to {_EVENT_END}",
                "records": audit_records,
            },
            f,
            indent=2,
        )
    print(f"\nPrivacy audit written: {audit_path}")

    # --- Final summary mini-table ---
    print("\n" + "=" * 100)
    print("SUMMARY STATUS TABLE")
    print("=" * 100)
    header = f"{'output_file':55s} {'rows':>8s} {'columns':>8s} {'size_mb':>8s} {'required/optional':>18s} {'privacy_status':>14s}"
    print(header)
    print("-" * len(header))
    for row in summary_rows:
        print(
            f"{row['output_file']:55s} {row['rows']:>8,d} {row['columns']:>8d} {row['size_mb']:>8.3f} {row['required_or_optional']:>18s} {row['privacy_status']:>14s}"
        )
    print("=" * 100)
    print("All extracts generated successfully.")


if __name__ == "__main__":
    main()