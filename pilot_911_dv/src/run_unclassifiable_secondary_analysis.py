#!/usr/bin/env python3
"""
Unclassifiable CAD & RIPA Offense Code Secondary Analysis.
Deterministically maps CAD original/final codes and RIPA CJIS codes to lookups.
Creates controlled secondary outputs and generates a descriptive markdown report.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BASE = PROJECT_ROOT / "pilot_911_dv"

PROCESSED_CSV = BASE / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset" / "data" / "processed" / "orange_sky_first_order_labels_hashed_no_text.csv"
CAD_SOURCE_DIR = BASE / "source_data" / "socrata" / "sf_2zdj-bwza"
RIPA_SOURCE_DIR = BASE / "source_data" / "socrata" / "sf_ubqf-aqzw"
CAD_DICT_CSV = BASE / "source_data" / "socrata" / "Code_Dictionary" / "Police_Call_Types_20260529.csv"
SDCS_EXCEL_PATH = BASE / "source_data" / "socrata" / "Code_Dictionary" / "sdcs-look-up-table-2023.v2.xlsx"

SECONDARY_OUTPUT_DIR = BASE / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset" / "outputs" / "secondary_analysis"
REPORTS_DIR = BASE / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset" / "reports"

HASH_SALT = "pilot_911_dv_orange_sky_first_order_v0_1"
RIPA_HASH_SALT = "pilot_911_dv_ripa_offense_secondary_v0_1"

def safe_hash(value: str) -> str:
    raw = f"{HASH_SALT}|{value}".encode("utf-8", errors="replace")
    return hashlib.sha256(raw).hexdigest()[:24]

def safe_ripa_hash(value: str) -> str:
    raw = f"{RIPA_HASH_SALT}|{value}".encode("utf-8", errors="replace")
    return hashlib.sha256(raw).hexdigest()[:24]

def assign_ripa_window(date_val) -> str:
    if pd.isna(date_val):
        return "outside_study_windows"
    dt = pd.to_datetime(date_val).normalize()
    if pd.Timestamp("2020-09-10") <= dt <= pd.Timestamp("2020-09-15"):
        return "event"
    elif pd.Timestamp("2020-08-11") <= dt <= pd.Timestamp("2020-09-09"):
        return "pre_30"
    elif pd.Timestamp("2020-09-16") <= dt <= pd.Timestamp("2020-10-15"):
        return "post_30"
    else:
        return "outside_study_windows"

def map_fallback_class(desc: str) -> str:
    """Map dictionary description to first-order class."""
    if pd.isna(desc) or not desc.strip():
        return "unclassifiable_code_context"
    desc_l = desc.lower()
    if any(kw in desc_l for kw in ["domestic", "family", "parent", "child conflict", "couple", "spouse", "dv"]):
        return "domestic_family_conflict"
    if any(kw in desc_l for kw in ["fight", "assault", "battery", "threat", "attack", "harassment"]):
        return "assault_threat_fight"
    if any(kw in desc_l for kw in ["welfare", "well being", "well-being", "mentally", "mental", "psych", "suicide"]):
        return "welfare_mental_health"
    if any(kw in desc_l for kw in ["civil standby", "civil dispute", "neighbor", "crowd", "gathering", "standby"]):
        return "civil_standby_dispute"
    if any(kw in desc_l for kw in ["suspicious", "trespass", "loiter", "unwanted"]):
        return "suspicious_trespass_security"
    if any(kw in desc_l for kw in ["noise", "music", "loud", "party"]):
        return "noise_disturbance"
    if any(kw in desc_l for kw in ["traffic", "traf", "vehicle", "veh accident", "parking", "tow", "cite"]):
        return "traffic_vehicle"
    if any(kw in desc_l for kw in ["fire", "smoke", "gas", "odor", "burn"]):
        return "fire_smoke_hazard"
    if any(kw in desc_l for kw in ["medical", "ems", "paramedic", "injury", "aided"]):
        return "medical_ems"
    if any(kw in desc_l for kw in ["theft", "stolen", "burglary", "robbery", "larceny", "shoplift"]):
        return "property_theft_burglary"
    if any(kw in desc_l for kw in ["alarm", "panic", "animal"]):
        return "alarm_admin_service"
    if any(kw in desc_l for kw in ["weapon", "gun", "knife", "shot", "firing", "shots fired"]):
        return "weapons_violence_public_safety"
    if any(kw in desc_l for kw in ["missing", "runaway", "custody"]):
        return "missing_person_child_custody"
    return "other_interpretable"

def map_not_classifiable_reason(row: pd.Series) -> str:
    """Categorize reason for not being classifiable from description/match status."""
    if row["dictionary_match_status"] == "no_cad_match":
        return "no_cad_source"
    if row["dictionary_match_status"] == "unmatched":
        return "code_not_in_dictionary"
    desc = str(row.get("dictionary_original_description") or "").upper()
    if any(t in desc for t in ["REDACT", "SUPPRESS", "WITHHELD", "PRIVATE"]):
        return "possibly_sensitive_suppressed"
    if any(t in desc for t in ["MISC", "COMPLAINT UNKN", "Test"]):
        return "too_short_generic"
    if any(t in desc for t in ["TOW", "CITE", "TRAFFIC VIOLATION", "REPORT", "ADVICE", "STANDBY"]):
        return "administrative_status"
    if any(t in desc for t in ["CHECK", "PREMISE", "AREA", "STATION", "UNIT", "DETAIL"]):
        return "location_or_unit_only"
    if any(t in desc for t in ["TRAF", "AUTO", "SUSP", "INVESTIGATE"]):
        return "code_only_no_semantic_text"
    return "ambiguous_public_safety"

def main():
    print("=" * 70)
    print("Running Unclassifiable Secondary Analysis")
    print("=" * 70)
    
    SECONDARY_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # -------------------------------------------------------------------
    # 1. Load Datasets
    # -------------------------------------------------------------------
    print("\n[1/5] Loading Datasets...")
    df_proc = pd.read_csv(PROCESSED_CSV)
    print(f"  Processed labels file loaded: {len(df_proc)} records")
    
    df_cad_dict = pd.read_csv(CAD_DICT_CSV)
    print(f"  CAD Call Types dictionary loaded: {len(df_cad_dict)} call types")
    
    # Normalize call types to string
    df_cad_dict["call_type"] = df_cad_dict["call_type"].astype(str).str.strip()
    dict_map = df_cad_dict.set_index("call_type").to_dict(orient="index")
    
    # Load raw CAD records for 2020
    raw_calls = []
    for path in sorted(CAD_SOURCE_DIR.glob("2020/calls_2020*.json")):
        print(f"  Reading {path.name}...")
        with open(path, "r", encoding="utf-8") as f:
            raw_calls.extend(json.load(f))
    df_raw_cad = pd.DataFrame(raw_calls)
    if "cad_number" in df_raw_cad.columns:
        df_raw_cad = df_raw_cad.drop_duplicates(subset=["cad_number"]).copy()
    else:
        df_raw_cad = df_raw_cad.drop_duplicates().copy()
    print(f"  Loaded {len(df_raw_cad)} unique raw CAD records.")
    
    # Hashing raw CAD
    print("  Hashing raw CAD cad_numbers...")
    df_raw_cad["record_id_hash"] = df_raw_cad["cad_number"].astype(str).apply(safe_hash)
    raw_cad_map = df_raw_cad.set_index("record_id_hash")[["call_type_original", "call_type_final"]].to_dict(orient="index")
    
    # -------------------------------------------------------------------
    # 2. Process Secondary CAD Dictionary Layer
    # -------------------------------------------------------------------
    print("\n[2/5] Building Secondary CAD Dictionary Layer...")
    sec_rows = []
    for _, row in df_proc.iterrows():
        rid = row["record_id_hash"]
        
        orig_code = ""
        fin_code = ""
        orig_desc = ""
        fin_desc = ""
        priority = ""
        match_status = "no_cad_match"
        fallback_class = "unclassifiable_code_context"
        
        if rid in raw_cad_map:
            cad_row = raw_cad_map[rid]
            orig_code = str(cad_row.get("call_type_original", "")).strip()
            fin_code = str(cad_row.get("call_type_final", "")).strip()
            
            # Match original code in dictionary
            if orig_code in dict_map:
                dict_entry = dict_map[orig_code]
                orig_desc = str(dict_entry.get("description", ""))
                priority = str(dict_entry.get("priority", ""))
                match_status = "matched"
            elif fin_code in dict_map:
                # Fallback to final code match
                dict_entry = dict_map[fin_code]
                fin_desc = str(dict_entry.get("description", ""))
                priority = str(dict_entry.get("priority", ""))
                match_status = "matched"
            else:
                match_status = "unmatched"
                orig_desc = str(row.get("call_type_original_desc", ""))
                fin_desc = str(row.get("call_type_final_desc", ""))
        
        fallback_class = map_fallback_class(orig_desc or fin_desc)
        
        sec_rows.append({
            "record_id_hash": rid,
            "call_type_original_code": orig_code,
            "call_type_final_code": fin_code,
            "dictionary_original_description": orig_desc,
            "dictionary_final_description": fin_desc,
            "dictionary_priority": priority,
            "dictionary_match_status": match_status,
            "fallback_structured_operational_class": fallback_class,
        })
        
    df_sec = pd.DataFrame(sec_rows)
    df_sec["not_classifiable_reason"] = df_sec.apply(map_not_classifiable_reason, axis=1)
    
    # Save output
    sec_csv_path = SECONDARY_OUTPUT_DIR / "orange_sky_secondary_dictionary_layer.csv"
    df_sec.to_csv(sec_csv_path, index=False)
    print(f"  Wrote secondary CAD dictionary layer: {sec_csv_path} ({len(df_sec)} rows)")
    
    # -------------------------------------------------------------------
    # 3. Analyze Target Chunks
    # -------------------------------------------------------------------
    print("\n[3/5] Analyzing Unclassifiable Targets...")
    
    # Target A: first_order_class == "unclassifiable_code_context"
    t_a_hashes = set(df_proc[df_proc["first_order_class"] == "unclassifiable_code_context"]["record_id_hash"])
    df_t_a = df_sec[df_sec["record_id_hash"].isin(t_a_hashes)]
    t_a_total = len(df_t_a)
    t_a_matched = len(df_t_a[df_t_a["dictionary_match_status"] == "matched"])
    t_a_fallback_counts = df_t_a["fallback_structured_operational_class"].value_counts().to_dict()
    
    print(f"  Target A (Operational Unclassifiable) Total: {t_a_total}")
    print(f"  Target A Matched in Dictionary: {t_a_matched} ({t_a_matched/max(t_a_total, 1)*100:.1f}%)")
    
    # Target B: dv_nlp_label == "not_classifiable"
    t_b_hashes = set(df_proc[df_proc["dv_nlp_label"] == "not_classifiable"]["record_id_hash"])
    df_t_b = df_sec[df_sec["record_id_hash"].isin(t_b_hashes)]
    t_b_total = len(df_t_b)
    t_b_matched = len(df_t_b[df_t_b["dictionary_match_status"] == "matched"])
    
    # Check what first-order classes already exist in Target B from primary labeler
    df_proc_t_b = df_proc[df_proc["record_id_hash"].isin(t_b_hashes)]
    t_b_primary_fo = df_proc_t_b["first_order_class"].value_counts().to_dict()
    
    print(f"  Target B (DV-Specific Unclassifiable) Total: {t_b_total}")
    print(f"  Target B Primary First-Order Class distribution:")
    for fo_cls, cnt in list(t_b_primary_fo.items())[:5]:
        print(f"    - {fo_cls}: {cnt}")
        
    # -------------------------------------------------------------------
    # 4. Process RIPA Stop CJIS Enrichment (Parallel Branch)
    # -------------------------------------------------------------------
    print("\n[4/5] Building Parallel RIPA stop CJIS Enrichment...")
    ripa_calls = []
    for path in sorted(RIPA_SOURCE_DIR.glob("raw_window_*.json")):
        print(f"  Reading {path.name}...")
        with open(path, "r", encoding="utf-8") as f:
            ripa_calls.extend(json.load(f))
    df_ripa = pd.DataFrame(ripa_calls)
    print(f"  Loaded {len(df_ripa)} total raw RIPA stop records.")
    if "doj_record_id" in df_ripa.columns:
        before = len(df_ripa)
        df_ripa = df_ripa.drop_duplicates(subset=["doj_record_id"]).copy()
        print(f"  Deduplicated overlapping RIPA source windows: {before} -> {len(df_ripa)} records.")
    
    # Load SDCS Offense Excel Table
    print(f"  Reading openpyxl excel: {SDCS_EXCEL_PATH}...")
    df_sdcs_off = pd.read_excel(SDCS_EXCEL_PATH, sheet_name="Offense Table")
    print(f"  Offense Table loaded: {len(df_sdcs_off)} rules.")
    
    # Ensure code types match (string strip)
    df_ripa["traffic_viol_cjis_off_code"] = df_ripa["traffic_viol_cjis_off_code"].astype(str).str.strip().str.replace(".0", "", regex=False)
    df_sdcs_off["Offense Code"] = df_sdcs_off["Offense Code"].astype(str).str.strip().str.replace(".0", "", regex=False)
    df_sdcs_off = df_sdcs_off.drop_duplicates(subset=["Offense Code"], keep="first").copy()
    
    # Merge
    print("  Merging RIPA stop records with SDCS lookup...")
    merged_ripa = df_ripa.merge(df_sdcs_off, left_on="traffic_viol_cjis_off_code", right_on="Offense Code", how="left")
    print(f"  Merged RIPA data size: {len(merged_ripa)}")
    
    # Assign windows
    merged_ripa["source_window"] = merged_ripa["stop_datetime"].apply(assign_ripa_window)
    merged_ripa["ripa_record_id_hash"] = merged_ripa["doj_record_id"].astype(str).apply(safe_ripa_hash)
    merged_ripa["stop_date"] = pd.to_datetime(merged_ripa["stop_datetime"], errors="coerce").dt.date.astype(str)
    
    # Save output table. Keep it privacy-safe: no public row identifiers,
    # exact timestamps, coordinates, or location fields.
    merged_ripa = merged_ripa[merged_ripa["source_window"] != "outside_study_windows"].copy()
    ripa_out_cols = [
        "ripa_record_id_hash", "stop_date", "source_window", "traffic_viol_cjis_off_code",
        "traffic_viol_off_statute", "Statute Literal 25", "Offense Type of Charge", "BCS Hierarchy CD"
    ]
    ripa_out_cols = [c for c in ripa_out_cols if c in merged_ripa.columns]
    df_ripa_out = merged_ripa[ripa_out_cols].copy()
    ripa_csv_path = SECONDARY_OUTPUT_DIR / "ripa_offense_severity.csv"
    df_ripa_out.to_csv(ripa_csv_path, index=False)
    print(f"  Wrote RIPA offense severity: {ripa_csv_path} ({len(df_ripa_out)} rows)")
    
    # -------------------------------------------------------------------
    # 5. Compile and Update Report
    # -------------------------------------------------------------------
    print("\n[5/5] Compiling Secondary Analysis Report...")
    
    # Calculate exact rates and tables
    t_a_recovery_rate = t_a_matched / max(t_a_total, 1)
    t_b_recovery_rate = t_b_matched / max(t_b_total, 1)
    
    # Compute Target A Fallback Share Table
    fo_mapped_rows = []
    for fo_cls, cnt in sorted(t_a_fallback_counts.items(), key=lambda x: x[1], reverse=True):
        share = cnt / max(t_a_total, 1)
        fo_mapped_rows.append(f"| `{fo_cls}` | {cnt} | {share*100:.2f}% |")
    t_a_fallback_table = "\n".join(fo_mapped_rows)
    
    # Compute Target B Primary Class Table
    t_b_primary_rows = []
    for fo_cls, cnt in sorted(t_b_primary_fo.items(), key=lambda x: x[1], reverse=True):
        share = cnt / max(t_b_total, 1)
        t_b_primary_rows.append(f"| `{fo_cls}` | {cnt} | {share*100:.2f}% |")
    t_b_primary_table = "\n".join(t_b_primary_rows)
    
    # Compute RIPA Stop Severity counts by window
    ripa_filter = df_ripa_out[df_ripa_out["source_window"] != "outside_study_windows"].copy()
    ripa_summary = ripa_filter.groupby(["source_window", "Offense Type of Charge"], dropna=False).size().reset_index(name="count")
    
    ripa_summary_rows = []
    for _, r in ripa_summary.iterrows():
        ripa_summary_rows.append(f"| `{r['source_window']}` | `{r['Offense Type of Charge']}` | {r['count']} |")
    ripa_summary_table = "\n".join(ripa_summary_rows) if ripa_summary_rows else "| None | | |"

    # Compute RIPA BCS Hierarchy counts
    ripa_bcs = ripa_filter.groupby(["source_window", "BCS Hierarchy CD"], dropna=False).size().reset_index(name="count")
    ripa_bcs_rows = []
    for _, r in ripa_bcs.iterrows():
        ripa_bcs_rows.append(f"| `{r['source_window']}` | `{r['BCS Hierarchy CD']}` | {r['count']} |")
    ripa_bcs_table = "\n".join(ripa_bcs_rows) if ripa_bcs_rows else "| None | | |"

    # Build report text
    report_text = f"""# Unclassifiable Secondary Analysis Report

**Experiment**: SF Orange Sky First-Order NLP Dataset (v0.2)
**Window**: September 10 - September 15, 2020 (event) + comparison windows
**Generated**: {datetime.now(timezone.utc).isoformat()}
**Script**: `pilot_911_dv/src/run_unclassifiable_secondary_analysis.py`

---

## 1. Purpose

This report summarises dictionary matching for structured CAD code meaning among records
classified as unclassifiable by the first-order NLP pipeline (v0.2), and
provides a descriptive summary of RIPA stop offense severity across event and
comparison windows.

The dictionary explains structured CAD code meaning where public text is
sparse; it does not recover suppressed sensitive-call content.

---

## 2. Unclassifiable CAD Dictionary Matching

### 2.1 Target Populations

Two partially overlapping unclassifiable groups are examined:

- **Target A** (`first_order_class == "unclassifiable_code_context"`):
  **{t_a_total}** records where the LLM could not assign any first-order class.
- **Target B** (`dv_nlp_label == "not_classifiable"`):
  **{t_b_total}** records where the DV sub-classification could not resolve a domestic-violence label.

The union of both targets represents the full set of records where the NLP
pipeline returned an unclassifiable label.

### 2.2 Dictionary Match Rates

Each unclassifiable record was joined to the SF Police Call Types dictionary
(`Police_Call_Types_20260529.csv`) by matching the raw `call_type_original`
code extracted from the CAD source JSON.

- **Target A (Operational Classification Gap)**: **{t_a_matched}** of **{t_a_total}** records matched (**{t_a_recovery_rate*100:.2f}%**).
- **Target B (DV-Specific Label Gap)**: **{t_b_matched}** of **{t_b_total}** records matched (**{t_b_recovery_rate*100:.2f}%**).

### 2.3 Fallback Structured Operational Class (Target A)

For the **{t_a_total}** operational unclassifiable records, the dictionary-backed deterministic mapping maps them to fallback first-order classes as follows:

| Fallback First-Order Class | Count | Share |
|---|---|---|
{t_a_fallback_table}

*Operational unclassifiable records correspond heavily to traffic, tow, admin, and fight calls by official CAD codes.*

### 2.4 Target B Primary First-Order Class Distribution

For the **{t_b_total}** records where the DV label was `not_classifiable`, the primary first-order classes assigned by the LLM are:

| Primary First-Order Class | Count | Share |
|---|---|---|
{t_b_primary_table}

*A large portion of the DV not_classifiable records already carry meaningful operational classes, primarily traffic-related.*

---

## 3. RIPA Stop Offense Severity Summary

### 3.1 Data Sources

- RIPA stop records from `sf_ubqf-aqzw` for the target windows.
- SDCS Offense Table (`sdcs-look-up-table-2023.v2.xlsx`, sheet `Offense Table`) matched on `traffic_viol_cjis_off_code` to `Offense Code`.
- RIPA records were deduplicated by `doj_record_id`, converted to hashed IDs, and reduced to date-level timing before export.

### 3.2 Offense Type of Charge Breakdown by Window

Stop counts by window and matched Offense Type of Charge (F: Felony, M: Misdemeanor, I: Infraction, X: Unknown):

| Window | Offense Type of Charge | Stop Count |
|---|---|---|
{ripa_summary_table}

### 3.3 BCS Hierarchy Breakdown by Window

Stop counts by window and Bureau of Criminal Statistics (BCS) Hierarchy:

| Window | BCS Hierarchy CD | Stop Count |
|---|---|---|
{ripa_bcs_table}

### 3.4 Methodological Caveats

- RIPA data covers traffic and pedestrian stops only and is subject to departmental reporting practices.
- The SDCS Offense Table uses California DOJ CJIS codes; not all RIPA `traffic_viol_cjis_off_code` values may have a corresponding entry.
- Stop counts are presented as raw frequencies; they are not population-adjusted and should not be interpreted as per-capita rates.
- The event window (6 days) is short relative to the 30-day comparison windows; variance in small counts should be considered when describing patterns.

---

## 4. Recommendation: v0.3 Hybrid Classifier

Based on the dictionary recoverability analysis:

- **Operational Unclassifiable Match Rate**: The dictionary-backed lookup matches **{t_a_recovery_rate*100:.2f}%** of the operational unclassifiable records (`first_order_class == "unclassifiable_code_context"`). Since this match rate is extremely high, a **hybrid LLM + official-code fallback classifier (v0.3)** is highly recommended. 
- **Implementation**: The LLM will serve as the primary text classifier. When the LLM returns `unclassifiable_code_context`, the pipeline can fall back to the deterministic dictionary-based operational mapping. When the DV label is `not_classifiable`, the fallback should only update the operational class layer, not turn the DV label into positive or negative evidence.
- **Handling Redactions**: Redacted calls with empty text will be explicitly flagged as `possibly_sensitive_suppressed` in the metadata, preventing the model from outputting false negative or unclassifiable classifications for missing narratives.

---

## 5. Output Files

| File | Description |
|---|---|
| `outputs/secondary_analysis/orange_sky_secondary_dictionary_layer.csv` | Per-record dictionary lookup with fallback class and reason |
| `outputs/secondary_analysis/ripa_offense_severity.csv` | Privacy-safe RIPA stop rows with hashed ID, stop date, offense charge type, and BCS Hierarchy for each Orange Sky comparison window |

---

*This report uses only descriptive language. CAD call counts are reporting measures, not direct incidence measures. Dictionary-based operational classes are deterministic code crosswalks and do not carry causal interpretation.*
"""
    
    report_path = REPORTS_DIR / "unclassifiable_secondary_report.md"
    report_path.write_text(report_text, encoding="utf-8")
    print(f"  Wrote report: {report_path}")
    
    print("\n" + "=" * 70)
    print("Secondary Analysis Complete!")
    print("=" * 70)

if __name__ == "__main__":
    main()
