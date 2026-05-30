from __future__ import annotations

import json
import os
import sys
import platform
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
INTERIM_DIR = PROJECT_ROOT / "data" / "interim"
METADATA_DIR = PROJECT_ROOT / "data" / "metadata"

def file_hash_and_size(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    
    # Calculate md5
    hasher = hashlib.md5()
    with open(path, 'rb') as f:
        buf = f.read(65536)
        while len(buf) > 0:
            hasher.update(buf)
            buf = f.read(65536)
            
    return {
        "exists": True,
        "size_bytes": path.stat().st_size,
        "md5": hasher.hexdigest()
    }

def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    
    classified_path = PROCESSED_DIR / "sf_calls_classified.csv"
    aqi_path = INTERIM_DIR / "sf_aqi_clean.csv"
    
    if not classified_path.exists():
        raise FileNotFoundError(f"Classified SF calls not found at {classified_path}")
    if not aqi_path.exists():
        raise FileNotFoundError(f"Cleaned SF AQI not found at {aqi_path}")
        
    print("Loading classified SF calls...")
    df_sf = pd.read_csv(classified_path, low_memory=False)
    
    # Normalize dates in SF calls
    df_sf["date_only"] = pd.to_datetime(df_sf["date"]).dt.normalize()
    
    min_date = df_sf["date_only"].min()
    max_date = df_sf["date_only"].max()
    print(f"SF calls date range: {min_date.date()} to {max_date.date()}")
    
    # Create continuous daily index
    full_date_range = pd.date_range(start=min_date, end=max_date, freq="D")
    print(f"Creating daily panel with {len(full_date_range)} continuous days...")
    
    # Aggregate to daily levels
    daily_agg = df_sf.groupby("date_only").agg(
        total_calls=("cad_number", "count"),
        structured_dv_calls=("dv_structured_flag", "sum"),
        notes_dv_calls=("dv_notes_flag", "sum"),
        combined_dv_calls=("dv_combined_flag", "sum"),
        non_missing_notes_count=("text_available_flag", "sum"),
        redacted_notes_count=("text_redacted_flag", "sum")
    )
    
    # Reindex to full date range, filling missing days with 0 for counts
    daily_agg = daily_agg.reindex(full_date_range)
    daily_agg.index.name = "date"
    daily_agg = daily_agg.reset_index()
    
    counts_cols = ["total_calls", "structured_dv_calls", "notes_dv_calls", "combined_dv_calls", "non_missing_notes_count", "redacted_notes_count"]
    daily_agg[counts_cols] = daily_agg[counts_cols].fillna(0).astype(int)
    
    # Calculate shares
    daily_agg["share_non_missing_notes"] = daily_agg["non_missing_notes_count"] / daily_agg["total_calls"].replace(0, 1)
    daily_agg["share_redacted_notes"] = daily_agg["redacted_notes_count"] / daily_agg["total_calls"].replace(0, 1)
    
    # Load and merge AQI
    print("Loading cleaned SF AQI...")
    df_aqi = pd.read_csv(aqi_path)
    df_aqi["date_only"] = pd.to_datetime(df_aqi["date"]).dt.normalize()
    
    # Deduplicate AQI by date just in case
    df_aqi_sub = df_aqi[["date_only", "AQI", "Defining Parameter"]].drop_duplicates(subset=["date_only"])
    df_aqi_sub = df_aqi_sub.rename(columns={
        "AQI": "aqi",
        "Defining Parameter": "defining_parameter"
    })
    
    # Merge datasets
    panel = pd.merge(daily_agg, df_aqi_sub, left_on="date", right_on="date_only", how="left")
    panel = panel.drop(columns=["date_only"])
    
    # Compute shock variables
    # PM2.5 proxy: AQI value if PM2.5 was the defining parameter for that day
    panel["pm25_aqi"] = np.where(panel["defining_parameter"] == "PM2.5", panel["aqi"], np.nan)
    
    # Smoke day: AQI > 50 and PM2.5 is the defining parameter (moderate or worse PM2.5 pollution)
    panel["smoke_day"] = np.where((panel["defining_parameter"] == "PM2.5") & (panel["aqi"] > 50), 1, 0)
    # If aqi is missing, preserve missingness or set to 0? Set to 0 but if AQI is missing, flag it as NaN if appropriate.
    panel.loc[panel["aqi"].isna(), "smoke_day"] = 0
    panel["smoke_day"] = panel["smoke_day"].astype(int)
    
    # Extreme pollution day: AQI > 100 (unhealthy for sensitive groups or worse)
    panel["extreme_pollution"] = np.where(panel["aqi"] > 100, 1, 0)
    panel.loc[panel["aqi"].isna(), "extreme_pollution"] = 0
    panel["extreme_pollution"] = panel["extreme_pollution"].astype(int)
    
    # Save processed daily panel
    out_panel_path = PROCESSED_DIR / "sf_daily_dv_aqi_panel.csv"
    panel.to_csv(out_panel_path, index=False, encoding="utf-8")
    print(f"Daily panel saved to {out_panel_path} ({len(panel)} rows)")
    
    # Plot results (and ensure no raw notes are plotted or exposed!)
    print("Generating preliminary plots...")
    plt.figure(figsize=(12, 6))
    
    fig, ax1 = plt.subplots(figsize=(14, 7))
    
    # Plot DV call counts on left y-axis
    color = 'tab:blue'
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Daily 911 DV Call Counts', color=color)
    line1 = ax1.plot(panel['date'], panel['structured_dv_calls'], label='Structured DV Calls', color='blue', alpha=0.6)
    line2 = ax1.plot(panel['date'], panel['combined_dv_calls'], label='Combined DV Calls (Structured + Notes)', color='darkblue', linewidth=1.8)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.grid(True, linestyle=':', alpha=0.6)
    
    # Plot AQI on right y-axis
    ax2 = ax1.twinx()  
    color = 'tab:red'
    ax2.set_ylabel('Air Quality Index (AQI)', color=color)
    line3 = ax2.plot(panel['date'], panel['aqi'], label='Daily AQI', color='red', alpha=0.5, linestyle='--')
    ax2.tick_params(axis='y', labelcolor=color)
    
    # Added indicator lines for extreme pollution
    smoke_days = panel[panel['smoke_day'] == 1]
    if not smoke_days.empty:
        ax2.scatter(smoke_days['date'], smoke_days['aqi'], color='orange', marker='o', s=40, label='Smoke Day (PM2.5 AQI > 50)', zorder=5)
        
    # Combine legends
    lines = line1 + line2 + line3
    labels = [l.get_label() for l in lines]
    if not smoke_days.empty:
        # Get scatter plot label
        sc = ax2.collections[0]
        lines.append(sc)
        labels.append(sc.get_label())
    ax1.legend(lines, labels, loc='upper left')
    
    plt.title('San Francisco 911 Domestic Violence Calls and Daily Air Quality (2024 Pilot)')
    plt.tight_layout()
    
    plot_out_path = PROCESSED_DIR / "dv_aqi_plot.png"
    plt.savefig(plot_out_path, dpi=150)
    plt.close()
    print(f"Plot saved to {plot_out_path}")
    
    # Create run manifest
    print("Compiling run manifest...")
    manifest = {
        "run_timestamp_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "environment": {
            "python_version": sys.version,
            "pandas_version": pd.__version__,
            "numpy_version": np.__version__,
            "matplotlib_version": plt.matplotlib.__version__,
            "os": platform.system(),
            "os_release": platform.release(),
            "os_version": platform.version()
        },
        "inputs": {
            "sf_calls_raw": file_hash_and_size(RAW_DIR / "sf_calls_raw.json"),
            "dallas_narratives_raw": file_hash_and_size(RAW_DIR / "dallas_narratives_raw.json"),
            "austin_cad_raw": file_hash_and_size(RAW_DIR / "austin_cad_raw.json"),
            "epa_aqi_raw": file_hash_and_size(RAW_DIR / "daily_aqi_by_county_2024.zip"),
            "sf_calls_clean": file_hash_and_size(INTERIM_DIR / "sf_calls_clean.csv"),
            "sf_aqi_clean": file_hash_and_size(INTERIM_DIR / "sf_aqi_clean.csv")
        },
        "outputs": {
            "sf_calls_classified": file_hash_and_size(PROCESSED_DIR / "sf_calls_classified.csv"),
            "sf_daily_dv_aqi_panel": file_hash_and_size(PROCESSED_DIR / "sf_daily_dv_aqi_panel.csv"),
            "dv_aqi_plot": file_hash_and_size(PROCESSED_DIR / "dv_aqi_plot.png")
        },
        "summary": {
            "sf_calls_total_rows": int(len(df_sf)),
            "daily_panel_total_days": int(len(panel)),
            "aqi_merge_count": int(panel["aqi"].notna().sum()),
            "aqi_merge_rate": float(panel["aqi"].notna().mean()),
            "structured_dv_count": int(panel["structured_dv_calls"].sum()),
            "notes_dv_count": int(panel["notes_dv_calls"].sum()),
            "combined_dv_count": int(panel["combined_dv_calls"].sum()),
            "smoke_days_count": int(panel["smoke_day"].sum()),
            "extreme_pollution_days_count": int(panel["extreme_pollution"].sum())
        }
    }
    
    manifest_path = METADATA_DIR / "run_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"Run manifest written to {manifest_path}")

if __name__ == "__main__":
    main()
