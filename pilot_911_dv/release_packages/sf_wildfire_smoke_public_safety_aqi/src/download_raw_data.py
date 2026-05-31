#!/usr/bin/env python3
"""
Download Raw Data: Download and organize Socrata CAD Closed Calls and EPA AQI datasets.

This script fetches the raw datasets required by `build_historical_exposure_bins.py`
to compile the supervisor district-day exposure panel from scratch (Mode B).
It downloads:
1. Daily county-level PM2.5 AQI zip archives from the US EPA (2017-2024).
2. Segmented CAD closed call records from DataSF (2017-2024).

Usage:
    python src/download_raw_data.py
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
import urllib.parse
from pathlib import Path
import zipfile

# Determine package root
PKG_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DATA_DIR = PKG_ROOT / "source_data"
SOC_DATA_DIR = SOURCE_DATA_DIR / "socrata" / "sf_2zdj-bwza"
EPA_DATA_DIR = SOURCE_DATA_DIR / "epa_aqi" / "daily_aqi_by_county"

YEARS = list(range(2017, 2025))

def download_file(url: str, dest_path: Path, label: str):
    """Download a file with basic progress indication."""
    if dest_path.exists() and dest_path.stat().st_size > 0:
        print(f"  [OK] Already cached: {dest_path.name}")
        return

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"  [Download] Downloading {label} from {url} ...")
    
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as response:
            with open(dest_path, "wb") as f:
                f.write(response.read())
        print(f"  [OK] Saved to {dest_path.relative_to(PKG_ROOT)}")
    except Exception as e:
        print(f"  [ERROR] Failed to download {label}: {e}", file=sys.stderr)
        raise

def download_socrata_segment(year: int, seg_start: str, seg_end: str):
    """Fetch and page a segmented CAD dataset from DataSF Socrata API."""
    dest_file = SOC_DATA_DIR / str(year) / f"calls_{seg_start}_{seg_end}.json"
    if dest_file.exists() and dest_file.stat().st_size > 0:
        print(f"  [OK] CAD Segment cached: {dest_file.name}")
        return

    dest_file.parent.mkdir(parents=True, exist_ok=True)
    
    base_url = "https://data.sfgov.org/resource/2zdj-bwza.json"
    where_query = f"received_datetime >= '{seg_start}T00:00:00' and received_datetime <= '{seg_end}T23:59:59'"
    
    params = {
        "$where": where_query,
        "$order": "received_datetime ASC",
        "$select": "cad_number,received_datetime,dispatch_datetime,onscene_datetime,close_datetime,call_type_original,call_type_original_desc,call_type_final,call_type_final_desc,priority_original,priority_final,disposition,onview_flag,supervisor_district,police_district"
    }

    print(f"  [Download] Querying CAD calls for segment {seg_start} to {seg_end} ...")
    
    all_rows = []
    limit = 50000
    offset = 0
    
    while True:
        params["$limit"] = limit
        params["$offset"] = offset
        
        query_str = urllib.parse.urlencode(params)
        url = f"{base_url}?{query_str}"
        
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as response:
                chunk = json.loads(response.read().decode("utf-8"))
            
            if not chunk:
                break
                
            all_rows.extend(chunk)
            print(f"    Page retrieved: {len(chunk)} rows (total segment so far: {len(all_rows)})")
            
            if len(chunk) < limit:
                break
                
            offset += limit
        except Exception as e:
            print(f"  [ERROR] Query failed on offset {offset}: {e}", file=sys.stderr)
            raise

    with open(dest_file, "w", encoding="utf-8") as f:
        json.dump(all_rows, f, ensure_ascii=False, indent=2)
        
    print(f"  [OK] Saved CAD Segment to {dest_file.relative_to(PKG_ROOT)} ({len(all_rows)} rows)")

def download_noaa_weather_segment(year: int):
    """Optional NOAA weather data downloader helper."""
    dest_dir = SOURCE_DATA_DIR / "noaa_weather" / "USW00023234" / str(year)
    dest_file = dest_dir / f"sfo_weather_{year}.json"
    if dest_file.exists() and dest_file.stat().st_size > 0:
        print(f"  [OK] Weather cached: {dest_file.name}")
        return

    dest_dir.mkdir(parents=True, exist_ok=True)
    url = f"https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00023234&startDate={year}-08-01&endDate={year}-10-15&format=json"
    
    print(f"  [Download] Querying NOAA SFO weather for year {year} ...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as response:
            content = response.read().decode("utf-8")
            # Validate JSON
            data = json.loads(content)
        with open(dest_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  [OK] Saved Weather to {dest_file.relative_to(PKG_ROOT)}")
    except Exception as e:
        print(f"  [WARNING] Could not retrieve NOAA weather for {year} (Optional): {e}")

def main():
    print("=" * 60)
    print("San Francisco Wildfire-Smoke AQI Panel: Raw Data Downloader")
    print("=" * 60)
    print(f"Project root identified as: {PKG_ROOT}")
    print(f"Downloading files to: {SOURCE_DATA_DIR.relative_to(PKG_ROOT)}")

    # 1. Download EPA AQI daily ZIP files
    print("\n--- Step 1: US EPA AQI Daily county archives ---")
    for year in YEARS:
        url = f"https://aqs.epa.gov/aqsweb/airdata/daily_aqi_by_county_{year}.zip"
        dest_zip = EPA_DATA_DIR / str(year) / f"daily_aqi_by_county_{year}.zip"
        download_file(url, dest_zip, f"EPA AQI {year}")

    # 2. Download DataSF Socrata CAD Closed Calls segment files
    print("\n--- Step 2: DataSF Socrata CAD closed calls segments ---")
    for year in YEARS:
        print(f"\nProcessing CAD segments for year {year}:")
        segments = [
            (f"{year}-07-16", f"{year}-07-31"),
            (f"{year}-08-01", f"{year}-10-15"),
            (f"{year}-10-16", f"{year}-12-23"),
        ]
        for start_date, end_date in segments:
            try:
                download_socrata_segment(year, start_date, end_date)
            except Exception as e:
                print(f"  [WARNING] Segment download failed for {start_date} to {end_date}: {e}")

    # 3. Download optional NOAA SFO weather data for event windows
    print("\n--- Step 3: NOAA Weather Data (Optional, for event window robustness checks) ---")
    for year in [2018, 2020, 2021]:
        download_noaa_weather_segment(year)

    print("\n" + "=" * 60)
    print("Download and setup complete!")
    print("All files are organized in the `source_data` cache directory.")
    print("You can now compile the panel from scratch by running:")
    print("    python src/build_historical_exposure_bins.py")
    print("=" * 60)

if __name__ == "__main__":
    main()
