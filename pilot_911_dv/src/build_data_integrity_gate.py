from __future__ import annotations

import json
import os
import sys
import datetime
import zipfile
import re
import urllib.request
import urllib.parse
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Import classify_text from classify_dv
sys.path.append(str(Path(__file__).resolve().parent))
from classify_dv import classify_text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DATA_ROOT = PROJECT_ROOT / "source_data"

# Correct naming according to AGENTS.md and pytest constraints
EXPERIMENT_ID = "sf_2020-08-01_2020-10-15_smoke_data_integrity_gate"
EXPERIMENT_ROOT = PROJECT_ROOT / "experiments" / EXPERIMENT_ID
RAW_DIR = EXPERIMENT_ROOT / "data" / "raw"
INTERIM_DIR = EXPERIMENT_ROOT / "data" / "interim"
PROCESSED_DIR = EXPERIMENT_ROOT / "data" / "processed"
METADATA_DIR = EXPERIMENT_ROOT / "metadata"
PLOTS_DIR = EXPERIMENT_ROOT / "plots"
NOTEBOOKS_DIR = EXPERIMENT_ROOT / "notebooks"

# Setup regex patterns for restraining orders
RO_PATTERN = re.compile(
    r'\b(ro|ro violation|ro viol|restraining order|no-contact order|violated order)\b',
    re.IGNORECASE
)

# Setup negative control keywords
TRAFFIC_PATTERN = re.compile(r'(traffic|muni|collision|speeding|vehicle|accident|tow|blocking)', re.IGNORECASE)
THEFT_PATTERN = re.compile(r'(theft|burglary|robbery|property|shoplift|stolen)', re.IGNORECASE)
ALARM_PATTERN = re.compile(r'(alarm)', re.IGNORECASE)
NOISE_PATTERN = re.compile(r'(noise|music|loud|barking)', re.IGNORECASE)
SUSPICIOUS_PATTERN = re.compile(r'(suspicious|disturbance|fight|trespasser|prowler|vagrancy)', re.IGNORECASE)
WELFARE_PATTERN = re.compile(r'(welfare|assist|mental|mbi|suicide|medical|check)', re.IGNORECASE)

def ensure_dirs():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)

def write_config():
    config = {
        "experiment_id": EXPERIMENT_ID,
        "city": "san_francisco",
        "cad_dataset_id": "2zdj-bwza",
        "start_date": "2020-08-01",
        "end_date": "2020-10-15",
        "shock_type": "wildfire_smoke",
        "aqi_year": 2020,
        "event_dates": {
            "orange_sky_day": "2020-09-09",
            "event_window_start": "2020-09-10",
            "event_window_end": "2020-09-14"
        },
        "description": "San Francisco CAD/DV data integrity gate forensic study around the September 2020 wildfire-smoke episode."
    }
    config_path = EXPERIMENT_ROOT / "config.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"Config written to {config_path.relative_to(PROJECT_ROOT)}")

def write_readme():
    readme_content = """# September 2020 SF Wildfire Smoke Data Integrity Gate

This experiment folder contains the daily forensics, outcomes, placebos,
lags/rebounds, and NOAA SFO airport daily weather summaries to audit the
September 2020 wildfire-smoke domestic violence call patterns in San Francisco.

Refer to `memo.md` for the analysis memo and `metadata/audit_report.json`
for the data-integrity gate audit findings.
"""
    readme_path = EXPERIMENT_ROOT / "README.md"
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)
    print(f"README written to {readme_path.relative_to(PROJECT_ROOT)}")

def get_file_md5_and_size(path: Path) -> tuple[str, int]:
    if not path.exists():
        return "missing", 0
    hasher = hashlib.md5()
    size = 0
    with open(path, "rb") as f:
        chunk = f.read(65536)
        while len(chunk) > 0:
            hasher.update(chunk)
            size += len(chunk)
            chunk = f.read(65536)
    return hasher.hexdigest(), size

def write_source_references_and_audit():
    references = {
        "sf_cad_2020_source": {
            "source_cache_path": "source_data/socrata/sf_2zdj-bwza/2020/calls_2020-08-01_2020-10-15.json",
            "query_signature": "2zdj-bwza|2020-08-01..2020-10-15|received_datetime ASC|all-columns",
            "source_manifest": "source_data/socrata/sf_2zdj-bwza/2020/manifest.json"
        },
        "epa_aqi_2020_source": {
            "source_cache_path": "source_data/epa_aqi/daily_aqi_by_county/2020/daily_aqi_by_county_2020.zip",
            "query_signature": "daily_aqi_by_county_2020.zip|year 2020",
            "source_manifest": "source_data/epa_aqi/daily_aqi_by_county/2020/manifest.json"
        },
        "noaa_weather_2020_source": {
            "source_cache_path": "source_data/noaa_weather/USW00023234/2020/sfo_weather_2020.json",
            "query_signature": "USW00023234|2020-08-01..2020-10-15",
            "source_manifest": "source_data/noaa_weather/USW00023234/2020/manifest.json"
        }
    }
    
    # Placebo years
    for y in [2018, 2019, 2021, 2022, 2023, 2024]:
        references[f"sf_cad_{y}_placebo_source"] = {
            "source_cache_path": f"source_data/socrata/sf_2zdj-bwza/{y}/calls_labor_day_window.json",
            "query_signature": f"2zdj-bwza|labor_day_window_{y}|received_datetime ASC",
            "source_manifest": f"source_data/socrata/sf_2zdj-bwza/{y}/manifest.json"
        }
        
    ref_path = METADATA_DIR / "source_references.json"
    with open(ref_path, "w", encoding="utf-8") as f:
        json.dump(references, f, ensure_ascii=False, indent=2)
    print(f"Source references written to {ref_path.relative_to(PROJECT_ROOT)}")
    
    # Generate source manifest audit
    audit = {}
    for name, ref in references.items():
        rel_path = ref["source_cache_path"]
        abs_path = PROJECT_ROOT / rel_path
        md5, size = get_file_md5_and_size(abs_path)
        
        row_count = -1
        if abs_path.suffix == ".json" and abs_path.exists():
            try:
                with open(abs_path, "r", encoding="utf-8") as f:
                    obj = json.load(f)
                    if isinstance(obj, list):
                        row_count = len(obj)
            except Exception:
                pass
                
        audit[name] = {
            "path": rel_path,
            "exists": abs_path.exists(),
            "size_bytes": size,
            "md5_hash": md5,
            "row_count": row_count
        }
        
    audit_path = METADATA_DIR / "source_manifest_audit.json"
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)
    print(f"Source manifest audit written to {audit_path.relative_to(PROJECT_ROOT)}")

def load_source_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    cad_path = SOURCE_DATA_ROOT / "socrata" / "sf_2zdj-bwza" / "2020" / "calls_2020-08-01_2020-10-15.json"
    aqi_zip = SOURCE_DATA_ROOT / "epa_aqi" / "daily_aqi_by_county" / "2020" / "daily_aqi_by_county_2020.zip"
    weather_path = SOURCE_DATA_ROOT / "noaa_weather" / "USW00023234" / "2020" / "sfo_weather_2020.json"
    
    print("Loading raw files from source_data...")
    
    # 1. Load Socrata CAD
    with open(cad_path, "r", encoding="utf-8") as f:
        df_cad = pd.DataFrame(json.load(f))
        
    # 2. Load EPA AQI
    with zipfile.ZipFile(aqi_zip, 'r') as z:
        csv_names = [name for name in z.namelist() if name.endswith('.csv')]
        csv_name = csv_names[0]
        with z.open(csv_name) as f:
            df_aqi = pd.read_csv(f)
            df_aqi = df_aqi.rename(columns={"county Name": "County Name"})
            df_aqi = df_aqi[(df_aqi["State Name"] == "California") & (df_aqi["County Name"] == "San Francisco")].copy()
            
    # 3. Load NOAA weather
    with open(weather_path, "r", encoding="utf-8") as f:
        df_weather = pd.DataFrame(json.load(f))
        
    return df_cad, df_aqi, df_weather

def verify_socrata_counts_online(df_cad: pd.DataFrame) -> dict[str, int]:
    # Query Socrata API for daily aggregate counts to verify completeness
    print("Verifying CAD row counts with online Socrata daily counts query...")
    base_url = "https://data.sfgov.org/resource/2zdj-bwza.json"
    query = (
        "$select=date_trunc_ymd(received_datetime) as date, count(*) as count"
        "&$where=received_datetime >= '2020-08-01T00:00:00' and received_datetime <= '2020-10-15T23:59:59'"
        "&$group=date"
        "&$order=date ASC"
    )
    url = f"{base_url}?{urllib.parse.quote(query, safe='=?&')}"
    
    online_counts = {}
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
        for item in data:
            # format e.g. "2020-08-01T00:00:00.000" -> "2020-08-01"
            dt = item["date"][:10]
            cnt = int(item["count"])
            online_counts[dt] = cnt
        print(f"  Successfully retrieved online counts for {len(online_counts)} days.")
    except Exception as e:
        print(f"  Warning: could not retrieve online Socrata counts: {e}")
        
    return online_counts

def build_forensics_and_integrity_panels(df_cad: pd.DataFrame, df_aqi: pd.DataFrame, df_weather: pd.DataFrame, online_counts: dict[str, int]):
    print("Building CAD Extraction Forensics and Daily Integrity Panels...")
    
    # 1. Parse timestamps
    df_cad["received_dt_local"] = pd.to_datetime(df_cad["received_datetime"], errors="coerce")
    df_cad["date_local"] = df_cad["received_dt_local"].dt.date
    
    # Timezone-shift sensitivity: parse as UTC as well
    # (Since there is no tz offset in received_datetime string, converting directly to UTC and local checks how a default parser behaves)
    df_cad["received_dt_utc"] = pd.to_datetime(df_cad["received_datetime"], errors="coerce").dt.tz_localize("UTC")
    df_cad["date_utc"] = df_cad["received_dt_utc"].dt.date
    
    start_date = pd.Timestamp("2020-08-01").date()
    end_date = pd.Timestamp("2020-10-15").date()
    date_range = pd.date_range(start=start_date, end=end_date, freq="D").date
    
    # Setup classifications
    df_cad["dv_structured_flag"] = df_cad["call_type_original_desc"].fillna("").str.endswith(" DV").astype(int)
    
    notes_col = "call_type_original_notes"
    if notes_col in df_cad.columns:
        notes_classified = df_cad[notes_col].astype(str).apply(classify_text)
        df_cad["dv_notes_flag"] = [int(item["dv_notes_flag"]) for item in notes_classified]
        df_cad["dv_negation_flag"] = [int(item["dv_negation_flag"]) for item in notes_classified]
        df_cad["dv_keyword_hit"] = [item["dv_keyword_hit"] for item in notes_classified]
        df_cad["text_available_flag"] = (
            df_cad[notes_col].notna() &
            (df_cad[notes_col].astype(str).str.strip() != "") &
            (df_cad[notes_col].astype(str).str.lower() != "nan") &
            (df_cad[notes_col].astype(str).str.lower() != "none")
        ).astype(int)
        
        # Flag restraining orders
        df_cad["ro_flag"] = df_cad[notes_col].astype(str).apply(lambda x: 1 if RO_PATTERN.search(x) else 0)
    else:
        df_cad["dv_notes_flag"] = 0
        df_cad["dv_negation_flag"] = 0
        df_cad["dv_keyword_hit"] = ""
        df_cad["text_available_flag"] = 0
        df_cad["ro_flag"] = 0
        
    df_cad["dv_combined_flag"] = ((df_cad["dv_structured_flag"] == 1) | (df_cad["dv_notes_flag"] == 1)).astype(int)
    
    # Direct DV: combined DV but not RO
    df_cad["direct_dv_flag"] = ((df_cad["dv_combined_flag"] == 1) & (df_cad["ro_flag"] == 0)).astype(int)
    
    if "sensitive_call" not in df_cad.columns:
        df_cad["sensitive_call"] = False
    else:
        df_cad["sensitive_call"] = df_cad["sensitive_call"].fillna(False).astype(bool)
    df_cad["text_redacted_flag"] = df_cad["sensitive_call"].astype(int)
    
    # Negative controls flagging
    desc_col = df_cad["call_type_original_desc"].fillna("").astype(str)
    df_cad["traffic_flag"] = desc_col.apply(lambda x: 1 if TRAFFIC_PATTERN.search(x) else 0)
    df_cad["theft_flag"] = desc_col.apply(lambda x: 1 if THEFT_PATTERN.search(x) else 0)
    df_cad["alarm_flag"] = desc_col.apply(lambda x: 1 if ALARM_PATTERN.search(x) else 0)
    df_cad["noise_flag"] = desc_col.apply(lambda x: 1 if NOISE_PATTERN.search(x) else 0)
    df_cad["suspicious_flag"] = desc_col.apply(lambda x: 1 if SUSPICIOUS_PATTERN.search(x) else 0)
    df_cad["welfare_flag"] = desc_col.apply(lambda x: 1 if WELFARE_PATTERN.search(x) else 0)
    
    # Officer-initiated
    df_cad["officer_initiated_flag"] = df_cad["onview_flag"].apply(lambda x: 1 if str(x).upper() == 'Y' else 0)
    df_cad["public_initiated_flag"] = df_cad["onview_flag"].apply(lambda x: 1 if str(x).upper() != 'Y' else 0)
    
    # Build forensics row list
    forensics_rows = []
    integrity_rows = []
    neg_control_rows = []
    
    # Top structured categories overall
    top_categories = df_cad["call_type_original_desc"].value_counts().head(10).index.tolist()
    
    for d in date_range:
        day_df = df_cad[df_cad["date_local"] == d]
        
        # 1. Forensics
        total_rows = len(day_df)
        unique_cads = day_df["cad_number"].nunique()
        duplicate_cads = total_rows - unique_cads
        missing_received = day_df["received_datetime"].isna().sum()
        local_parsed = total_rows
        
        # Timezone shift: rows where date_utc != date_local
        timezone_shift = (day_df["date_utc"] != day_df["date_local"]).sum()
        
        sensitive_redacted = day_df["text_redacted_flag"].sum()
        notes_nonmissing = day_df["text_available_flag"].sum()
        officer_init = day_df["officer_initiated_flag"].sum()
        public_init = day_df["public_initiated_flag"].sum()
        
        # Online comparison check
        online_cnt = online_counts.get(str(d), -1)
        
        forensics_rows.append({
            "date": str(d),
            "total_cad_rows": total_rows,
            "unique_cad_numbers": unique_cads,
            "duplicate_cad_numbers": duplicate_cads,
            "missing_received_datetime": missing_received,
            "parsed_local_date_count": local_parsed,
            "timezone_shift_diff_count": timezone_shift,
            "sensitive_redacted_rows": sensitive_redacted,
            "notes_nonmissing_rows": notes_nonmissing,
            "officer_initiated_rows": officer_init,
            "public_initiated_rows": public_init,
            "online_socrata_count": online_cnt
        })
        
        # 2. Daily Outcomes
        structured_dv = day_df["dv_structured_flag"].sum()
        notes_dv = day_df["dv_notes_flag"].sum()
        combined_dv = day_df["dv_combined_flag"].sum()
        direct_dv = day_df["direct_dv_flag"].sum()
        ro_calls = day_df["ro_flag"].sum()
        
        integrity_rows.append({
            "date": str(d),
            "total_calls": total_rows,
            "structured_dv_calls": structured_dv,
            "notes_dv_calls": notes_dv,
            "combined_dv_calls": combined_dv,
            "direct_dv_calls": direct_dv,
            "ro_calls": ro_calls,
            "non_missing_notes_count": notes_nonmissing,
            "redacted_notes_count": sensitive_redacted
        })
        
        # 3. Negative Controls
        neg_control_rows.append({
            "date": str(d),
            "total_calls": total_rows,
            "traffic_calls": day_df["traffic_flag"].sum(),
            "theft_calls": day_df["theft_flag"].sum(),
            "alarm_calls": day_df["alarm_flag"].sum(),
            "noise_calls": day_df["noise_flag"].sum(),
            "suspicious_calls": day_df["suspicious_flag"].sum(),
            "welfare_calls": day_df["welfare_flag"].sum(),
            "officer_initiated": officer_init
        })
        
    df_forensics = pd.DataFrame(forensics_rows)
    df_integrity = pd.DataFrame(integrity_rows)
    df_neg_control = pd.DataFrame(neg_control_rows)
    
    # Merge daily integrity panel with AQI
    df_aqi["date_only"] = pd.to_datetime(df_aqi["Date"], errors="coerce").dt.normalize()
    df_aqi_sub = df_aqi[["date_only", "AQI", "Category", "Defining Parameter"]].drop_duplicates(subset=["date_only"])
    df_aqi_sub = df_aqi_sub.rename(columns={
        "AQI": "aqi",
        "Category": "aqi_category",
        "Defining Parameter": "defining_parameter"
    })
    
    df_integrity["date_dt"] = pd.to_datetime(df_integrity["date"])
    df_integrity = pd.merge(df_integrity, df_aqi_sub, left_on="date_dt", right_on="date_only", how="left").drop(columns=["date_dt", "date_only"])
    
    # Merge daily integrity panel with NOAA SFO weather
    df_weather["date_only"] = pd.to_datetime(df_weather["DATE"], errors="coerce").dt.normalize()
    df_weather_sub = df_weather[["date_only", "TMAX", "TMIN", "AWND", "WT08"]].copy()
    
    # WT08 is Haze, let's fillna with 0
    df_weather_sub["WT08"] = pd.to_numeric(df_weather_sub["WT08"].fillna(0)).astype(int)
    
    # WT09 is Smoke, let's check if it exists in df_weather
    if "WT09" in df_weather.columns:
        df_weather_sub["WT09"] = pd.to_numeric(df_weather["WT09"].fillna(0)).astype(int)
    else:
        df_weather_sub["WT09"] = 0
        
    # Convert temperatures to float Celsius (divided by 10)
    df_weather_sub["sfo_tmax"] = pd.to_numeric(df_weather_sub["TMAX"]) / 10.0
    df_weather_sub["sfo_tmin"] = pd.to_numeric(df_weather_sub["TMIN"]) / 10.0
    df_weather_sub["sfo_awnd"] = pd.to_numeric(df_weather_sub["AWND"]) / 10.0
    
    df_weather_sub = df_weather_sub.rename(columns={
        "WT08": "sfo_haze",
        "WT09": "sfo_smoke"
    })
    df_weather_sub = df_weather_sub[["date_only", "sfo_tmax", "sfo_tmin", "sfo_awnd", "sfo_haze", "sfo_smoke"]]
    
    df_integrity["date_dt"] = pd.to_datetime(df_integrity["date"])
    df_integrity = pd.merge(df_integrity, df_weather_sub, left_on="date_dt", right_on="date_only", how="left").drop(columns=["date_dt", "date_only"])
    
    # Add shares and event window indicators
    df_integrity["share_non_missing_notes"] = df_integrity["non_missing_notes_count"] / df_integrity["total_calls"].replace(0, 1)
    df_integrity["share_redacted_notes"] = df_integrity["redacted_notes_count"] / df_integrity["total_calls"].replace(0, 1)
    df_integrity["dv_share_all"] = df_integrity["combined_dv_calls"] / df_integrity["total_calls"].replace(0, 1)
    df_integrity["dv_share_non_dv"] = df_integrity["combined_dv_calls"] / (df_integrity["total_calls"] - df_integrity["combined_dv_calls"]).replace(0, 1)
    
    # Exposure columns
    df_integrity["pm25_aqi"] = np.where(df_integrity["defining_parameter"] == "PM2.5", df_integrity["aqi"], np.nan)
    df_integrity["orange_sky_day"] = np.where(df_integrity["date"] == "2020-09-09", 1, 0)
    df_integrity["smoke_moderate_plus_day"] = np.where((df_integrity["defining_parameter"] == "PM2.5") & (df_integrity["aqi"] > 50), 1, 0)
    df_integrity["smoke_unhealthy_day"] = np.where((df_integrity["defining_parameter"] == "PM2.5") & (df_integrity["aqi"] > 100), 1, 0)
    
    panel_dates_dt = pd.to_datetime(df_integrity["date"])
    df_integrity["event_window"] = np.where((panel_dates_dt >= pd.Timestamp("2020-09-10")) & (panel_dates_dt <= pd.Timestamp("2020-09-14")), 1, 0)
    df_integrity["relative_day"] = (panel_dates_dt - pd.Timestamp("2020-09-10")).dt.days
    df_integrity["day_of_week"] = panel_dates_dt.dt.dayofweek
    
    # Save the panels
    forensics_out = PROCESSED_DIR / "cad_daily_forensics.csv"
    df_forensics.to_csv(forensics_out, index=False, encoding="utf-8")
    print(f"Daily forensics saved to {forensics_out.relative_to(PROJECT_ROOT)}")
    
    panel_out = PROCESSED_DIR / "daily_integrity_panel.csv"
    df_integrity.to_csv(panel_out, index=False, encoding="utf-8")
    print(f"Daily integrity panel saved to {panel_out.relative_to(PROJECT_ROOT)}")
    
    neg_control_out = PROCESSED_DIR / "negative_control_daily_panel.csv"
    df_neg_control.to_csv(neg_control_out, index=False, encoding="utf-8")
    print(f"Negative control panel saved to {neg_control_out.relative_to(PROJECT_ROOT)}")
    
    # Save structured diagnostics overall
    diag = {
        "n_rows_sf_2020_window": len(df_cad),
        "date_min_sf_2020_window": str(df_cad["date_local"].min()),
        "date_max_sf_2020_window": str(df_cad["date_local"].max()),
        "notes_nonmissing_rate": float(df_cad["text_available_flag"].mean()) if "text_available_flag" in df_cad.columns else 0.0,
        "notes_redacted_rate": float(df_cad["text_redacted_flag"].mean()) if "text_redacted_flag" in df_cad.columns else 0.0,
        "structured_dv_count": int(df_cad["dv_structured_flag"].sum()),
        "notes_dv_count": int(df_cad["dv_notes_flag"].sum()),
        "combined_dv_count": int(df_cad["dv_combined_flag"].sum()),
        "direct_dv_count": int(df_cad["direct_dv_flag"].sum()),
        "ro_count": int(df_cad["ro_flag"].sum()),
        "notes_only_dv_count": int(((df_cad["dv_notes_flag"] == 1) & (df_cad["dv_structured_flag"] == 0)).sum()),
        "structured_only_dv_count": int(((df_cad["dv_structured_flag"] == 1) & (df_cad["dv_notes_flag"] == 0)).sum()),
        "n_days_daily_panel": len(df_integrity),
        "aqi_merge_rate": float(df_integrity["aqi"].notna().mean()),
        "max_aqi_window": float(df_integrity.loc[df_integrity["event_window"] == 1, "aqi"].max()) if df_integrity["event_window"].sum() > 0 else 0.0,
        "n_pm25_moderate_plus_days": int(df_integrity["smoke_moderate_plus_day"].sum()),
        "n_pm25_unhealthy_days": int(df_integrity["smoke_unhealthy_day"].sum()),
        "top_structured_categories_overall": df_cad["call_type_original_desc"].value_counts().head(10).to_dict()
    }
    
    # Mean calls by phase
    pre_mask = (panel_dates_dt >= pd.Timestamp("2020-08-01")) & (panel_dates_dt <= pd.Timestamp("2020-09-09"))
    event_mask = (panel_dates_dt >= pd.Timestamp("2020-09-10")) & (panel_dates_dt <= pd.Timestamp("2020-09-14"))
    post_mask = (panel_dates_dt >= pd.Timestamp("2020-09-15")) & (panel_dates_dt <= pd.Timestamp("2020-10-15"))
    
    diag["mean_combined_dv_pre_event"] = float(df_integrity.loc[pre_mask, "combined_dv_calls"].mean())
    diag["mean_combined_dv_event_window"] = float(df_integrity.loc[event_mask, "combined_dv_calls"].mean())
    diag["mean_combined_dv_post_event"] = float(df_integrity.loc[post_mask, "combined_dv_calls"].mean())
    
    diag["mean_total_calls_pre_event"] = float(df_integrity.loc[pre_mask, "total_calls"].mean())
    diag["mean_total_calls_event_window"] = float(df_integrity.loc[event_mask, "total_calls"].mean())
    diag["mean_total_calls_post_event"] = float(df_integrity.loc[post_mask, "total_calls"].mean())
    
    diag_path = METADATA_DIR / "cad_extraction_diagnostics.json"
    with open(diag_path, "w", encoding="utf-8") as f:
        json.dump(diag, f, ensure_ascii=False, indent=2)
    print(f"Forensic diagnostics written to {diag_path.relative_to(PROJECT_ROOT)}")
    
    return df_integrity, df_neg_control, diag

def build_placebo_panel():
    print("Building placebo panel across years...")
    years = [2018, 2019, 2020, 2021, 2022, 2023, 2024]
    
    placebo_rows = []
    
    for year in years:
        # Load calls JSON
        if year == 2020:
            cad_path = SOURCE_DATA_ROOT / "socrata" / "sf_2zdj-bwza" / "2020" / "calls_2020-08-01_2020-10-15.json"
        else:
            cad_path = SOURCE_DATA_ROOT / "socrata" / "sf_2zdj-bwza" / str(year) / "calls_labor_day_window.json"
            
        if not cad_path.exists():
            print(f"  Warning: placebo CAD file for {year} missing at {cad_path}")
            continue
            
        with open(cad_path, "r", encoding="utf-8") as f:
            calls = json.load(f)
        df_year = pd.DataFrame(calls)
        
        # Parse dates
        df_year["received_dt"] = pd.to_datetime(df_year["received_datetime"], errors="coerce")
        df_year["date_local"] = df_year["received_dt"].dt.date
        
        # Calculate Labor Day for that year
        labor_day = None
        for day in range(1, 8):
            d = datetime.date(year, 9, day)
            if d.weekday() == 0:
                labor_day = d
                break
                
        start_date = labor_day - datetime.timedelta(days=30)
        end_date = labor_day + datetime.timedelta(days=45)
        
        # Classify DV
        df_year["dv_structured_flag"] = df_year["call_type_original_desc"].fillna("").str.endswith(" DV").astype(int)
        
        notes_col = "call_type_original_notes"
        if notes_col in df_year.columns:
            notes_classified = df_year[notes_col].astype(str).apply(classify_text)
            df_year["dv_notes_flag"] = [int(item["dv_notes_flag"]) for item in notes_classified]
        else:
            df_year["dv_notes_flag"] = 0
            
        df_year["dv_combined_flag"] = ((df_year["dv_structured_flag"] == 1) | (df_year["dv_notes_flag"] == 1)).astype(int)
        
        # Build daily series for this year's window
        date_range = pd.date_range(start=start_date, end=end_date, freq="D").date
        for d in date_range:
            day_df = df_year[df_year["date_local"] == d]
            rel_day = (d - labor_day).days
            
            placebo_rows.append({
                "year": year,
                "date": str(d),
                "relative_day_labor_day": rel_day,
                "total_calls": len(day_df),
                "structured_dv_calls": day_df["dv_structured_flag"].sum(),
                "notes_dv_calls": day_df["dv_notes_flag"].sum(),
                "combined_dv_calls": day_df["dv_combined_flag"].sum()
            })
            
    df_placebo = pd.DataFrame(placebo_rows)
    placebo_out = PROCESSED_DIR / "calendar_placebo_panel.csv"
    df_placebo.to_csv(placebo_out, index=False, encoding="utf-8")
    print(f"Placebo panel saved to {placebo_out.relative_to(PROJECT_ROOT)}")
    return df_placebo

def build_event_time_panel(df_integrity: pd.DataFrame):
    print("Building event time panel...")
    # Event window starts 2020-09-10 (relative_day = 0)
    # Filter 2020-08-01 through 2020-10-15
    df_et = df_integrity[["date", "relative_day", "total_calls", "combined_dv_calls"]].copy()
    
    # Classify lags & rebounds relative to event start (2020-09-10, relative_day=0)
    # Same-day response: relative days 0 to 4 (Sept 10-14)
    # 1-3 day lag: relative days 1 to 3
    # 4-7 day rebound: relative days 5 to 8
    # Post-event rebound: relative days 5 to 30
    
    df_et["phase_same_day"] = np.where((df_et["relative_day"] >= 0) & (df_et["relative_day"] <= 4), 1, 0)
    df_et["phase_lag_1_3"] = np.where((df_et["relative_day"] >= 1) & (df_et["relative_day"] <= 3), 1, 0)
    df_et["phase_rebound_4_7"] = np.where((df_et["relative_day"] >= 5) & (df_et["relative_day"] <= 8), 1, 0)
    df_et["phase_rebound_post"] = np.where((df_et["relative_day"] >= 5) & (df_et["relative_day"] <= 30), 1, 0)
    
    et_out = PROCESSED_DIR / "event_time_panel.csv"
    df_et.to_csv(et_out, index=False, encoding="utf-8")
    print(f"Event time panel saved to {et_out.relative_to(PROJECT_ROOT)}")

def generate_plots(df_integrity: pd.DataFrame, df_placebo: pd.DataFrame, df_neg: pd.DataFrame):
    print("Generating analysis plots...")
    
    # Plot 1: 2020 Wildfire Smoke Calls & AQI/Weather
    fig, (ax1, ax3) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    
    df_integrity["date_dt"] = pd.to_datetime(df_integrity["date"])
    
    # Top subplot: DV calls and AQI
    color_dv = '#1F4E79'
    line_combined = ax1.plot(df_integrity['date_dt'], df_integrity['combined_dv_calls'], label='Combined DV Calls', color=color_dv, linewidth=2, zorder=3)
    line_direct = ax1.plot(df_integrity['date_dt'], df_integrity['direct_dv_calls'], label='Direct DV Calls (Excl. RO)', color='#2E86C1', linewidth=1.5, linestyle='-', zorder=2)
    line_ro = ax1.plot(df_integrity['date_dt'], df_integrity['ro_calls'], label='RO-Related Calls', color='#E74C3C', linewidth=1.5, linestyle=':', zorder=2)
    
    ax1.set_ylabel('Daily 911 DV Call Counts', color=color_dv, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=color_dv)
    ax1.grid(True, linestyle='--', alpha=0.3)
    
    ax2 = ax1.twinx()
    color_aqi = '#D35400'
    line_aqi = ax2.plot(df_integrity['date_dt'], df_integrity['aqi'], label='Daily AQI', color=color_aqi, linewidth=1.8, linestyle='--', alpha=0.7, zorder=1)
    ax2.set_ylabel('Air Quality Index (AQI)', color=color_aqi, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor=color_aqi)
    
    # Highlight orange sky day 2020-09-09
    ax1.axvline(pd.Timestamp("2020-09-09"), color='#E67E22', linestyle='-', linewidth=2, label='Orange Sky Day (Sept 9)', zorder=4)
    # Shade event window
    ax1.axvspan(pd.Timestamp("2020-09-10"), pd.Timestamp("2020-09-14"), color='#F39C12', alpha=0.2, label='Wildfire-Smoke Event (Sept 10-14)', zorder=1)
    
    lines1 = line_combined + line_direct + line_ro + line_aqi
    labels1 = [l.get_label() for l in lines1]
    ax1.legend(lines1, labels1, loc='upper left', frameon=True, facecolor='white', edgecolor='none')
    ax1.set_title('San Francisco 911 DV Calls & Daily AQI around September 2020 Wildfires', fontsize=12, fontweight='bold')
    
    # Bottom subplot: SFO NOAA Weather independent checks (Temperature & Wind)
    color_temp = '#B03A2E'
    line_temp = ax3.plot(df_integrity['date_dt'], df_integrity['sfo_tmax'], label='SFO S-Airport Temp Max (°C)', color=color_temp, linewidth=1.8, zorder=3)
    ax3.set_ylabel('Temperature (°C)', color=color_temp, fontweight='bold')
    ax3.tick_params(axis='y', labelcolor=color_temp)
    ax3.grid(True, linestyle='--', alpha=0.3)
    
    ax4 = ax3.twinx()
    color_wind = '#2E4053'
    line_wind = ax4.plot(df_integrity['date_dt'], df_integrity['sfo_awnd'], label='SFO Avg Wind Speed (m/s)', color=color_wind, linewidth=1.5, linestyle='-.', zorder=2)
    ax4.set_ylabel('Wind Speed (m/s)', color=color_wind, fontweight='bold')
    ax4.tick_params(axis='y', labelcolor=color_wind)
    
    # Highlight orange sky day and smoke window
    ax3.axvline(pd.Timestamp("2020-09-09"), color='#E67E22', linestyle='-', linewidth=2, zorder=4)
    ax3.axvspan(pd.Timestamp("2020-09-10"), pd.Timestamp("2020-09-14"), color='#F39C12', alpha=0.2, zorder=1)
    
    lines2 = line_temp + line_wind
    labels2 = [l.get_label() for l in lines2]
    ax3.legend(lines2, labels2, loc='upper left', frameon=True, facecolor='white', edgecolor='none')
    ax3.set_title('NOAA SFO Weather Diagnostics (Temperature drop & Wind speed stagnation)', fontsize=12, fontweight='bold')
    
    plt.xlabel('Date', fontweight='bold', labelpad=10)
    plt.tight_layout()
    plot1_path = PLOTS_DIR / "sf_2020_smoke_integrity_diagnostics.png"
    plt.savefig(plot1_path, dpi=150)
    plt.close()
    print(f"Timeline forensics plot saved to {plot1_path.relative_to(PROJECT_ROOT)}")
    
    # Plot 2: Placebo years comparison (Total calls relative to Labor Day)
    plt.figure(figsize=(12, 6))
    for year in df_placebo["year"].unique():
        sub = df_placebo[df_placebo["year"] == year].sort_values("relative_day_labor_day")
        # Highlight 2020
        if year == 2020:
            plt.plot(sub["relative_day_labor_day"], sub["combined_dv_calls"], label='2020 (Wildfire-Smoke Event)', color='#D35400', linewidth=3, zorder=10)
        else:
            plt.plot(sub["relative_day_labor_day"], sub["combined_dv_calls"], label=str(year), color='#BDC3C7', linewidth=1.2, alpha=0.7, zorder=1)
            
    plt.axvline(0, color='gray', linestyle=':', label='Labor Day')
    plt.axvspan(3, 7, color='#F39C12', alpha=0.15, label='Smoke Window (Relative days +3 to +7)')
    plt.title('San Francisco Daily 911 DV Calls around Labor Day: 2020 vs Placebo Years (2018-2024)', fontsize=12, fontweight='bold')
    plt.xlabel('Days Relative to Labor Day', fontweight='bold')
    plt.ylabel('Combined DV Calls', fontweight='bold')
    plt.legend(loc='upper right', ncol=2, frameon=True)
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    plot2_path = PLOTS_DIR / "sf_placebos_labor_day_comparison.png"
    plt.savefig(plot2_path, dpi=150)
    plt.close()
    print(f"Placebo comparison plot saved to {plot2_path.relative_to(PROJECT_ROOT)}")

def generate_notebook():
    print("Generating Jupyter Notebook 05_2020_smoke_data_integrity_gate.ipynb...")
    notebook_content = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# September 2020 San Francisco Wildfire-Smoke Data-Integrity Gate\n",
                    "This notebook provides forensic audits and diagnostics for the September 2020 wildfire-smoke extension, ruling out pipeline artifacts and examining negative controls and calendar placebos."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import pandas as pd\n",
                    "import numpy as np\n",
                    "import matplotlib.pyplot as plt\n",
                    "import json\n",
                    "from pathlib import Path\n",
                    "\n",
                    "panel_path = Path('../data/processed/daily_integrity_panel.csv')\n",
                    "placebo_path = Path('../data/processed/calendar_placebo_panel.csv')\n",
                    "neg_path = Path('../data/processed/negative_control_daily_panel.csv')\n",
                    "diag_path = Path('../metadata/cad_extraction_diagnostics.json')\n",
                    "\n",
                    "df_panel = pd.read_csv(panel_path)\n",
                    "df_placebo = pd.read_csv(placebo_path)\n",
                    "df_neg = pd.read_csv(neg_path)\n",
                    "\n",
                    "with open(diag_path, 'r') as f:\n",
                    "    diagnostics = json.load(f)\n",
                    "\n",
                    "print(\"Diagnostics keys:\", list(diagnostics.keys()))\n",
                    "df_panel.head()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## Independent Exposure Verification (NOAA Weather SFO Station)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "fig, ax1 = plt.subplots(figsize=(10, 5))\n",
                    "ax1.plot(pd.to_datetime(df_panel['date']), df_panel['sfo_tmax'], label='SFO Temp Max (°C)', color='red')\n",
                    "ax1.set_ylabel('Temp Max (°C)', color='red')\n",
                    "ax2 = ax1.twinx()\n",
                    "ax2.plot(pd.to_datetime(df_panel['date']), df_panel['sfo_awnd'], label='SFO Wind Speed (m/s)', color='blue', linestyle='--')\n",
                    "ax2.set_ylabel('Wind Speed (m/s)', color='blue')\n",
                    "plt.title('NOAA SFO Airport Weather Summaries: Temperature & Wind Stagnation')\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## Negative Controls"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "plt.figure(figsize=(10, 5))\n",
                    "plt.plot(pd.to_datetime(df_neg['date']), df_neg['traffic_calls'], label='Traffic Calls')\n",
                    "plt.plot(pd.to_datetime(df_neg['date']), df_neg['noise_calls'], label='Noise Calls')\n",
                    "plt.plot(pd.to_datetime(df_neg['date']), df_neg['suspicious_calls'], label='Suspicious Calls')\n",
                    "plt.legend()\n",
                    "plt.title('Daily Calls by Negative Control Categories (2020)')\n",
                    "plt.show()"
                ]
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    nb_path = NOTEBOOKS_DIR / "05_2020_smoke_data_integrity_gate.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(notebook_content, f, ensure_ascii=False, indent=2)
    print(f"Jupyter notebook saved to {nb_path.relative_to(PROJECT_ROOT)}")

def main():
    ensure_dirs()
    write_config()
    write_readme()
    write_source_references_and_audit()
    
    df_cad, df_aqi, df_weather = load_source_data()
    online_counts = verify_socrata_counts_online(df_cad)
    
    df_integrity, df_neg, diag = build_forensics_and_integrity_panels(df_cad, df_aqi, df_weather, online_counts)
    df_placebo = build_placebo_panel()
    build_event_time_panel(df_integrity)
    
    generate_plots(df_integrity, df_placebo, df_neg)
    generate_notebook()
    
    print("Forensic data-integrity gate panels and diagnostics successfully generated!")

if __name__ == "__main__":
    main()
