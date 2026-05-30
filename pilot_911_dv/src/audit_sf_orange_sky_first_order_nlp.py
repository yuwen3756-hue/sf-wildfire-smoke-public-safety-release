#!/usr/bin/env python3
"""
Audit script for September 2020 Orange Sky First-Order NLP classification dataset.
Verifies schemas, taxonomy constraints, privacy (no raw notes), and obsidian math delimiters.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"
DATA_PROCESSED_PATH = EXPERIMENT_DIR / "data" / "processed" / "orange_sky_first_order_labels_hashed_no_text.csv"
PROGRESS_PATH = EXPERIMENT_DIR / "metadata" / "classification_progress.json"

FIRST_ORDER_CLASSES = {
    "domestic_family_conflict",
    "assault_threat_fight",
    "welfare_mental_health",
    "civil_standby_dispute",
    "suspicious_trespass_security",
    "noise_disturbance",
    "traffic_vehicle",
    "fire_smoke_hazard",
    "medical_ems",
    "property_theft_burglary",
    "alarm_admin_service",
    "weapons_violence_public_safety",
    "missing_person_child_custody",
    "other_interpretable",
    "unclassifiable_code_context",
}

VALID_DV_NLP_LABELS = {"positive", "negative", "uncertain", "not_classifiable"}
VALID_SOURCE_WINDOWS = {"event", "pre_30", "post_30", "seasonal_non_event_control"}


def run_audit() -> int:
    errors = []
    print("=" * 70)
    print("Auditing SF Orange Sky First-Order NLP Dataset Outputs...")
    print("=" * 70)

    # 1. Check required files
    if not DATA_PROCESSED_PATH.exists():
        errors.append(f"Missing processed labels file: {DATA_PROCESSED_PATH}")
        return 1

    df = pd.read_csv(DATA_PROCESSED_PATH)

    # 2. Check no raw notes or sensitive text leaked
    sensitive_cols = {"call_type_original_notes", "call_type_final_notes", "notes", "text"}
    found_sensitive = sensitive_cols.intersection(df.columns)
    if found_sensitive:
        errors.append(f"Privacy Leak: Sensitive columns found in processed CSV: {found_sensitive}")

    # Check that text fields do not contain raw note text (e.g. check lengths of string columns)
    for col in df.columns:
        if df[col].dtype == object:
            # None of the columns should have long text (more than 100 chars) except maybe class descriptions if mapped,
            # but call type descriptions are short. Let's make sure no cell exceeds 150 chars.
            long_cells = df[df[col].astype(str).str.len() > 150]
            if not long_cells.empty:
                errors.append(f"Privacy Leak: Column '{col}' contains values exceeding 150 characters.")

    # 3. Check provenance columns exist
    required_cols = {
        "record_id_hash",
        "source_window",
        "call_date",
        "call_type_original_desc",
        "call_type_final_desc",
        "control_call_class",
        "text_available",
        "first_order_class",
        "dv_nlp_label",
        "domestic_relation_signal",
        "legal_protection_signal",
        "violence_or_threat_signal",
        "dv_reason_code",
        "parse_status",
        "retry_count",
        "model_version",
        "prompt_version",
        "classified_at_utc",
    }
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        errors.append(f"Missing required columns in schema: {sorted(missing_cols)}")

    # 4. Check stable record_id_hash format (24 characters)
    invalid_hashes = df[~df["record_id_hash"].astype(str).str.match(r"^[a-f0-9]{24}$")]
    if not invalid_hashes.empty:
        errors.append(f"Invalid record hashes found (must be 24-character hex strings): {len(invalid_hashes)} rows")

    # 5. Check taxonomy compliance
    invalid_classes = df[~df["first_order_class"].isin(FIRST_ORDER_CLASSES)]
    if not invalid_classes.empty:
        errors.append(f"Invalid first-order class labels found: {invalid_classes['first_order_class'].unique()}")

    invalid_dv = df[~df["dv_nlp_label"].isin(VALID_DV_NLP_LABELS)]
    if not invalid_dv.empty:
        errors.append(f"Invalid dv_nlp_label values found: {invalid_dv['dv_nlp_label'].unique()}")

    invalid_windows = df[~df["source_window"].isin(VALID_SOURCE_WINDOWS)]
    if not invalid_windows.empty:
        errors.append(f"Invalid source_window values found: {invalid_windows['source_window'].unique()}")

    # 6. Check Obsidian math delimiters in markdown files
    for md_path in EXPERIMENT_DIR.rglob("*.md"):
        content = md_path.read_text(encoding="utf-8")
        if "\\" in content:
            # Check for backslash delimiters \( or \[
            if re.search(r"\\\(|\\\[|\\\)|\\\]", content):
                errors.append(f"Formatting error: Forbidden math delimiters found in {md_path.name}")

    if errors:
        print("\n[FAIL] Audit failed with the following errors:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("\n[PASS] All audit checks passed successfully!")
    print(f"  - Verified {len(df)} records in processed dataset.")
    print("  - Zero raw note columns found.")
    print("  - Taxonomy and vocabulary values compliant.")
    print("  - Obsidian math delimiters compliant.")
    return 0


if __name__ == "__main__":
    sys.exit(run_audit())
