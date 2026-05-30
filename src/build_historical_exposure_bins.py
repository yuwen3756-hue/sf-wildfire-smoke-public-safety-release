#!/usr/bin/env python3
"""
Build Historical Exposure Bins: District-Day Panel with Daily AQI Exposure Categories.

Loads EPA daily PM2.5/AQI data for San Francisco (2017-2024), defines daily
exposure bins, rebuilds the district-day panel dataset across all six historical
wildfire-smoke events using structured Socrata CAD source caches, and computes
district-day aggregate safety-production metrics.

Usage:
    python pilot_911_dv/src/build_historical_exposure_bins.py

Outputs:
    experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/
        district_day_exposure_panel.csv      Primary output
        exposure_bin_summary.csv             Per-bin summary statistics
        first_order_class_mapping.csv        Call-type to first-order class mapping
"""
from __future__ import annotations

import hashlib, json, os, re, sys, zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2"
SOURCE_DATA_DIR = PROJECT_ROOT / "source_data"
SOC_DATA_DIR = SOURCE_DATA_DIR / "socrata" / "sf_2zdj-bwza"
EPA_DATA_DIR = SOURCE_DATA_DIR / "epa_aqi" / "daily_aqi_by_county"
PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"
METADATA_DIR = EXPERIMENT_DIR / "metadata"
YEARS = list(range(2017, 2025))

# ---------------------------------------------------------------------------
# First-Order Call Class Mapping (structured dispatch codes -> operational class)
# ---------------------------------------------------------------------------
FIRST_ORDER_CLASS_MAP: dict[str, str] = {
    "DOMESTIC DISTURBANCE": "domestic_family_conflict",
    "DOMESTIC DIST VIOLENT": "domestic_family_conflict",
    "DOMESTIC DISTURBANCE DV": "domestic_family_conflict",
    "DOMESTIC VIOLENCE DV": "domestic_family_conflict",
    "FAMILY DISTURBANCE": "domestic_family_conflict",
    "CHILD CUSTODY DISPUTE": "domestic_family_conflict",
    "RESTRAINING ORDER VIOL": "domestic_family_conflict",
    "RO VIOLATION": "domestic_family_conflict",
    "ASSAULT": "assault_threat_fight",
    "ASSAULT DV": "assault_threat_fight",
    "BATTERY": "assault_threat_fight",
    "FIGHT NO WEAPON": "assault_threat_fight",
    "FIGHT W/ WEAPON": "assault_threat_fight",
    "THREATS": "assault_threat_fight",
    "TERRORIST THREATS": "assault_threat_fight",
    "BRANDISHING A WEAPON": "assault_threat_fight",
    "WEAPON": "weapons_violence_public_safety",
    "WEAPONS OFFENSE": "weapons_violence_public_safety",
    "SHOOTING": "weapons_violence_public_safety",
    "SHOTS FIRED": "weapons_violence_public_safety",
    "PERSON WITH A GUN": "weapons_violence_public_safety",
    "ROBBERY": "weapons_violence_public_safety",
    "ARMED ROBBERY": "weapons_violence_public_safety",
    "CARJACKING": "weapons_violence_public_safety",
    "HOMICIDE": "weapons_violence_public_safety",
    "WELFARE CHECK": "welfare_mental_health",
    "MENTAL HEALTH": "welfare_mental_health",
    "PSYCHIATRIC": "welfare_mental_health",
    "SUICIDE": "welfare_mental_health",
    "SUICIDAL": "welfare_mental_health",
    "5150": "welfare_mental_health",
    "PUBLIC ASSIST": "welfare_mental_health",
    "ASSIST PUBLIC": "welfare_mental_health",
    "MEDICAL": "medical_ems",
    "INJURED PERSON": "medical_ems",
    "AMBULANCE": "medical_ems",
    "FIRE": "fire_smoke_hazard",
    "SMOKE": "fire_smoke_hazard",
    "HAZARD": "fire_smoke_hazard",
    "HAZMAT": "fire_smoke_hazard",
    "GAS LEAK": "fire_smoke_hazard",
    "TRAFFIC COLLISION": "traffic_vehicle",
    "TRAFFIC ACCIDENT": "traffic_vehicle",
    "TRAFFIC STOP": "traffic_vehicle",
    "TRAFFIC VIOLATION": "traffic_vehicle",
    "HIT AND RUN": "traffic_vehicle",
    "VEHICLE": "traffic_vehicle",
    "STOLEN VEHICLE": "traffic_vehicle",
    "RECOVERED VEHICLE": "traffic_vehicle",
    "THEFT": "theft_property",
    "BURGLARY": "theft_property",
    "LARCENY": "theft_property",
    "STOLEN PROPERTY": "theft_property",
    "VANDALISM": "theft_property",
    "GRAFFITI": "theft_property",
    "TRESPASSER": "theft_property",
    "NOISE": "noise_nuisance",
    "NOISE COMPLAINT": "noise_nuisance",
    "DISTURBANCE": "noise_nuisance",
    "LOUD": "noise_nuisance",
    "ALARM": "alarm",
    "BURGLAR ALARM": "alarm",
    "FIRE ALARM": "alarm",
    "PANIC ALARM": "alarm",
    "SUSPICIOUS": "suspicious",
    "SUSPICIOUS PERSON": "suspicious",
    "SUSPICIOUS VEHICLE": "suspicious",
    "SUSPICIOUS OCCURRENCE": "suspicious",
    "MISSING PERSON": "missing_person_child_custody",
    "MISSING JUVENILE": "missing_person_child_custody",
    "RUNAWAY": "missing_person_child_custody",
    "CIVIL": "civil_standby",
    "CIVIL STANDBY": "civil_standby",
    "CITIZEN STANDBY": "civil_standby",
    "CIVIL DISPUTE": "civil_standby",
    "LANDLORD TENANT": "civil_standby",
    "ADMINISTRATIVE": "administrative",
    "ADMIN": "administrative",
    "REPORT": "administrative",
    "FOLLOW UP": "administrative",
    "INFORMATION": "administrative",
    "MESSAGE": "administrative",
}

HIGH_DISCRETION_CLASSES = {
    "domestic_family_conflict", "welfare_mental_health",
    "noise_nuisance", "suspicious", "civil_standby",
    "missing_person_child_custody",
}

UNCLASSIFIABLE_PATTERNS = [
    r"^\d{3}[A-Z]?$",
    r"^[A-Z]{1,3}$",
]

# Expected class columns (unique values from the map)
EXPECTED_CLASS_COLUMNS = sorted(set(FIRST_ORDER_CLASS_MAP.values()))


def _find_column(df: pd.DataFrame, candidates: list[str]) -> Optional[str]:
    for c in candidates:
        if c in df.columns:
            return c
    return None


# ---------------------------------------------------------------------------
# EPA AQI Loading
# ---------------------------------------------------------------------------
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
            print(f"  [EPA] ERROR {zip_path}: {e}")
            continue

        county_col = _find_column(df_year, ["county Name", "County Name", "county_name", "county", "County"])
        state_col = _find_column(df_year, ["State Name", "State Name", "state_name", "state", "State"])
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

        date_col = _find_column(df_sf, ["Date", "date", "Date Local"])
        if date_col:
            df_sf["date"] = pd.to_datetime(df_sf[date_col]).dt.normalize()

        param_col = _find_column(df_sf, ["Defining Parameter", "defining_parameter", "Parameter"])
        aqi_col = _find_column(df_sf, ["AQI", "aqi"])
        pm25 = df_sf[df_sf[param_col] == "PM2.5"].copy() if param_col else df_sf.copy()
        if aqi_col:
            pm25["aqi"] = pd.to_numeric(pm25[aqi_col], errors="coerce")
        pm25 = pm25[["date", "aqi"]].drop_duplicates(subset=["date"]).dropna(subset=["aqi"])
        pm25["year"] = year
        records.append(pm25)
        print(f"  [EPA] Year {year}: {len(pm25)} AQI days")

    if not records:
        raise RuntimeError("No EPA AQI data")
    df = pd.concat(records, ignore_index=True).sort_values("date").reset_index(drop=True)
    full_dr = pd.date_range(start=df["date"].min(), end=df["date"].max(), freq="D")
    df = df.set_index("date").reindex(full_dr).reset_index().rename(columns={"index": "date"})
    df["year"] = df["date"].dt.year
    return df


def assign_exposure_bins(aqi_df: pd.DataFrame) -> pd.DataFrame:
    df = aqi_df.copy()
    conditions = [
        df["aqi"].isna(), df["aqi"] <= 100,
        (df["aqi"] >= 101) & (df["aqi"] <= 150),
        (df["aqi"] >= 151) & (df["aqi"] <= 200), df["aqi"] > 200,
    ]
    choices = ["aqi_missing", "clean_moderate", "moderate_smoke_usg",
               "severe_smoke_unhealthy", "extreme_smoke"]
    df["aqi_bin"] = np.select(conditions, choices, default="aqi_missing")
    df["is_clean"] = (df["aqi_bin"] == "clean_moderate").astype(int)
    df["is_moderate_smoke"] = (df["aqi_bin"] == "moderate_smoke_usg").astype(int)
    df["is_severe_smoke"] = (df["aqi_bin"] == "severe_smoke_unhealthy").astype(int)
    df["is_extreme_smoke"] = (df["aqi_bin"] == "extreme_smoke").astype(int)
    df["aqi_clean"] = df["aqi"].fillna(0).clip(upper=100)
    df["aqi_over_100"] = (df["aqi"] - 100).clip(lower=0)
    return df


# ---------------------------------------------------------------------------
# Event Registry
# ---------------------------------------------------------------------------
def load_event_registry() -> list[dict]:
    path = PROCESSED_DIR / "historical_event_registry.csv"
    if not path.exists():
        return _get_known_events()
    df = pd.read_csv(path)
    return [{"event_label": row.get("event_label", row["event_start"]),
             "event_start": row["event_start"], "event_end": row["event_end"],
             "note": row.get("note", "")} for _, row in df.iterrows()]


def _get_known_events() -> list[dict]:
    return [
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


# ---------------------------------------------------------------------------
# CAD Loading and Processing
# ---------------------------------------------------------------------------
def load_cad_window(year: int, start_date: str, end_date: str) -> pd.DataFrame:
    year_dir = SOC_DATA_DIR / str(year)
    segments = [
        (f"{year}-07-16", f"{year}-07-31"),
        (f"{year}-08-01", f"{year}-10-15"),
        (f"{year}-10-16", f"{year}-12-23"),
    ]
    all_dfs = []
    for seg_start, seg_end in segments:
        cache_path = year_dir / f"calls_{seg_start}_{seg_end}.json"
        if cache_path.exists():
            try:
                df_seg = pd.read_json(cache_path)
                if len(df_seg) > 0:
                    all_dfs.append(df_seg)
            except Exception as e:
                print(f"    [CAD] Error {cache_path.name}: {e}")
    if not all_dfs:
        return pd.DataFrame()
    df = pd.concat(all_dfs, ignore_index=True)
    df["date"] = pd.to_datetime(df["received_datetime"]).dt.normalize()
    mask = (df["date"] >= pd.Timestamp(start_date)) & (df["date"] <= pd.Timestamp(end_date))
    return df[mask].copy()


def process_cad_records(df: pd.DataFrame) -> pd.DataFrame:
    """Add computed columns: district_id, first_order_class, delay metrics, flags."""
    df = df.copy()

    # District ID: Daily panel strictly uses numbered SF Supervisor Districts (1 to 11).
    # This is distinct from the 10 named Police Districts used in the Orange Sky micro-dynamics panel.
    if "supervisor_district" in df.columns:
        # Convert float/numeric to int then str safely to avoid decimal points
        s_dist = pd.to_numeric(df["supervisor_district"], errors="coerce")
        mask_notna = s_dist.notna()
        df["district_id"] = ""
        df.loc[mask_notna, "district_id"] = s_dist[mask_notna].astype(int).astype(str)
        df["district_id"] = df["district_id"].str.strip()
    elif "police_district" in df.columns:
        # If fallback is needed, we map here, but only numeric supervisor districts 1-11 are valid.
        df["district_id"] = df["police_district"].fillna("").astype(str).str.strip()
    else:
        df["district_id"] = "UNKNOWN"
    valid = {str(i) for i in range(1, 12)}
    df.loc[~df["district_id"].isin(valid), "district_id"] = "UNKNOWN"

    # First-order class
    desc_col = _find_column(df, ["call_type_original_desc", "call_type_final_desc"])
    if desc_col:
        df["first_order_class"] = df[desc_col].fillna("").astype(str).str.upper().apply(_map_class)
    else:
        df["first_order_class"] = "unclassifiable"

    # Flags
    df["is_dv_structured"] = (df[desc_col].fillna("").str.endswith(" DV")).astype(int) if desc_col else 0
    df["is_high_discretion"] = df["first_order_class"].isin(HIGH_DISCRETION_CLASSES).astype(int)
    df["is_onview"] = (df.get("onview_flag", pd.Series("", index=df.index)).fillna("").astype(str).str.upper() == "Y").astype(int)
    df["is_unclassifiable"] = (df["first_order_class"] == "unclassifiable").astype(int)
    df["is_sensitive"] = df.get("sensitive_call", pd.Series(False, index=df.index)).fillna(False).astype(bool).astype(int)

    # Timing: convert datetime strings to datetime64 explicitly, then compute diffs
    for tc in ["received_datetime", "dispatch_datetime", "onscene_datetime", "close_datetime"]:
        if tc in df.columns:
            df[tc] = pd.to_datetime(df[tc], errors="coerce")

    if "received_datetime" in df.columns and "dispatch_datetime" in df.columns:
        delta = (df["dispatch_datetime"] - df["received_datetime"]).dt.total_seconds() / 60.0
        delta = delta.where((delta >= 0) & (delta <= 1440), np.nan)
        df["recd_to_disp_min"] = delta.astype("float64")
    else:
        df["recd_to_disp_min"] = np.nan

    if "dispatch_datetime" in df.columns and "onscene_datetime" in df.columns:
        delta = (df["onscene_datetime"] - df["dispatch_datetime"]).dt.total_seconds() / 60.0
        delta = delta.where((delta >= 0) & (delta <= 1440), np.nan)
        df["disp_to_onscene_min"] = delta.astype("float64")
    else:
        df["disp_to_onscene_min"] = np.nan

    if "received_datetime" in df.columns and "close_datetime" in df.columns:
        delta = (df["close_datetime"] - df["received_datetime"]).dt.total_seconds() / 60.0
        delta = delta.where((delta >= 0) & (delta <= 10080), np.nan)
        df["recd_to_close_min"] = delta.astype("float64")
    else:
        df["recd_to_close_min"] = np.nan

    return df


def _map_class(desc: str) -> str:
    if not desc or desc.strip() in ("", "NAN", "NONE"):
        return "unclassifiable"
    if desc in FIRST_ORDER_CLASS_MAP:
        return FIRST_ORDER_CLASS_MAP[desc]
    for key, cls in FIRST_ORDER_CLASS_MAP.items():
        if key in desc:
            return cls
    return "unclassifiable"


# ---------------------------------------------------------------------------
# District-Day Panel Builder
# ---------------------------------------------------------------------------
def _winsorized_mean(series: pd.Series, trim: float = 0.05) -> float:
    vals = series.dropna()
    if len(vals) == 0:
        return np.nan
    lo, hi = vals.quantile(trim), vals.quantile(1.0 - trim)
    return float(vals.clip(lo, hi).mean())


def build_district_day_panel(cad_df: pd.DataFrame, aqi_df: pd.DataFrame,
                              event_start: str, event_end: str,
                              pre_days: int = 30, post_days: int = 30) -> pd.DataFrame:
    es, ee = pd.Timestamp(event_start), pd.Timestamp(event_end)
    ws, we = es - timedelta(days=pre_days), ee + timedelta(days=post_days)

    cad_window = cad_df[(cad_df["date"] >= ws) & (cad_df["date"] <= we)].copy()
    all_districts = [str(i) for i in range(1, 12)]
    all_dates = pd.date_range(start=ws, end=we, freq="D")
    grid = pd.DataFrame([(d, dist) for d in all_dates for dist in all_districts],
                         columns=["date", "district_id"])

    if len(cad_window) == 0:
        for c in EXPECTED_CLASS_COLUMNS:
            grid[c] = 0
        for c in ["total_calls", "dv_structured_calls", "high_discretion_calls",
                   "onview_calls", "unclassifiable_calls", "sensitive_calls"]:
            grid[c] = 0
        for c in ["recd_to_disp_median", "recd_to_disp_winsor", "disp_to_onscene_median",
                   "disp_to_onscene_winsor", "recd_to_close_median", "recd_to_close_winsor"]:
            grid[c] = np.nan
    else:
        dh = cad_window.groupby(["date", "district_id"], dropna=False)
        # Use separate aggregations for count columns (simple) and delay columns (need special NaN handling)
        main_agg = dh.agg(
            total_calls=("date", "size"),
            dv_structured_calls=("is_dv_structured", "sum"),
            high_discretion_calls=("is_high_discretion", "sum"),
            onview_calls=("is_onview", "sum"),
            unclassifiable_calls=("is_unclassifiable", "sum"),
            sensitive_calls=("is_sensitive", "sum"),
            recd_to_disp_median=("recd_to_disp_min", "median"),
            recd_to_disp_winsor=("recd_to_disp_min", lambda s: _winsorized_mean(s, 0.05)),
            disp_to_onscene_median=("disp_to_onscene_min", "median"),
            disp_to_onscene_winsor=("disp_to_onscene_min", lambda s: _winsorized_mean(s, 0.05)),
            recd_to_close_median=("recd_to_close_min", "median"),
            recd_to_close_winsor=("recd_to_close_min", lambda s: _winsorized_mean(s, 0.05)),
        ).reset_index()

        # Class counts: pivot to wide
        class_counts = (cad_window.groupby(["date", "district_id"])["first_order_class"]
                        .value_counts().unstack(fill_value=0).reset_index())
        # Ensure all expected class columns exist
        for cc in EXPECTED_CLASS_COLUMNS:
            if cc not in class_counts.columns:
                class_counts[cc] = 0
        # Keep only expected columns + keys
        keep_cols = ["date", "district_id"] + EXPECTED_CLASS_COLUMNS
        class_counts = class_counts[keep_cols]

        panel = main_agg.merge(class_counts, on=["date", "district_id"], how="left")
        # Only fill NaN in class count columns, preserve NaN in delay/median columns
        for c in EXPECTED_CLASS_COLUMNS:
            if c in panel.columns:
                panel[c] = panel[c].fillna(0).astype(int)

        grid = grid.merge(panel, on=["date", "district_id"], how="left")
        # Fill count columns that should be 0 for missing district-days
        count_fill_cols = (["total_calls", "dv_structured_calls", "high_discretion_calls",
                            "onview_calls", "unclassifiable_calls", "sensitive_calls"]
                           + EXPECTED_CLASS_COLUMNS)
        for c in count_fill_cols:
            if c in grid.columns:
                grid[c] = grid[c].fillna(0).astype(int)
        # Delay columns: keep NaN as NaN (don't zero out)

    # Merge AQI
    aqi_sub = aqi_df[["date", "aqi", "aqi_bin", "is_clean", "is_moderate_smoke",
                       "is_severe_smoke", "is_extreme_smoke", "aqi_clean", "aqi_over_100"]]
    grid = grid.merge(aqi_sub, on="date", how="left")
    grid["aqi_bin"] = grid["aqi_bin"].fillna("aqi_missing")
    for col in ["is_clean", "is_moderate_smoke", "is_severe_smoke", "is_extreme_smoke"]:
        grid[col] = grid[col].fillna(0).astype(int)
    grid["aqi_clean"] = grid["aqi_clean"].fillna(0.0)
    grid["aqi_over_100"] = grid["aqi_over_100"].fillna(0.0)

    # Window markers and time FEs
    grid["is_pre_window"] = ((grid["date"] >= ws) & (grid["date"] < es)).astype(int)
    grid["is_event_window"] = ((grid["date"] >= es) & (grid["date"] <= ee)).astype(int)
    grid["is_post_window"] = ((grid["date"] > ee) & (grid["date"] <= we)).astype(int)
    grid["event_label"] = _event_label(event_start, event_end)
    grid["event_start"] = event_start
    grid["event_end"] = event_end
    grid["day_of_week"] = grid["date"].dt.dayofweek
    grid["month"] = grid["date"].dt.month
    grid["year"] = grid["date"].dt.year
    grid["month_year"] = grid["date"].dt.strftime("%Y-%m")
    grid["is_weekend"] = (grid["day_of_week"] >= 5).astype(int)
    grid["rel_day"] = (grid["date"] - es).dt.days

    # Derived shares
    denom = grid["total_calls"].replace(0, 1).astype("float64")
    grid["high_discretion_share"] = grid["high_discretion_calls"] / denom
    grid["onview_rate"] = grid["onview_calls"] / denom
    grid["unclassifiable_rate"] = grid["unclassifiable_calls"] / denom
    grid["dv_structured_share"] = grid["dv_structured_calls"] / denom

    return grid


def _event_label(start: str, end: str) -> str:
    for evt in _get_known_events():
        if evt["event_start"] == start and evt["event_end"] == end:
            return evt["label"]
    return f"Smoke Event {pd.Timestamp(start).strftime('%B %Y')}"


# ---------------------------------------------------------------------------
# Main Build
# ---------------------------------------------------------------------------
def build_all_event_panels() -> pd.DataFrame:
    print("=" * 60)
    print("Building Historical Exposure Bins: District-Day Panel")
    print("=" * 60)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)

    # AQI
    print("\n--- Step 1: EPA AQI ---")
    aqi_df = load_epa_aqi_sf()
    aqi_df = assign_exposure_bins(aqi_df)
    print(f"  {len(aqi_df)} days, {aqi_df['date'].min().date()} to {aqi_df['date'].max().date()}")
    bin_summary = aqi_df.groupby("aqi_bin").agg(n_days=("date", "nunique"), mean_aqi=("aqi", "mean")).reset_index()
    bin_summary.to_csv(PROCESSED_DIR / "exposure_bin_summary.csv", index=False)

    # Events
    print("\n--- Step 2: Event Registry ---")
    events = load_event_registry()
    for e in events:
        print(f"    - {e.get('event_label', e['event_start'])}: {e['event_start']} to {e['event_end']}")

    # CAD
    print("\n--- Step 3: Loading CAD ---")
    all_starts = [pd.Timestamp(e["event_start"]) - timedelta(days=30) for e in events]
    all_ends = [pd.Timestamp(e["event_end"]) + timedelta(days=30) for e in events]
    gs, ge = min(all_starts), max(all_ends)
    years_needed = sorted(set(range(gs.year, ge.year + 1)))
    print(f"  Range: {gs.date()} to {ge.date()}, Years: {years_needed}")

    all_cad = []
    for yr in years_needed:
        ys = max(gs, pd.Timestamp(f"{yr}-01-01")).strftime("%Y-%m-%d")
        ye = min(ge, pd.Timestamp(f"{yr}-12-31")).strftime("%Y-%m-%d")
        cad_y = load_cad_window(yr, ys, ye)
        if len(cad_y) > 0:
            all_cad.append(cad_y)
            print(f"    {yr}: {len(cad_y)} records")
    if not all_cad:
        raise RuntimeError("No CAD data loaded")
    cad_all = pd.concat(all_cad, ignore_index=True)
    print(f"  Total: {len(cad_all)} records")

    # Process
    print("\n--- Step 4: Processing ---")
    cad_all = process_cad_records(cad_all)
    note_cols = [c for c in cad_all.columns if "note" in c.lower() or "notes" in c.lower()]
    if note_cols:
        cad_all = cad_all.drop(columns=note_cols)
        print(f"  Dropped: {note_cols}")

    # Check timing columns exist and have non-null values
    for tc in ["recd_to_disp_min", "disp_to_onscene_min", "recd_to_close_min"]:
        if tc in cad_all.columns:
            nn = cad_all[tc].notna().sum()
            print(f"  {tc}: {nn}/{len(cad_all)} non-null")

    # Build panels per event
    print("\n--- Step 5: Building Panels ---")
    all_panels = []
    for evt in events:
        label = evt.get("event_label", evt["event_start"])
        yk = evt["event_start"][:4]
        cad_year = cad_all[cad_all["date"].dt.year == int(yk)]
        if len(cad_year) == 0:
            continue
        panel = build_district_day_panel(cad_year, aqi_df, evt["event_start"], evt["event_end"])
        all_panels.append(panel)
        print(f"    {label}: {len(panel)} rows ({panel['date'].min().date()} to {panel['date'].max().date()})")

    if not all_panels:
        raise RuntimeError("No panels built")
    combined = pd.concat(all_panels, ignore_index=True).sort_values(["event_start", "date", "district_id"]).reset_index(drop=True)

    # Ensure consistent numeric types for all count columns
    for c in EXPECTED_CLASS_COLUMNS + ["total_calls", "dv_structured_calls", "high_discretion_calls",
                                         "onview_calls", "unclassifiable_calls", "sensitive_calls"]:
        if c in combined.columns:
            combined[c] = combined[c].fillna(0).astype(int)

    # Save outputs
    print("\n--- Step 6: Saving ---")
    class_map_df = pd.DataFrame(sorted(FIRST_ORDER_CLASS_MAP.items()), columns=["dispatch_code", "first_order_class"])
    class_map_df.to_csv(PROCESSED_DIR / "first_order_class_mapping.csv", index=False)

    # Define output column order
    output_order = [
        "event_label", "event_start", "event_end", "date", "district_id",
        "rel_day", "day_of_week", "month", "year", "month_year", "is_weekend",
        "is_pre_window", "is_event_window", "is_post_window",
        "aqi", "aqi_bin", "is_clean", "is_moderate_smoke", "is_severe_smoke", "is_extreme_smoke",
        "aqi_clean", "aqi_over_100",
        "total_calls", "dv_structured_calls", "dv_structured_share",
        "high_discretion_calls", "high_discretion_share",
        "onview_calls", "onview_rate",
        "unclassifiable_calls", "unclassifiable_rate",
        "sensitive_calls",
        "recd_to_disp_median", "recd_to_disp_winsor",
        "disp_to_onscene_median", "disp_to_onscene_winsor",
        "recd_to_close_median", "recd_to_close_winsor",
    ] + EXPECTED_CLASS_COLUMNS

    available = [c for c in output_order if c in combined.columns]
    remaining = [c for c in combined.columns if c not in available]
    combined[available + remaining].to_csv(PROCESSED_DIR / "district_day_exposure_panel.csv", index=False)
    print(f"  district_day_exposure_panel.csv: {len(combined)} rows, {len(available + remaining)} cols")

    # Summary
    print("\n--- Summary ---")
    print(f"  Observations: {len(combined)}")
    print(f"  Events: {combined['event_label'].nunique()}")
    print(f"  Districts: {sorted(combined['district_id'].unique())}")
    print(f"  Date range: {combined['date'].min().date()} to {combined['date'].max().date()}")
    for b in ["clean_moderate", "moderate_smoke_usg", "severe_smoke_unhealthy", "extreme_smoke"]:
        print(f"    {b}: {(combined['aqi_bin']==b).sum()} district-days")
    for tc in ["recd_to_disp_median", "recd_to_disp_winsor"]:
        nn = combined[tc].notna().sum() if tc in combined.columns else 0
        print(f"    {tc}: {nn} non-null")
    for col in combined.columns:
        if "note" in col.lower():
            print(f"  [PRIVACY VIOLATION] '{col}' in output!")

    print("\n" + "=" * 60)
    print("Build complete!")
    print("=" * 60)
    return combined


def main():
    try:
        build_all_event_panels()
        return 0
    except Exception as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())