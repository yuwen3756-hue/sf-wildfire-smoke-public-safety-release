from __future__ import annotations

import json
import zipfile
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
INTERIM_DIR = PROJECT_ROOT / "data" / "interim"
METADATA_DIR = PROJECT_ROOT / "data" / "metadata"

def ensure_dirs():
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)

def load_json_raw(path: Path) -> pd.DataFrame:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return pd.DataFrame(data)

def clean_sf():
    print("Cleaning San Francisco CAD Calls...")
    raw_path = RAW_DIR / "sf_calls_raw.json"
    df = load_json_raw(raw_path)
    
    # Standardize column types and format
    df["date"] = pd.to_datetime(df["received_datetime"], errors="coerce")
    df["sensitive_call"] = df["sensitive_call"].fillna(False).astype(bool)
    
    # Save to interim
    out_path = INTERIM_DIR / "sf_calls_clean.csv"
    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"Cleaned SF calls: {len(df)} rows. Saved to {out_path.name}")
    return df.columns.tolist()

def clean_dallas():
    print("Cleaning Dallas Bulk Narratives...")
    raw_path = RAW_DIR / "dallas_narratives_raw.json"
    df = load_json_raw(raw_path)
    
    # Standardize column types
    if "offensedate" in df.columns:
        df["date"] = pd.to_datetime(df["offensedate"], errors="coerce")
        
    out_path = INTERIM_DIR / "dallas_narratives_clean.csv"
    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"Cleaned Dallas narratives: {len(df)} rows. Saved to {out_path.name}")
    return df.columns.tolist()

def clean_austin():
    print("Cleaning Austin CAD Incidents...")
    raw_path = RAW_DIR / "austin_cad_raw.json"
    df = load_json_raw(raw_path)
    
    # Standardize column types
    if "response_datetime" in df.columns:
        df["date"] = pd.to_datetime(df["response_datetime"], errors="coerce")
        
    out_path = INTERIM_DIR / "austin_cad_clean.csv"
    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"Cleaned Austin CAD: {len(df)} rows. Saved to {out_path.name}")
    return df.columns.tolist()

def clean_epa_aqi():
    print("Processing EPA daily AQI...")
    zip_path = RAW_DIR / "daily_aqi_by_county_2024.zip"
    
    # Find CSV name inside the zip
    with zipfile.ZipFile(zip_path, 'r') as z:
        csv_names = [name for name in z.namelist() if name.endswith('.csv')]
        if not csv_names:
            raise FileNotFoundError("No CSV file found inside the EPA zip archive")
        csv_name = csv_names[0]
        
        # Read directly from zip
        with z.open(csv_name) as f:
            df = pd.read_csv(f)
            df = df.rename(columns={"county Name": "County Name"})
            
    print(f"Total rows in EPA AQI: {len(df)}")
    
    # Filter for SF, California
    # Columns typically: 'State Name', 'County Name', 'Date', 'AQI', 'Category', 'Defining Parameter', etc.
    df_sf = df[(df["State Name"] == "California") & (df["County Name"] == "San Francisco")].copy()
    
    # Standardize column names and format
    df_sf["date"] = pd.to_datetime(df_sf["Date"], errors="coerce")
    
    # Sort by date
    df_sf = df_sf.sort_values("date")
    
    out_path = INTERIM_DIR / "sf_aqi_clean.csv"
    df_sf.to_csv(out_path, index=False, encoding="utf-8")
    print(f"Cleaned SF AQI: {len(df_sf)} rows. Saved to {out_path.name}")

def generate_schema_report(sf_cols: list[str], dal_cols: list[str], aus_cols: list[str]):
    ensure_dirs()
    
    # We identify unstructured text fields.
    # SF has call_type_original_notes.
    # Dallas has offensenarrative.
    # Austin does NOT have unstructured text fields (only categorical descriptions like initial_problem_description)
    report = {
        "san_francisco": {
            "timestamp_field": "received_datetime",
            "structured_call_type_field": "call_type_original_desc",
            "columns": sf_cols,
            "notes_field_present": "call_type_original_notes" in sf_cols,
            "notes_field_absent_reason": None if "call_type_original_notes" in sf_cols else "call_type_original_notes column missing"
        },
        "dallas": {
            "columns": dal_cols,
            "offensenarrative_present": "offensenarrative" in dal_cols,
            "offensenarrative_absent_reason": None if "offensenarrative" in dal_cols else "offensenarrative column missing"
        },
        "austin": {
            "columns": aus_cols,
            "text_fields": [], # Empty list since there are no unstructured narrative/notes fields
            "text_fields_absent_reason": "Austin CAD dataset only contains categorical problem descriptions (initial_problem_description, final_problem_description) and call_disposition_description, but no raw unstructured text narratives or notes."
        }
    }
    
    report_path = METADATA_DIR / "schema_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"Schema report written to {report_path}")

def main():
    ensure_dirs()
    sf_cols = clean_sf()
    dal_cols = clean_dallas()
    aus_cols = clean_austin()
    clean_epa_aqi()
    generate_schema_report(sf_cols, dal_cols, aus_cols)

if __name__ == "__main__":
    main()
