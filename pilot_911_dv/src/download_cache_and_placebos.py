from __future__ import annotations

import json
import os
import shutil
import urllib.request
import urllib.parse
import hashlib
import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DATA_ROOT = PROJECT_ROOT / "source_data"
EXPERIMENT_2020_RAW = PROJECT_ROOT / "experiments" / "sf_2020-08-01_2020-10-15_wildfire_smoke" / "data" / "raw"

def get_file_md5_and_size(path: Path) -> tuple[str, int]:
    hasher = hashlib.md5()
    size = 0
    with open(path, "rb") as f:
        chunk = f.read(65536)
        while len(chunk) > 0:
            hasher.update(chunk)
            size += len(chunk)
            chunk = f.read(65536)
    return hasher.hexdigest(), size

def make_manifest(file_path: Path, url: str, params: dict | None, downloader: str, notes: str = "") -> dict:
    md5, size = get_file_md5_and_size(file_path)
    
    row_count = -1
    if file_path.suffix == ".json":
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                obj = json.load(f)
                if isinstance(obj, list):
                    row_count = len(obj)
        except Exception as e:
            print(f"  Warning: could not parse row count from {file_path.name}: {e}")
            
    manifest = {
        "source_url": url,
        "query_parameters": params,
        "download_timestamp_utc": datetime.datetime.fromtimestamp(file_path.stat().st_mtime, tz=datetime.timezone.utc).isoformat(),
        "file_size_bytes": size,
        "md5_hash": md5,
        "row_count": row_count,
        "downloader_script": downloader,
        "api_limit_notes": notes
    }
    
    manifest_path = file_path.parent / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        
    print(f"  Manifest written to {manifest_path.relative_to(PROJECT_ROOT)}")
    return manifest

def fetch_socrata_data(base_url: str, params: dict, output_file: Path, page_size: int = 20000) -> int:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading data from {base_url} to {output_file.relative_to(PROJECT_ROOT)}...")
    all_data = []
    offset = 0
    current_params = params.copy()
    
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
                
            offset += page_size
        except Exception as e:
            print(f"Error fetching page at offset {offset}: {e}")
            raise e

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
        
    print(f"Successfully downloaded {len(all_data)} rows.")
    return len(all_data)

def migrate_2020_experiment_data():
    print("Migrating/copying existing 2020 experiment raw data to source_data cache...")
    
    # 1. 2020 CAD calls
    dest_cad_dir = SOURCE_DATA_ROOT / "socrata" / "sf_2zdj-bwza" / "2020"
    dest_cad_dir.mkdir(parents=True, exist_ok=True)
    dest_cad_file = dest_cad_dir / "calls_2020-08-01_2020-10-15.json"
    src_cad_file = EXPERIMENT_2020_RAW / "sf_calls_2020_smoke_raw.json"
    
    if src_cad_file.exists():
        if not dest_cad_file.exists() or dest_cad_file.stat().st_size != src_cad_file.stat().st_size:
            print(f"  Copying {src_cad_file.name} to {dest_cad_file.relative_to(PROJECT_ROOT)}")
            shutil.copy(src_cad_file, dest_cad_file)
        make_manifest(
            file_path=dest_cad_file,
            url="https://data.sfgov.org/resource/2zdj-bwza.json",
            params={
                "$where": "received_datetime >= '2020-08-01T00:00:00' and received_datetime <= '2020-10-15T23:59:59'",
                "$order": "received_datetime ASC"
            },
            downloader="download_cache_and_placebos.py",
            notes="Copied from experiment folder raw cache to source data cache."
        )
    else:
        print(f"  Error: source CAD file missing at {src_cad_file}")
        
    # 2. 2020 EPA AQI
    dest_aqi_dir = SOURCE_DATA_ROOT / "epa_aqi" / "daily_aqi_by_county" / "2020"
    dest_aqi_dir.mkdir(parents=True, exist_ok=True)
    dest_aqi_file = dest_aqi_dir / "daily_aqi_by_county_2020.zip"
    src_aqi_file = EXPERIMENT_2020_RAW / "daily_aqi_by_county_2020.zip"
    
    if src_aqi_file.exists():
        if not dest_aqi_file.exists() or dest_aqi_file.stat().st_size != src_aqi_file.stat().st_size:
            print(f"  Copying {src_aqi_file.name} to {dest_aqi_file.relative_to(PROJECT_ROOT)}")
            shutil.copy(src_aqi_file, dest_aqi_file)
        make_manifest(
            file_path=dest_aqi_file,
            url="https://aqs.epa.gov/aqsweb/airdata/daily_aqi_by_county_2020.zip",
            params=None,
            downloader="download_cache_and_placebos.py",
            notes="Copied from experiment folder raw cache to source data cache."
        )
    else:
        print(f"  Error: source AQI file missing at {src_aqi_file}")

def download_sfo_weather_2020():
    print("Downloading 2020 SFO weather summaries from NOAA...")
    dest_weather_dir = SOURCE_DATA_ROOT / "noaa_weather" / "USW00023234" / "2020"
    dest_weather_dir.mkdir(parents=True, exist_ok=True)
    dest_file = dest_weather_dir / "sfo_weather_2020.json"
    
    url = "https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00023234&startDate=2020-08-01&endDate=2020-10-15&format=json"
    
    if dest_file.exists() and dest_file.stat().st_size > 0:
        print(f"  SFO weather 2020 already cached at {dest_file.relative_to(PROJECT_ROOT)}")
    else:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as response:
                content = response.read().decode("utf-8")
                # Parse to ensure it is valid JSON
                json_data = json.loads(content)
            with open(dest_file, "w", encoding="utf-8") as f:
                json.dump(json_data, f, ensure_ascii=False, indent=2)
            print(f"  Successfully downloaded SFO weather 2020 to {dest_file.relative_to(PROJECT_ROOT)}")
        except Exception as e:
            print(f"  Error downloading NOAA SFO weather: {e}")
            raise e
            
    make_manifest(
        file_path=dest_file,
        url=url,
        params=None,
        downloader="download_cache_and_placebos.py",
        notes="NOAA NCEI SFO Airport daily weather summaries containing visibility, haze, temperature, wind."
    )

def download_placebo_years():
    placebo_years = [2018, 2019, 2021, 2022, 2023, 2024]
    
    for year in placebo_years:
        print(f"Processing placebo year {year}...")
        
        # Calculate Labor Day for the year
        # First Monday in September
        labor_day = None
        for day in range(1, 8):
            d = datetime.date(year, 9, day)
            if d.weekday() == 0:
                labor_day = d
                break
        
        start_date = labor_day - datetime.timedelta(days=30)
        end_date = labor_day + datetime.timedelta(days=45)
        
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")
        
        print(f"  Labor Day in {year} is {labor_day}. Window: {start_str} to {end_str}")
        
        dest_year_dir = SOURCE_DATA_ROOT / "socrata" / "sf_2zdj-bwza" / str(year)
        dest_year_dir.mkdir(parents=True, exist_ok=True)
        dest_file = dest_year_dir / "calls_labor_day_window.json"
        
        sf_base = "https://data.sfgov.org/resource/2zdj-bwza.json"
        sf_params = {
            "$where": f"received_datetime >= '{start_str}T00:00:00' and received_datetime <= '{end_str}T23:59:59'",
            "$order": "received_datetime ASC"
        }
        
        if dest_file.exists() and dest_file.stat().st_size > 0:
            print(f"  Placebo CAD {year} already cached at {dest_file.relative_to(PROJECT_ROOT)}")
        else:
            try:
                fetch_socrata_data(sf_base, sf_params, dest_file, page_size=20000)
            except Exception as e:
                print(f"  Error downloading placebo year {year}: {e}")
                # We can choose to raise or log, but raising is safer for integrity
                raise e
                
        make_manifest(
            file_path=dest_file,
            url=sf_base,
            params=sf_params,
            downloader="download_cache_and_placebos.py",
            notes=f"SF Closed calls placebo window around Labor Day in {year}."
        )

def main():
    SOURCE_DATA_ROOT.mkdir(parents=True, exist_ok=True)
    migrate_2020_experiment_data()
    download_sfo_weather_2020()
    download_placebo_years()
    print("All source data cached successfully!")

if __name__ == "__main__":
    main()
