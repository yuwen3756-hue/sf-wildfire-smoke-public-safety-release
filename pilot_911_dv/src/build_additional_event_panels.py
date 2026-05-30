#!/usr/bin/env python3
"""
Build Additional Event Panels: SFPD Incident Reports, RIPA Stop Data, Use of Force.

Downloads raw JSON from Socrata SODA API for three datasets across six historical
wildfire-smoke event windows, processes each into a daily supervisor-district panel,
and merges with the existing AQI/weather exposure panel.

Usage:
    python pilot_911_dv/src/build_additional_event_panels.py

Outputs (in experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/):
    incidents_district_day_panel.csv
    stops_district_day_panel.csv
    uof_district_day_panel.csv
"""
from __future__ import annotations

import hashlib, json, os, sys, time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from urllib.parse import urlencode

import numpy as np
import pandas as pd
import requests
from requests.auth import HTTPBasicAuth

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2"
SOURCE_DATA_DIR = PROJECT_ROOT / "source_data"
SOCRATA_DIR = SOURCE_DATA_DIR / "socrata"
PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Socrata base URL
# ---------------------------------------------------------------------------
SOCRATA_BASE = "https://data.sfgov.org/resource"

# ---------------------------------------------------------------------------
# Credential loading (silent, never logged)
# ---------------------------------------------------------------------------
def _load_socrata_creds():
    """Load DATASF_API_KEY_ID and DATASF_API_KEY_SECRET from env or workspace-root .env."""
    # Try environment first
    key_id = os.environ.get("DATASF_API_KEY_ID", "")
    key_secret = os.environ.get("DATASF_API_KEY_SECRET", "")
    if key_id and key_secret:
        return key_id, key_secret

    # Try workspace-root .env (not pilot_911_dv/.env)
    dotenv_paths = [
        PROJECT_ROOT.parent / ".env",
        PROJECT_ROOT / ".env",
    ]
    for dotenv_path in dotenv_paths:
        if dotenv_path.exists():
            try:
                with open(dotenv_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith("#") or "=" not in line:
                            continue
                        k, v = line.split("=", 1)
                        k, v = k.strip(), v.strip().strip('"').strip("'")
                        if k == "DATASF_API_KEY_ID":
                            key_id = v
                        elif k == "DATASF_API_KEY_SECRET":
                            key_secret = v
                if key_id and key_secret:
                    return key_id, key_secret
            except Exception:
                pass

    return key_id, key_secret


def _get_auth():
    """Return HTTPBasicAuth tuple if credentials available, else None."""
    key_id, key_secret = _load_socrata_creds()
    if key_id and key_secret:
        return HTTPBasicAuth(key_id, key_secret)
    return None


# ---------------------------------------------------------------------------
# Event Registry (6 historical wildfire-smoke events)
# ---------------------------------------------------------------------------
KNOWN_EVENTS = [
    {"label": "September 2017 Local Fires",          "event_start": "2017-09-01", "event_end": "2017-09-04", "note": "Local fire smoke event"},
    {"label": "October 2017 North Bay Fires",         "event_start": "2017-10-10", "event_end": "2017-10-12", "note": "North Bay firestorm smoke event"},
    {"label": "November 2018 Camp Fire",              "event_start": "2018-11-09", "event_end": "2018-11-23", "note": "Camp Fire smoke event - largest smoke plume"},
    {"label": "September 2020 Orange Sky",            "event_start": "2020-09-10", "event_end": "2020-09-15", "note": "2020 discovery event - orange sky smoke event"},
    {"label": "October 2020 Re-burn Smoke",           "event_start": "2020-10-01", "event_end": "2020-10-02", "note": "Re-burn smoke episode"},
    {"label": "August-September 2021 Dixie/Caldor",  "event_start": "2021-08-15", "event_end": "2021-09-10", "note": "Dixie and Caldor fires smoke period"},
]


def get_event_windows(pre_days: int = 30, post_days: int = 30) -> list[dict]:
    """Return events with +/- margin applied."""
    windows = []
    for evt in KNOWN_EVENTS:
        es = pd.Timestamp(evt["event_start"])
        ee = pd.Timestamp(evt["event_end"])
        ws = (es - timedelta(days=pre_days)).strftime("%Y-%m-%d")
        we = (ee + timedelta(days=post_days)).strftime("%Y-%m-%d")
        windows.append({
            "label": evt["label"],
            "event_start": evt["event_start"],
            "event_end": evt["event_end"],
            "window_start": ws,
            "window_end": we,
            "note": evt.get("note", ""),
        })
    return windows


def _make_label_slug(label: str) -> str:
    """Convert event label to filename-safe slug."""
    return label.lower().replace(" ", "_").replace("/", "_").replace("-", "_")


# ---------------------------------------------------------------------------
# Socrata Download Functions
# ---------------------------------------------------------------------------
def _socrata_url(dataset_id: str) -> str:
    return f"{SOCRATA_BASE}/{dataset_id}.json"


def download_dataset(dataset_id: str, window_start: str, window_end: str,
                     date_col: str, output_dir: Path, label: str,
                     row_limit: int = 50000) -> Path:
    """
    Download raw JSON from Socrata with date filter using offset pagination.
    Saves to output_dir/raw_window_<label>.json.
    Skips if file already exists.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    slug = _make_label_slug(label)
    output_path = output_dir / f"raw_window_{slug}.json"

    if output_path.exists():
        print(f"  [SKIP] {output_path.name} exists ({output_path.stat().st_size / 1e6:.1f} MB)")
        return output_path

    base_url = _socrata_url(dataset_id)
    auth = _get_auth()
    all_rows = []
    offset = 0
    max_retries = 5

    where_clause = f"{date_col} >= '{window_start}' AND {date_col} <= '{window_end}'"
    print(f"  [DOWNLOAD] {dataset_id}: {window_start} to {window_end} ({label})")

    while True:
        params = {
            "$where": where_clause,
            "$limit": row_limit,
            "$offset": offset,
            "$order": date_col,
        }
        url = f"{base_url}?{urlencode(params)}"

        for attempt in range(max_retries):
            try:
                resp = requests.get(url, auth=auth, timeout=120)
                if resp.status_code == 200:
                    data = resp.json()
                    if not data:
                        # No more rows
                        break
                    all_rows.extend(data)
                    n = len(data)
                    print(f"    offset={offset}: {n} rows (total {len(all_rows)})")
                    offset += n
                    if n < row_limit:
                        # Last page
                        break
                    break  # continue outer loop
                elif resp.status_code == 429:
                    wait = min(2 ** attempt, 30)
                    print(f"    Rate limited (attempt {attempt+1}), waiting {wait}s...")
                    time.sleep(wait)
                else:
                    print(f"    HTTP {resp.status_code}: {resp.text[:200]}")
                    time.sleep(2)
            except requests.exceptions.RequestException as e:
                print(f"    Request error (attempt {attempt+1}): {e}")
                time.sleep(5)
        else:
            print(f"    ERROR: Failed after {max_retries} attempts for offset={offset}")
            break

        if not data or n < row_limit:
            break

    if not all_rows:
        print(f"  [WARN] No rows downloaded for {dataset_id} {window_start} to {window_end}")
        # Write empty list
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump([], f)
        return output_path

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_rows, f)

    print(f"  [SAVED] {output_path.name}: {len(all_rows)} rows ({output_path.stat().st_size / 1e6:.1f} MB)")
    return output_path


# ---------------------------------------------------------------------------
# Dataset-specific download orchestration
# ---------------------------------------------------------------------------
def download_incident_reports():
    """Download SFPD Incident Reports (wg3w-h783) for all event windows covering 2018-2021."""
    dataset_id = "wg3w-h783"
    out_dir = SOCRATA_DIR / f"sf_{dataset_id}"
    windows = get_event_windows()
    # Filter to events with windows overlapping 2018-2021
    results = {}
    for w in windows:
        ws = pd.Timestamp(w["window_start"])
        we = pd.Timestamp(w["window_end"])
        # Only download if window overlaps with 2018-01-01 to 2021-12-31
        if we < pd.Timestamp("2018-01-01") or ws > pd.Timestamp("2021-12-31"):
            print(f"  [SKIP] {w['label']}: outside incident report range")
            continue
        path = download_dataset(dataset_id, w["window_start"], w["window_end"],
                                "incident_date", out_dir, w["label"])
        results[w["label"]] = path
    return results


def download_ripa_stops():
    """Download RIPA Stop Data (ubqf-aqzw) for all event windows covering 2018-07-01 to 2021-12-31."""
    dataset_id = "ubqf-aqzw"
    out_dir = SOCRATA_DIR / f"sf_{dataset_id}"
    windows = get_event_windows()
    results = {}
    for w in windows:
        ws = pd.Timestamp(w["window_start"])
        we = pd.Timestamp(w["window_end"])
        if we < pd.Timestamp("2018-07-01") or ws > pd.Timestamp("2021-12-31"):
            print(f"  [SKIP] {w['label']}: outside RIPA stop data range")
            continue
        path = download_dataset(dataset_id, w["window_start"], w["window_end"],
                                "stop_datetime", out_dir, w["label"])
        results[w["label"]] = path
    return results


def download_use_of_force():
    """Download Use of Force (hrt5-562g) for all event windows covering 2017-2021."""
    dataset_id = "hrt5-562g"
    out_dir = SOCRATA_DIR / f"sf_{dataset_id}"
    windows = get_event_windows()
    results = {}
    for w in windows:
        ws = pd.Timestamp(w["window_start"])
        we = pd.Timestamp(w["window_end"])
        if we < pd.Timestamp("2017-01-01") or ws > pd.Timestamp("2021-12-31"):
            print(f"  [SKIP] {w['label']}: outside use of force range")
            continue
        path = download_dataset(dataset_id, w["window_start"], w["window_end"],
                                "incident_date", out_dir, w["label"])
        results[w["label"]] = path
    return results


# ---------------------------------------------------------------------------
# Load cached raw files
# ---------------------------------------------------------------------------
def load_raw_files(dataset_id: str) -> pd.DataFrame:
    """Load and combine all raw_window_*.json files for a dataset."""
    dir_path = SOCRATA_DIR / f"sf_{dataset_id}"
    if not dir_path.exists():
        return pd.DataFrame()
    all_rows = []
    for fpath in sorted(dir_path.glob("raw_window_*.json")):
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data:
                all_rows.extend(data)
                print(f"  Loaded {fpath.name}: {len(data)} rows")
        except Exception as e:
            print(f"  [ERROR] {fpath.name}: {e}")
    if not all_rows:
        return pd.DataFrame()
    raw_df = pd.DataFrame(all_rows)
    # Privacy: drop coordinate/location columns
    coord_cols = [c for c in raw_df.columns if c.lower() in ("latitude", "longitude", "lat", "lon", "point", "location", "intersection")]
    if coord_cols:
        raw_df = raw_df.drop(columns=coord_cols)
        print(f"  [PRIVACY] Dropped coordinate columns: {coord_cols}")
    return raw_df


# ---------------------------------------------------------------------------
# Helper: extract supervisor_district
# ---------------------------------------------------------------------------
def _extract_district(df: pd.DataFrame, col_candidates: list[str]) -> pd.Series:
    """Extract numeric supervisor district 1-11 from candidate columns."""
    dist = pd.Series(np.nan, index=df.index, dtype="float64")
    for col in col_candidates:
        if col in df.columns:
            s = pd.to_numeric(df[col], errors="coerce")
            mask = s.notna() & (s >= 1) & (s <= 11)
            dist = dist.where(dist.notna(), s.where(mask, np.nan))
    # Also check for "supervisor_district" key
    if "supervisor_district" in df.columns:
        s = pd.to_numeric(df["supervisor_district"], errors="coerce")
        mask = s.notna() & (s >= 1) & (s <= 11)
        dist = dist.where(dist.notna(), s.where(mask, np.nan))
    return dist


# ---------------------------------------------------------------------------
# Panel Builders
# ---------------------------------------------------------------------------
def _build_panel_grid(window_start: str, window_end: str) -> pd.DataFrame:
    """Create date x district grid for a window."""
    ws, we = pd.Timestamp(window_start), pd.Timestamp(window_end)
    all_dates = pd.date_range(start=ws, end=we, freq="D")
    all_districts = [str(i) for i in range(1, 12)]
    return pd.DataFrame([(d, dist) for d in all_dates for dist in all_districts],
                        columns=["date", "supervisor_district"])


def build_incidents_panel() -> pd.DataFrame:
    """Build incident reports daily supervisor-district panel."""
    print("\n--- Building Incidents Panel ---")
    df = load_raw_files("wg3w-h783")
    if len(df) == 0:
        print("  [WARN] No incident report data loaded")
        return pd.DataFrame()

    # Determine date column
    date_col = None
    for c in ["incident_date", "incident_datetime"]:
        if c in df.columns:
            date_col = c
            break
    if date_col is None:
        print("  [ERROR] No date column found")
        return pd.DataFrame()
    df["date"] = pd.to_datetime(df[date_col]).dt.normalize()

    # District extraction
    df["supervisor_district"] = _extract_district(df, ["supervisor_district"])
    # Exclude unknown districts
    df = df.dropna(subset=["supervisor_district"])
    df["supervisor_district"] = df["supervisor_district"].astype(int).astype(str)

    # Incident number
    inc_col = None
    for c in ["incident_number", "incident_id"]:
        if c in df.columns:
            inc_col = c
            break

    # DV detection
    desc_col = None
    for c in ["incident_description", "incident_subcategory", "incident_category"]:
        if c in df.columns:
            desc_col = c
            break
    if desc_col:
        df["is_dv"] = df[desc_col].fillna("").astype(str).str.upper().str.contains("DOMESTIC", na=False).astype(int)
    else:
        df["is_dv"] = 0

    # Control categories
    if desc_col:
        desc_upper = df[desc_col].fillna("").astype(str).str.upper()
        df["is_larceny_theft"] = desc_upper.str.contains("LARCENY|THEFT", na=False).astype(int)
        df["is_assault"] = desc_upper.str.contains("ASSAULT", na=False).astype(int)
        df["is_burglary"] = desc_upper.str.contains("BURGLARY", na=False).astype(int)
        df["is_mvt"] = desc_upper.str.contains("MOTOR VEHICLE THEFT|VEHICLE THEFT|STOLEN VEHICLE", na=False).astype(int)
    else:
        df["is_larceny_theft"] = 0
        df["is_assault"] = 0
        df["is_burglary"] = 0
        df["is_mvt"] = 0

    # Aggregate
    group_cols = ["date", "supervisor_district"]
    agg = df.groupby(group_cols, dropna=False).agg(
        total_incidents=("date", "size"),
        distinct_incidents=(inc_col if inc_col else "incident_date", "nunique"),
        dv_incidents=("is_dv", "sum"),
    ).reset_index()

    # distinct_dv_incidents needs separate aggregation
    dv_mask = df["is_dv"] == 1
    if dv_mask.sum() > 0 and inc_col:
        dv_distinct = df[dv_mask].groupby(group_cols, dropna=False)[inc_col].nunique().reset_index()
        dv_distinct.rename(columns={inc_col: "distinct_dv_incidents"}, inplace=True)
        agg = agg.merge(dv_distinct, on=group_cols, how="left")
        agg["distinct_dv_incidents"] = agg["distinct_dv_incidents"].fillna(0).astype(int)
    else:
        agg["distinct_dv_incidents"] = 0

    # Control counts
    ctrl_agg = df.groupby(group_cols, dropna=False).agg(
        larceny_theft=("is_larceny_theft", "sum"),
        assault=("is_assault", "sum"),
        burglary=("is_burglary", "sum"),
        motor_vehicle_theft=("is_mvt", "sum"),
    ).reset_index()
    agg = agg.merge(ctrl_agg, on=group_cols, how="left")

    grid = _build_panel_grid(df["date"].min().strftime("%Y-%m-%d"), df["date"].max().strftime("%Y-%m-%d"))
    panel = grid.merge(agg, on=group_cols, how="left")
    for c in ["total_incidents", "distinct_incidents", "dv_incidents", "distinct_dv_incidents",
              "larceny_theft", "assault", "burglary", "motor_vehicle_theft"]:
        if c in panel.columns:
            panel[c] = panel[c].fillna(0).astype(int)

    print(f"  Incidents panel: {len(panel)} rows, {panel['date'].nunique()} days, {panel['supervisor_district'].nunique()} districts")
    return panel


def build_stops_panel() -> pd.DataFrame:
    """Build RIPA stop data daily supervisor-district panel."""
    print("\n--- Building Stops Panel ---")
    df = load_raw_files("ubqf-aqzw")
    if len(df) == 0:
        print("  [WARN] No stop data loaded")
        return pd.DataFrame()

    # Date
    date_col = None
    for c in ["stop_datetime", "date_of_stop", "date_of_stop_or_detention"]:
        if c in df.columns:
            date_col = c
            break
    if date_col is None:
        print("  [ERROR] No date column found")
        return pd.DataFrame()
    df["date"] = pd.to_datetime(df[date_col]).dt.normalize()

    # District
    df["supervisor_district"] = _extract_district(df, ["supervisor_district"])
    df = df.dropna(subset=["supervisor_district"])
    df["supervisor_district"] = df["supervisor_district"].astype(int).astype(str)

    # Record ID for distinct counts
    id_col = None
    for c in ["lea_record_id", "doj_record_id"]:
        if c in df.columns:
            id_col = c
            break
    if id_col is None and "objectid" in df.columns:
        id_col = "objectid"

    # Discretionary stops: is_stop_response_to_call == false/0
    response_col = None
    for c in ["is_stop_response_to_call", "stop_response_to_call"]:
        if c in df.columns:
            response_col = c
            break
    if response_col:
        df["is_discretionary"] = (df[response_col].astype(str).str.lower().isin(["false", "0", "no", "n"])).astype(int)
    else:
        df["is_discretionary"] = 0

    # Result categories
    result_col = None
    for c in ["results_of_stop", "result_of_stop", "stop_result"]:
        if c in df.columns:
            result_col = c
            break
    if result_col:
        result_upper = df[result_col].fillna("").astype(str).str.upper()
        df["is_citation"] = result_upper.str.contains("CITATION", na=False).astype(int)
        df["is_arrest"] = result_upper.str.contains("ARREST|CUSTODIAL", na=False).astype(int)
        df["is_warning"] = result_upper.str.contains("WARNING", na=False).astype(int)
    else:
        df["is_citation"] = 0
        df["is_arrest"] = 0
        df["is_warning"] = 0

    group_cols = ["date", "supervisor_district"]
    agg = df.groupby(group_cols, dropna=False).agg(
        total_stops=("date", "size"),
        distinct_stops=(id_col, "nunique") if id_col else ("date", "size"),
        discretionary_stops=("is_discretionary", "sum"),
        citation_count=("is_citation", "sum"),
        arrest_count=("is_arrest", "sum"),
        warning_count=("is_warning", "sum"),
    ).reset_index()

    # If no id_col, distinct_stops defaults to same as total
    if id_col is None:
        agg["distinct_stops"] = agg["total_stops"]

    grid = _build_panel_grid(df["date"].min().strftime("%Y-%m-%d"), df["date"].max().strftime("%Y-%m-%d"))
    panel = grid.merge(agg, on=group_cols, how="left")
    for c in ["total_stops", "distinct_stops", "discretionary_stops",
              "citation_count", "arrest_count", "warning_count"]:
        if c in panel.columns:
            panel[c] = panel[c].fillna(0).astype(int)

    print(f"  Stops panel: {len(panel)} rows, {panel['date'].nunique()} days")
    return panel


def build_uof_panel() -> pd.DataFrame:
    """Build Use of Force daily supervisor-district panel."""
    print("\n--- Building Use of Force Panel ---")
    df = load_raw_files("hrt5-562g")
    if len(df) == 0:
        print("  [WARN] No use of force data loaded")
        return pd.DataFrame()

    # Date
    date_col = None
    for c in ["incident_date", "date_of_incident", "date"]:
        if c in df.columns:
            date_col = c
            break
    if date_col is None:
        print("  [ERROR] No date column found")
        return pd.DataFrame()
    df["date"] = pd.to_datetime(df[date_col]).dt.normalize()

    # District
    df["supervisor_district"] = _extract_district(df, ["supervisor_district"])
    df = df.dropna(subset=["supervisor_district"])
    df["supervisor_district"] = df["supervisor_district"].astype(int).astype(str)

    # Incident ID
    id_col = None
    for c in ["incident_id", "incident_number"]:
        if c in df.columns:
            id_col = c
            break

    group_cols = ["date", "supervisor_district"]
    agg = df.groupby(group_cols, dropna=False).agg(
        total_uof_rows=("date", "size"),
        distinct_uof_incidents=(id_col, "nunique") if id_col else ("date", "size"),
    ).reset_index()

    if id_col is None:
        agg["distinct_uof_incidents"] = agg["total_uof_rows"]

    grid = _build_panel_grid(df["date"].min().strftime("%Y-%m-%d"), df["date"].max().strftime("%Y-%m-%d"))
    panel = grid.merge(agg, on=group_cols, how="left")
    for c in ["total_uof_rows", "distinct_uof_incidents"]:
        if c in panel.columns:
            panel[c] = panel[c].fillna(0).astype(int)

    print(f"  Use of Force panel: {len(panel)} rows, {panel['date'].nunique()} days")
    return panel


# ---------------------------------------------------------------------------
# Merge with existing AQI/weather exposure panel
# ---------------------------------------------------------------------------
def load_exposure_panel() -> pd.DataFrame:
    """Load the existing district_day_exposure_panel.csv from the release package."""
    # First try the release package version (authoritative)
    paths = [
        PROJECT_ROOT / "release_packages" / "sf_wildfire_smoke_public_safety_aqi" / "data" / "processed" / "district_day_exposure_panel.csv",
        PROCESSED_DIR / "district_day_exposure_panel.csv",
    ]
    for p in paths:
        if p.exists():
            print(f"  Loading exposure panel: {p}")
            return pd.read_csv(p, low_memory=False)
    raise FileNotFoundError("Could not find district_day_exposure_panel.csv")


def merge_with_exposure(panel: pd.DataFrame, exposure: pd.DataFrame, panel_name: str) -> pd.DataFrame:
    """Merge a public-safety panel with the AQI/weather exposure panel on date and supervisor_district."""
    # Ensure district_id column matches supervisor_district
    if "district_id" in exposure.columns and "supervisor_district" not in exposure.columns:
        exposure = exposure.rename(columns={"district_id": "supervisor_district"})

    # Ensure both have string district
    panel["supervisor_district"] = panel["supervisor_district"].astype(str)
    exposure["supervisor_district"] = exposure["supervisor_district"].astype(str)

    # Parse dates
    panel["date"] = pd.to_datetime(panel["date"]).dt.normalize()
    exposure["date"] = pd.to_datetime(exposure["date"]).dt.normalize()

    # Select relevant columns from exposure
    aqi_cols = ["date", "supervisor_district", "event_label", "event_start", "event_end",
                 "rel_day", "day_of_week", "month", "year", "month_year", "is_weekend",
                 "is_pre_window", "is_event_window", "is_post_window",
                 "aqi", "aqi_bin", "is_clean", "is_moderate_smoke", "is_severe_smoke",
                 "is_extreme_smoke", "aqi_clean", "aqi_over_100"]
    # Add weather controls if they exist
    weather_cols = [c for c in exposure.columns if any(w in c.lower() for w in ["temp", "precip", "wind", "weather"])]
    available_aqi = [c for c in aqi_cols if c in exposure.columns]

    exp_sub = exposure[available_aqi + weather_cols].drop_duplicates(subset=["date", "supervisor_district"])

    merged = panel.merge(exp_sub, on=["date", "supervisor_district"], how="left")

    # Fill missing AQI for rows outside exposure range
    if "aqi_bin" in merged.columns:
        merged["aqi_bin"] = merged["aqi_bin"].fillna("aqi_missing")
    for c in ["is_clean", "is_moderate_smoke", "is_severe_smoke", "is_extreme_smoke"]:
        if c in merged.columns:
            merged[c] = merged[c].fillna(0).astype(int)
    for c in ["aqi_clean", "aqi_over_100"]:
        if c in merged.columns:
            merged[c] = merged[c].fillna(0.0)

    print(f"  {panel_name}: {len(merged)} rows after merge, {merged['date'].nunique()} days")
    print(f"    Date range: {merged['date'].min().date()} to {merged['date'].max().date()}")
    return merged


# ---------------------------------------------------------------------------
# Privacy check
# ---------------------------------------------------------------------------
def privacy_check(df: pd.DataFrame, name: str):
    """Scan for potential note text, coordinates, or credential leakage."""
    issues = []
    for col in df.columns:
        col_lower = col.lower()
        if any(w in col_lower for w in ["note", "notes", "narrative", "description", "detail"]):
            # Check if values look like free text (long strings)
            sample = df[col].dropna().head(5).astype(str)
            if any(len(v) > 50 for v in sample):
                issues.append(f"Column '{col}' may contain raw notes (long text)")
        if any(w in col_lower for w in ["latitude", "longitude", "lat", "lon", "location", "point", "geocode"]):
            issues.append(f"Column '{col}' may contain coordinates")
    if issues:
        print(f"  [PRIVACY WARNING] {name}:")
        for issue in issues:
            print(f"    - {issue}")
    else:
        print(f"  [PRIVACY OK] {name}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("Building Additional Event Panels")
    print("=" * 60)

    # Check credentials
    key_id, key_secret = _load_socrata_creds()
    if not key_id or not key_secret:
        print("  [WARN] DATASF_API_KEY_ID / DATASF_API_KEY_SECRET not set.")
        print("  Download steps will be skipped. Using existing cached files only.")

    # Step 1: Download raw data
    print("\n--- Step 1: Downloading Raw Data ---")
    if key_id and key_secret:
        download_incident_reports()
        download_ripa_stops()
        download_use_of_force()
    else:
        print("  Skipping downloads (no Socrata credentials)")

    # Step 2: Build panels
    print("\n--- Step 2: Building District-Day Panels ---")
    incidents = build_incidents_panel()
    stops = build_stops_panel()
    uof = build_uof_panel()

    if len(incidents) == 0 and len(stops) == 0 and len(uof) == 0:
        print("\n  [ERROR] No panel data built. Check source data cache.")
        return 1

    # Step 3: Load exposure panel
    print("\n--- Step 3: Loading Exposure Panel ---")
    try:
        exposure = load_exposure_panel()
        print(f"  Exposure panel: {len(exposure)} rows")
    except FileNotFoundError as e:
        print(f"  [ERROR] {e}")
        print("  Cannot merge with exposure. Saving panels without AQI/weather merge.")
        exposure = None

    # Step 4: Merge and save
    print("\n--- Step 4: Merging and Saving ---")
    panels = [
        (incidents, "incidents_district_day_panel.csv", "Incidents"),
        (stops, "stops_district_day_panel.csv", "Stops"),
        (uof, "uof_district_day_panel.csv", "Use of Force"),
    ]

    for panel_df, fname, label in panels:
        if len(panel_df) == 0:
            print(f"  [SKIP] {label}: no data")
            continue

        if exposure is not None:
            panel_df = merge_with_exposure(panel_df, exposure, label)

        out_path = PROCESSED_DIR / fname
        panel_df.to_csv(out_path, index=False)
        print(f"  [SAVED] {out_path}: {len(panel_df)} rows, {len(panel_df.columns)} cols")

        # Privacy check
        privacy_check(panel_df, label)

    print("\n" + "=" * 60)
    print("Build complete!")
    print("=" * 60)

    # Summary
    for panel_df, fname, label in panels:
        out_path = PROCESSED_DIR / fname
        if out_path.exists():
            print(f"  {fname}: {len(panel_df) if len(panel_df)>0 else 'N/A'} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())