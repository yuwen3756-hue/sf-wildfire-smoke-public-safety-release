#!/usr/bin/env python3
"""
Authenticity Audit script for September 2020 Orange Sky First-Order NLP classification dataset.
Performs verification without API keys.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"
SOURCE_SOC_DIR = PROJECT_ROOT / "source_data" / "socrata" / "sf_2zdj-bwza"
DATA_PROCESSED_PATH = EXPERIMENT_DIR / "data" / "processed" / "orange_sky_first_order_labels_hashed_no_text.csv"
CACHE_PATH = EXPERIMENT_DIR / "metadata" / "orange_sky_first_order_classification_cache_no_text_v0_2.jsonl"
OUTPUTS_DIR = EXPERIMENT_DIR / "outputs"
REPORTS_DIR = EXPERIMENT_DIR / "reports"

EVENT_START = pd.Timestamp("2020-09-10")
EVENT_END = pd.Timestamp("2020-09-15")
PRE_EVENT_START = pd.Timestamp("2020-08-11")
PRE_EVENT_END = pd.Timestamp("2020-09-09")
POST_EVENT_START = pd.Timestamp("2020-09-16")
POST_EVENT_END = pd.Timestamp("2020-10-15")
CONTROL_START = pd.Timestamp("2020-08-01")
CONTROL_END = pd.Timestamp("2020-10-31")

DOW_CONTROL_DATES = {"2020-08-10", "2020-08-11", "2020-08-13", "2020-08-14", "2020-08-15", "2020-08-16"}

def safe_hash(value: str) -> str:
    """Generate stable salted SHA-256 hash (24 hex chars) matching builder."""
    raw = f"pilot_911_dv_orange_sky_first_order_v0_1|{value}".encode("utf-8", errors="replace")
    return hashlib.sha256(raw).hexdigest()[:24]

def assign_source_window(date: pd.Timestamp) -> str | None:
    """Assign source_window label based on date (mutually exclusive)."""
    if pd.isna(date):
        return None
    if EVENT_START <= date <= EVENT_END:
        return "event"
    elif PRE_EVENT_START <= date <= PRE_EVENT_END:
        return "pre_30"
    elif POST_EVENT_START <= date <= POST_EVENT_END:
        return "post_30"
    elif CONTROL_START <= date <= CONTROL_END:
        if not (EVENT_START <= date <= EVENT_END) and not (PRE_EVENT_START <= date <= PRE_EVENT_END) and not (POST_EVENT_START <= date <= POST_EVENT_END):
            return "seasonal_non_event_control"
    return None

def load_source_cad_data() -> pd.DataFrame:
    """Load cached SF Socrata CAD data for 2020."""
    frames = []
    for path in sorted(SOURCE_SOC_DIR.glob("2020/calls_2020*.json")):
        try:
            df = pd.read_json(path, convert_dates=False)
            if len(df) == 0:
                continue
            frames.append(df)
        except ValueError:
            continue
    if not frames:
        raise RuntimeError("No cached SF Socrata CAD files found for 2020.")
    df = pd.concat(frames, ignore_index=True)
    if "cad_number" in df.columns:
        df = df.drop_duplicates(subset=["cad_number"]).copy()
    else:
        df = df.drop_duplicates().copy()
    return df

def run_authenticity_audit() -> int:
    errors = []
    print("=" * 70)
    print("Running SF Orange Sky First-Order NLP Dataset Authenticity Audit...")
    print("=" * 70)

    # Ensure output directories exist
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load source CAD data
    print("  [1/9] Loading source CAD data...")
    try:
        source_df = load_source_cad_data()
    except Exception as exc:
        print(f"  [ERROR] Failed to load source CAD data: {exc}")
        return 1

    # Date parsing
    if "received_datetime" in source_df.columns:
        source_df["date"] = pd.to_datetime(source_df["received_datetime"]).dt.normalize()
    elif "call_date" in source_df.columns:
        source_df["date"] = pd.to_datetime(source_df["call_date"]).dt.normalize()
    else:
        source_df["date"] = pd.NaT

    source_df["record_id_hash"] = source_df.get("cad_number", pd.Series(source_df.index, index=source_df.index)).astype(str).apply(safe_hash)

    # Reconstruct classification_text
    note_cols = []
    for col in ["call_type_original_notes", "call_type_final_notes"]:
        if col in source_df.columns:
            s = source_df[col].where(source_df[col].notna(), "").astype(str).str.strip()
            s = s.mask(s.str.lower().isin({"", "nan", "none"}), "")
            note_cols.append(s)
            
    if note_cols:
        text_s = note_cols[0]
        for extra in note_cols[1:]:
            text_s = np.where((text_s != "") & (extra != ""), text_s + " | " + extra, text_s + extra)
        text_s = pd.Series(text_s, index=source_df.index).astype(str)
        text = text_s.mask(text_s == "", None)
    else:
        text = pd.Series(None, index=source_df.index)

    source_df["text_available"] = text.notna().astype(int)
    source_df["classification_text"] = text
    source_df["source_window"] = source_df["date"].apply(assign_source_window)

    # Populate matched_control_6day indicator matching the builder logic
    source_df["matched_control_6day"] = 0
    valid_dates = source_df["date"].notna()
    source_df.loc[valid_dates, "matched_control_6day"] = source_df.loc[valid_dates, "date"].dt.strftime("%Y-%m-%d").isin(DOW_CONTROL_DATES).astype(int)

    eligible_source = source_df[source_df["source_window"].notna() & (source_df["text_available"] == 1)].copy()
    eligible_count = len(eligible_source)
    print(f"  - Found {eligible_count} eligible source rows in CAD cache")

    # 2. Check if processed output file exists
    print("  [2/9] Loading processed output dataset...")
    if not DATA_PROCESSED_PATH.exists():
        errors.append(f"Processed output file does not exist: {DATA_PROCESSED_PATH}")
        # Make a dummy df so we can proceed with writing reports
        processed_df = pd.DataFrame(columns=["record_id_hash", "source_window", "call_date", "parse_status", "matched_control_6day"])
    else:
        processed_df = pd.read_csv(DATA_PROCESSED_PATH)
    processed_count = len(processed_df)
    print(f"  - Loaded {processed_count} processed rows")

    # 3. Check if cache file exists and load
    print("  [3/9] Loading cache JSONL...")
    cache_records = {}
    if CACHE_PATH.exists():
        with CACHE_PATH.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    cache_records[rec["record_id_hash"]] = rec
    cache_count = len(cache_records)
    print(f"  - Loaded {cache_count} cache JSONL records")

    # 4. Count successful classifications vs fallbacks
    print("  [4/9] Counting classifications and fallbacks...")
    processed_success = 0
    processed_fallback = 0
    if "parse_status" in processed_df.columns:
        processed_success = int((processed_df["parse_status"] == "success").sum())
        processed_fallback = int((processed_df["parse_status"] != "success").sum())
    
    cache_success = sum(1 for rec in cache_records.values() if rec.get("parse_status") == "success")
    cache_fallback = sum(1 for rec in cache_records.values() if rec.get("parse_status") != "success")

    # 5. Verify every processed hash maps to success, fallback, or explicit merge fallback
    print("  [5/9] Verifying provenance mapping...")
    mapped_success = 0
    mapped_cache_fallback = 0
    mapped_explicit_merge_fallback = 0
    unmapped_count = 0
    for idx, row in processed_df.iterrows():
        rid = row["record_id_hash"]
        p_status = row.get("parse_status")
        if rid in cache_records:
            c_status = cache_records[rid].get("parse_status")
            if c_status == "success":
                mapped_success += 1
            else:
                mapped_cache_fallback += 1
        else:
            if p_status == "fallback_default":
                mapped_explicit_merge_fallback += 1
            else:
                unmapped_count += 1
                errors.append(f"Row hash {rid} not in cache and does not have parse_status 'fallback_default' (has '{p_status}')")

    # 6. Verify uniqueness and privacy leaks
    print("  [6/9] Verifying uniqueness and privacy...")
    # Duplicate hashes
    duplicate_count = 0
    if "record_id_hash" in processed_df.columns:
        duplicate_count = int(processed_df["record_id_hash"].duplicated().sum())
        if duplicate_count > 0:
            errors.append(f"Duplicate record hashes found in processed output: {duplicate_count}")

    # Column names leak check
    sensitive_patterns = ["note", "text"]
    for col in processed_df.columns:
        if col == "text_available" or col == "classification_text_present_rate" or col == "matched_control_6day":
            continue
        if any(pat in col.lower() for pat in sensitive_patterns):
            errors.append(f"Privacy Leak: Sensitive column name found in processed output: '{col}'")

    # Values leak check (cell len > 150)
    for col in processed_df.columns:
        if processed_df[col].dtype == object:
            long_cells = processed_df[processed_df[col].astype(str).str.len() > 150]
            if not long_cells.empty:
                errors.append(f"Privacy Leak: Column '{col}' contains values exceeding 150 characters.")

    # 7. Verify date ranges and exclusivity
    print("  [7/9] Verifying date ranges and exclusivity...")
    window_exclusivity_ok = True
    if "call_date" in processed_df.columns and "source_window" in processed_df.columns:
        for idx, row in processed_df.iterrows():
            c_date_str = row["call_date"]
            if pd.isna(c_date_str):
                continue
            c_date = pd.Timestamp(c_date_str)
            assigned_win = row["source_window"]
            expected_win = assign_source_window(c_date)
            if assigned_win != expected_win:
                window_exclusivity_ok = False
                errors.append(f"Date range mismatch: Date {c_date_str} assigned to '{assigned_win}' but expected '{expected_win}'")

    # 8. Verify matched_control_6day indicator
    print("  [8/9] Verifying matched_control_6day indicator...")
    matched_control_6day_ok = True
    unique_control_dates = set()
    if "matched_control_6day" in processed_df.columns and "call_date" in processed_df.columns:
        for idx, row in processed_df.iterrows():
            c_date_str = row["call_date"]
            ind = row["matched_control_6day"]
            if pd.isna(c_date_str):
                continue
            should_be_1 = c_date_str in DOW_CONTROL_DATES
            if should_be_1 != (ind == 1):
                matched_control_6day_ok = False
                errors.append(f"matched_control_6day indicator mismatch for date {c_date_str}: got {ind}, expected {int(should_be_1)}")
            if ind == 1:
                unique_control_dates.add(c_date_str)
                
    # Check in source data to make sure it matches exactly 6 unique dates
    source_control_dates = source_df[source_df["matched_control_6day"] == 1]["date"].dt.strftime("%Y-%m-%d").unique()
    source_unique_count = len(source_control_dates)
    if source_unique_count != 6:
        matched_control_6day_ok = False
        errors.append(f"matched_control_6day in source CAD data has {source_unique_count} unique dates, expected exactly 6: {sorted(source_control_dates)}")
    elif set(source_control_dates) != DOW_CONTROL_DATES:
        matched_control_6day_ok = False
        errors.append(f"matched_control_6day unique dates {sorted(source_control_dates)} do not match expected control dates {sorted(DOW_CONTROL_DATES)}")

    # Verify that matched_control_6day is not a source_window label
    if "source_window" in processed_df.columns:
        invalid_windows = processed_df[processed_df["source_window"] == "matched_control_6day"]
        if not invalid_windows.empty:
            matched_control_6day_ok = False
            errors.append("source_window contains 'matched_control_6day' as a window label (it must be a separate overlapping indicator only)")

    # Verify that reports do not double-count it
    memo_path = REPORTS_DIR / "orange_sky_first_order_dataset_memo.md"
    if memo_path.exists():
        memo_text = memo_path.read_text(encoding="utf-8")
        if "matched_control_6day" in memo_text.lower():
            # If it's listed under target windows or counts section as a source_window
            if re.search(r"-\s+\*\*matched_control_6day\*\*", memo_text, re.IGNORECASE):
                matched_control_6day_ok = False
                errors.append("Memo report contains 'matched_control_6day' listed as a target source window")

    # 9. Compute text richness summary
    print("  [9/9] Computing text richness summary...")
    hash_to_text = dict(zip(source_df["record_id_hash"], source_df["classification_text"]))
    processed_texts = []
    if "record_id_hash" in processed_df.columns:
        processed_texts = [hash_to_text.get(rid) for rid in processed_df["record_id_hash"]]
        
    non_empty_texts = [str(t) for t in processed_texts if pd.notna(t) and str(t).strip() != ""]
    text_present_rate = len(non_empty_texts) / len(processed_df) if len(processed_df) > 0 else 0.0
    text_lengths = [len(t) for t in non_empty_texts]
    if text_lengths:
        mean_len = float(np.mean(text_lengths))
        median_len = float(np.median(text_lengths))
        max_len = int(np.max(text_lengths))
    else:
        mean_len = 0.0
        median_len = 0.0
        max_len = 0

    audit_passed = len(errors) == 0

    # Write audit JSON
    audit_json = {
        "audit_passed": audit_passed,
        "eligible_source_rows": eligible_count,
        "processed_output_rows": processed_count,
        "cache_jsonl_rows": cache_count,
        "processed_success_count": processed_success,
        "processed_fallback_count": processed_fallback,
        "cache_success_count": cache_success,
        "cache_fallback_count": cache_fallback,
        "mapped_to_cache_success": mapped_success,
        "mapped_to_cache_fallback": mapped_cache_fallback,
        "mapped_to_explicit_merge_fallback": mapped_explicit_merge_fallback,
        "unmapped_count": unmapped_count,
        "no_duplicate_hashes": duplicate_count == 0,
        "no_raw_note_columns": len([e for e in errors if "Privacy Leak: Sensitive column name" in e]) == 0,
        "no_raw_note_length_exceeded": len([e for e in errors if "Privacy Leak: Column" in e and "exceeding 150 characters" in e]) == 0,
        "mutually_exclusive_windows": window_exclusivity_ok,
        "matched_control_6day_is_separate": matched_control_6day_ok,
        "source_matched_control_dates": sorted(list(source_control_dates)),
        "source_matched_control_dates_count": int(source_unique_count),
        "processed_sample_matched_control_dates": sorted(list(unique_control_dates)),
        "processed_sample_matched_control_dates_count": len(unique_control_dates),
        "classification_text_present_rate": text_present_rate,
        "classification_text_length_summary": {
            "mean": mean_len,
            "median": median_len,
            "max": max_len
        },
        "errors": errors
    }

    audit_json_path = OUTPUTS_DIR / "orange_sky_first_order_authenticity_audit.json"
    with audit_json_path.open("w", encoding="utf-8") as f:
        json.dump(audit_json, f, indent=2, ensure_ascii=False)
    print(f"  - Wrote audit JSON to {audit_json_path}")

    # Write audit MD report (Obsidian math must use dollar signs only!)
    errors_section = ""
    if errors:
        errors_section = "### Detected Issues\n\n" + "\n".join(f"- {err}" for err in errors)
    else:
        errors_section = "No errors or authenticity issues detected. The dataset has successfully passed the authenticity audit."

    md_report = f"""# September 2020 Orange Sky First-Order NLP Dataset Authenticity Audit Report

## 1. Summary of Audit Status

- **Audit Gate Status**: {"PASSED" if audit_passed else "FAILED"}
- **Audit Run Date (UTC)**: {pd.Timestamp.now(tz='UTC').isoformat()}
- **Schema Version**: `orange-sky-first-order-v0.2`
- **Prompt Version**: `first-order-taxonomy-v0.2`

## 2. Row Counts and Coverage

| Metric | Count |
|--------|-------|
| Eligible Source Rows from CAD Cache | ${eligible_count}$ |
| Processed Output Rows | ${processed_count}$ |
| Cache JSONL Rows | ${cache_count}$ |

## 3. Classification Results & Fallback Distribution

### Processed Output Dataset
- **Successful Classifications**: ${processed_success}$
- **Fallback/Default Classifications**: ${processed_fallback}$

### Cache JSONL Dataset
- **Successful Classifications**: ${cache_success}$
- **Fallback/Default Classifications**: ${cache_fallback}$

### Provenance Mapping Verification
- **Mapped to Cache Success**: ${mapped_success}$
- **Mapped to Cache Fallback**: ${mapped_cache_fallback}$
- **Mapped to Explicit Merge Fallback**: ${mapped_explicit_merge_fallback}$
- **Unmapped/Invalid Provenance Rows**: ${unmapped_count}$

## 4. Integrity and Privacy Verification

- **Duplicate Hash Verification**: {"Pass" if duplicate_count == 0 else "Fail"} (Hashed IDs must be unique. Found ${duplicate_count}$ duplicate hashes.)
- **Privacy Leak Column Check**: {"Pass" if not any("Privacy Leak: Sensitive column name" in e for e in errors) else "Fail"} (No raw note or sensitive text columns allowed in processed output.)
- **Privacy Leak Content Check**: {"Pass" if not any("exceeding 150 characters" in e for e in errors) else "Fail"} (No values exceeding 150 characters in any text column.)
- **Date Ranges and Exclusivity Verification**: {"Pass" if window_exclusivity_ok else "Fail"}
- **Matched Control Indicator Verification**: {"Pass" if matched_control_6day_ok else "Fail"}
  - Mutually exclusive `source_window` values are correct and do not include the overlapping indicator.
  - Source CAD matched control dates: {source_unique_count} unique dates ({sorted(list(source_control_dates))})
  - Processed output matched control dates: {len(unique_control_dates)} unique dates ({sorted(list(unique_control_dates))})

## 5. Classifier Text Richness Summary

- **Classification Text Present Rate**: ${text_present_rate * 100:.2f}\\%$
- **Classification Text Lengths**:
  - **Mean Length**: ${mean_len:.2f}$ characters
  - **Median Length**: ${median_len:.1f}$ characters
  - **Max Length**: ${max_len}$ characters

## 6. Audit Log/Errors

{errors_section}
"""

    # Scan md_report to ensure no backslash math delimiters (double check)
    if re.search(r"\\\(|\\\[|\\\)|\\\]", md_report):
        print("  [ERROR] Forbidden math delimiters found in generated markdown report text. Fixing...")
        md_report = re.sub(r"\\\(", "$", md_report)
        md_report = re.sub(r"\\\)", "$", md_report)
        md_report = re.sub(r"\\\[", "$$", md_report)
        md_report = re.sub(r"\\\]", "$$", md_report)

    audit_md_path = REPORTS_DIR / "orange_sky_first_order_authenticity_audit.md"
    audit_md_path.write_text(md_report, encoding="utf-8")
    print(f"  - Wrote audit report MD to {audit_md_path}")

    if not audit_passed:
        print("\n[FAIL] Authenticity audit failed with errors:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("\n[PASS] All authenticity checks passed successfully!")
    return 0

if __name__ == "__main__":
    sys.exit(run_authenticity_audit())
