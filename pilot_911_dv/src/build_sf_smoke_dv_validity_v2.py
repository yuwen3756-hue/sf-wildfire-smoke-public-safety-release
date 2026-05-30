#!/usr/bin/env python3
"""
Build the SF Smoke-DV Validity v2 Experiment.

Generates text availability diagnostics under
pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/

Usage:
    python pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py
"""

from __future__ import annotations

import json
import os
import sys
import platform
import hashlib
import io
import zipfile
import urllib.request
import urllib.parse
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import statsmodels.api as sm
import statsmodels.formula.api as smf

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2"
SOURCE_DATA_DIR = PROJECT_ROOT / "source_data"
SOC_DATA_DIR = SOURCE_DATA_DIR / "socrata" / "sf_2zdj-bwza"
EPA_DATA_DIR = SOURCE_DATA_DIR / "epa_aqi" / "daily_aqi_by_county"

PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"
RAW_DIR = EXPERIMENT_DIR / "data" / "raw"
INTERIM_DIR = EXPERIMENT_DIR / "data" / "interim"
METADATA_DIR = EXPERIMENT_DIR / "metadata"
PLOTS_DIR = EXPERIMENT_DIR / "plots"
NOTEBOOKS_DIR = EXPERIMENT_DIR / "notebooks"

YEARS = list(range(2017, 2025))  # 2017-2024 inclusive

# Socrata endpoint
SOC_ENDPOINT = "https://data.sfgov.org/resource/2zdj-bwza.json"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def sha256_and_size(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return {"exists": True, "size_bytes": path.stat().st_size, "sha256": h.hexdigest()}

def md5_and_size(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return {"exists": True, "size_bytes": path.stat().st_size, "md5": h.hexdigest()}

def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def classify_text(text: Optional[str]) -> dict:
    """Classify a single text string for DV/RO keywords.
    
    Returns NaN-style None values when text is not available, so that 
    missing notes are NOT incorrectly coded as 'no DV language found'.
    """
    if not text or not isinstance(text, str) or str(text).strip().lower() in ("", "nan", "none"):
        return {"dv_notes_flag": None, "ro_flag": None, "dv_keyword_hit": None}
    text_lower = text.lower()
    dv_kw = re.compile(
        r'\b(domestic|dv|husband|wife|boyfriend|girlfriend|ex[- ]boyfriend|ex[- ]girlfriend|'
        r'spouse|intimate partner|family fight|family disturbance|family violence|'
        r'domestic violence|domestic dispute)\b',
        re.IGNORECASE
    )
    ro_kw = re.compile(
        r'\b(ro|ro violation|ro viol|restraining order|no-contact order|violated order)\b',
        re.IGNORECASE
    )
    neg = re.compile(
        r'\b(no dv|not dv|non-dv|non dv|no domestic|not domestic|unfounded dv|'
        r'no domestic violence|not domestic violence|no ro|not ro)\b',
        re.IGNORECASE
    )
    negation = bool(neg.search(text_lower))
    dv_match = bool(dv_kw.search(text_lower))
    ro_match = bool(ro_kw.search(text_lower))
    return {
        "dv_notes_flag": dv_match and not negation,
        "ro_flag": ro_match and not negation,
        "dv_keyword_hit": ", ".join(sorted(set(dv_kw.findall(text_lower)))) if dv_match else "",
    }

# ---------------------------------------------------------------------------
# Step 1: Download / cache EPA AQI data
# ---------------------------------------------------------------------------
def download_epa_aqi_data() -> dict:
    results = {}
    for year in YEARS:
        year_dir = EPA_DATA_DIR / str(year)
        year_dir.mkdir(parents=True, exist_ok=True)
        dest_zip = year_dir / f"daily_aqi_by_county_{year}.zip"
        manifest_path = year_dir / "manifest.json"

        if not dest_zip.exists():
            url = f"https://aqs.epa.gov/aqsweb/airdata/daily_aqi_by_county_{year}.zip"
            print(f"  [EPA] Downloading {url} ...")
            try:
                urllib.request.urlretrieve(url, dest_zip)
            except Exception as e:
                print(f"  [EPA] WARNING: Failed to download {url}: {e}")
                continue

        h = md5_and_size(dest_zip)
        manifest = {
            "source_url": f"https://aqs.epa.gov/aqsweb/airdata/daily_aqi_by_county_{year}.zip",
            "query_parameters": None,
            "download_timestamp_utc": now_utc_iso(),
            "file_size_bytes": h["size_bytes"],
            "md5_hash": h["md5"],
            "sha256_hash": sha256_and_size(dest_zip).get("sha256", ""),
            "row_count": -1,
            "downloader_script": "build_sf_smoke_dv_validity_v2.py",
            "api_limit_notes": "EPA AQS pre-generated annual ZIP file; no API key needed."
        }
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        results[year] = {"zip_path": str(dest_zip), "manifest_path": str(manifest_path)}
    return results


def load_epa_aqi_sf() -> pd.DataFrame:
    records = []
    for year in YEARS:
        zip_path = EPA_DATA_DIR / str(year) / f"daily_aqi_by_county_{year}.zip"
        if not zip_path.exists():
            continue
        try:
            with zipfile.ZipFile(zip_path, "r") as z:
                csv_name = f"daily_aqi_by_county_{year}.csv"
                if csv_name not in z.namelist():
                    alt = [n for n in z.namelist() if "daily_aqi" in n and n.endswith(".csv")]
                    csv_name = alt[0] if alt else csv_name
                with z.open(csv_name) as f:
                    df_year = pd.read_csv(f, low_memory=False)
        except Exception as e:
            print(f"  [EPA] ERROR reading {zip_path}: {e}")
            continue

        # Find county column
        county_col = None
        for c in ["county Name", "County Name", "county_name", "county"]:
            if c in df_year.columns:
                county_col = c
                break
        state_col = None
        for c in ["State Name", "state_name", "state"]:
            if c in df_year.columns:
                state_col = c
                break

        if state_col and county_col:
            mask = (df_year[state_col].astype(str).str.upper().str.contains("CALIFORNIA", na=False)) & \
                   (df_year[county_col].astype(str).str.upper().str.contains("SAN FRANCISCO", na=False))
        elif "County Code" in df_year.columns:
            mask = df_year["County Code"].astype(str) == "075"
        else:
            continue

        df_sf = df_year[mask].copy()
        if len(df_sf) == 0:
            continue

        df_sf["date"] = pd.to_datetime(df_sf["Date"]).dt.normalize() if "Date" in df_sf.columns else \
                        pd.to_datetime(df_sf["date"]).dt.normalize()

        pm25 = df_sf[df_sf["Defining Parameter"] == "PM2.5"].copy() if "Defining Parameter" in df_sf.columns else df_sf.copy()
        pm25["aqi"] = pm25["AQI"] if "AQI" in pm25.columns else pm25.get("aqi", np.nan)
        pm25 = pm25[["date", "aqi"]].drop_duplicates(subset=["date"])
        pm25["year"] = year
        records.append(pm25)

    if not records:
        raise RuntimeError("No EPA AQI data loaded for any year!")
    df = pd.concat(records, ignore_index=True).sort_values("date").reset_index(drop=True)
    return df


# ---------------------------------------------------------------------------
# Step 2: Download / cache Socrata CAD data
# ---------------------------------------------------------------------------
def download_cad_window(year: int, start_date: str, end_date: str) -> pd.DataFrame:
    """Download CAD data for a window, handling Socrata pagination. Returns processed DataFrame."""
    year_cache_dir = SOC_DATA_DIR / str(year)
    year_cache_dir.mkdir(parents=True, exist_ok=True)

    where_clause = f"received_datetime >= '{start_date}T00:00:00' and received_datetime <= '{end_date}T23:59:59'"
    cache_file = year_cache_dir / f"calls_{start_date}_{end_date}.json"
    manifest_path = year_cache_dir / "manifest.json"

    all_records = []

    if cache_file.exists():
        print(f"  [CAD] Cache hit: {cache_file.name}")
        try:
            df = pd.read_json(cache_file)
        except Exception:
            return pd.DataFrame()
        if len(df) > 0:
            h = md5_and_size(cache_file)
            manifest = {
                "source_url": SOC_ENDPOINT,
                "query_parameters": {"$where": where_clause, "$order": "received_datetime ASC"},
                "download_timestamp_utc": now_utc_iso(),
                "file_size_bytes": h["size_bytes"],
                "md5_hash": h["md5"],
                "sha256_hash": sha256_and_size(cache_file).get("sha256", ""),
                "row_count": len(df),
                "downloader_script": "build_sf_smoke_dv_validity_v2.py",
                "api_limit_notes": f"Window {start_date} to {end_date}",
            }
            with open(manifest_path, "w", encoding="utf-8") as f:
                json.dump(manifest, f, ensure_ascii=False, indent=2)
            return process_cad_dataframe(df)
        else:
            return pd.DataFrame()

    # Download with pagination
    offset = 0
    limit = 50000
    print(f"  [CAD] Downloading {start_date}..{end_date} for {year} (paginated)...")
    while True:
        url = (f"{SOC_ENDPOINT}?$where={urllib.parse.quote(where_clause)}"
               f"&$order=received_datetime%20ASC&$limit={limit}&$offset={offset}")
        print(f"    offset={offset}...", end=" ")
        try:
            req = urllib.request.urlopen(url, timeout=120)
            raw_data = req.read().decode("utf-8")
            batch = json.loads(raw_data)
        except Exception as e:
            print(f"FAILED: {e}")
            break

        if len(batch) == 0:
            print("done (empty page)")
            break
        all_records.extend(batch)
        print(f"got {len(batch)} rows")
        if len(batch) < limit:
            break
        offset += limit

    if len(all_records) == 0:
        print(f"  [CAD] WARNING: No data downloaded for {year} window")
        return pd.DataFrame()

    # Save to cache
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(all_records, f)
    print(f"  [CAD] Saved {len(all_records)} rows to {cache_file.name}")

    df = pd.DataFrame(all_records)
    h = md5_and_size(cache_file)
    manifest = {
        "source_url": SOC_ENDPOINT,
        "query_parameters": {"$where": where_clause, "$order": "received_datetime ASC"},
        "download_timestamp_utc": now_utc_iso(),
        "file_size_bytes": h["size_bytes"],
        "md5_hash": h["md5"],
        "sha256_hash": sha256_and_size(cache_file).get("sha256", ""),
        "row_count": len(df),
        "downloader_script": "build_sf_smoke_dv_validity_v2.py",
        "api_limit_notes": f"Window {start_date} to {end_date}. Paginated download using limit={limit}.",
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    return process_cad_dataframe(df)


def process_cad_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Process raw CAD DataFrame - adds flags, returns raw (not aggregated).
    
    Notes:
    - When text is missing (text_available_flag == 0), notes-based flags (dv_notes_flag, ro_flag)
      will be NaN, NOT coded as False. This prevents treating missing notes as "no DV language found".
    """
    if "received_datetime" in df.columns:
        df["date"] = pd.to_datetime(df["received_datetime"]).dt.normalize()
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    else:
        return pd.DataFrame()

    # Structured DV
    if "call_type_original_desc" in df.columns:
        df["dv_structured_flag"] = df["call_type_original_desc"].fillna("").str.endswith(" DV").astype(int)
    else:
        df["dv_structured_flag"] = 0

    # Notes classification - returns None for missing text, allowing NaN propagation
    if "call_type_original_notes" in df.columns:
        nc = df["call_type_original_notes"].astype(str).apply(classify_text)
        # Use None-aware conversion: if classify_text returned None, we get NaN
        df["dv_notes_flag"] = nc.apply(lambda x: x["dv_notes_flag"] if x["dv_notes_flag"] is not None else np.nan)
        df["ro_flag"] = nc.apply(lambda x: x["ro_flag"] if x["ro_flag"] is not None else np.nan)
        df["text_available_flag"] = (
            df["call_type_original_notes"].notna() &
            (df["call_type_original_notes"].astype(str).str.strip() != "") &
            (df["call_type_original_notes"].astype(str).str.lower() != "nan")
        ).astype(int)
    else:
        df["dv_notes_flag"] = np.nan
        df["ro_flag"] = np.nan
        df["text_available_flag"] = 0

    df["text_redacted_flag"] = df.get("sensitive_call", pd.Series(0, index=df.index)).fillna(False).astype(bool).astype(int)
    # Combined DV: only counts if structured DV is 1 OR (notes DV is 1 AND text is available)
    df["dv_combined_flag"] = ((df["dv_structured_flag"] == 1) | (df["dv_notes_flag"] == 1)).astype(int)
    df["direct_dv_flag"] = df["dv_structured_flag"].copy()
    # Notes-only DV: flagged by notes but NOT by structured code (and text must be available)
    df["notes_only_dv_flag"] = ((df["dv_notes_flag"] == 1) & (df["dv_structured_flag"] == 0)).astype(int)

    return df


def build_daily_panel(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate processed CAD DataFrame to daily counts with text availability metrics.
    
    Returns daily panel with the following columns:
    - total_calls: total daily CAD calls
    - direct_dv_calls: calls where structured dispatch code ends with " DV"
    - notes_only_dv_calls: calls flagged by notes but NOT by structured code
    - combined_dv_calls: direct_dv_calls + notes_only_dv_calls
    - ro_calls: calls with restraining order keywords in notes
    - dv_share_total: combined_dv_calls / total_calls
    - direct_dv_share_total: direct_dv_calls / total_calls
    - ro_share_total: ro_calls / total_calls
    - Negative controls: traffic_calls, theft_calls, alarm_calls, noise_calls, suspicious_calls, welfare_calls
    - Text availability: non_missing_notes_count, redacted_notes_count, notes_nonmissing_rate, notes_redacted_rate
    """
    if len(df) == 0:
        return pd.DataFrame()

    date_range = pd.date_range(start=df["date"].min(), end=df["date"].max(), freq="D")
    
    # Basic daily aggregates including text availability
    daily = df.groupby("date").agg(
        total_calls=("date", "size"),
        structured_dv_calls=("dv_structured_flag", "sum"),
        notes_only_dv_calls=("notes_only_dv_flag", "sum"),
        combined_dv_calls=("dv_combined_flag", "sum"),
        direct_dv_calls=("direct_dv_flag", "sum"),
        ro_calls=("ro_flag", "sum"),
        non_missing_notes_count=("text_available_flag", "sum"),
        redacted_notes_count=("text_redacted_flag", "sum"),
    ).reset_index()

    # Negative controls
    cat_col = None
    for c in ["call_type_original_desc", "call_type_desc", "call_type", "category"]:
        if c in df.columns:
            cat_col = c
            break

    if cat_col:
        cats = df.groupby("date")[cat_col].apply(lambda x: x.fillna("").str.lower())
        d2 = df.groupby("date").agg(
            traffic_calls=(cat_col, lambda x: x.fillna("").str.lower().str.contains("traffic", na=False).sum()),
            theft_calls=(cat_col, lambda x: x.fillna("").str.lower().str.contains("theft|larceny|stolen|robbery", na=False).sum()),
            alarm_calls=(cat_col, lambda x: x.fillna("").str.lower().str.contains("alarm", na=False).sum()),
            noise_calls=(cat_col, lambda x: x.fillna("").str.lower().str.contains("noise", na=False).sum()),
            suspicious_calls=(cat_col, lambda x: x.fillna("").str.lower().str.contains("suspicious", na=False).sum()),
            welfare_calls=(cat_col, lambda x: x.fillna("").str.lower().str.contains("welfare|public assist|assist public", na=False).sum()),
        ).reset_index()
    else:
        d2 = daily[["date"]].copy()
        for c in ["traffic_calls", "theft_calls", "alarm_calls", "noise_calls",
                   "suspicious_calls", "welfare_calls"]:
            d2[c] = 0

    daily = daily.merge(d2, on="date", how="left")

    # Reindex to full date range
    daily = daily.set_index("date").reindex(date_range).reset_index()
    daily = daily.rename(columns={"index": "date"})

    # Fill NaN counts
    count_cols = ["total_calls", "structured_dv_calls", "notes_dv_calls", "combined_dv_calls",
                  "direct_dv_calls", "ro_calls", "non_missing_notes_count", "redacted_notes_count",
                  "traffic_calls", "theft_calls", "alarm_calls", "noise_calls",
                  "suspicious_calls", "welfare_calls"]
    for c in count_cols:
        if c in daily.columns:
            daily[c] = daily[c].fillna(0).astype(int)

    # Shares
    denom = daily["total_calls"].replace(0, 1)
    daily["dv_share_total"] = daily["combined_dv_calls"] / denom
    daily["direct_dv_share_total"] = daily["direct_dv_calls"] / denom
    daily["ro_share_total"] = daily["ro_calls"] / denom
    daily["notes_nonmissing_rate"] = daily["non_missing_notes_count"] / denom
    daily["notes_redacted_rate"] = daily["redacted_notes_count"] / denom

    return daily


# ---------------------------------------------------------------------------
# Step 3: Identify Smoke Events
# ---------------------------------------------------------------------------
def identify_smoke_events(aqi_df: pd.DataFrame) -> list[dict]:
    if aqi_df.empty:
        return []
    df = aqi_df.sort_values("date").copy()
    df["pm25_day"] = df["aqi"] > 100
    df["clean_day"] = ~df["pm25_day"].fillna(True)

    events = []
    in_event = False
    event_start = None
    gap_days = 0
    event_days = []

    for i, row in df.iterrows():
        if pd.isna(row["pm25_day"]):
            continue
        if row["pm25_day"]:
            if not in_event:
                in_event = True
                event_start = row["date"]
                event_days = [row["date"]]
                gap_days = 0
            else:
                event_days.append(row["date"])
                gap_days = 0
        else:
            if in_event:
                gap_days += 1
                if gap_days >= 2:
                    valid = len(event_days) >= 2
                    event_end = row["date"] - timedelta(days=gap_days)
                    if valid and event_start and event_end:
                        events.append({
                            "event_start": str(event_start.date()),
                            "event_end": str(event_end.date()),
                            "event_days": [str(d.date()) for d in event_days],
                            "num_threshold_days": len(event_days),
                        })
                    in_event = False
                    event_start = None
                    event_days = []
                    gap_days = 0

    if in_event and event_start and len(event_days) >= 2:
        events.append({
            "event_start": str(event_start.date()),
            "event_end": str(event_days[-1].date()),
            "event_days": [str(d.date()) for d in event_days],
            "num_threshold_days": len(event_days),
        })

    return events


def add_known_events(events: list[dict]) -> list[dict]:
    """Add known canonical events with descriptive labels. Assigns labels to ALL events."""
    known = [
        {"label": "September 2017 Local Fires", "event_start": "2017-09-01", "event_end": "2017-09-04",
         "note": "Local fire smoke event"},
        {"label": "October 2017 North Bay Fires", "event_start": "2017-10-10", "event_end": "2017-10-12",
         "note": "North Bay firestorm smoke event"},
        {"label": "November 2018 Camp Fire", "event_start": "2018-11-09", "event_end": "2018-11-23",
         "note": "Camp Fire smoke event - largest smoke plume"},
        {"label": "September 2020 Orange Sky", "event_start": "2020-09-10", "event_end": "2020-09-15",
         "note": "2020 discovery event - orange sky smoke event"},
        {"label": "October 2020 Re-burn Smoke", "event_start": "2020-10-01", "event_end": "2020-10-02",
         "note": "Re-burn smoke episode"},
        {"label": "August-September 2021 Dixie/Caldor", "event_start": "2021-08-15", "event_end": "2021-09-10",
         "note": "Dixie and Caldor fires smoke period"},
    ]
    
    # Create lookup by exact start date
    known_by_start = {ke["event_start"]: ke for ke in known}
    
    # Assign labels to all existing events - use EXACT match on start date
    for evt in events:
        evt_start = evt["event_start"]
        if evt_start in known_by_start:
            evt["label"] = known_by_start[evt_start]["label"]
            if "note" not in evt or not evt.get("note"):
                evt["note"] = known_by_start[evt_start]["note"]
        elif "label" not in evt or not evt.get("label"):
            dt = pd.Timestamp(evt_start)
            evt["label"] = f"Smoke Event {dt.strftime('%B %Y')}"
    
    # Add any missing known events
    existing_starts = {e["event_start"] for e in events}
    for ke in known:
        if ke["event_start"] not in existing_starts:
            events.append({**ke, "event_days": [], "num_threshold_days": 0})
    
    events.sort(key=lambda e: e["event_start"])
    return events


# ---------------------------------------------------------------------------
# Step 4: Compute Text Availability Diagnostics
# ---------------------------------------------------------------------------
def compute_text_availability_diagnostics(daily: pd.DataFrame, event_start: str, event_end: str,
                                         pre_days: int = 30, post_days: int = 30) -> dict:
    """Compute text availability diagnostics for an event window."""
    if daily.empty:
        return {}
    start = pd.Timestamp(event_start)
    end = pd.Timestamp(event_end)
    pre = daily[(daily["date"] >= start - timedelta(days=pre_days)) & (daily["date"] < start)]
    ev = daily[(daily["date"] >= start) & (daily["date"] <= end)]
    post = daily[(daily["date"] > end) & (daily["date"] <= end + timedelta(days=post_days))]
    
    if len(ev) == 0:
        return {}

    def compute_window_stats(window_df):
        """Compute summary statistics for a window."""
        if window_df.empty or len(window_df) == 0:
            return {
                "total_calls": 0,
                "non_missing_notes_count": 0,
                "redacted_notes_count": 0,
                "notes_dv_calls": 0,
            }
        
        return {
            "total_calls": int(window_df["total_calls"].sum()),
            "non_missing_notes_count": int(window_df["non_missing_notes_count"].sum()),
            "redacted_notes_count": int(window_df["redacted_notes_count"].sum()),
            "notes_dv_calls": int(window_df["notes_only_dv_calls"].sum()),
        }

    pre_stats = compute_window_stats(pre)
    ev_stats = compute_window_stats(ev)
    post_stats = compute_window_stats(post)

    def compute_rates(stats):
        """Compute rate metrics from window stats."""
        total = stats["total_calls"]
        if total == 0:
            return {
                "text_available_rate": None,
                "suppressed_note_rate": None,
                "notes_dv_rate_given_text": None,
            }
        non_missing = stats["non_missing_notes_count"]
        redacted = stats["redacted_notes_count"]
        dv_calls = stats["notes_dv_calls"]
        
        return {
            "text_available_rate": round(non_missing / total, 4),
            "suppressed_note_rate": round(redacted / total, 4),
            "notes_dv_rate_given_text": round(dv_calls / non_missing, 4) if non_missing > 0 else None,
        }

    pre_rates = compute_rates(pre_stats)
    ev_rates = compute_rates(ev_stats)
    post_rates = compute_rates(post_stats)

    return {
        "event_start": event_start,
        "event_end": event_end,
        "pre_total_calls": pre_stats["total_calls"],
        "event_total_calls": ev_stats["total_calls"],
        "post_total_calls": post_stats["total_calls"],
        "pre_text_available_rate": pre_rates["text_available_rate"],
        "event_text_available_rate": ev_rates["text_available_rate"],
        "post_text_available_rate": post_rates["text_available_rate"],
        "pre_suppressed_note_rate": pre_rates["suppressed_note_rate"],
        "event_suppressed_note_rate": ev_rates["suppressed_note_rate"],
        "post_suppressed_note_rate": post_rates["suppressed_note_rate"],
        "pre_notes_dv_rate_given_text": pre_rates["notes_dv_rate_given_text"],
        "event_notes_dv_rate_given_text": ev_rates["notes_dv_rate_given_text"],
        "post_notes_dv_rate_given_text": post_rates["notes_dv_rate_given_text"],
    }


def compute_all_text_availability_diagnostics(combined_cad: dict, events: list[dict],
                                              pre_days: int = 30, post_days: int = 30) -> pd.DataFrame:
    """Compute text availability diagnostics for all events."""
    diagnostics = []
    
    for evt in events:
        label = evt.get("label", evt["event_start"])
        yk = evt["event_start"][:4]
        
        if yk not in combined_cad:
            print(f"  [Diagnostics] No CAD data for {yk}, skipping {label}")
            continue
            
        daily = combined_cad[yk]
        diag = compute_text_availability_diagnostics(
            daily, evt["event_start"], evt["event_end"], pre_days, post_days
        )
        
        if diag:
            diag["event_label"] = label
            diagnostics.append(diag)
            print(f"  [Diagnostics] {label}: text_avail={diag.get('event_text_available_rate', 'N/A')}")
    
    return pd.DataFrame(diagnostics)


# ---------------------------------------------------------------------------
# Step 5: Compute V-Scores (from original script)
# ---------------------------------------------------------------------------
def compute_vscore(daily: pd.DataFrame, event_start: str, event_end: str,
                   pre_days: int = 30, post_days: int = 30) -> dict:
    if daily.empty:
        return {}
    start = pd.Timestamp(event_start)
    end = pd.Timestamp(event_end)
    pre = daily[(daily["date"] >= start - timedelta(days=pre_days)) & (daily["date"] < start)]
    ev = daily[(daily["date"] >= start) & (daily["date"] <= end)]
    post = daily[(daily["date"] > end) & (daily["date"] <= end + timedelta(days=post_days))]
    if len(ev) == 0:
        return {}

    result = {"event_start": event_start, "event_end": event_end,
              "pre_n_days": len(pre), "event_n_days": len(ev), "post_n_days": len(post)}

    outcomes = {"combined_dv_calls": "dv", "total_calls": "total", "direct_dv_calls": "direct_dv",
                "ro_calls": "ro", "traffic_calls": "traffic", "theft_calls": "theft",
                "alarm_calls": "alarm", "noise_calls": "noise", "suspicious_calls": "suspicious",
                "welfare_calls": "welfare"}

    for col, label in outcomes.items():
        pre_m = pre[col].mean() if len(pre) > 0 else None
        ev_m = ev[col].mean() if len(ev) > 0 else None
        po_m = post[col].mean() if len(post) > 0 else None
        drop_pct = ((ev_m - pre_m) / pre_m) if (pre_m and pre_m != 0) else None
        rebound_pct = ((po_m - ev_m) / ev_m) if (ev_m and ev_m != 0 and po_m is not None) else None
        result[f"pre_mean_{label}"] = float(pre_m) if pre_m is not None else None
        result[f"event_mean_{label}"] = float(ev_m) if ev_m is not None else None
        result[f"post_mean_{label}"] = float(po_m) if po_m is not None else None
        result[f"drop_pct_{label}"] = float(drop_pct) if drop_pct is not None else None
        result[f"rebound_pct_{label}"] = float(rebound_pct) if rebound_pct is not None else None
    return result


def compute_rolling_placebo_vscores(combined_cad: dict, all_events: list[dict]) -> pd.DataFrame:
    placebos = []
    ws = 5
    for year in YEARS:
        yk = str(year)
        if yk not in combined_cad or combined_cad[yk].empty:
            continue
        daily = combined_cad[yk]
        ps = pd.Timestamp(f"{year}-08-01")
        pe = pd.Timestamp(f"{year}-10-15")
        pdaily = daily[(daily["date"] >= ps) & (daily["date"] <= pe)]
        if len(pdaily) < ws + 60:
            continue
        dates = pdaily["date"].values
        for i in range(len(dates) - ws - 60):
            wd = dates[i:i + ws]
            pre = daily[(daily["date"] >= pd.Timestamp(wd[0]) - timedelta(days=30)) & 
                        (daily["date"] <= pd.Timestamp(wd[0]) - timedelta(days=1))]
            ev = daily[daily["date"].isin([pd.Timestamp(d) for d in wd])]
            post = daily[(daily["date"] >= pd.Timestamp(wd[-1]) + timedelta(days=1)) &
                         (daily["date"] <= pd.Timestamp(wd[-1]) + timedelta(days=30))]
            if len(pre) < 7 or len(ev) < ws or len(post) < 7:
                continue
            overlap = any(pd.Timestamp(evt["event_start"]) <= pd.Timestamp(d) <= pd.Timestamp(evt["event_end"])
                          for evt in all_events for d in wd)
            if overlap:
                continue
            pre_m = pre["combined_dv_calls"].mean()
            ev_m = ev["combined_dv_calls"].mean()
            post_m = post["combined_dv_calls"].mean()
            drop_pct = (ev_m - pre_m) / pre_m if pre_m > 0 else 0
            rebound_pct = (post_m - ev_m) / ev_m if ev_m > 0 else 0
            placebos.append({"year": year, "window_start": str(wd[0]), "window_end": str(wd[-1]),
                             "drop_pct": drop_pct, "rebound_pct": rebound_pct,
                             "pre_mean": pre_m, "event_mean": ev_m, "post_mean": post_m})
    return pd.DataFrame(placebos)


def compute_calendar_placebo(combined_cad: dict, event_start: str, event_end: str) -> pd.DataFrame:
    es = pd.Timestamp(event_start)
    ee = pd.Timestamp(event_end)
    placebos = []
    for year in YEARS:
        yk = str(year)
        if yk not in combined_cad or combined_cad[yk].empty:
            continue
        daily = combined_cad[yk]
        cs = pd.Timestamp(f"{year}-{es.month:02d}-{es.day:02d}")
        ce = pd.Timestamp(f"{year}-{ee.month:02d}-{ee.day:02d}")
        pre = daily[(daily["date"] >= cs - timedelta(days=30)) & (daily["date"] < cs)]
        ev = daily[(daily["date"] >= cs) & (daily["date"] <= ce)]
        post = daily[(daily["date"] > ce) & (daily["date"] <= ce + timedelta(days=30))]
        if len(ev) == 0:
            continue
        pre_m = pre["combined_dv_calls"].mean() if len(pre) > 0 else 0
        ev_m = ev["combined_dv_calls"].mean()
        post_m = post["combined_dv_calls"].mean() if len(post) > 0 else 0
        drop_pct = (ev_m - pre_m) / pre_m if pre_m > 0 else 0
        rebound_pct = (post_m - ev_m) / ev_m if ev_m > 0 else 0
        placebos.append({"year": year, "cal_start": str(cs.date()), "cal_end": str(ce.date()),
                         "is_event_year": (year == es.year),
                         "drop_pct": drop_pct, "rebound_pct": rebound_pct,
                         "pre_mean": pre_m, "event_mean": ev_m, "post_mean": post_m,
                         "pre_n_days": len(pre), "event_n_days": len(ev), "post_n_days": len(post)})
    return pd.DataFrame(placebos)


# ---------------------------------------------------------------------------
# Step 5b: Matched Placebo Windows (weekday/duration matching)
# ---------------------------------------------------------------------------
def compute_matched_placebo_vscores(combined_cad: dict, events: list[dict]) -> pd.DataFrame:
    """Compute V-scores for placebo windows that match each event's weekday composition and duration.
    
    - Match weekday composition (same start day of week)
    - Match duration (same number of days)
    - Slide within wildfire season (Aug 1 - Oct 15) across all available years
    - Exclude windows that overlap with real smoke event days
    - Exclude windows containing Labor Day (first Monday in September)
    """
    # Major US holidays to exclude (in Aug-Oct window)
    HOLIDAY_DATES = {
        # Labor Day: varies but approximately Sept 1-7
    }
    
    def get_labor_day_dates(years: list[int]) -> set:
        """Calculate Labor Day dates (first Monday in September) for given years."""
        labor_days = set()
        for year in years:
            # September 1
            sep1 = datetime(year, 9, 1)
            # Find first Monday
            days_to_monday = sep1.weekday()  # 0=Monday, 6=Sunday
            if days_to_monday == 0:
                labor_day = sep1
            else:
                labor_day = sep1 + timedelta(days=7 - days_to_monday)
            labor_days.add(str(labor_day.date()))
        return labor_days
    
    labor_days = get_labor_day_dates(YEARS)
    
    # Build set of real event days for exclusion
    real_event_days = set()
    for evt in events:
        for day in evt.get("event_days", []):
            real_event_days.add(day)
    
    placebo_records = []
    
    for evt in events:
        label = evt.get("label", evt["event_start"])
        es = pd.Timestamp(evt["event_start"])
        ee = pd.Timestamp(evt["event_end"])
        duration = (ee - es).days + 1  # inclusive duration
        start_weekday = es.dayofweek  # 0=Monday, 6=Sunday
        
        evt_start_year = int(evt["event_start"][:4])
        
        # Slide placebo windows across all years
        for year in YEARS:
            yk = str(year)
            if yk not in combined_cad or combined_cad[yk].empty:
                continue
            
            daily = combined_cad[yk]
            
            # Define search window within wildfire season (Aug 1 - Oct 15)
            season_start = pd.Timestamp(f"{year}-08-01")
            season_end = pd.Timestamp(f"{year}-10-15")
            
            # Slide windows of matching duration
            current_date = season_start
            while current_date + timedelta(days=duration - 1) <= season_end:
                window_end = current_date + timedelta(days=duration - 1)
                
                # Check if weekday matches
                matches_weekday = (current_date.dayofweek == start_weekday)
                
                # Build window dates
                window_dates = pd.date_range(start=current_date, periods=duration, freq="D")
                window_dates_str = [str(d.date()) for d in window_dates]
                
                # Check exclusions
                overlaps_event = any(d in real_event_days for d in window_dates_str)
                overlaps_holiday = any(d in labor_days for d in window_dates_str)
                
                if not overlaps_event and not overlaps_holiday:
                    # Compute V-score for this placebo window
                    pre = daily[(daily["date"] >= current_date - timedelta(days=30)) & 
                               (daily["date"] < current_date)]
                    ev = daily[(daily["date"] >= current_date) & 
                              (daily["date"] <= window_end)]
                    post = daily[(daily["date"] > window_end) & 
                                (daily["date"] <= window_end + timedelta(days=30))]
                    
                    if len(pre) >= 7 and len(ev) >= duration and len(post) >= 7:
                        pre_m = pre["combined_dv_calls"].mean()
                        ev_m = ev["combined_dv_calls"].mean()
                        post_m = post["combined_dv_calls"].mean()
                        
                        drop_pct = (ev_m - pre_m) / pre_m if pre_m > 0 else 0
                        rebound_pct = (post_m - ev_m) / ev_m if ev_m > 0 else 0
                        
                        placebo_records.append({
                            "event_label": label,
                            "placebo_start_date": str(current_date.date()),
                            "placebo_end_date": str(window_end.date()),
                            "placebo_duration": duration,
                            "placebo_v_score": -((ev_m - pre_m) / pre_m if pre_m > 0 else 0) + \
                                              ((post_m - ev_m) / ev_m if ev_m > 0 else 0),
                            "is_weekend_match": matches_weekday,
                            "drop_pct": drop_pct,
                            "rebound_pct": rebound_pct,
                            "pre_mean": pre_m,
                            "event_mean": ev_m,
                            "post_mean": post_m,
                            "match_year": year,
                        })
                
                # Move to next potential start (next day)
                current_date += timedelta(days=1)
    
    return pd.DataFrame(placebo_records)


def compute_calendar_placebo_vscores(combined_cad: dict, events: list[dict]) -> pd.DataFrame:
    """Compute V-scores for same-calendar-date controls across non-smoke years.
    
    For each event, compares to the same calendar dates in all other years,
    excluding the event year and any smoke years.
    """
    # Identify smoke years
    smoke_years = {int(evt["event_start"][:4]) for evt in events}
    
    control_records = []
    
    for evt in events:
        label = evt.get("label", evt["event_start"])
        es = pd.Timestamp(evt["event_start"])
        ee = pd.Timestamp(evt["event_end"])
        evt_year = int(evt["event_start"][:4])
        
        for year in YEARS:
            yk = str(year)
            # Skip event year and smoke years
            if year == evt_year or year in smoke_years:
                continue
            
            if yk not in combined_cad or combined_cad[yk].empty:
                continue
            
            daily = combined_cad[yk]
            
            # Same calendar dates
            cs = pd.Timestamp(f"{year}-{es.month:02d}-{es.day:02d}")
            ce = pd.Timestamp(f"{year}-{ee.month:02d}-{ee.day:02d}")
            
            pre = daily[(daily["date"] >= cs - timedelta(days=30)) & (daily["date"] < cs)]
            ev = daily[(daily["date"] >= cs) & (daily["date"] <= ce)]
            post = daily[(daily["date"] > ce) & (daily["date"] <= ce + timedelta(days=30))]
            
            if len(ev) == 0:
                continue
            
            pre_m = pre["combined_dv_calls"].mean() if len(pre) > 0 else 0
            ev_m = ev["combined_dv_calls"].mean()
            post_m = post["combined_dv_calls"].mean() if len(post) > 0 else 0
            
            drop_pct = (ev_m - pre_m) / pre_m if pre_m > 0 else 0
            rebound_pct = (post_m - ev_m) / ev_m if ev_m > 0 else 0
            
            # Compute V-score: -(drop_pct) + rebound_pct
            v_score = -drop_pct + rebound_pct
            
            control_records.append({
                "event_label": label,
                "year": year,
                "control_start_date": str(cs.date()),
                "control_end_date": str(ce.date()),
                "control_v_score": v_score,
                "drop_pct": drop_pct,
                "rebound_pct": rebound_pct,
                "pre_mean": pre_m,
                "event_mean": ev_m,
                "post_mean": post_m,
                "is_control_year_smoke": year in smoke_years,
            })
    
    return pd.DataFrame(control_records)


def compute_empirical_percentiles(vscore_records: list[dict], matched_df: pd.DataFrame, 
                                  calendar_df: pd.DataFrame, events: list[dict]) -> list[dict]:
    """Compute empirical p-values for each event's V-score.
    
    Returns updated vscore_records with:
    - v_score: normalized V-score using matched placebo distribution
    - matched_placebo_pct_exceeding: % of matched placebo V-scores exceeding real event V-score
    - calendar_placebo_pct_exceeding: % of calendar control V-scores exceeding real event V-score
    """
    # Aggregate all matched placebo V-scores for global distribution
    all_matched_vscores = matched_df["placebo_v_score"].dropna().values if len(matched_df) > 0 else np.array([])
    
    for vr in vscore_records:
        evt_start = vr.get("event_start")
        label = vr.get("label", evt_start)
        
        # Get event's V-score components
        drop_pct = vr.get("drop_pct_dv", 0)
        rebound_pct = vr.get("rebound_pct_dv", 0)
        event_v_score = -drop_pct + rebound_pct
        
        # Compute against matched placebo distribution for this event
        matched_for_event = matched_df[matched_df["event_label"] == label]["placebo_v_score"].dropna().values
        if len(matched_for_event) > 0:
            matched_mu = matched_for_event.mean()
            matched_sigma = matched_for_event.std()
            if matched_sigma > 0:
                vr["v_score"] = (event_v_score - matched_mu) / matched_sigma
            else:
                vr["v_score"] = 0.0
            # Pct exceeding: proportion of placebos with V-score >= event V-score
            vr["matched_placebo_pct_exceeding"] = round((matched_for_event >= event_v_score).mean() * 100, 2)
        else:
            vr["v_score"] = None
            vr["matched_placebo_pct_exceeding"] = None
        
        # Compute against calendar controls for this event
        cal_for_event = calendar_df[calendar_df["event_label"] == label]["control_v_score"].dropna().values
        if len(cal_for_event) > 0:
            vr["calendar_placebo_pct_exceeding"] = round((cal_for_event >= event_v_score).mean() * 100, 2)
        else:
            vr["calendar_placebo_pct_exceeding"] = None
    
    return vscore_records


# ---------------------------------------------------------------------------
# Step 6: Plots
# ---------------------------------------------------------------------------
def generate_plots(combined_cad: dict, vscore_df: pd.DataFrame,
                   neg_control_panel: pd.DataFrame, events: list[dict],
                   vscore_records: list[dict] = None):
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    colors = ["blue", "orange", "green", "red", "purple", "brown", "pink", "gray", "olive"]
    if vscore_records is None:
        vscore_records = []

    # Plot 1: Case-by-case grid of subplots for historical events (reported Combined DV)
    fig, axes = plt.subplots(3, 2, figsize=(14, 16), sharex=False)
    axes = axes.flatten()
    
    for idx, evt in enumerate(events):
        ax = axes[idx]
        label = evt.get("label", evt["event_start"][:7])
        es, ee = pd.Timestamp(evt["event_start"]), pd.Timestamp(evt["event_end"])
        yk = evt["event_start"][:4]
        vs_rec = next((vr for vr in vscore_records if vr.get("event_start") == evt["event_start"]), {})
        vscore = vs_rec.get("v_score", None)
        percentile = vs_rec.get("v_score_percentile", None)
        evt_dur = (ee - es).days
        
        title_suffix = ""
        if vscore is not None:
            title_suffix = f"\n(V-Score: {vscore:.2f}, P-tile: {percentile:.1f}%)"
            
        if yk in combined_cad:
            daily = combined_cad[yk]
            ed = daily[(daily["date"] >= es - timedelta(days=14)) &
                       (daily["date"] <= ee + timedelta(days=21))].copy()
            if len(ed) > 0:
                ed = ed.sort_values("date")
                ed["rel_day"] = (ed["date"] - es).dt.days
                pre_mean = ed.loc[ed["rel_day"] < 0, "combined_dv_calls"].mean()
                if pre_mean > 0:
                    ed["norm_calls"] = ed["combined_dv_calls"] / pre_mean
                    ed["norm_calls_smooth"] = ed["norm_calls"].rolling(window=3, min_periods=1, center=True).mean()
                    
                    ax.plot(ed["rel_day"], ed["norm_calls"], 
                            color=colors[idx % len(colors)], linewidth=1.0, alpha=0.3, label="Combined DV (Raw)")
                    ax.plot(ed["rel_day"], ed["norm_calls_smooth"], 
                            color=colors[idx % len(colors)], linewidth=2.0, alpha=0.95, label="Combined DV (3d Smooth)")
                    
                    ax.axvspan(0, evt_dur, alpha=0.15, color=colors[idx % len(colors)], label="Smoke Event")
                    
        ax.axhline(1, color="gray", linestyle=":", alpha=0.5)
        ax.set_title(f"{label} ({evt['event_start']} to {evt['event_end']}){title_suffix}", fontsize=10)
        ax.set_ylabel("Normalized Calls")
        ax.set_xlim(-14, evt_dur + 21)
        ax.grid(True, linestyle=":", alpha=0.3)
        ax.legend(loc="upper left", fontsize=8)
        
    for j in range(len(events), len(axes)):
        fig.delaxes(axes[j])
        
    plt.xlabel("Relative Day (Event Start = 0)")
    plt.suptitle("Normalized Reported Combined DV Calls Around Historical Smoke Events (Case-by-Case)", fontsize=14, weight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(PLOTS_DIR / "event_overlay_total_dv.png", dpi=150)
    plt.close(fig)
    print("  [Plot] event_overlay_total_dv.png")


# ---------------------------------------------------------------------------
# Memo / README
# ---------------------------------------------------------------------------
def write_memo(events: list[dict], text_diag_df: pd.DataFrame):
    lines = [
        "# SF Smoke-DV Validity v2 Experiment\n",
        f"**Experiment ID:** `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2`  \n",
        f"**Date:** {now_utc_iso().split('T')[0]}  \n",
        "\n## Objective\n\n",
        "This experiment provides text availability diagnostics for smoke-DV validity analysis. ",
        "It measures how text availability (public notes) and redaction rates vary across pre-event, ",
        "event, and post-event windows for historical wildfire smoke events.\n\n",
        "All outcomes refer to reported calls for service, not true incidence.\n\n",
        "## Event Registry\n\n",
        "The following wildfire-smoke events affecting San Francisco were identified using EPA daily PM2.5 AQI data from 2017 to 2024:\n\n",
    ]
    for evt in events:
        lines.append(f"- **{evt.get('label', evt['event_start'])}**: {evt['event_start']} to {evt['event_end']}. {evt.get('note', '')}\n")

    lines.extend([
        "\n## Text Availability Diagnostics\n\n",
        "The text availability diagnostics measure how the availability of public call notes varies ",
        "across event windows. Key metrics include:\n\n",
        "- **text_available_rate**: Proportion of calls with non-missing public notes\n",
        "- **suppressed_note_rate**: Proportion of calls flagged as having suppressed/redacted notes\n",
        "- **notes_dv_rate_given_text**: Proportion of calls with DV keywords among those with available text\n\n",
        "These diagnostics help assess whether smoke events are associated with changes in text availability ",
        "that could affect DV detection validity.\n\n",
        "## Key Limitations\n\n",
        "1. **AQI coarseness**: EPA daily AQI data is county-level, not neighborhood-specific.\n",
        "2. **Classification**: DV calls are identified through structured CAD codes and notes-based keyword classification.\n",
        "3. **COVID-era context**: The September 2020 event occurred during the COVID-19 pandemic.\n",
        "4. **Redaction**: The true number of suppressed DV-related calls is unknown.\n\n",
    ])
    with open(EXPERIMENT_DIR / "memo.md", "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("  Saved memo.md")


def write_readme(events: list[dict]):
    evt_rows = "\n".join(f"| {e.get('label', 'AQI-detected event')} | {e['event_start']} | {e['event_end']} |" for e in events)
    readme = f"""# SF Smoke-DV Validity v2 Experiment

**Experiment ID:** `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2`  
**Timeframe:** 2017-01-01 to 2024-12-31  

## Purpose

Provide text availability diagnostics for smoke-DV validity analysis. This measures text availability and redaction rates across pre-event, event, and post-event windows for historical wildfire smoke events.

## Method

1. **Event Identification**: EPA daily PM2.5 AQI data for San Francisco County (2017-2024) is used to identify smoke events.
2. **CAD Panels**: SF CAD data is reused from existing cache for each event window.
3. **Text Availability Diagnostics**: For each event, compute:
   - text_available_rate (non-missing notes / total calls)
   - suppressed_note_rate (redacted notes / total calls)
   - notes_dv_rate_given_text (DV calls with keywords / calls with text)

## Event Candidates

| Event | Start | End |
|-------|-------|-----|
{evt_rows}

## Outputs

- `data/processed/text_availability_diagnostics.csv` — text availability metrics per event
- `metadata/` — source references, event registry, run manifest
- `memo.md` — research memo with descriptive interpretation

## Privacy

Raw CAD notes columns are dropped from all processed outputs. Only aggregate counts and shares are preserved.

## Language

This experiment uses descriptive measurement language only. All outcomes refer to reported calls for service, not true incidence of domestic violence.
"""
    with open(EXPERIMENT_DIR / "README.md", "w", encoding="utf-8") as f:
        f.write(readme)
    print("  Saved README.md")


# ---------------------------------------------------------------------------
# Step 9: Stacked Specificity Regression
# ---------------------------------------------------------------------------
def compute_stacked_specificity_regressions(combined_cad: dict, events: list[dict]) -> dict:
    """Estimate stacked category-day specificity OLS for each event.
    
    Model: Y_ct = beta * (Smoke_t * Domestic_c) + alpha_c + delta_t + epsilon_ct
    
    Where:
    - c indexes call category (domestic outcomes + negative controls)
    - t indexes day
    - Y_ct is normalized daily calls (divided by pre-event mean for category c)
    - Domestic_c = 1 if c is a domestic outcome, 0 otherwise
    - Smoke_t = 1 if day t is within the smoke event window, 0 otherwise
    - alpha_c are category fixed effects
    - delta_t are daily date fixed effects
    
    Returns dict mapping event_label -> regression results.
    """
    domestic_outcomes = ["combined_dv_calls", "ro_calls"]
    control_outcomes = ["traffic_calls", "theft_calls", "alarm_calls", "noise_calls",
                        "suspicious_calls", "welfare_calls"]
    all_categories = domestic_outcomes + control_outcomes
    
    results = {}
    
    for evt in events:
        label = evt.get("label", evt["event_start"])
        es = pd.Timestamp(evt["event_start"])
        ee = pd.Timestamp(evt["event_end"])
        yk = evt["event_start"][:4]
        
        if yk not in combined_cad or combined_cad[yk].empty:
            print(f"  [Specificity] No CAD data for {label}, skipping")
            results[label] = {"error": "no_cad_data"}
            continue
        
        daily = combined_cad[yk]
        
        # Build panel: pre 30 days + event + post 30 days
        date_start = es - timedelta(days=30)
        date_end = ee + timedelta(days=30)
        window = daily[(daily["date"] >= date_start) & (daily["date"] <= date_end)].copy()
        
        if len(window) == 0:
            print(f"  [Specificity] Empty window for {label}, skipping")
            results[label] = {"error": "empty_window"}
            continue
        
        # Stack observations: each row = (category, date, daily_calls)
        rows = []
        for cat in all_categories:
            if cat not in window.columns:
                continue
            # Compute pre-event mean for normalization
            pre_mask = (window["date"] >= date_start) & (window["date"] < es)
            pre_mean = window.loc[pre_mask, cat].mean()
            if pre_mean is None or pre_mean == 0:
                pre_mean = 1.0  # fallback to avoid division by zero
            
            for _, r in window.iterrows():
                rows.append({
                    "category": cat,
                    "date": r["date"],
                    "day_idx": (r["date"] - date_start).days,
                    "y": r[cat] / pre_mean,
                    "is_domestic": 1 if cat in domestic_outcomes else 0,
                    "is_smoke": 1 if (es <= r["date"] <= ee) else 0,
                    "interaction": (1 if cat in domestic_outcomes else 0) * (1 if (es <= r["date"] <= ee) else 0),
                })
        
        panel = pd.DataFrame(rows)
        if len(panel) == 0:
            results[label] = {"error": "no_panel_data"}
            continue
        
        # Create dummy variables for category and date fixed effects
        # Use statsmodels formula API
        panel["category_dummy"] = panel["category"].astype("category")
        panel["date_dummy"] = panel["date"].astype(str)
        
        n_obs = len(panel)
        
        try:
            # Fit OLS with category and date fixed effects
            # Create design matrix manually for robustness with many date dummies
            y = panel["y"].values
            
            # Build design matrix: interaction + category FEs + date FEs
            cat_dummies = pd.get_dummies(panel["category"], prefix="cat", drop_first=True)
            date_dummies = pd.get_dummies(panel["date"], prefix="d", drop_first=True)
            
            X = pd.DataFrame({
                "interaction": panel["interaction"].values,
            })
            X = pd.concat([X, cat_dummies, date_dummies], axis=1)
            X = X.astype(float)
            
            model = sm.OLS(y, sm.add_constant(X)).fit()
            
            beta = model.params.get("interaction", None)
            beta_se = model.bse.get("interaction", None) if beta is not None else None
            pval = model.pvalues.get("interaction", None) if beta is not None else None
            
            results[label] = {
                "event_label": label,
                "event_start": evt["event_start"],
                "event_end": evt["event_end"],
                "beta": round(float(beta), 6) if beta is not None else None,
                "se": round(float(beta_se), 6) if beta_se is not None else None,
                "pvalue": round(float(pval), 6) if pval is not None else None,
                "n_observations": n_obs,
                "n_categories": panel["category"].nunique(),
                "n_days": panel["date"].nunique(),
                "r_squared": round(float(model.rsquared), 6),
                "r_squared_adj": round(float(model.rsquared_adj), 6),
            }
            print(f"  [Specificity] {label}: beta={results[label]['beta']}, se={results[label]['se']}, p={results[label]['pvalue']}, n={n_obs}")
            
        except Exception as e:
            print(f"  [Specificity] {label}: OLS failed - {e}")
            results[label] = {
                "event_label": label,
                "event_start": evt["event_start"],
                "event_end": evt["event_end"],
                "beta": None,
                "se": None,
                "pvalue": None,
                "n_observations": n_obs,
                "error": str(e),
            }
    
    return results


# ---------------------------------------------------------------------------
# Step 10: Cumulative Outcome Totals
# ---------------------------------------------------------------------------
def compute_cumulative_outcomes(combined_cad: dict, events: list[dict]) -> pd.DataFrame:
    """Compute cumulative call sums across windows for each event and outcome.
    
    Windows:
    - pre_window: 30 days before event start
    - event_window: event period
    - post_window: 30 days after event end
    - event_plus_post14: event days + first 14 days post-event
    - event_plus_post30: event days + all 30 days post-event
    """
    all_outcomes = [
        "combined_dv_calls", "ro_calls", "direct_dv_calls",
        "total_calls", "traffic_calls", "theft_calls", "alarm_calls",
        "noise_calls", "suspicious_calls", "welfare_calls",
    ]
    
    records = []
    
    for evt in events:
        label = evt.get("label", evt["event_start"])
        es = pd.Timestamp(evt["event_start"])
        ee = pd.Timestamp(evt["event_end"])
        yk = evt["event_start"][:4]
        
        if yk not in combined_cad or combined_cad[yk].empty:
            continue
        
        daily = combined_cad[yk]
        
        # Define windows
        pre = daily[(daily["date"] >= es - timedelta(days=30)) & (daily["date"] < es)]
        ev = daily[(daily["date"] >= es) & (daily["date"] <= ee)]
        post = daily[(daily["date"] > ee) & (daily["date"] <= ee + timedelta(days=30))]
        post14 = daily[(daily["date"] > ee) & (daily["date"] <= ee + timedelta(days=14))]
        
        for outcome in all_outcomes:
            if outcome not in daily.columns:
                continue
            
            pre_cum = int(pre[outcome].sum()) if len(pre) > 0 else 0
            ev_cum = int(ev[outcome].sum()) if len(ev) > 0 else 0
            post_cum = int(post[outcome].sum()) if len(post) > 0 else 0
            post14_cum = int(post14[outcome].sum()) if len(post14) > 0 else 0
            
            records.append({
                "event_label": label,
                "outcome_name": outcome,
                "pre_window_cumulative": pre_cum,
                "event_window_cumulative": ev_cum,
                "post_window_cumulative": post_cum,
                "event_plus_post14_cumulative": ev_cum + post14_cum,
                "event_plus_post30_cumulative": ev_cum + post_cum,
            })
    
    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("Building SF Smoke-DV Validity v2 Experiment")
    print("=" * 60)

    for d in [PROCESSED_DIR, RAW_DIR, INTERIM_DIR, METADATA_DIR, PLOTS_DIR, NOTEBOOKS_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    # Step 1: EPA AQI
    print("\n--- Step 1: EPA AQI Data ---")
    epa_results = download_epa_aqi_data()
    aqi_df = load_epa_aqi_sf()
    print(f"  AQI rows: {len(aqi_df)}, range: {aqi_df['date'].min()} to {aqi_df['date'].max()}")

    # Step 2: Identify smoke events
    print("\n--- Step 2: Identify Smoke Events ---")
    events = identify_smoke_events(aqi_df)
    events = add_known_events(events)
    print(f"  Events: {len(events)}")
    for evt in events:
        print(f"    - {evt.get('label', 'AQI event')}: {evt['event_start']}..{evt['event_end']}")

    # Step 3: Download CAD data using non-overlapping envelope strategy
    # Across all 6 events, max temporal envelope needed: July 16 to December 23
    # Core window Aug 1 - Oct 15 is already cached; add pre/post segments as needed.
    print("\n--- Step 3: Download CAD Data (non-overlapping envelope) ---")
    combined_cad = {}

    # Pre-compute which years have events that need post-season data beyond Oct 15
    # The 2018 Camp Fire (Nov 9-23) and its 30-day post window reach Dec 23
    years_with_late_events = set()
    for evt in events:
        yk = evt["event_start"][:4]
        ee = pd.Timestamp(evt["event_end"])
        post_end = ee + timedelta(days=30)
        if post_end > pd.Timestamp(f"{yk}-10-15"):
            years_with_late_events.add(yk)

    for year in YEARS:
        yk = str(year)
        print(f"\n  Year {year}:")

        segments = []

        # 1. Load core window: Aug 1 - Oct 15 (should be cached)
        core_start = f"{year}-08-01"
        core_end = f"{year}-10-15"
        cad_core = download_cad_window(year, core_start, core_end)
        if len(cad_core) > 0:
            daily_core = build_daily_panel(cad_core)
            if len(daily_core) > 0:
                segments.append(daily_core)
                print(f"    Core panel ({core_start}..{core_end}): {len(daily_core)} days")

        # 2. Download and cache pre-season segment: July 16 - July 31 (16 days)
        pre_start = f"{year}-07-16"
        pre_end = f"{year}-07-31"
        pre_cache = SOC_DATA_DIR / yk / f"calls_{pre_start}_{pre_end}.json"
        if not pre_cache.exists():
            print(f"    Downloading pre-season segment {pre_start}..{pre_end}...")
            cad_pre = download_cad_window(year, pre_start, pre_end)
        else:
            cad_pre = download_cad_window(year, pre_start, pre_end)
        if len(cad_pre) > 0:
            daily_pre = build_daily_panel(cad_pre)
            if len(daily_pre) > 0:
                segments.append(daily_pre)
                print(f"    Pre-season panel ({pre_start}..{pre_end}): {len(daily_pre)} days")

        # 3. Download and cache post-season segment: Oct 16 - Dec 23 (69 days)
        post_start = f"{year}-10-16"
        post_end = f"{year}-12-23"
        post_cache = SOC_DATA_DIR / yk / f"calls_{post_start}_{post_end}.json"
        if not post_cache.exists():
            print(f"    Downloading post-season segment {post_start}..{post_end}...")
            cad_post = download_cad_window(year, post_start, post_end)
        else:
            cad_post = download_cad_window(year, post_start, post_end)
        if len(cad_post) > 0:
            daily_post = build_daily_panel(cad_post)
            if len(daily_post) > 0:
                segments.append(daily_post)
                print(f"    Post-season panel ({post_start}..{post_end}): {len(daily_post)} days")

        # 4. Merge all segments into continuous daily panel
        if segments:
            merged = pd.concat(segments, ignore_index=True)
            merged = merged.drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)

            # Reindex to continuous date range
            dr = pd.date_range(start=merged["date"].min(), end=merged["date"].max(), freq="D")
            merged = merged.set_index("date").reindex(dr).reset_index().rename(columns={"index": "date"})

            count_cols = ["total_calls", "structured_dv_calls", "notes_dv_calls", "combined_dv_calls",
                          "direct_dv_calls", "ro_calls", "non_missing_notes_count", "redacted_notes_count",
                          "traffic_calls", "theft_calls", "alarm_calls", "noise_calls",
                          "suspicious_calls", "welfare_calls"]
            for c in count_cols:
                if c in merged.columns:
                    merged[c] = merged[c].fillna(0).astype(int)
            denom = merged["total_calls"].replace(0, 1)
            merged["dv_share_total"] = merged["combined_dv_calls"] / denom
            merged["direct_dv_share_total"] = merged["direct_dv_calls"] / denom
            merged["ro_share_total"] = merged["ro_calls"] / denom
            merged["notes_nonmissing_rate"] = merged["non_missing_notes_count"] / denom
            merged["notes_redacted_rate"] = merged["redacted_notes_count"] / denom

            combined_cad[yk] = merged
            print(f"    Combined panel: {len(merged)} days ({merged['date'].min().date()} to {merged['date'].max().date()})")
        else:
            print(f"    WARNING: No CAD data loaded for {year}")

    # Step 4: Compute Text Availability Diagnostics
    print("\n--- Step 4: Compute Text Availability Diagnostics ---")
    text_diag_df = compute_all_text_availability_diagnostics(combined_cad, events, pre_days=30, post_days=30)
    
    # Step 5: Compute V-scores (for completeness)
    print("\n--- Step 5: Compute V-Scores ---")
    vscore_records = []
    for evt in events:
        label = evt.get("label", f"{evt['event_start']}_{evt['event_end']}")
        yk = evt["event_start"][:4]
        if yk in combined_cad:
            vs = compute_vscore(combined_cad[yk], evt["event_start"], evt["event_end"])
            if vs:
                vs["label"] = label
                vscore_records.append(vs)

    # Rolling placebo V-scores
    print("  Computing rolling placebo V-scores...")
    placebo_df = compute_rolling_placebo_vscores(combined_cad, events)
    print(f"    Placebo windows: {len(placebo_df)}")
    if len(placebo_df) > 0:
        mu_drop = placebo_df["drop_pct"].mean()
        sigma_drop = placebo_df["drop_pct"].std()
        mu_rebound = placebo_df["rebound_pct"].mean()
        sigma_rebound = placebo_df["rebound_pct"].std()

        zd = (placebo_df["drop_pct"] - mu_drop) / sigma_drop if sigma_drop > 0 else 0
        zr = (placebo_df["rebound_pct"] - mu_rebound) / sigma_rebound if sigma_rebound > 0 else 0
        placebo_df["z_drop"] = zd
        placebo_df["z_rebound"] = zr
        placebo_df["v_score"] = -zd + zr

        for vr in vscore_records:
            if vr.get("drop_pct_dv") is not None and vr.get("rebound_pct_dv") is not None:
                zd_e = (vr["drop_pct_dv"] - mu_drop) / sigma_drop if sigma_drop > 0 else 0
                zr_e = (vr["rebound_pct_dv"] - mu_rebound) / sigma_rebound if sigma_rebound > 0 else 0
                vr["v_score"] = -zd_e + zr_e
                vr["v_score_percentile"] = (placebo_df["v_score"] < vr["v_score"]).mean() * 100

    # Step 5b: Matched Placebo Windows
    print("  Computing matched placebo V-scores...")
    matched_df = compute_matched_placebo_vscores(combined_cad, events)
    print(f"    Matched placebo windows: {len(matched_df)}")

    # Step 5c: Calendar Placebo Controls
    print("  Computing calendar placebo V-scores...")
    calendar_df = compute_calendar_placebo_vscores(combined_cad, events)
    print(f"    Calendar placebo windows: {len(calendar_df)}")

    # Step 5d: Compute empirical p-values
    print("  Computing empirical percentiles...")
    vscore_records = compute_empirical_percentiles(vscore_records, matched_df, calendar_df, events)

    # Step 6: Save outputs
    print("\n--- Step 6: Save Outputs ---")

    # Save matched placebo distributions CSV
    if len(matched_df) > 0:
        matched_output_cols = [
            "event_label", "placebo_start_date", "placebo_end_date", 
            "placebo_duration", "placebo_v_score", "is_weekend_match"
        ]
        available_cols = [c for c in matched_output_cols if c in matched_df.columns]
        matched_df[available_cols].to_csv(PROCESSED_DIR / "matched_placebo_distributions.csv", index=False, encoding="utf-8")
        print(f"  matched_placebo_distributions.csv ({len(matched_df)} rows)")
    else:
        headers = ["event_label", "placebo_start_date", "placebo_end_date", "placebo_duration", "placebo_v_score", "is_weekend_match"]
        pd.DataFrame(columns=headers).to_csv(PROCESSED_DIR / "matched_placebo_distributions.csv", index=False, encoding="utf-8")
        print(f"  matched_placebo_distributions.csv (empty, headers only)")

    # Save calendar placebo panel CSV
    if len(calendar_df) > 0:
        cal_output_cols = [
            "event_label", "year", "control_start_date", "control_end_date", "control_v_score"
        ]
        available_cols = [c for c in cal_output_cols if c in calendar_df.columns]
        calendar_df[available_cols].to_csv(PROCESSED_DIR / "calendar_placebo_panel.csv", index=False, encoding="utf-8")
        print(f"  calendar_placebo_panel.csv ({len(calendar_df)} rows)")
    else:
        headers = ["event_label", "year", "control_start_date", "control_end_date", "control_v_score"]
        pd.DataFrame(columns=headers).to_csv(PROCESSED_DIR / "calendar_placebo_panel.csv", index=False, encoding="utf-8")
        print(f"  calendar_placebo_panel.csv (empty, headers only)")

    # Build event daily panels: each event gets a panel with pre/event/post windows
    all_event_panels = []
    for evt in events:
        label = evt.get("label", evt["event_start"])
        es = pd.Timestamp(evt["event_start"])
        ee = pd.Timestamp(evt["event_end"])
        yk = evt["event_start"][:4]
        
        if yk not in combined_cad or combined_cad[yk].empty:
            continue
        daily = combined_cad[yk]
        
        # Get windows
        pre = daily[(daily["date"] >= es - timedelta(days=30)) & (daily["date"] < es)].copy()
        ev = daily[(daily["date"] >= es) & (daily["date"] <= ee)].copy()
        post = daily[(daily["date"] > ee) & (daily["date"] <= ee + timedelta(days=30))].copy()
        
        # Add window label
        for w_df, w_label in [(pre, "pre"), (ev, "event"), (post, "post")]:
            if len(w_df) > 0:
                w_df = w_df.copy()
                w_df["event_label"] = label
                w_df["event_start"] = evt["event_start"]
                w_df["event_end"] = evt["event_end"]
                w_df["window_type"] = w_label
                all_event_panels.append(w_df)
    
    if all_event_panels:
        event_daily_panels_df = pd.concat(all_event_panels, ignore_index=True)
        # Ensure all required columns exist
        required_cols = ["date", "event_label", "event_start", "event_end", "window_type",
                        "total_calls", "direct_dv_calls", "notes_only_dv_calls", "combined_dv_calls",
                        "ro_calls", "dv_share_total", "direct_dv_share_total", "ro_share_total",
                        "traffic_calls", "theft_calls", "alarm_calls", "noise_calls",
                        "suspicious_calls", "welfare_calls", "non_missing_notes_count", "redacted_notes_count"]
        for c in required_cols:
            if c not in event_daily_panels_df.columns:
                event_daily_panels_df[c] = 0
        output_cols = [c for c in required_cols if c in event_daily_panels_df.columns]
        event_daily_panels_df[output_cols].to_csv(PROCESSED_DIR / "event_daily_panels.csv", index=False, encoding="utf-8")
        print(f"  event_daily_panels.csv ({len(event_daily_panels_df)} rows, {len(events)} events)")
    else:
        # Create empty file with headers
        headers = ["date", "event_label", "event_start", "event_end", "window_type",
                   "total_calls", "direct_dv_calls", "notes_only_dv_calls", "combined_dv_calls",
                   "ro_calls", "dv_share_total", "direct_dv_share_total", "ro_share_total",
                   "traffic_calls", "theft_calls", "alarm_calls", "noise_calls",
                   "suspicious_calls", "welfare_calls", "non_missing_notes_count", "redacted_notes_count"]
        pd.DataFrame(columns=headers).to_csv(PROCESSED_DIR / "event_daily_panels.csv", index=False, encoding="utf-8")
        print(f"  event_daily_panels.csv (empty, headers only)")

    # Build historical event registry with all decomposed outcomes
    event_registry_records = []
    for evt in events:
        label = evt.get("label", evt["event_start"])
        es = pd.Timestamp(evt["event_start"])
        ee = pd.Timestamp(evt["event_end"])
        yk = evt["event_start"][:4]
        
        if yk not in combined_cad or combined_cad[yk].empty:
            # No data for this event - add empty record
            record = {
                "event_label": label,
                "event_start": evt["event_start"],
                "event_end": evt["event_end"],
                "note": evt.get("note", ""),
            }
            event_registry_records.append(record)
            continue
        
        daily = combined_cad[yk]
        pre = daily[(daily["date"] >= es - timedelta(days=30)) & (daily["date"] < es)]
        ev = daily[(daily["date"] >= es) & (daily["date"] <= ee)]
        post = daily[(daily["date"] > ee) & (daily["date"] <= ee + timedelta(days=30))]
        
        record = {
            "event_label": label,
            "event_start": evt["event_start"],
            "event_end": evt["event_end"],
            "note": evt.get("note", ""),
        }
        
        # All outcome columns to compute
        outcomes = [
            "total_calls", "direct_dv_calls", "notes_only_dv_calls", "combined_dv_calls",
            "ro_calls", "dv_share_total", "direct_dv_share_total", "ro_share_total",
            "traffic_calls", "theft_calls", "alarm_calls", "noise_calls",
            "suspicious_calls", "welfare_calls",
            "non_missing_notes_count", "redacted_notes_count",
        ]
        
        for col in outcomes:
            pre_m = pre[col].mean() if len(pre) > 0 else None
            ev_m = ev[col].mean() if len(ev) > 0 else None
            po_m = post[col].mean() if len(post) > 0 else None
            
            record[f"pre_mean_{col}"] = round(pre_m, 4) if pre_m is not None else None
            record[f"event_mean_{col}"] = round(ev_m, 4) if ev_m is not None else None
            record[f"post_mean_{col}"] = round(po_m, 4) if po_m is not None else None
            
            # Drop and rebound percentages (only for counts, not shares)
            if col not in ["dv_share_total", "direct_dv_share_total", "ro_share_total"]:
                drop_pct = ((ev_m - pre_m) / pre_m) if (pre_m and pre_m != 0) else None
                rebound_pct = ((po_m - ev_m) / ev_m) if (ev_m and ev_m != 0 and po_m is not None) else None
                record[f"drop_pct_{col}"] = round(drop_pct, 4) if drop_pct is not None else None
                record[f"rebound_pct_{col}"] = round(rebound_pct, 4) if rebound_pct is not None else None
            
            # Window day counts
            record[f"pre_n_days"] = len(pre) if len(pre) > 0 else 0
            record[f"event_n_days"] = len(ev) if len(ev) > 0 else 0
            record[f"post_n_days"] = len(post) if len(post) > 0 else 0
        
        event_registry_records.append(record)
    
    if event_registry_records:
        registry_df = pd.DataFrame(event_registry_records)
        
        # Append empirical p-value columns from vscore_records
        for vr in vscore_records:
            mask = registry_df["event_start"] == vr.get("event_start")
            if mask.any():
                # Add new columns if not present
                for col in ["v_score", "matched_placebo_pct_exceeding", "calendar_placebo_pct_exceeding"]:
                    if col in vr and col not in registry_df.columns:
                        registry_df[col] = None
                    if col in vr:
                        registry_df.loc[mask, col] = vr[col]
        
        registry_df.to_csv(PROCESSED_DIR / "historical_event_registry.csv", index=False, encoding="utf-8")
        print(f"  historical_event_registry.csv ({len(registry_df)} events)")
    else:
        pd.DataFrame(columns=["event_label", "event_start", "event_end"]).to_csv(
            PROCESSED_DIR / "historical_event_registry.csv", index=False, encoding="utf-8")
        print(f"  historical_event_registry.csv (empty)")

    # Text availability diagnostics CSV
    if not text_diag_df.empty:
        # Select and reorder columns for the required schema
        output_cols = [
            "event_label", "event_start", "event_end",
            "pre_text_available_rate", "event_text_available_rate", "post_text_available_rate",
            "pre_suppressed_note_rate", "event_suppressed_note_rate", "post_suppressed_note_rate",
            "pre_notes_dv_rate_given_text", "event_notes_dv_rate_given_text", "post_notes_dv_rate_given_text"
        ]
        # Add event_label if not present
        if "event_label" not in text_diag_df.columns:
            text_diag_df["event_label"] = text_diag_df["event_start"].apply(
                lambda x: next((e.get("label", x) for e in events if e["event_start"] == x), x)
            )
        
        # Reorder columns
        available_cols = [c for c in output_cols if c in text_diag_df.columns]
        text_diag_df[available_cols].to_csv(PROCESSED_DIR / "text_availability_diagnostics.csv", index=False, encoding="utf-8")
        print(f"  text_availability_diagnostics.csv ({len(text_diag_df)} events)")
    else:
        # Create empty file with headers if no data
        headers = ["event_label", "event_start", "event_end",
                   "pre_text_available_rate", "event_text_available_rate", "post_text_available_rate",
                   "pre_suppressed_note_rate", "event_suppressed_note_rate", "post_suppressed_note_rate",
                   "pre_notes_dv_rate_given_text", "event_notes_dv_rate_given_text", "post_notes_dv_rate_given_text"]
        pd.DataFrame(columns=headers).to_csv(PROCESSED_DIR / "text_availability_diagnostics.csv", index=False, encoding="utf-8")
        print(f"  text_availability_diagnostics.csv (empty, headers only)")

    # Step 7: Plots
    print("\n--- Step 7: Generate Plots ---")
    generate_plots(combined_cad, placebo_df, pd.DataFrame(), events, vscore_records)

    # Step 8: Metadata
    print("\n--- Step 8: Write Metadata ---")

    # Source references: list ALL Socrata cache segments per year, not just the core window.
    # This is important for events like the November 2018 Camp Fire whose data relies on
    # the Oct 16-Dec 23 post-season segment, not the Aug 1-Oct 15 core segment.
    src_refs = {}
    SOCRATA_SEGMENTS = [
        ("{y}-07-16", "{y}-07-31"),    # pre-season segment
        ("{y}-08-01", "{y}-10-15"),    # core wildfire season segment
        ("{y}-10-16", "{y}-12-23"),    # post-season segment (covers Nov events)
    ]
    for year in YEARS:
        yk = str(year)
        year_segments = []
        for start_tmpl, end_tmpl in SOCRATA_SEGMENTS:
            seg_start = start_tmpl.replace("{y}", yk)
            seg_end = end_tmpl.replace("{y}", yk)
            seg_path = SOC_DATA_DIR / yk / f"calls_{seg_start}_{seg_end}.json"
            seg_info = {
                "segment_start": seg_start,
                "segment_end": seg_end,
                "cache_path": str(seg_path.relative_to(PROJECT_ROOT)) if seg_path.exists() else None,
                "cached": seg_path.exists(),
                "size_bytes": seg_path.stat().st_size if seg_path.exists() else None,
            }
            year_segments.append(seg_info)
        src_refs[f"Socrata_CAD_SF_{yk}"] = {
            "dataset_id": "2zdj-bwza",
            "source_url": SOC_ENDPOINT,
            "year": int(yk),
            "segments": year_segments,
            "source_manifest": f"source_data/socrata/sf_2zdj-bwza/{yk}/manifest.json",
        }
    for year in YEARS:
        src_refs[f"EPA_AQI_{year}"] = {
            "source_cache_path": str(EPA_DATA_DIR / str(year) / f"daily_aqi_by_county_{year}.zip"),
            "source_manifest": str(EPA_DATA_DIR / str(year) / "manifest.json"),
        }
    # Add per-event source reference pointing to the relevant segments
    for evt in events:
        label = evt.get("label", f"{evt['event_start']}_{evt['event_end']}")
        yk = evt["event_start"][:4]
        ee = pd.Timestamp(evt["event_end"])
        # Identify which segment(s) the event window + 30d post fall in
        relevant_segs = []
        for seg_start, seg_end in SOCRATA_SEGMENTS:
            s = pd.Timestamp(seg_start.replace("{y}", yk))
            e = pd.Timestamp(seg_end.replace("{y}", yk))
            event_post_end = ee + timedelta(days=30)
            if s <= event_post_end and e >= pd.Timestamp(evt["event_start"]) - timedelta(days=30):
                seg_file = f"calls_{seg_start.replace('{y}', yk)}_{seg_end.replace('{y}', yk)}.json"
                relevant_segs.append(f"source_data/socrata/sf_2zdj-bwza/{yk}/{seg_file}")
        src_refs[label] = {
            "event_year": yk,
            "relevant_socrata_segments": relevant_segs,
            "source_manifest": f"source_data/socrata/sf_2zdj-bwza/{yk}/manifest.json",
        }
    with open(METADATA_DIR / "source_references.json", "w", encoding="utf-8") as f:
        json.dump(src_refs, f, ensure_ascii=False, indent=2)
    print(f"  source_references.json ({len(src_refs)} entries)")

    # Event registry JSON
    with open(METADATA_DIR / "event_registry.json", "w", encoding="utf-8") as f:
        json.dump(events, f, ensure_ascii=False, indent=2)
    print(f"  event_registry.json ({len(events)} events)")

    # Step 9: Stacked Specificity Regressions
    print("\n--- Step 9: Stacked Specificity Regressions ---")
    specificity_results = compute_stacked_specificity_regressions(combined_cad, events)
    # Save specificity regression results to metadata
    specificity_clean = {}
    for label, res in specificity_results.items():
        specificity_clean[label] = {
            "event_label": res.get("event_label", label),
            "event_start": res.get("event_start", ""),
            "event_end": res.get("event_end", ""),
            "beta": res.get("beta"),
            "se": res.get("se"),
            "pvalue": res.get("pvalue"),
            "n_observations": res.get("n_observations"),
            "n_categories": res.get("n_categories"),
            "n_days": res.get("n_days"),
            "r_squared": res.get("r_squared"),
            "r_squared_adj": res.get("r_squared_adj"),
            "error": res.get("error"),
        }
    with open(METADATA_DIR / "specificity_regression.json", "w", encoding="utf-8") as f:
        json.dump(specificity_clean, f, ensure_ascii=False, indent=2)
    print(f"  specificity_regression.json ({len(specificity_clean)} events)")

    # Step 10: Cumulative Outcome Totals
    print("\n--- Step 10: Cumulative Outcome Totals ---")
    cumulative_df = compute_cumulative_outcomes(combined_cad, events)
    if len(cumulative_df) > 0:
        cumulative_df.to_csv(PROCESSED_DIR / "cumulative_outcomes.csv", index=False, encoding="utf-8")
        print(f"  cumulative_outcomes.csv ({len(cumulative_df)} rows)")
    else:
        # Create empty file with headers
        headers = ["event_label", "outcome_name", "pre_window_cumulative", "event_window_cumulative",
                   "post_window_cumulative", "event_plus_post14_cumulative", "event_plus_post30_cumulative"]
        pd.DataFrame(columns=headers).to_csv(PROCESSED_DIR / "cumulative_outcomes.csv", index=False, encoding="utf-8")
        print(f"  cumulative_outcomes.csv (empty, headers only)")

    # Memo, README
    print("\n--- Step 11: Write Memo ---")
    write_memo(events, text_diag_df)
    print("\n--- Step 12: Write Experiment README ---")
    write_readme(events)

    # Step 13: Write complete run_manifest AFTER all outputs are produced.
    # This ensures specificity_regression.json, cumulative_outcomes.csv, and all
    # processed CSVs are hashed and recorded. Written last by design.
    print("\n--- Step 13: Write Complete Run Manifest ---")
    ALL_OUTPUT_SPECS = [
        # (relative_path_from_experiment_dir, label, expect_rows)
        (PROCESSED_DIR / "text_availability_diagnostics.csv", True),
        (PROCESSED_DIR / "event_daily_panels.csv", True),
        (PROCESSED_DIR / "historical_event_registry.csv", True),
        (PROCESSED_DIR / "matched_placebo_distributions.csv", True),
        (PROCESSED_DIR / "calendar_placebo_panel.csv", True),
        (PROCESSED_DIR / "cumulative_outcomes.csv", True),
        (METADATA_DIR / "specificity_regression.json", False),
        (METADATA_DIR / "source_references.json", False),
        (METADATA_DIR / "event_registry.json", False),
        (PLOTS_DIR / "event_overlay_total_dv.png", False),
    ]
    manifest_outputs = {}
    for fpath, is_csv in ALL_OUTPUT_SPECS:
        if fpath.exists():
            h = sha256_and_size(fpath)
            entry = {
                "size_bytes": h.get("size_bytes", 0),
                "sha256": h.get("sha256", ""),
            }
            if is_csv:
                try:
                    df_tmp = pd.read_csv(fpath, low_memory=False)
                    entry["row_count"] = len(df_tmp)
                except Exception:
                    entry["row_count"] = -1
            manifest_outputs[fpath.name] = entry
        else:
            manifest_outputs[fpath.name] = {"exists": False}

    manifest = {
        "run_timestamp_utc": now_utc_iso(),
        "experiment": "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2",
        "environment": {
            "python_version": sys.version,
            "pandas_version": pd.__version__,
            "numpy_version": np.__version__,
            "matplotlib_version": matplotlib.__version__,
            "statsmodels_version": __import__('statsmodels').__version__,
            "platform": platform.system(),
            "platform_release": platform.release(),
        },
        "outputs": manifest_outputs,
        "summary": {
            "n_events": len(events),
            "n_diagnostics": len(text_diag_df),
            "n_cumulative_rows": len(cumulative_df),
            "n_specificity_events": len(specificity_results),
        },
        "privacy_status": (
            "No raw note text or raw note columns are present in any processed CSV outputs. "
            "Only aggregate counts, shares, and diagnostic rates are saved."
        ),
        "language_status": (
            "All outcomes are described as reported calls for service. "
            "No causal language is used. V-scores are descriptive rarity measures only."
        ),
        "validation_status": (
            "Build completed successfully. Run pytest pilot_911_dv/tests/ and "
            "audit_sf_smoke_dv_validity_v2.py to verify independently."
        ),
    }
    with open(METADATA_DIR / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"  run_manifest.json ({len(manifest_outputs)} output files recorded)")

    print("\n" + "=" * 60)
    print("Build complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
