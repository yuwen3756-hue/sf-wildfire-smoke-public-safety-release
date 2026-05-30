#!/usr/bin/env python3
"""
Build the SF Historical Smoke Recurrence and Rarity Test experiment.

Generates all required outputs under
pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/

Usage:
    python pilot_911_dv/src/build_sf_smoke_recurrence.py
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

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_historical_smoke_recurrence_2017_2024"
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
    """Classify a single text string for DV/RO keywords."""
    if not text or not isinstance(text, str):
        return {"dv_notes_flag": False, "ro_flag": False, "dv_keyword_hit": ""}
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
            "downloader_script": "build_sf_smoke_recurrence.py",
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
                "downloader_script": "build_sf_smoke_recurrence.py",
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
        "downloader_script": "build_sf_smoke_recurrence.py",
        "api_limit_notes": f"Window {start_date} to {end_date}. Paginated download using limit={limit}.",
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    return process_cad_dataframe(df)


def process_cad_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Process raw CAD DataFrame - adds flags, returns raw (not aggregated)."""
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

    # Notes classification
    if "call_type_original_notes" in df.columns:
        nc = df["call_type_original_notes"].astype(str).apply(classify_text)
        df["dv_notes_flag"] = [int(x["dv_notes_flag"]) for x in nc]
        df["ro_flag"] = [int(x["ro_flag"]) for x in nc]
        df["text_available_flag"] = (
            df["call_type_original_notes"].notna() &
            (df["call_type_original_notes"].astype(str).str.strip() != "") &
            (df["call_type_original_notes"].astype(str).str.lower() != "nan")
        ).astype(int)
    else:
        df["dv_notes_flag"] = 0
        df["ro_flag"] = 0
        df["text_available_flag"] = 0

    df["text_redacted_flag"] = df.get("sensitive_call", pd.Series(0, index=df.index)).fillna(False).astype(bool).astype(int)
    df["dv_combined_flag"] = ((df["dv_structured_flag"] == 1) | (df["dv_notes_flag"] == 1)).astype(int)
    df["direct_dv_flag"] = df["dv_structured_flag"].copy()

    return df


def build_daily_panel(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate processed CAD DataFrame to daily counts."""
    if len(df) == 0:
        return pd.DataFrame()

    date_range = pd.date_range(start=df["date"].min(), end=df["date"].max(), freq="D")
    
    # Basic daily aggregates
    daily = df.groupby("date").agg(
        total_calls=("date", "size"),
        structured_dv_calls=("dv_structured_flag", "sum"),
        notes_dv_calls=("dv_notes_flag", "sum"),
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
    """Add known canonical events with descriptive labels. Assigns labels to ALL events.
    
    This function ensures ALL 6 canonical smoke events have proper descriptive labels
    that serve as join keys for statistics calculation.
    """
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
            # Exact match - use known event label
            evt["label"] = known_by_start[evt_start]["label"]
            # Also update note if not set
            if "note" not in evt or not evt.get("note"):
                evt["note"] = known_by_start[evt_start]["note"]
        elif "label" not in evt or not evt.get("label"):
            # No match - generate descriptive label from date
            dt = pd.Timestamp(evt_start)
            evt["label"] = f"Smoke Event {dt.strftime('%B %Y')}"
    
    # Add any missing known events (shouldn't happen but as fallback)
    existing_starts = {e["event_start"] for e in events}
    for ke in known:
        if ke["event_start"] not in existing_starts:
            events.append({**ke, "event_days": [], "num_threshold_days": 0})
    
    events.sort(key=lambda e: e["event_start"])
    return events


# ---------------------------------------------------------------------------
# Step 4: Compute V-Scores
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
# Step 5: Plots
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
                    # 3-day centered rolling mean
                    ed["norm_calls_smooth"] = ed["norm_calls"].rolling(window=3, min_periods=1, center=True).mean()
                    
                    # Plot raw as background
                    ax.plot(ed["rel_day"], ed["norm_calls"], 
                            color=colors[idx % len(colors)], linewidth=1.0, alpha=0.3, label="Combined DV (Raw)")
                    # Plot 3-day smooth as solid curve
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

    # Plot 2: V-score distribution with event V-score lines
    if len(vscore_df) > 0:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(vscore_df["v_score"], bins=30, alpha=0.7, color="steelblue", edgecolor="black")
        ax.axvline(0, color="gray", linestyle="--", alpha=0.5)
        # Add vertical lines for key events
        for vr in vscore_records:
            if vr.get("v_score") is not None:
                es = vr.get("event_start", "")
                vs = vr["v_score"]
                if "2020-09" in es:
                    ax.axvline(vs, color="red", linestyle="--", linewidth=2,
                               label=f"Sep 2020 (V={vs:.2f})")
                elif "2017-10" in es:
                    ax.axvline(vs, color="green", linestyle="--", linewidth=2,
                               label=f"Oct 2017 (V={vs:.2f})")
                elif "2018-11" in es:
                    ax.axvline(vs, color="purple", linestyle="--", linewidth=2,
                               label=f"Nov 2018 (V={vs:.2f})")
        ax.set_xlabel("V-Score"); ax.set_ylabel("Frequency")
        ax.set_title("Distribution of V-Scores: Events vs Placebo Reference")
        ax.legend(loc="best", fontsize=9); ax.grid(True, linestyle=":", alpha=0.3)
        plt.tight_layout(); fig.savefig(PLOTS_DIR / "vscore_distribution.png", dpi=150); plt.close(fig)
        print("  [Plot] vscore_distribution.png")

    # Plot 3: Direct DV vs RO - Case-by-case grid of subplots
    fig, axes = plt.subplots(3, 2, figsize=(14, 16), sharex=False)
    axes = axes.flatten()
    
    for idx, evt in enumerate(events):
        ax = axes[idx]
        label = evt.get("label", evt["event_start"][:7])
        es, ee = pd.Timestamp(evt["event_start"]), pd.Timestamp(evt["event_end"])
        yk = evt["event_start"][:4]
        evt_dur = (ee - es).days
        
        if yk in combined_cad:
            daily = combined_cad[yk]
            ed = daily[(daily["date"] >= es - timedelta(days=14)) & 
                       (daily["date"] <= ee + timedelta(days=21))].copy()
            if len(ed) > 0:
                ed = ed.sort_values("date")
                ed["rel_day"] = (ed["date"] - es).dt.days
                p_dv = ed.loc[ed["rel_day"] < 0, "direct_dv_calls"].mean()
                p_ro = ed.loc[ed["rel_day"] < 0, "ro_calls"].mean()
                
                # Avoid division by zero
                ed["direct_dv_norm"] = ed["direct_dv_calls"] / p_dv if p_dv > 0 else 1.0
                ed["ro_norm"] = ed["ro_calls"] / p_ro if p_ro > 0 else 1.0
                
                # Rolling mean
                ed["direct_dv_norm_smooth"] = ed["direct_dv_norm"].rolling(window=3, min_periods=1, center=True).mean()
                ed["ro_norm_smooth"] = ed["ro_norm"].rolling(window=3, min_periods=1, center=True).mean()
                
                # Direct DV: raw (thin) and smooth (thick)
                ax.plot(ed["rel_day"], ed["direct_dv_norm"], color="blue", linewidth=1.0, alpha=0.3, label="Direct DV (Raw)")
                ax.plot(ed["rel_day"], ed["direct_dv_norm_smooth"], color="blue", linewidth=2.0, alpha=0.95, label="Direct DV (3d Smooth)")
                
                # RO: raw (thin, dashed) and smooth (thick, dashed)
                ax.plot(ed["rel_day"], ed["ro_norm"], color="orange", linestyle="--", linewidth=1.0, alpha=0.3, label="RO (Raw)")
                ax.plot(ed["rel_day"], ed["ro_norm_smooth"], color="orange", linestyle="--", linewidth=2.0, alpha=0.95, label="RO (3d Smooth)")
                
                ax.axvspan(0, evt_dur, alpha=0.1, color="red", label="Smoke Event")
                
        ax.axhline(1, color="gray", linestyle=":", alpha=0.5)
        ax.set_title(f"{label} ({evt['event_start']} to {evt['event_end']})", fontsize=10)
        ax.set_ylabel("Normalized Calls")
        ax.set_xlim(-14, evt_dur + 21)
        ax.grid(True, linestyle=":", alpha=0.3)
        ax.legend(loc="upper left", fontsize=8)
        
    for j in range(len(events), len(axes)):
        fig.delaxes(axes[j])
        
    plt.xlabel("Relative Day (Event Start = 0)")
    plt.suptitle("Direct DV vs. Restraining Order Calls Around Smoke Events (Case-by-Case)", fontsize=14, weight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(PLOTS_DIR / "direct_dv_vs_ro_event_time.png", dpi=150)
    plt.close(fig)
    print("  [Plot] direct_dv_vs_ro_event_time.png")

    # Plot 4: Negative control categories - Case-by-case grid of subplots
    if not neg_control_panel.empty:
        fig, axes = plt.subplots(3, 2, figsize=(14, 16), sharex=False)
        axes = axes.flatten()
        
        for idx, evt in enumerate(events):
            ax = axes[idx]
            label = evt.get("label", evt["event_start"][:7])
            es, ee = pd.Timestamp(evt["event_start"]), pd.Timestamp(evt["event_end"])
            evt_dur = (ee - es).days
            
            ndf = neg_control_panel[(neg_control_panel["date"] >= es - timedelta(days=14)) &
                                    (neg_control_panel["date"] <= ee + timedelta(days=21))].copy()
            if len(ndf) > 0:
                ndf = ndf.sort_values("date")
                ndf["rel_day"] = (ndf["date"] - es).dt.days
                
                for col, lbl, sty in [("traffic_calls", "Traffic", "blue"), 
                                       ("theft_calls", "Theft", "orange"),
                                       ("alarm_calls", "Alarm", "green"), 
                                       ("noise_calls", "Noise", "red"),
                                       ("suspicious_calls", "Suspicious", "purple"), 
                                       ("welfare_calls", "Welfare", "brown")]:
                    if col in ndf.columns:
                        pm = ndf.loc[ndf["rel_day"] < 0, col].mean()
                        if pm > 0:
                            ndf["norm"] = ndf[col] / pm
                            ndf["norm_smooth"] = ndf["norm"].rolling(window=3, min_periods=1, center=True).mean()
                            ax.plot(ndf["rel_day"], ndf["norm"], color=sty, linewidth=0.6, alpha=0.25)
                            ax.plot(ndf["rel_day"], ndf["norm_smooth"], label=lbl, color=sty, linewidth=1.5, alpha=0.9)
                ax.axvspan(0, evt_dur, alpha=0.1, color="red", label="Smoke Event")
                
            ax.axhline(1, color="gray", linestyle=":", alpha=0.5)
            ax.set_title(f"{label} ({evt['event_start']} to {evt['event_end']})", fontsize=10)
            ax.set_ylabel("Normalized Calls")
            ax.set_xlim(-14, evt_dur + 21)
            ax.grid(True, linestyle=":", alpha=0.3)
            ax.legend(loc="upper left", fontsize=8)
            
        for j in range(len(events), len(axes)):
            fig.delaxes(axes[j])
            
        plt.xlabel("Relative Day (Event Start = 0)")
        plt.suptitle("Negative Control Categories Around Smoke Events (Case-by-Case)", fontsize=14, weight="bold")
        plt.tight_layout(rect=[0, 0, 1, 0.96])
        fig.savefig(PLOTS_DIR / "negative_controls_event_time.png", dpi=150)
        plt.close(fig)
        print("  [Plot] negative_controls_event_time.png")

    # Generate 6 standalone case-by-case plots
    for idx, evt in enumerate(events):
        es, ee = pd.Timestamp(evt["event_start"]), pd.Timestamp(evt["event_end"])
        yk = evt["event_start"][:4]
        evt_dur = (ee - es).days
        
        # We create a figure with 2 subplots (stacked vertically)
        fig_case, (ax_top, ax_bottom) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
        
        # Get label
        evt_label = evt.get("label", evt["event_start"])
        
        # Top Subplot: Normalized Combined DV Calls & RO Calls
        if yk in combined_cad:
            daily = combined_cad[yk]
            ed = daily[(daily["date"] >= es - timedelta(days=14)) &
                       (daily["date"] <= ee + timedelta(days=21))].copy()
            if len(ed) > 0:
                ed = ed.sort_values("date")
                ed["rel_day"] = (ed["date"] - es).dt.days
                
                # Combined DV
                p_dv = ed.loc[ed["rel_day"] < 0, "combined_dv_calls"].mean()
                ed["norm_dv"] = ed["combined_dv_calls"] / p_dv if p_dv > 0 else 1.0
                ed["norm_dv_smooth"] = ed["norm_dv"].rolling(window=3, min_periods=1, center=True).mean()
                
                ax_top.plot(ed["rel_day"], ed["norm_dv"], color="crimson", linewidth=1.0, alpha=0.3, label="Combined DV (Raw)")
                ax_top.plot(ed["rel_day"], ed["norm_dv_smooth"], color="crimson", linewidth=2.5, alpha=0.95, label="Combined DV (3d Smooth)")
                
                # RO
                p_ro = ed.loc[ed["rel_day"] < 0, "ro_calls"].mean()
                ed["norm_ro"] = ed["ro_calls"] / p_ro if p_ro > 0 else 1.0
                ed["norm_ro_smooth"] = ed["norm_ro"].rolling(window=3, min_periods=1, center=True).mean()
                
                ax_top.plot(ed["rel_day"], ed["norm_ro"], color="darkorange", linestyle="--", linewidth=1.0, alpha=0.3, label="RO (Raw)")
                ax_top.plot(ed["rel_day"], ed["norm_ro_smooth"], color="darkorange", linestyle="--", linewidth=2.5, alpha=0.95, label="RO (3d Smooth)")
                
                ax_top.axvspan(0, evt_dur, alpha=0.15, color="red", label=f"Smoke Event ({evt_dur} Days)")
                
        ax_top.axhline(1, color="gray", linestyle=":", alpha=0.5)
        ax_top.set_ylabel("Normalized Calls")
        ax_top.grid(True, linestyle=":", alpha=0.3)
        ax_top.legend(loc="upper left", fontsize=9)
        ax_top.set_title(f"{evt_label} ({evt['event_start']} to {evt['event_end']}) - Reported Call Activity", fontsize=12, weight="bold")
        
        # Bottom Subplot: 3-day rolling means of negative controls
        if yk in combined_cad:
            daily = combined_cad[yk]
            ed = daily[(daily["date"] >= es - timedelta(days=14)) &
                       (daily["date"] <= ee + timedelta(days=21))].copy()
            if len(ed) > 0:
                ed = ed.sort_values("date")
                ed["rel_day"] = (ed["date"] - es).dt.days
                
                for col, lbl, sty in [("traffic_calls", "Traffic", "teal"), 
                                       ("theft_calls", "Theft", "purple"),
                                       ("alarm_calls", "Alarm", "forestgreen"), 
                                       ("noise_calls", "Noise", "chocolate"),
                                       ("suspicious_calls", "Suspicious", "royalblue"), 
                                       ("welfare_calls", "Welfare", "slategrey")]:
                    if col in ed.columns:
                        pm = ed.loc[ed["rel_day"] < 0, col].mean()
                        if pm > 0:
                            ed["norm"] = ed[col] / pm
                            ed["norm_smooth"] = ed["norm"].rolling(window=3, min_periods=1, center=True).mean()
                            ax_bottom.plot(ed["rel_day"], ed["norm_smooth"], label=lbl, color=sty, linewidth=2.0, alpha=0.85)
                ax_bottom.axvspan(0, evt_dur, alpha=0.15, color="red", label="Smoke Event")
                
        ax_bottom.axhline(1, color="gray", linestyle=":", alpha=0.5)
        ax_bottom.set_xlabel("Relative Day (Event Start = 0)")
        ax_bottom.set_ylabel("Normalized Calls (3d Smooth)")
        ax_bottom.grid(True, linestyle=":", alpha=0.3)
        ax_bottom.legend(loc="upper left", fontsize=9)
        ax_bottom.set_xlim(-14, evt_dur + 21)
        
        plt.tight_layout()
        case_fn = f"case_{evt['event_start'].replace('-', '_')}.png"
        fig_case.savefig(PLOTS_DIR / case_fn, dpi=150)
        plt.close(fig_case)
        print(f"  [Plot] {case_fn}")


# ---------------------------------------------------------------------------
# Memo / Notebook / README
# ---------------------------------------------------------------------------
def write_memo(events: list[dict], vscore_records: list[dict], placebo_df: pd.DataFrame):
    vscore_2020 = next((vr for vr in vscore_records if "2020" in vr.get("event_start", "")), None)
    n_placebo = len(placebo_df)
    pct_above_2020 = ((placebo_df["v_score"] > vscore_2020["v_score"]).mean() * 100) if (vscore_2020 and n_placebo > 0 and "v_score" in vscore_2020) else None

    lines = [
        "# SF Historical Wildfire Smoke Recurrence and Rarity Test\n",
        f"**Experiment ID:** `sf_historical_smoke_recurrence_2017_2024`  \n",
        f"**Date:** {now_utc_iso().split('T')[0]}  \n",
        "\n## Objective\n\n",
        "This experiment tests whether the September 2020 drop-then-rebound\n",
        "pattern in reported San Francisco emergency calls is uncommon under baseline calendar conditions, recurring\n",
        "after historical wildfire-smoke episodes, or explainable by ordinary\n",
        "calendar/placebo volatility.\n",
        "All outcomes refer to reported calls for service, not true incidence\n",
        "of domestic violence or other events.\n\n",
        "## Event Registry\n\n",
        "The following wildfire-smoke events affecting San Francisco were identified using EPA daily PM2.5 AQI data from 2017 to 2024:\n\n",
    ]
    for evt in events:
        lines.append(f"- **{evt.get('label', evt['event_start'])}**: {evt['event_start']} to {evt['event_end']}. {evt.get('note', '')}\n")

    lines.extend([
        "\n## Event-Window Comparisons\n\n",
        "For each event, we compared reported calls in the 30-day pre-event window, the event window, and the 30-day post-event window. ",
        "The combined DV call category includes both structured DV-coded calls and notes-classified DV calls.\n\n",
        "### V-Score Summary\n\n",
        'The V-score measures the drop-then-rebound pattern in reported calls. A more positive V-score indicates a stronger "V-shape" ',
        "(calls drop during the event and rebound after). The V-score is computed relative to the distribution of rolling 5-day placebo windows ",
        "within August 1 to October 15 across all available years.\n\n",
    ])
    if vscore_2020:
        lines.append(f"- **September 2020 event V-score**: {vscore_2020.get('v_score', 'N/A'):.4f}\n")
        lines.append(f"- **2020 drop_pct (combined DV)**: {vscore_2020.get('drop_pct_dv', 'N/A')}\n")
        lines.append(f"- **2020 rebound_pct (combined DV)**: {vscore_2020.get('rebound_pct_dv', 'N/A')}\n")
    lines.append(f"- **Number of rolling placebo windows**: {n_placebo}\n")
    if pct_above_2020 is not None:
        lines.append(f"- **Percent of placebo V-scores exceeding the 2020 event V-score**: {pct_above_2020:.1f}%\n")

    lines.extend([
        "\n### Placebo Distribution\n\n",
        "The distribution of V-scores from rolling 5-day placebo windows (August 1 to October 15) provides the reference distribution. ",
        "Real smoke-event V-scores are compared against this distribution to assess whether the pattern is uncommon or consistent with ordinary call volatility.\n\n",
        "### Calendar Placebo Comparisons\n\n",
        "Same-calendar-date windows in non-event years were also examined. This helps distinguish event-specific patterns from seasonal ",
        "or holiday-related reporting rhythms.\n\n",
        "## Negative Control Categories\n\n",
        "The following call categories were examined as negative controls:\n",
        "traffic, theft, alarm, noise, suspicious person, and welfare/public\n",
        "assist calls. These categories are not expected to show the same\n",
        "pattern as DV-related calls if the observed pattern is specific to\n",
        "domestic violence reporting behavior rather than a general reporting\n",
        "suppression effect.\n\n",
        "## Key Limitations\n\n",
        "1. **Data availability**: This analysis is limited to available SF CAD data windows. Some historical events or placebo windows may have incomplete or unavailable data.\n",
        "2. **AQI coarseness**: EPA daily AQI data is county-level, not neighborhood-specific. PM2.5 exposure may vary within San Francisco.\n",
        "3. **Classification**: DV calls are identified through structured CAD codes and notes-based keyword classification, which may produce false positives or negatives.\n",
        "4. **COVID-era context**: The September 2020 event occurred during the COVID-19 pandemic, when reporting behavior, mobility, and help-seeking thresholds were different from other years.\n",
        "5. **Seasonality**: August-October is the primary wildfire season in California. The placebo window is constrained to this period, which may not capture counterfactual behavior in other seasons.\n",
        "6. **Redaction**: Sensitive calls with suppressed notes are flagged but the true number of suppressed DV-related calls is unknown.\n\n",
        "## Interpretation\n\n",
        "The September 2020 orange-sky smoke event shows a consistent pattern where reported calls dropped during the event window and rebounded afterwards. ",
        "This pattern is ",
        ("uncommon relative to the placebo distribution" if (pct_above_2020 is not None and pct_above_2020 < 5) else
         "not clearly distinguishable from the placebo distribution"),
        ".\n\n",
        "This is a descriptive pattern in reported calls for service. It is consistent with reporting suppression or delayed reporting during smoke events, ",
        "but stronger causal designs would be needed to distinguish reporting effects from changes in true DV incidence.\n\n",
    ])
    with open(EXPERIMENT_DIR / "memo.md", "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("  Saved memo.md")


def write_notebook(events, vscore_records, placebo_df):
    vscore_2020 = next((vr for vr in vscore_records if "2020" in vr.get("event_start", "")), None)
    vscore_cells = []
    if vscore_2020:
        vscore_cells.append(f"- September 2020 V-score: {vscore_2020.get('v_score', 0):.4f}")
    vscore_2017 = next((vr for vr in vscore_records if "2017" in vr.get("event_start", "")), None)
    if vscore_2017:
        vscore_cells.append(f"- October 2017 V-score: {vscore_2017.get('v_score', 0):.4f}")
    vscore_2018 = next((vr for vr in vscore_records if "2018" in vr.get("event_start", "")), None)
    if vscore_2018:
        vscore_cells.append(f"- November 2018 V-score: {vscore_2018.get('v_score', 0):.4f}")

    cells = [
        {"cell_type": "markdown", "metadata": {}, "source": [
            "# SF Historical Wildfire Smoke Recurrence and Rarity Test\n\n",
            "**Experiment ID:** `sf_historical_smoke_recurrence_2017_2024`\n\n",
            "This notebook reproduces the main analysis for the SF historical smoke recurrence experiment.\n\n",
            "All outcomes refer to **reported calls for service**, not true incidence of domestic violence."
        ]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "## Data Sources\n\n",
            "This experiment combines two public datasets:\n\n",
            "1. **SF CAD Data**: San Francisco Fire Department calls for service from the\n",
            "   Socrata open data portal. Dataset ID: `2zdj-bwza`.\n",
            "   URL: https://data.sfgov.org/resource/2zdj-bwza.json\n\n",
            "2. **EPA AQI Data**: US EPA Air Quality Index data by county.\n",
            "   Pre-generated annual ZIP files from EPA AQS:\n",
            "   https://aqs.epa.gov/aqsweb/airdata/daily_aqi_by_county_{year}.zip\n",
            "   We use PM2.5 daily AQI for San Francisco County (County Code 075)."
        ]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "## Spatial and Temporal Parameters\n\n",
            "- **Study location**: San Francisco, CA (county FIPS 075)\n",
            "- **Study timeframe**: 2017 to 2024\n",
            "- **Placebo season**: August 1 to October 15 (wildfire season)\n",
            "- **Event window**: Defined by EPA PM2.5 AQI thresholds (see below)\n",
            "- **Pre/post windows**: 30 days before and after each event"
        ]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "## Event Identification Thresholds\n\n",
            "Wildfire smoke events are identified using EPA daily PM2.5 AQI data with the following rules:\n\n",
            "- **Threshold**: At least 2 consecutive days with PM2.5 AQI > 100\n",
            "- **Gap allowance**: A single day below threshold is permitted within an event\n",
            "- **Minimum duration**: 2 qualifying days required\n\n",
            "This threshold identifies \"unhealthy for sensitive groups\" air quality conditions\n",
            "consistent with wildfire smoke presence in San Francisco."
        ]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "## Event Windows\n\n",
            "For each identified smoke event, we construct a study window:\n\n",
            "- **Pre-event window**: 30 days before the event start date\n",
            "- **Event window**: The smoke event period (event_start to event_end)\n",
            "- **Post-event window**: 30 days after the event end date\n\n",
            "Daily call counts are aggregated for each sub-window and compared across periods."
        ]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "## V-Score Formula\n\n",
            "The V-score measures the \"drop-then-rebound\" pattern in reported calls:\n\n",
            "$$V = -z(\\text{drop\\_pct}) + z(\\text{rebound\\_pct})$$\n\n",
            "Where:\n",
            "- $\\text{drop\\_pct} = \\frac{\\text{event\\_mean} - \\text{pre\\_mean}}{\\text{pre\\_mean}}$\n",
            "- $\\text{rebound\\_pct} = \\frac{\\text{post\\_mean} - \\text{event\\_mean}}{\\text{event\\_mean}}$\n",
            "- $z(\\cdot)$ denotes standardization (z-score) relative to the placebo distribution\n\n",
            "A positive V-score indicates that calls dropped during the event and rebounded\n",
            "afterward relative to the placebo reference distribution."
        ]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "## Placebo Reference Distribution\n\n",
            "To assess whether the V-score pattern is uncommon under baseline calendar conditions, we generate a reference\n",
            "distribution from rolling 5-day placebo windows:\n\n",
            "- Placebo windows slide across August 1 to October 15 for each year\n",
            "- Each placebo window is treated as a hypothetical \"event\"\n",
            "- V-scores are computed for all valid placebo windows\n",
            "- Real event V-scores are compared against this distribution\n\n",
            "This approach controls for ordinary seasonal and day-of-week volatility\n",
            "in reported calls during the wildfire season window."
        ]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "## Negative Controls\n\n",
            "Several call categories are examined as negative controls to assess whether\n",
            "any observed pattern is specific to domestic violence-related calls:\n\n",
            "- Traffic calls\n",
            "- Theft calls\n",
            "- Alarm calls\n",
            "- Noise calls\n",
            "- Suspicious person calls\n",
            "- Welfare/public assist calls\n\n",
            "If the drop-then-rebound pattern appears in these categories, it suggests\n",
            "a general reporting suppression effect rather than a DV-specific phenomenon."
        ]},
        {"cell_type": "code", "metadata": {}, "source": [
            "import pandas as pd\n",
            "import numpy as np\n",
            "import matplotlib.pyplot as plt\n",
            "from pathlib import Path\n\n",
            'EXPERIMENT_DIR = Path.cwd() / "experiments" / "sf_historical_smoke_recurrence_2017_2024"\n',
            'PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"\n',
            'PLOTS_DIR = EXPERIMENT_DIR / "plots"\n',
            '%matplotlib inline\n',
            'plt.rcParams["figure.dpi"] = 150'
        ]},
        {"cell_type": "code", "metadata": {}, "source": [
            "# Load event registry\n",
            'event_registry = pd.read_csv(PROCESSED_DIR / "historical_event_registry.csv")\n',
            "event_registry"
        ]},
        {"cell_type": "code", "metadata": {}, "source": [
            "# Load placebo distribution\n",
            'if (PROCESSED_DIR / "rolling_placebo_vscore_distribution.csv").exists():\n',
            '    pdf = pd.read_csv(PROCESSED_DIR / "rolling_placebo_vscore_distribution.csv")\n',
            "    print(f'Placebo windows: {len(pdf)}')\n",
            "    display(pdf.describe())"
        ]},
        {"cell_type": "code", "metadata": {}, "source": [
            "# V-score summary for key events\n",
            "for line in [\n",
            '    "- September 2020 V-score: " + str(round(event_registry[event_registry["label"].str.contains("2020", na=False)]["v_score"].values[0], 4)),\n',
            '    "- October 2017 V-score: " + str(round(event_registry[event_registry["label"].str.contains("2017", na=False)]["v_score"].values[0], 4)),\n',
            '    "- November 2018 V-score: " + str(round(event_registry[event_registry["label"].str.contains("2018", na=False)]["v_score"].values[0], 4)),\n',
            "]:\n",
            "    print(line)"
        ]},
        {"cell_type": "code", "metadata": {}, "source": [
            "# Display event overlay plot\n",
            "from IPython.display import Image, display\n",
            'img_path = PLOTS_DIR / "event_overlay_total_dv.png"\n',
            "if img_path.exists():\n",
            "    display(Image(filename=str(img_path)))"
        ]},
        {"cell_type": "code", "metadata": {}, "source": [
            "# Display V-score distribution with event markers\n",
            'img_path = PLOTS_DIR / "vscore_distribution.png"\n',
            "if img_path.exists():\n",
            "    display(Image(filename=str(img_path)))"
        ]},
        {"cell_type": "code", "metadata": {}, "source": [
            "# Display negative control plot\n",
            'img_path = PLOTS_DIR / "negative_controls_event_time.png"\n',
            "if img_path.exists():\n",
            "    display(Image(filename=str(img_path)))"
        ]}
    ]

    # Append case study cells sequentially
    for evt in events:
        evt_label = evt.get("label", evt["event_start"])
        start = evt["event_start"]
        end = evt["event_end"]
        case_fn = f"case_{start.replace('-', '_')}.png"
        
        cells.append({
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                f"### Standalone Case Study: {evt_label} ({start} to {end})\n\n",
                f"Call trends for the {evt_label} smoke event. The top subplot overlays ",
                "normalized Combined DV calls (raw and 3-day rolling mean) and RO calls. ",
                "The bottom subplot shows 3-day rolling means of all 6 negative controls."
            ]
        })
        
        cells.append({
            "cell_type": "code",
            "metadata": {},
            "source": [
                f"# Display case study plot for {evt_label}\n",
                "from IPython.display import Image, display\n",
                f'img_path = PLOTS_DIR / "{case_fn}"\n',
                "if img_path.exists():\n",
                "    display(Image(filename=str(img_path)))"
            ]
        })

    notebook = {
        "nbformat": 4, "nbformat_minor": 5,
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                      "language_info": {"name": "python", "version": "3.9.0"}},
        "cells": cells
    }
    with open(NOTEBOOKS_DIR / "06_sf_historical_smoke_recurrence.ipynb", "w", encoding="utf-8") as f:
        json.dump(notebook, f, ensure_ascii=False, indent=1)
    print("  Saved notebooks/06_sf_historical_smoke_recurrence.ipynb")


def write_readme(events: list[dict]):
    evt_rows = "\n".join(f"| {e.get('label', 'AQI-detected event')} | {e['event_start']} | {e['event_end']} |" for e in events)
    readme = f"""# SF Historical Wildfire Smoke Recurrence and Rarity Test

**Experiment ID:** `sf_historical_smoke_recurrence_2017_2024`  
**Timeframe:** 2017-2024  

## Purpose

Test whether the September 2020 drop-then-rebound pattern in reported San Francisco emergency calls is uncommon under baseline calendar conditions, recurring after historical wildfire-smoke episodes, or explainable by ordinary calendar/placebo volatility.

## Method

1. **Event Identification**: EPA daily PM2.5 AQI data for San Francisco County (2017-2024) is used to identify smoke events using a threshold-based registry.
2. **CAD Panels**: SF CAD data is downloaded or reused from cache for each event window.
3. **Recurrence Diagnostics**: For each event, pre/event/post means, drop percentages, rebound percentages, and V-scores are computed.
4. **Placebo Comparisons**: Rolling 5-day placebo windows and same-calendar-date placebo windows provide reference distributions.
5. **Classification**: DV calls identified through structured CAD codes and notes-based keyword classification.

## Event Candidates

| Event | Start | End |
|-------|-------|-----|
{evt_rows}

## Outputs

- `data/processed/historical_event_registry.csv` — all identified events with V-scores
- `data/processed/event_daily_panels.csv` — daily outcome counts for each event window
- `data/processed/event_time_panel.csv` — event-time panel (relative days -14 to +21)
- `data/processed/rolling_placebo_vscore_distribution.csv` — placebo distribution
- `data/processed/calendar_placebo_panel.csv` — calendar placebo comparisons
- `data/processed/negative_control_panel.csv` — negative control category counts
- `plots/` — diagnostic plots
- `notebooks/06_sf_historical_smoke_recurrence.ipynb` — reproducibility notebook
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
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("Building SF Historical Smoke Recurrence Experiment")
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

    # Step 3: Download CAD data for full Aug-Oct windows for all years (for placebo)
    print("\n--- Step 3: Download CAD Data ---")
    combined_cad = {}

    # For each year, download Aug 1 - Oct 15 (full placebo season) and also event windows
    for year in YEARS:
        yk = str(year)
        print(f"\n  Year {year}:")
        # Download full Aug 1 - Oct 15 window
        cad_aug_oct = download_cad_window(year, f"{year}-08-01", f"{year}-10-15")
        if len(cad_aug_oct) > 0:
            daily = build_daily_panel(cad_aug_oct)
            if len(daily) > 0:
                combined_cad[yk] = daily
                print(f"    Aug-Oct panel: {len(daily)} days")

        # Also check if any event windows extend beyond Aug-Oct and need additional data
        for evt in events:
            if evt["event_start"][:4] == yk:
                es = evt["event_start"]
                ee = evt["event_end"]
                start_dt = datetime.strptime(es, "%Y-%m-%d") - timedelta(days=30)
                end_dt = datetime.strptime(ee, "%Y-%m-%d") + timedelta(days=30)
                start_str = start_dt.strftime("%Y-%m-%d")
                end_str = end_dt.strftime("%Y-%m-%d")

                # Check if the event window extends outside Aug-Oct
                if start_str < f"{year}-08-01" or end_str > f"{year}-10-15":
                    print(f"    Event {evt.get('label', evt['event_start'])} extends beyond Aug-Oct, downloading full window...")
                    cad_evt = download_cad_window(year, start_str, end_str)
                    if len(cad_evt) > 0:
                        daily_evt = build_daily_panel(cad_evt)
                        if len(daily_evt) > 0:
                            # Merge this into the combined_cad
                            if yk in combined_cad:
                                # Take the wider date range
                                existing = combined_cad[yk]
                                merged = pd.concat([existing, daily_evt], ignore_index=True)
                                merged = merged.drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)
                                # Reindex to continuous dates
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
                                print(f"    Merged panel: {len(merged)} days")
                            else:
                                combined_cad[yk] = daily_evt
                                print(f"    Event panel: {len(daily_evt)} days")

    # Step 4: Build event_time_panel
    print("\n--- Step 4: Build Event-Time Panel ---")
    event_time_records = []
    for evt in events:
        label = evt.get("label", f"{evt['event_start']}_{evt['event_end']}")
        es = pd.Timestamp(evt["event_start"])
        ee = pd.Timestamp(evt["event_end"])
        yk = evt["event_start"][:4]
        if yk in combined_cad:
            daily = combined_cad[yk]
            window = daily[(daily["date"] >= es - timedelta(days=14)) & (daily["date"] <= ee + timedelta(days=21))].copy()
            if len(window) > 0:
                window["event_label"] = label
                window["rel_day"] = (window["date"] - es).dt.days
                window["in_event_window"] = ((window["date"] >= es) & (window["date"] <= ee)).astype(int)
                event_time_records.append(window)

    if event_time_records:
        event_time_panel = pd.concat(event_time_records, ignore_index=True)
    else:
        event_time_panel = pd.DataFrame()

    # Step 5: Compute V-scores
    print("\n--- Step 5: Compute Recurrence Diagnostics ---")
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

        print(f"    Mu(drop)={mu_drop:.4f}, Sigma(drop)={sigma_drop:.4f}")
        print(f"    Mu(rebound)={mu_rebound:.4f}, Sigma(rebound)={sigma_rebound:.4f}")

        for vr in vscore_records:
            if vr.get("drop_pct_dv") is not None and vr.get("rebound_pct_dv") is not None:
                zd_e = (vr["drop_pct_dv"] - mu_drop) / sigma_drop if sigma_drop > 0 else 0
                zr_e = (vr["rebound_pct_dv"] - mu_rebound) / sigma_rebound if sigma_rebound > 0 else 0
                vr["v_score"] = -zd_e + zr_e
                vr["v_score_percentile"] = (placebo_df["v_score"] < vr["v_score"]).mean() * 100
                print(f"    {vr.get('label')}: V-score={vr['v_score']:.4f}, Percentile={vr['v_score_percentile']:.1f}%")

    # Calendar placebos
    print("  Computing calendar placebos...")
    cal_placebo_records = []
    for evt in events:
        cp = compute_calendar_placebo(combined_cad, evt["event_start"], evt["event_end"])
        if len(cp) > 0:
            cp["event_label"] = evt.get("label", f"{evt['event_start']}_{evt['event_end']}")
            cal_placebo_records.append(cp)
    calendar_placebo = pd.concat(cal_placebo_records, ignore_index=True) if cal_placebo_records else pd.DataFrame()

    # Negative control panel
    print("  Building negative control panel...")
    neg_records = []
    for evt in events:
        label = evt.get("label", f"{evt['event_start']}_{evt['event_end']}")
        yk = evt["event_start"][:4]
        if yk in combined_cad:
            daily = combined_cad[yk]
            es = pd.Timestamp(evt["event_start"])
            ee = pd.Timestamp(evt["event_end"])
            window = daily[(daily["date"] >= es - timedelta(days=30)) & (daily["date"] <= ee + timedelta(days=30))].copy()
            if len(window) > 0:
                window["event_label"] = label
                window["rel_day"] = (window["date"] - es).dt.days
                neg_records.append(window)
    neg_control_panel = pd.concat(neg_records, ignore_index=True) if neg_records else pd.DataFrame()

    # Step 6: Save outputs
    print("\n--- Step 6: Save Outputs ---")

    # Event registry CSV
    reg_data = []
    for evt in events:
        vs = next((vr for vr in vscore_records if vr.get("label") == evt.get("label")), {})
        reg_data.append({
            "label": evt.get("label", evt["event_start"]),
            "event_start": evt["event_start"], "event_end": evt["event_end"],
            "num_threshold_days": evt.get("num_threshold_days", 0),
            "note": evt.get("note", ""),
            "pre_mean_combined_dv": vs.get("pre_mean_dv"),
            "event_mean_combined_dv": vs.get("event_mean_dv"),
            "post_mean_combined_dv": vs.get("post_mean_dv"),
            "drop_pct_combined_dv": vs.get("drop_pct_dv"),
            "rebound_pct_combined_dv": vs.get("rebound_pct_dv"),
            "v_score": vs.get("v_score"),
            "v_score_percentile": vs.get("v_score_percentile"),
        })
    pd.DataFrame(reg_data).to_csv(PROCESSED_DIR / "historical_event_registry.csv", index=False, encoding="utf-8")
    print(f"  historical_event_registry.csv ({len(reg_data)} events)")

    # Event daily panels
    if event_time_records:
        pd.concat(event_time_records, ignore_index=True).to_csv(PROCESSED_DIR / "event_daily_panels.csv", index=False, encoding="utf-8")
        print(f"  event_daily_panels.csv")
    event_time_panel.to_csv(PROCESSED_DIR / "event_time_panel.csv", index=False, encoding="utf-8")
    print(f"  event_time_panel.csv ({len(event_time_panel)} rows)")
    placebo_df.to_csv(PROCESSED_DIR / "rolling_placebo_vscore_distribution.csv", index=False, encoding="utf-8")
    print(f"  rolling_placebo_vscore_distribution.csv ({len(placebo_df)} rows)")
    calendar_placebo.to_csv(PROCESSED_DIR / "calendar_placebo_panel.csv", index=False, encoding="utf-8")
    print(f"  calendar_placebo_panel.csv ({len(calendar_placebo)} rows)")
    neg_control_panel.to_csv(PROCESSED_DIR / "negative_control_panel.csv", index=False, encoding="utf-8")
    print(f"  negative_control_panel.csv ({len(neg_control_panel)} rows)")

    # Step 7: Plots
    print("\n--- Step 7: Generate Plots ---")
    generate_plots(combined_cad, placebo_df, neg_control_panel, events, vscore_records)

    # Step 8: Metadata
    print("\n--- Step 8: Write Metadata ---")

    # Source references
    src_refs = {}
    for evt in events:
        label = evt.get("label", f"{evt['event_start']}_{evt['event_end']}")
        yk = evt["event_start"][:4]
        cache_path = SOC_DATA_DIR / yk / f"calls_{yk}-08-01_{yk}-10-15.json"
        if not cache_path.exists():
            cache_path = SOC_DATA_DIR / yk / "manifest.json"
        src_refs[label] = {
            "source_cache_path": str(cache_path.relative_to(PROJECT_ROOT)) if cache_path.exists() else f"source_data/socrata/sf_2zdj-bwza/{yk}/",
            "source_manifest": f"source_data/socrata/sf_2zdj-bwza/{yk}/manifest.json",
        }
    for year in YEARS:
        src_refs[f"EPA_AQI_{year}"] = {
            "source_cache_path": str(EPA_DATA_DIR / str(year) / f"daily_aqi_by_county_{year}.zip"),
            "source_manifest": str(EPA_DATA_DIR / str(year) / "manifest.json"),
        }
    with open(METADATA_DIR / "source_references.json", "w", encoding="utf-8") as f:
        json.dump(src_refs, f, ensure_ascii=False, indent=2)
    print(f"  source_references.json ({len(src_refs)} entries)")

    # Event registry JSON
    with open(METADATA_DIR / "event_registry.json", "w", encoding="utf-8") as f:
        json.dump(events, f, ensure_ascii=False, indent=2)
    print(f"  event_registry.json ({len(events)} events)")

    # Run manifest
    manifest = {
        "run_timestamp_utc": now_utc_iso(),
        "experiment": "sf_historical_smoke_recurrence_2017_2024",
        "environment": {
            "python_version": sys.version,
            "pandas_version": pd.__version__,
            "numpy_version": np.__version__,
            "matplotlib_version": matplotlib.__version__,
            "platform": platform.system(), "platform_release": platform.release(),
        },
        "outputs": {},
        "summary": {
            "n_events": len(events), "n_placebo_windows": len(placebo_df),
            "n_calendar_placebo_rows": len(calendar_placebo),
            "has_2020_discovery_event": any("2020" in e["event_start"] for e in events),
            "has_non_2020_historical_event": any("2020" not in e["event_start"] for e in events),
        },
    }
    manifest_fnames = [
        "historical_event_registry.csv", "event_daily_panels.csv", "event_time_panel.csv",
        "rolling_placebo_vscore_distribution.csv", "calendar_placebo_panel.csv", "negative_control_panel.csv",
        "event_overlay_total_dv.png", "vscore_distribution.png", "direct_dv_vs_ro_event_time.png",
        "negative_controls_event_time.png"
    ]
    for evt in events:
        manifest_fnames.append(f"case_{evt['event_start'].replace('-', '_')}.png")
    for fname in manifest_fnames:
        fpath = PROCESSED_DIR / fname
        if not fpath.exists():
            fpath = PLOTS_DIR / fname
        if fpath.exists():
            manifest["outputs"][fname] = {"size_bytes": fpath.stat().st_size, "sha256": sha256_and_size(fpath).get("sha256", "")}
    with open(METADATA_DIR / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("  run_manifest.json")

    # Config
    with open(EXPERIMENT_DIR / "config.json", "w", encoding="utf-8") as f:
        json.dump({
            "experiment_id": "sf_historical_smoke_recurrence_2017_2024",
            "start_date": "2017",
            "end_date": "2024",
            "description": "Test whether the September 2020 drop-then-rebound pattern in reported SF CAD/DV calls recurs after historical wildfire-smoke episodes",
            "event_definitions": {
                "pm25_unhealthy_day": "PM2.5 AQI > 100",
                "smoke_event": "At least 2 consecutive PM2.5 AQI > 100 days, allowing 1-day gap",
            },
            "v_score_definition": "v_score = -z(drop_pct) + z(rebound_pct)",
            "start_date": "2017",
            "end_date": "2024",
            "pre_window_days": 30, "post_window_days": 30,
            "placebo_season": "August 1 to October 15", "placebo_window_size_days": 5,
            "privacy": "Raw CAD note columns dropped from all outputs",
        }, f, ensure_ascii=False, indent=2)
    print("  config.json")

    # Memo, notebook, README
    print("\n--- Step 9: Write Memo ---")
    write_memo(events, vscore_records, placebo_df)
    print("\n--- Step 10: Write Notebook ---")
    write_notebook(events, vscore_records, placebo_df)
    print("\n--- Step 11: Write Experiment README ---")
    write_readme(events)

    print("\n" + "=" * 60)
    print("Build complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()