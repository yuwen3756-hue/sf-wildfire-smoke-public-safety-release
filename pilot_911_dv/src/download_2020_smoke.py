from __future__ import annotations

import json
import os
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_ROOT = PROJECT_ROOT / "experiments" / "sf_2020-08-01_2020-10-15_wildfire_smoke"
RAW_DIR = EXPERIMENT_ROOT / "data" / "raw"
METADATA_DIR = EXPERIMENT_ROOT / "metadata"

def ensure_dirs():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)

def fetch_socrata_data(base_url: str, params: dict, output_file: Path, limit_total: int | None = None, page_size: int = 20000) -> dict:
    ensure_dirs()
    if output_file.exists() and output_file.stat().st_size > 0:
        print(f"File {output_file.name} already exists. Using cached version.")
        return {
            "status": "cached",
            "url": base_url,
            "params": params,
            "timestamp": datetime.fromtimestamp(output_file.stat().st_mtime, tz=timezone.utc).isoformat(),
            "row_count": -1,  # Will be resolved during cleaning
            "path": str(output_file.relative_to(PROJECT_ROOT))
        }

    print(f"Downloading data from {base_url} to {output_file}...")
    all_data = []
    offset = 0
    current_params = params.copy()
    start_time = datetime.now(timezone.utc)
    
    while True:
        current_params["$limit"] = page_size
        current_params["$offset"] = offset
        
        query_str = urllib.parse.urlencode(current_params)
        url = f"{base_url}?{query_str}"
        
        print(f"  Fetching page: limit={page_size}, offset={offset}...")
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=60) as response:
                page_data = json.loads(response.read().decode("utf-8"))
                
            if not page_data:
                break
                
            all_data.extend(page_data)
            print(f"    Retrieved {len(page_data)} rows. Total so far: {len(all_data)}")
            
            if len(page_data) < page_size:
                break
                
            if limit_total and len(all_data) >= limit_total:
                all_data = all_data[:limit_total]
                break
                
            offset += page_size
        except Exception as e:
            print(f"Error fetching page at offset {offset}: {e}")
            raise e

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
        
    end_time = datetime.now(timezone.utc)
    print(f"Successfully downloaded {len(all_data)} rows and saved to {output_file.name}")
    
    return {
        "status": "downloaded",
        "url": base_url,
        "params": params,
        "timestamp": end_time.isoformat(),
        "duration_seconds": (end_time - start_time).total_seconds(),
        "row_count": len(all_data),
        "path": str(output_file.relative_to(PROJECT_ROOT))
    }

def download_epa_aqi(url: str, output_file: Path) -> dict:
    ensure_dirs()
    if output_file.exists() and output_file.stat().st_size > 0:
        print(f"File {output_file.name} already exists. Using cached version.")
        return {
            "status": "cached",
            "url": url,
            "timestamp": datetime.fromtimestamp(output_file.stat().st_mtime, tz=timezone.utc).isoformat(),
            "path": str(output_file.relative_to(PROJECT_ROOT))
        }

    print(f"Downloading EPA AQI file from {url} to {output_file}...")
    start_time = datetime.now(timezone.utc)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=120) as response, open(output_file, 'wb') as out_file:
            out_file.write(response.read())
        end_time = datetime.now(timezone.utc)
        print(f"Successfully downloaded EPA AQI file to {output_file.name}")
        return {
            "status": "downloaded",
            "url": url,
            "timestamp": end_time.isoformat(),
            "duration_seconds": (end_time - start_time).total_seconds(),
            "path": str(output_file.relative_to(PROJECT_ROOT))
        }
    except Exception as e:
        print(f"Error downloading EPA AQI: {e}")
        raise e

def main():
    ensure_dirs()
    log = {}
    
    # 1. San Francisco CAD Calls for 2020 smoke window
    sf_base = "https://data.sfgov.org/resource/2zdj-bwza.json"
    sf_params = {
        "$where": "received_datetime >= '2020-08-01T00:00:00' and received_datetime <= '2020-10-15T23:59:59'",
        "$order": "received_datetime ASC"
    }
    sf_file = RAW_DIR / "sf_calls_2020_smoke_raw.json"
    # Download all calls in the 2020 window (no low limits, but we can set a safe large max limit of 300,000)
    log["san_francisco"] = fetch_socrata_data(sf_base, sf_params, sf_file, limit_total=300000, page_size=20000)

    # 2. EPA AQI 2020 zip
    aqi_url = "https://aqs.epa.gov/aqsweb/airdata/daily_aqi_by_county_2020.zip"
    aqi_file = RAW_DIR / "daily_aqi_by_county_2020.zip"
    log["epa_aqi"] = download_epa_aqi(aqi_url, aqi_file)

    # Write download log
    log_file = METADATA_DIR / "download_log.json"
    with open(log_file, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print(f"Download log written to {log_file}")

if __name__ == "__main__":
    main()
