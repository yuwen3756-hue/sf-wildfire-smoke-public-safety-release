from __future__ import annotations

import json
import os
import sys
import platform
import hashlib
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Import classify_text from classify_dv
sys.path.append(str(Path(__file__).resolve().parent))
from classify_dv import classify_text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_ROOT = PROJECT_ROOT / "experiments" / "sf_2020-08-01_2020-10-15_wildfire_smoke"
RAW_DIR = EXPERIMENT_ROOT / "data" / "raw"
INTERIM_DIR = EXPERIMENT_ROOT / "data" / "interim"
PROCESSED_DIR = EXPERIMENT_ROOT / "data" / "processed"
METADATA_DIR = EXPERIMENT_ROOT / "metadata"
PLOTS_DIR = EXPERIMENT_ROOT / "plots"
NOTEBOOKS_DIR = EXPERIMENT_ROOT / "notebooks"

def ensure_dirs():
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)

def file_hash_and_size(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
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

def clean_sf_calls():
    print("Cleaning 2020 SF CAD calls...")
    raw_path = RAW_DIR / "sf_calls_2020_smoke_raw.json"
    if not raw_path.exists():
        raise FileNotFoundError(f"Raw calls JSON not found at {raw_path}")
        
    with open(raw_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    df = pd.DataFrame(data)
    
    # Normalize dates
    df["date"] = pd.to_datetime(df["received_datetime"], errors="coerce")
    if "sensitive_call" not in df.columns:
        df["sensitive_call"] = False
    else:
        df["sensitive_call"] = df["sensitive_call"].fillna(False).astype(bool)
        
    out_path = INTERIM_DIR / "sf_calls_2020_smoke_clean.csv"
    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"Cleaned SF calls: {len(df)} rows. Saved to {out_path.name}")
    return df

def clean_epa_aqi():
    print("Cleaning 2020 EPA daily AQI...")
    zip_path = RAW_DIR / "daily_aqi_by_county_2020.zip"
    if not zip_path.exists():
        raise FileNotFoundError(f"EPA AQI zip not found at {zip_path}")
        
    with zipfile.ZipFile(zip_path, 'r') as z:
        csv_names = [name for name in z.namelist() if name.endswith('.csv')]
        if not csv_names:
            raise FileNotFoundError("No CSV file found inside EPA 2020 AQI zip")
        csv_name = csv_names[0]
        with z.open(csv_name) as f:
            df = pd.read_csv(f)
            df = df.rename(columns={"county Name": "County Name"})
            
    df_sf = df[(df["State Name"] == "California") & (df["County Name"] == "San Francisco")].copy()
    df_sf["date"] = pd.to_datetime(df_sf["Date"], errors="coerce")
    df_sf = df_sf.sort_values("date")
    
    out_path = INTERIM_DIR / "sf_aqi_2020_clean.csv"
    df_sf.to_csv(out_path, index=False, encoding="utf-8")
    print(f"Cleaned SF AQI: {len(df_sf)} rows. Saved to {out_path.name}")
    return df_sf

def generate_schema_report(df_sf: pd.DataFrame):
    print("Generating 2020 schema report...")
    sf_cols = df_sf.columns.tolist()
    report = {
        "san_francisco_2020": {
            "timestamp_field": "received_datetime",
            "structured_call_type_field": "call_type_original_desc",
            "columns": sf_cols,
            "notes_field_present": "call_type_original_notes" in sf_cols,
            "notes_field_absent_reason": None if "call_type_original_notes" in sf_cols else "call_type_original_notes column missing"
        }
    }
    report_path = METADATA_DIR / "schema_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"Schema report written to {report_path}")

def classify_sf_calls(df_sf: pd.DataFrame):
    print("Classifying 2020 SF CAD calls...")
    # Structured flag
    df_sf["dv_structured_flag"] = df_sf["call_type_original_desc"].fillna("").str.endswith(" DV").astype(int)
    
    # Notes classification
    notes_col = "call_type_original_notes" if "call_type_original_notes" in df_sf.columns else ""
    if notes_col:
        notes_classified = df_sf[notes_col].astype(str).apply(classify_text)
        df_sf["dv_notes_flag"] = [int(item["dv_notes_flag"]) for item in notes_classified]
        df_sf["dv_negation_flag"] = [int(item["dv_negation_flag"]) for item in notes_classified]
        df_sf["dv_keyword_hit"] = [item["dv_keyword_hit"] for item in notes_classified]
        df_sf["text_available_flag"] = (
            df_sf[notes_col].notna() &
            (df_sf[notes_col].astype(str).str.strip() != "") &
            (df_sf[notes_col].astype(str).str.lower() != "nan") &
            (df_sf[notes_col].astype(str).str.lower() != "none")
        ).astype(int)
    else:
        df_sf["dv_notes_flag"] = 0
        df_sf["dv_negation_flag"] = 0
        df_sf["dv_keyword_hit"] = ""
        df_sf["text_available_flag"] = 0
        
    df_sf["dv_combined_flag"] = ((df_sf["dv_structured_flag"] == 1) | (df_sf["dv_notes_flag"] == 1)).astype(int)
    df_sf["text_redacted_flag"] = df_sf["sensitive_call"].fillna(False).astype(bool).astype(int)
    
    # Drop raw note columns and save classified output
    cols_to_drop = ["call_type_original_notes", "call_type_final_notes", "dup_cad_number"]
    existing_drops = [col for col in cols_to_drop if col in df_sf.columns]
    df_classified = df_sf.drop(columns=existing_drops)
    
    out_path = PROCESSED_DIR / "sf_2020_smoke_calls_classified.csv"
    df_classified.to_csv(out_path, index=False, encoding="utf-8")
    print(f"Classified 2020 SF calls saved to {out_path} ({len(df_classified)} rows)")
    return df_classified

def build_daily_panel(df_classified: pd.DataFrame, df_aqi: pd.DataFrame):
    print("Building 2020 daily panel...")
    # Normalize dates in classified calls
    df_classified["date_only"] = pd.to_datetime(df_classified["date"]).dt.normalize()
    
    # continuous date range from 2020-08-01 to 2020-10-15
    start_date = pd.Timestamp("2020-08-01")
    end_date = pd.Timestamp("2020-10-15")
    full_date_range = pd.date_range(start=start_date, end=end_date, freq="D")
    
    # Aggregate CAD calls to daily level
    daily_agg = df_classified.groupby("date_only").agg(
        total_calls=("cad_number", "count"),
        structured_dv_calls=("dv_structured_flag", "sum"),
        notes_dv_calls=("dv_notes_flag", "sum"),
        combined_dv_calls=("dv_combined_flag", "sum"),
        non_missing_notes_count=("text_available_flag", "sum"),
        redacted_notes_count=("text_redacted_flag", "sum")
    )
    
    # Reindex
    daily_agg = daily_agg.reindex(full_date_range)
    daily_agg.index.name = "date"
    daily_agg = daily_agg.reset_index()
    
    counts_cols = ["total_calls", "structured_dv_calls", "notes_dv_calls", "combined_dv_calls", "non_missing_notes_count", "redacted_notes_count"]
    daily_agg[counts_cols] = daily_agg[counts_cols].fillna(0).astype(int)
    
    # Shares
    daily_agg["share_non_missing_notes"] = daily_agg["non_missing_notes_count"] / daily_agg["total_calls"].replace(0, 1)
    daily_agg["share_redacted_notes"] = daily_agg["redacted_notes_count"] / daily_agg["total_calls"].replace(0, 1)
    
    # Normalize AQI dates
    df_aqi["date_only"] = pd.to_datetime(df_aqi["date"]).dt.normalize()
    df_aqi_sub = df_aqi[["date_only", "AQI", "Category", "Defining Parameter"]].drop_duplicates(subset=["date_only"])
    df_aqi_sub = df_aqi_sub.rename(columns={
        "AQI": "aqi",
        "Category": "aqi_category",
        "Defining Parameter": "defining_parameter"
    })
    
    # Merge daily panel with AQI
    panel = pd.merge(daily_agg, df_aqi_sub, left_on="date", right_on="date_only", how="left")
    panel = panel.drop(columns=["date_only"])
    
    # Format date as YYYY-MM-DD
    panel["date"] = panel["date"].dt.strftime("%Y-%m-%d")
    panel_dates_dt = pd.to_datetime(panel["date"])
    
    # Compute shock columns
    panel["pm25_aqi"] = np.where(panel["defining_parameter"] == "PM2.5", panel["aqi"], np.nan)
    panel["orange_sky_day"] = np.where(panel["date"] == "2020-09-09", 1, 0)
    panel["smoke_moderate_plus_day"] = np.where((panel["defining_parameter"] == "PM2.5") & (panel["aqi"] > 50), 1, 0)
    panel.loc[panel["aqi"].isna(), "smoke_moderate_plus_day"] = 0
    
    panel["smoke_unhealthy_day"] = np.where((panel["defining_parameter"] == "PM2.5") & (panel["aqi"] > 100), 1, 0)
    panel.loc[panel["aqi"].isna(), "smoke_unhealthy_day"] = 0
    
    # Event window: 2020-09-10 to 2020-09-14
    panel["event_window"] = np.where((panel_dates_dt >= pd.Timestamp("2020-09-10")) & (panel_dates_dt <= pd.Timestamp("2020-09-14")), 1, 0)
    
    # Relative day: relative to 2020-09-10
    panel["relative_day"] = (panel_dates_dt - pd.Timestamp("2020-09-10")).dt.days
    
    # Day of week
    panel["day_of_week"] = panel_dates_dt.dt.dayofweek
    
    out_panel_path = PROCESSED_DIR / "sf_2020_smoke_daily_panel.csv"
    panel.to_csv(out_panel_path, index=False, encoding="utf-8")
    print(f"Daily panel saved to {out_panel_path} ({len(panel)} rows)")
    return panel

def perform_event_study(panel: pd.DataFrame):
    print("Performing event study calculations...")
    panel_dt = pd.to_datetime(panel["date"])
    
    # Windows
    # Pre-event: 2020-08-01 through 2020-09-09 (includes orange sky day)
    # Event: 2020-09-10 through 2020-09-14
    # Post-event: 2020-09-15 through 2020-10-15
    pre_mask = (panel_dt >= pd.Timestamp("2020-08-01")) & (panel_dt <= pd.Timestamp("2020-09-09"))
    event_mask = (panel_dt >= pd.Timestamp("2020-09-10")) & (panel_dt <= pd.Timestamp("2020-09-14"))
    post_mask = (panel_dt >= pd.Timestamp("2020-09-15")) & (panel_dt <= pd.Timestamp("2020-10-15"))
    
    study_rows = []
    for mask, label, start, end in [
        (pre_mask, "pre_event", "2020-08-01", "2020-09-09"),
        (event_mask, "event_window", "2020-09-10", "2020-09-14"),
        (post_mask, "post_event", "2020-09-15", "2020-10-15")
    ]:
        sub = panel[mask]
        study_rows.append({
            "window": label,
            "start_date": start,
            "end_date": end,
            "n_days": len(sub),
            "mean_total_calls": float(sub["total_calls"].mean()),
            "mean_structured_dv_calls": float(sub["structured_dv_calls"].mean()),
            "mean_notes_dv_calls": float(sub["notes_dv_calls"].mean()),
            "mean_combined_dv_calls": float(sub["combined_dv_calls"].mean())
        })
        
    study_df = pd.DataFrame(study_rows)
    out_study_path = PROCESSED_DIR / "sf_2020_smoke_event_study.csv"
    study_df.to_csv(out_study_path, index=False, encoding="utf-8")
    print(f"Event study summary saved to {out_study_path}")
    
    # Extract values for manifest
    means = {}
    for row in study_rows:
        w = row["window"]
        means[f"mean_combined_dv_{w}"] = row["mean_combined_dv_calls"]
        means[f"mean_total_calls_{w}"] = row["mean_total_calls"]
        
    return means

def generate_plots(panel: pd.DataFrame, event_study_means: dict):
    print("Generating premium 2020 smoke event plots...")
    panel["date_dt"] = pd.to_datetime(panel["date"])
    
    # Style configuration
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
    
    # Plot 1: Daily combined DV calls and AQI timeline
    fig, ax1 = plt.subplots(figsize=(15, 7))
    
    color_dv = '#2B5C8F'
    ax1.set_xlabel('Date', fontweight='bold', labelpad=10)
    ax1.set_ylabel('Daily 911 DV Call Counts', color=color_dv, fontweight='bold', labelpad=10)
    
    # Smooth line for combined DV calls
    line_combined = ax1.plot(panel['date_dt'], panel['combined_dv_calls'], label='Combined DV Calls (Structured + Notes)', color=color_dv, linewidth=2, zorder=3)
    line_struct = ax1.plot(panel['date_dt'], panel['structured_dv_calls'], label='Structured DV Calls', color='#7292B5', linewidth=1.2, linestyle=':', alpha=0.8, zorder=2)
    
    ax1.tick_params(axis='y', labelcolor=color_dv)
    ax1.grid(True, linestyle='--', alpha=0.3)
    
    # Right axis for AQI
    ax2 = ax1.twinx()
    color_aqi = '#D9534F'
    ax2.set_ylabel('Air Quality Index (AQI)', color=color_aqi, fontweight='bold', labelpad=10)
    line_aqi = ax2.plot(panel['date_dt'], panel['aqi'], label='Daily AQI', color=color_aqi, linewidth=1.8, linestyle='--', alpha=0.7, zorder=1)
    ax2.tick_params(axis='y', labelcolor=color_aqi)
    
    # Highlight orange sky day 2020-09-09
    ax1.axvline(pd.Timestamp("2020-09-09"), color='#E67E22', linestyle='-', linewidth=2, label='Orange Sky Day (Sept 9)', zorder=4)
    
    # Shade event window 2020-09-10 through 2020-09-14
    ax1.axvspan(pd.Timestamp("2020-09-10"), pd.Timestamp("2020-09-14"), color='#F39C12', alpha=0.25, label='Wildfire-Smoke Event (Sept 10-14)', zorder=1)
    
    # Legends
    lines = line_combined + line_struct + line_aqi
    labels = [l.get_label() for l in lines]
    # Add vertical line and span to legend
    ax1.legend(lines, labels, loc='upper left', frameon=True, facecolor='white', edgecolor='none')
    
    plt.title('San Francisco 911 Domestic Violence Calls & Daily AQI around September 2020 Wildfires', fontsize=14, fontweight='bold', pad=15)
    plt.tight_layout()
    
    plot1_path = PLOTS_DIR / "sf_2020_smoke_event_plot.png"
    plt.savefig(plot1_path, dpi=150)
    plt.close()
    print(f"Timeline plot saved to {plot1_path}")
    
    # Plot 2: Before/during/after mean DV calls bar chart
    plt.figure(figsize=(8, 6))
    categories = ['Pre-Event\n(Aug 1 - Sept 9)', 'Event Window\n(Sept 10 - Sept 14)', 'Post-Event\n(Sept 15 - Oct 15)']
    means_dv = [
        event_study_means['mean_combined_dv_pre_event'],
        event_study_means['mean_combined_dv_event_window'],
        event_study_means['mean_combined_dv_post_event']
    ]
    
    bars = plt.bar(categories, means_dv, color=['#7292B5', '#D9534F', '#2B5C8F'], width=0.5, edgecolor='none', alpha=0.85)
    plt.ylabel('Mean Daily Combined DV Calls', fontweight='bold', labelpad=10)
    plt.title('Mean Daily 911 DV Call Counts by Event Phase', fontsize=12, fontweight='bold', pad=15)
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    
    # Add values on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.1, f'{height:.2f}', ha='center', va='bottom', fontweight='bold')
        
    plt.tight_layout()
    plot2_path = PLOTS_DIR / "sf_2020_smoke_distribution.png"
    plt.savefig(plot2_path, dpi=150)
    plt.close()
    print(f"Distribution plot saved to {plot2_path}")

def compile_manifest(df_sf: pd.DataFrame, panel: pd.DataFrame, event_study_means: dict):
    print("Compiling 2020 run manifest...")
    panel_dt = pd.to_datetime(panel["date"])
    pre_mask = (panel_dt >= pd.Timestamp("2020-08-01")) & (panel_dt <= pd.Timestamp("2020-09-09"))
    event_mask = (panel_dt >= pd.Timestamp("2020-09-10")) & (panel_dt <= pd.Timestamp("2020-09-14"))
    post_mask = (panel_dt >= pd.Timestamp("2020-09-15")) & (panel_dt <= pd.Timestamp("2020-10-15"))
    
    pre_calls = panel.loc[pre_mask, "total_calls"].sum()
    event_calls = panel.loc[event_mask, "total_calls"].sum()
    post_calls = panel.loc[post_mask, "total_calls"].sum()
    
    total_calls_classified = int(df_sf["dv_combined_flag"].count())
    
    diagnostics = {
        "n_rows_sf_2020_window": total_calls_classified,
        "date_min_sf_2020_window": str(df_sf["date"].min().date()) if df_sf["date"].notna().any() else None,
        "date_max_sf_2020_window": str(df_sf["date"].max().date()) if df_sf["date"].notna().any() else None,
        "notes_nonmissing_rate": float(df_sf["text_available_flag"].mean()) if "text_available_flag" in df_sf.columns else 0.0,
        "notes_redacted_rate": float(df_sf["text_redacted_flag"].mean()) if "text_redacted_flag" in df_sf.columns else 0.0,
        "structured_dv_count": int(df_sf["dv_structured_flag"].sum()),
        "notes_dv_count": int(df_sf["dv_notes_flag"].sum()),
        "combined_dv_count": int(df_sf["dv_combined_flag"].sum()),
        "notes_only_dv_count": int(((df_sf["dv_notes_flag"] == 1) & (df_sf["dv_structured_flag"] == 0)).sum()),
        "structured_only_dv_count": int(((df_sf["dv_structured_flag"] == 1) & (df_sf["dv_notes_flag"] == 0)).sum()),
        "n_days_daily_panel": int(len(panel)),
        "aqi_merge_rate": float(panel["aqi"].notna().mean()),
        "max_aqi_window": float(panel.loc[panel["event_window"] == 1, "aqi"].max()),
        "n_pm25_moderate_plus_days": int(panel["smoke_moderate_plus_day"].sum()),
        "n_pm25_unhealthy_days": int(panel["smoke_unhealthy_day"].sum()),
        "mean_combined_dv_pre_event": float(event_study_means["mean_combined_dv_pre_event"]),
        "mean_combined_dv_event_window": float(event_study_means["mean_combined_dv_event_window"]),
        "mean_combined_dv_post_event": float(event_study_means["mean_combined_dv_post_event"]),
        "mean_total_calls_pre_event": float(event_study_means["mean_total_calls_pre_event"]),
        "mean_total_calls_event_window": float(event_study_means["mean_total_calls_event_window"]),
        "mean_total_calls_post_event": float(event_study_means["mean_total_calls_post_event"])
    }
    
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
            "sf_calls_2020_smoke_raw": file_hash_and_size(RAW_DIR / "sf_calls_2020_smoke_raw.json"),
            "daily_aqi_by_county_2020": file_hash_and_size(RAW_DIR / "daily_aqi_by_county_2020.zip")
        },
        "outputs": {
            "sf_calls_2020_smoke_clean": file_hash_and_size(INTERIM_DIR / "sf_calls_2020_smoke_clean.csv"),
            "sf_aqi_2020_clean": file_hash_and_size(INTERIM_DIR / "sf_aqi_2020_clean.csv"),
            "sf_2020_smoke_calls_classified": file_hash_and_size(PROCESSED_DIR / "sf_2020_smoke_calls_classified.csv"),
            "sf_2020_smoke_daily_panel": file_hash_and_size(PROCESSED_DIR / "sf_2020_smoke_daily_panel.csv"),
            "sf_2020_smoke_event_study": file_hash_and_size(PROCESSED_DIR / "sf_2020_smoke_event_study.csv"),
            "sf_2020_smoke_event_plot": file_hash_and_size(PLOTS_DIR / "sf_2020_smoke_event_plot.png"),
            "sf_2020_smoke_distribution": file_hash_and_size(PLOTS_DIR / "sf_2020_smoke_distribution.png")
        },
        "diagnostics": diagnostics
    }
    
    manifest_path = METADATA_DIR / "run_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"Run manifest written to {manifest_path}")

def generate_notebook():
    print("Generating Jupyter Notebook 04_2020_smoke_event_pilot.ipynb...")
    notebook_content = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# San Francisco Wildfire-Smoke Episode & Domestic Violence Calls (September 2020)\n",
                    "This notebook provides a descriptive event study around the September 2020 wildfire-smoke episode, examining counts of domestic violence CAD calls in San Francisco."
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
                    "from pathlib import Path\n",
                    "\n",
                    "# Locate files\n",
                    "panel_path = Path('../data/processed/sf_2020_smoke_daily_panel.csv')\n",
                    "study_path = Path('../data/processed/sf_2020_smoke_event_study.csv')\n",
                    "\n",
                    "df_panel = pd.read_csv(panel_path)\n",
                    "df_study = pd.read_csv(study_path)\n",
                    "\n",
                    "print(\"Daily Panel loaded:\", len(df_panel), \"rows\")\n",
                    "display(df_study)"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## Plot timeline of calls and air pollution (AQI)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "fig, ax1 = plt.subplots(figsize=(12, 6))\n",
                    "ax1.plot(pd.to_datetime(df_panel['date']), df_panel['combined_dv_calls'], label='Combined DV Calls', color='navy')\n",
                    "ax1.set_ylabel('Combined DV Calls', color='navy')\n",
                    "ax2 = ax1.twinx()\n",
                    "ax2.plot(pd.to_datetime(df_panel['date']), df_panel['aqi'], label='AQI', color='red', linestyle='--')\n",
                    "ax2.set_ylabel('AQI', color='red')\n",
                    "plt.title('San Francisco 911 DV Calls & AQI Timeline (2020 Wildfires)')\n",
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
    
    nb_path = NOTEBOOKS_DIR / "04_2020_smoke_event_pilot.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(notebook_content, f, ensure_ascii=False, indent=2)
    print(f"Jupyter notebook saved to {nb_path}")

def main():
    ensure_dirs()
    df_sf = clean_sf_calls()
    df_aqi = clean_epa_aqi()
    generate_schema_report(df_sf)
    df_classified = classify_sf_calls(df_sf)
    panel = build_daily_panel(df_classified, df_aqi)
    event_study_means = perform_event_study(panel)
    generate_plots(panel, event_study_means)
    compile_manifest(df_classified, panel, event_study_means)
    generate_notebook()
    print("2020 wild-fire smoke panel successfully built!")

if __name__ == "__main__":
    main()
