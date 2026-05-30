import pandas as pd
import hashlib
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_CSV = PROJECT_ROOT / "pilot_911_dv" / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset" / "data" / "processed" / "orange_sky_first_order_labels_hashed_no_text.csv"
SOURCE_SOC_DIR = PROJECT_ROOT / "pilot_911_dv" / "source_data" / "socrata" / "sf_2zdj-bwza"

# Salt used for hashing
HASH_SALT = "pilot_911_dv_orange_sky_first_order_v0_1"

def safe_hash(value):
    raw = f"{HASH_SALT}|{value}".encode("utf-8", errors="replace")
    return hashlib.sha256(raw).hexdigest()[:24]

def main():
    print("Loading processed labels...")
    df_proc = pd.read_csv(PROCESSED_CSV)
    unclass = df_proc[df_proc["dv_nlp_label"] == "not_classifiable"].copy()
    print(f"Total unclassifiable records: {len(unclass)}")
    
    # Load raw CAD calls for 2020
    print("Loading raw 2020 CAD calls...")
    raw_calls = []
    for path in sorted(SOURCE_SOC_DIR.glob("2020/calls_2020*.json")):
        print(f"  Reading {path.name}...")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            raw_calls.extend(data)
    
    df_raw = pd.DataFrame(raw_calls)
    print(f"Loaded {len(df_raw)} raw CAD records.")
    
    # Drop duplicates
    if "cad_number" in df_raw.columns:
        df_raw = df_raw.drop_duplicates(subset=["cad_number"])
    else:
        df_raw = df_raw.drop_duplicates()
    print(f"Unique raw CAD records: {len(df_raw)}")
    
    # Hash cad_number in raw
    print("Hashing raw cad_numbers...")
    df_raw["record_id_hash"] = df_raw["cad_number"].apply(safe_hash)
    
    # Merge
    print("Merging raw codes with unclassifiable...")
    merged = unclass.merge(df_raw[["record_id_hash", "call_type_original", "call_type_final", "priority_original", "priority_final", "agency", "disposition", "sensitive_call"]], on="record_id_hash", how="inner")
    print(f"Merged successfully: {len(merged)} matches.")
    
    # Value counts
    print("\nTop 20 call_type_original for unclassifiable:")
    print(merged["call_type_original"].value_counts().head(20))
    
    print("\nTop 20 call_type_final for unclassifiable:")
    print(merged["call_type_final"].value_counts().head(20))
    
    print("\nDV-related codes in unclassifiable original:")
    dv_orig = merged[merged["call_type_original"].astype(str).str.contains("DV", case=False, na=False)]
    print(dv_orig["call_type_original"].value_counts())
    
    print("\nDV-related codes in unclassifiable final:")
    dv_fin = merged[merged["call_type_final"].astype(str).str.contains("DV", case=False, na=False)]
    print(dv_fin["call_type_final"].value_counts())
    
    print("\nSensitive call flag in unclassifiable:")
    print(merged["sensitive_call"].value_counts(dropna=False))

if __name__ == "__main__":
    main()
