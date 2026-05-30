#!/usr/bin/env python3
"""
Additional Event Regressions: PD Incidents, RIPA Stops, Police Use of Force.

Estimates Model C daily supervisor-district panel fixed-effects regressions:
  - Exposure: is_moderate_smoke, is_severe_smoke, is_extreme_smoke
  - Fixed Effects: event-by-supervisor-district FE, DOW FE, month-year FE
  - Controls: SFO Airport NOAA weather (temperature_max, temperature_min,
    precipitation, wind_speed, temperature)
  - Standard Errors: date-clustered

Pre-regression feasibility screen filters sparse/unestimable outcomes.

Usage:
    python src/run_additional_event_regressions.py
"""
from __future__ import annotations

import hashlib, json, os, sys, warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, List, Dict, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

# Suppress statsmodels non-convergence warnings during batch runs
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=RuntimeWarning)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2"
PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"
OUTPUTS_DIR = EXPERIMENT_DIR / "outputs"
PLOTS_DIR = EXPERIMENT_DIR / "plots"
NOAA_WEATHER_DIR = PROJECT_ROOT / "source_data" / "noaa_weather" / "USW00023234"

INCIDENTS_PATH = PROCESSED_DIR / "incidents_district_day_panel.csv"
STOPS_PATH     = PROCESSED_DIR / "stops_district_day_panel.csv"
UOF_PATH       = PROCESSED_DIR / "uof_district_day_panel.csv"

# ---------------------------------------------------------------------------
# Outcome definitions per dataset
# ---------------------------------------------------------------------------
INCIDENTS_OUTCOMES = [
    "total_incidents", "distinct_incidents",
    "dv_incidents", "distinct_dv_incidents",
    "larceny_theft", "assault", "burglary", "motor_vehicle_theft",
]

STOPS_OUTCOMES = [
    "total_stops", "distinct_stops", "discretionary_stops",
    "citation_count", "arrest_count", "warning_count",
]

UOF_OUTCOMES = [
    "total_uof_rows", "distinct_uof_incidents",
]

# Outcome display labels
OUTCOME_LABELS: Dict[str, str] = {
    # Incidents
    "total_incidents": "Total PD Incidents",
    "distinct_incidents": "Distinct PD Incidents",
    "dv_incidents": "DV Incidents (All)",
    "distinct_dv_incidents": "Distinct DV Incidents",
    "larceny_theft": "Larceny Theft",
    "assault": "Assault",
    "burglary": "Burglary",
    "motor_vehicle_theft": "Motor Vehicle Theft",
    # Stops
    "total_stops": "Total RIPA Stops",
    "distinct_stops": "Distinct RIPA Stops",
    "discretionary_stops": "Discretionary RIPA Stops",
    "citation_count": "Citation Count",
    "arrest_count": "Arrest Count",
    "warning_count": "Warning Count",
    # UOF
    "total_uof_rows": "Total UOF Rows",
    "distinct_uof_incidents": "Distinct UOF Incidents",
}

EXPOSURE_VARS = ["is_moderate_smoke", "is_severe_smoke", "is_extreme_smoke"]
EXPOSURE_LABELS = {
    "is_moderate_smoke": "Moderate Smoke (USG: 101-150 AQI)",
    "is_severe_smoke":   "Severe Smoke (Unhealthy: 151-200 AQI)",
    "is_extreme_smoke":  "Extreme Smoke (AQI > 200)",
}

WEATHER_VARS = ["temperature_max", "temperature_min", "precipitation", "wind_speed", "temperature"]

# Events to drop for incidents/stops (2017 events before data coverage)
DROP_EVENTS_INCIDENTS_STOPS = [
    "September 2017 Local Fires",
    "October 2017 North Bay Fires",
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_and_size(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return {"exists": True, "size_bytes": path.stat().st_size, "sha256": h.hexdigest()}


def load_weather_cache() -> Optional[pd.DataFrame]:
    """Parse all NOAA weather JSON files from year subdirectories.
    
    Returns DataFrame with columns: date, temperature_max, temperature_min,
    precipitation, wind_speed, temperature.
    All raw values (tenths of units) are divided by 10.0.
    """
    if not NOAA_WEATHER_DIR.exists():
        return None
    all_data = []
    for year_dir in sorted(NOAA_WEATHER_DIR.glob("*")):
        if not year_dir.is_dir():
            continue
        for fpath in sorted(year_dir.glob("*.json")):
            if fpath.name == "manifest.json":
                continue
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    records = json.load(f)
                    if isinstance(records, list):
                        all_data.extend(records)
            except Exception:
                continue
    if not all_data:
        return None
    wdf = pd.DataFrame(all_data)
    if "DATE" not in wdf.columns:
        return None
    wdf["date"] = pd.to_datetime(wdf["DATE"])
    weather_cols_raw = {
        "TMAX": "temperature_max",
        "TMIN": "temperature_min",
        "PRCP": "precipitation",
        "AWND": "wind_speed",
    }
    for raw_col, clean_name in weather_cols_raw.items():
        if raw_col in wdf.columns:
            wdf[clean_name] = pd.to_numeric(wdf[raw_col], errors="coerce") / 10.0
    if "temperature_max" in wdf.columns and "temperature_min" in wdf.columns:
        wdf["temperature"] = (wdf["temperature_max"] + wdf["temperature_min"]) / 2.0
    keep_cols = ["date"] + [v for v in weather_cols_raw.values() if v in wdf.columns]
    if "temperature" in wdf.columns:
        keep_cols.append("temperature")
    return wdf[keep_cols].drop_duplicates(subset=["date"])


def check_weather_coverage(panel_dates: pd.Series, weather_df: pd.DataFrame) -> dict:
    panel_dates_set = set(panel_dates.dt.date)
    weather_dates_set = set(weather_df["date"].dt.date)
    missing = panel_dates_set - weather_dates_set
    covered = panel_dates_set & weather_dates_set
    return {
        "panel_n_dates": len(panel_dates_set),
        "weather_n_dates": len(weather_dates_set),
        "covered_dates": len(covered),
        "missing_dates": len(missing),
        "coverage_pct": round(len(covered) / max(len(panel_dates_set), 1) * 100, 1),
        "sufficient": len(missing) == 0,
    }


# ---------------------------------------------------------------------------
# Pre-Regression Feasibility Screen
# ---------------------------------------------------------------------------
def screen_outcome(df: pd.DataFrame, outcome: str) -> dict:
    """Check whether an outcome has enough variation to estimate Model C.
    
    Returns a dict with screening metrics. Sets 'status' to:
      - 'estimated' if it passes
      - 'not_estimated_all_zero' if all values are zero
      - 'not_estimated_sparse_outcome' if n_nonzero < 10
      - 'not_estimated_no_within_cell_variance' if no variation within FE cells
      - 'not_estimated_collinear' if exposure columns are collinear
      - 'error' for runtime issues
    """
    sub = df.dropna(subset=[outcome]).copy()
    n_obs = len(sub)
    if n_obs == 0:
        return {"outcome": outcome, "n_obs": 0, "status": "not_estimated_all_zero",
                "n_nonzero": 0, "share_nonzero": 0.0}

    outcome_vals = pd.to_numeric(sub[outcome], errors="coerce")
    n_nonzero = int((outcome_vals > 0).sum())
    share_nonzero = round(n_nonzero / max(n_obs, 1), 6)
    n_dates = sub["date"].nunique()

    # Check all-zero
    if n_nonzero == 0:
        return {"outcome": outcome, "n_obs": n_obs, "n_nonzero": n_nonzero,
                "share_nonzero": share_nonzero, "n_dates": n_dates,
                "n_date_clusters": n_dates, "n_event_labels": sub["event_label"].nunique(),
                "status": "not_estimated_all_zero"}

    # Check sparsity
    if n_nonzero < 10:
        return {"outcome": outcome, "n_obs": n_obs, "n_nonzero": n_nonzero,
                "share_nonzero": share_nonzero, "n_dates": n_dates,
                "n_date_clusters": n_dates, "n_event_labels": sub["event_label"].nunique(),
                "status": "not_estimated_sparse_outcome"}

    # Check exposure support: at least one obs per exposure bin
    exposure_support = {}
    exposure_pass = True
    for ev in EXPOSURE_VARS:
        if ev in sub.columns:
            n_ev = int((sub[ev] > 0).sum())
            exposure_support[ev] = n_ev
            if n_ev == 0:
                exposure_pass = False
    if not exposure_pass:
        return {"outcome": outcome, "n_obs": n_obs, "n_nonzero": n_nonzero,
                "share_nonzero": share_nonzero, "n_dates": n_dates,
                "n_date_clusters": n_dates, "n_event_labels": sub["event_label"].nunique(),
                "exposure_support": exposure_support,
                "status": "not_estimated_collinear"}

    # Check within-event-district-cell variance
    sub["event_district_id"] = sub["event_label"].astype(str) + "_" + sub["supervisor_district"].astype(str)
    cell_var = sub.groupby("event_district_id")[outcome].var(ddof=0)
    cells_with_variance = int((cell_var > 0).sum())
    if cells_with_variance == 0:
        return {"outcome": outcome, "n_obs": n_obs, "n_nonzero": n_nonzero,
                "share_nonzero": share_nonzero, "n_dates": n_dates,
                "n_date_clusters": n_dates, "n_event_labels": sub["event_label"].nunique(),
                "exposure_support": exposure_support,
                "status": "not_estimated_no_within_cell_variance"}

    return {"outcome": outcome, "n_obs": n_obs, "n_nonzero": n_nonzero,
            "share_nonzero": share_nonzero, "n_dates": n_dates,
            "n_date_clusters": n_dates,
            "n_event_labels": sub["event_label"].nunique(),
            "exposure_support": exposure_support,
            "cells_with_variance": cells_with_variance,
            "status": "estimated"}


# ---------------------------------------------------------------------------
# Model C Regression Engine
# ---------------------------------------------------------------------------
def run_model_c_regression(
    df: pd.DataFrame, outcome: str,
    weather_vars: List[str],
    standard_error_method: str = "date_clustered",
) -> dict:
    """Estimate Model C: three-bin exposure + event-by-district FE + DOW FE + MY FE
    + weather controls, with date-clustered standard errors.
    
    Returns dict with coefficient rows, diagnostics, and metadata.
    """
    # Drop rows with missing outcome
    sub = df.dropna(subset=[outcome]).copy()
    
    # Ensure numeric types for exposure and FE columns
    for c in EXPOSURE_VARS:
        if c in sub.columns:
            sub[c] = pd.to_numeric(sub[c], errors="coerce").fillna(0).astype(float)
    sub["day_of_week"] = pd.to_numeric(sub["day_of_week"], errors="coerce").fillna(0).astype(int)
    sub[outcome] = pd.to_numeric(sub[outcome], errors="coerce")
    
    # Handle weather: drop rows with missing weather values
    weather_cols_used = []
    for wv in weather_vars:
        if wv in sub.columns:
            sub[wv] = pd.to_numeric(sub[wv], errors="coerce")
            weather_cols_used.append(wv)
    if weather_cols_used:
        sub = sub.dropna(subset=weather_cols_used)
    
    n_obs = len(sub)
    n_dates = sub["date"].nunique()
    
    # Build FE identifiers
    sub["district_str"] = sub["supervisor_district"].astype(str)
    sub["event_str"] = sub["event_label"].astype(str)
    sub["event_district_fe"] = sub["event_str"] + "_" + sub["district_str"]
    sub["dow_fe"] = sub["day_of_week"].astype(str)
    sub["my_fe"] = sub["month_year"].astype(str)
    
    warning_msg = None
    se_method_used = standard_error_method
    
    try:
        y = sub[outcome].values.astype(float)
        
        # Build X: exposure vars + FE dummies + weather controls
        X_parts = []
        for ev in EXPOSURE_VARS:
            if ev in sub.columns:
                X_parts.append(pd.DataFrame(sub[ev].values, columns=[ev], index=sub.index))
        
        ed_dummies = pd.get_dummies(sub["event_district_fe"], prefix="ed", drop_first=True)
        dow_dummies = pd.get_dummies(sub["dow_fe"], prefix="dow", drop_first=True)
        my_dummies = pd.get_dummies(sub["my_fe"], prefix="my", drop_first=True)
        
        X_parts.extend([ed_dummies, dow_dummies, my_dummies])
        
        if weather_cols_used:
            X_parts.append(pd.DataFrame(sub[weather_cols_used].values, columns=weather_cols_used, index=sub.index))
        
        X_df = pd.concat(X_parts, axis=1)
        X_df = sm.add_constant(X_df)
        
        # Convert all columns to float to avoid object dtype issues in statsmodels
        X_df = X_df.astype(float)
        X_full = X_df.values
        
        # Identify collinear columns via QR with tolerance 1e-10
        q, r = np.linalg.qr(X_full)
        tol = 1e-10
        collinear_indices = np.where(np.abs(np.diag(r)) < tol)[0]
        collinear_cols = X_df.columns[collinear_indices].tolist()
        
        # Explicitly drop collinear columns from X_df to make it full rank
        X_clean_df = X_df.drop(columns=collinear_cols)
        
        # Fit OLS passing the clean DataFrame so that we retain column names
        model = sm.OLS(y, X_clean_df).fit()
        
        # Cluster at date level
        clusters = sub["date"].values
        cluster_ids = pd.Series(clusters).factorize()[0]
        try:
            model_c = model.get_robustcov_results(cov_type="cluster", groups=cluster_ids)
            se_method_used = "date_clustered"
        except Exception as e:
            model_c = model
            se_method_used = "OLS"
            warning_msg = f"Date clustering failed: {str(e)[:200]}"
        
    except Exception as e:
        return {"outcome": outcome, "error": str(e)[:200], "n_obs": n_obs,
                "n_dates": n_dates, "status": "error"}
    
    # Extract coefficients for the three exposure variables by column name
    column_names = list(model.params.index)
    coefficients = []
    for ev in EXPOSURE_VARS:
        if ev in column_names:
            idx = column_names.index(ev)
            coef = float(model_c.params[idx])
            se = float(model_c.bse[idx])
            t_stat = coef / se if se != 0 else 0.0
            p_val = float(model_c.pvalues[idx])
            ci = model_c.conf_int()
            ci_low = float(ci[idx, 0])
            ci_high = float(ci[idx, 1])
            coefficients.append({
                "variable": ev,
                "variable_label": EXPOSURE_LABELS.get(ev, ev),
                "coefficient": round(coef, 6),
                "std_error": round(se, 6),
                "t_statistic": round(t_stat, 4),
                "p_value": round(p_val, 6),
                "ci_95_lower": round(ci_low, 6),
                "ci_95_upper": round(ci_high, 6),
                "significant_05": p_val < 0.05,
            })
        else:
            # Column was dropped due to collinearity
            coefficients.append({
                "variable": ev,
                "variable_label": EXPOSURE_LABELS.get(ev, ev),
                "coefficient": 0.0,
                "std_error": np.nan,
                "t_statistic": 0.0,
                "p_value": np.nan,
                "ci_95_lower": np.nan,
                "ci_95_upper": np.nan,
                "significant_05": False,
            })
    
    return {
        "outcome": outcome,
        "outcome_label": OUTCOME_LABELS.get(outcome, outcome),
        "specification": "model_c",
        "n_observations": n_obs,
        "n_districts": sub["district_str"].nunique(),
        "n_events": sub["event_str"].nunique(),
        "n_dates": n_dates,
        "n_date_clusters": n_dates,
        "n_clusters": len(set(cluster_ids)),
        "r_squared": round(float(model.rsquared), 6),
        "r_squared_adj": round(float(model.rsquared_adj), 6),
        "standard_error_method": se_method_used,
        "coefficients": coefficients,
        "collinear_dropped": collinear_cols,
        "warning": warning_msg,
        "status": "estimated",
    }


# ---------------------------------------------------------------------------
# Run all regressions for a single dataset
# ---------------------------------------------------------------------------
def process_dataset(
    df: pd.DataFrame,
    outcomes: List[str],
    dataset_name: str,
    weather_df: pd.DataFrame,
) -> Tuple[List[dict], List[dict]]:
    """Screen and estimate all outcomes for one dataset.
    
    Returns (feasibility_results, regression_results).
    """
    # Merge weather controls
    df = df.merge(weather_df, on="date", how="left")
    
    # Build district_id string early for convenience
    df["supervisor_district"] = df["supervisor_district"].astype(int)
    
    feasibility_results = []
    regression_results = []
    
    for outcome in outcomes:
        if outcome not in df.columns:
            feasibility_results.append({
                "dataset": dataset_name, "outcome": outcome,
                "status": "not_in_data",
            })
            continue
        
        # Screen
        screen = screen_outcome(df, outcome)
        screen["dataset"] = dataset_name
        feasibility_results.append(screen)
        
        if screen["status"] != "estimated":
            regression_results.append({
                "outcome": outcome,
                "outcome_label": OUTCOME_LABELS.get(outcome, outcome),
                "dataset": dataset_name,
                "specification": "model_c",
                "status": screen["status"],
                "n_observations": screen.get("n_obs", 0),
                "n_dates": screen.get("n_dates", 0),
                "standard_error_method": "not_applicable",
                "warning": None,
                "coefficients": [],
            })
            print(f"  [{dataset_name}] {outcome}: SKIPPED ({screen['status']})")
            continue
        
        # Run Model C
        result = run_model_c_regression(df, outcome, WEATHER_VARS)
        result["dataset"] = dataset_name
        regression_results.append(result)
        
        if "error" in result:
            print(f"  [{dataset_name}] {outcome}: ERROR - {result['error']}")
        else:
            sig_n = sum(1 for c in result.get("coefficients", []) if c.get("significant_05"))
            n_coefs = len(result.get("coefficients", []))
            print(f"  [{dataset_name}] {outcome}: n={result['n_observations']}, "
                  f"R2_adj={result['r_squared_adj']:.4f}, sig={sig_n}/{n_coefs}, "
                  f"SE={result['standard_error_method']}")
            if result.get("warning"):
                print(f"    WARNING: {result['warning']}")
    
    return feasibility_results, regression_results


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------
def generate_additional_coefficient_plot(
    results: List[dict],
    dataset_name: str,
    filename: str,
):
    """Generate dot-and-whisker plot for a single dataset."""
    estimated = [r for r in results if r.get("status") == "estimated" and "error" not in r]
    if not estimated:
        print(f"  [Plot] No estimated results for {dataset_name}, skipping")
        return
    
    colors = {
        "is_moderate_smoke": "#2196F3",
        "is_severe_smoke":   "#FF9800",
        "is_extreme_smoke":  "#F44336",
    }
    
    # Sort outcomes consistently
    all_outcome_labels = []
    outcome_order = []
    for r in estimated:
        lbl = r.get("outcome_label", r["outcome"])
        if lbl not in outcome_order:
            outcome_order.append(lbl)
        all_outcome_labels.append(lbl)
    
    n_exposures = len(EXPOSURE_VARS)
    fig_height = max(5, len(outcome_order) * 1.2)
    fig, axes = plt.subplots(n_exposures, 1, figsize=(10, fig_height), sharex=False)
    if n_exposures == 1:
        axes = [axes]
    
    for ax_idx, exp_var in enumerate(EXPOSURE_VARS):
        ax = axes[ax_idx]
        labels, coefs, ses, sig = [], [], [], []
        
        for r in estimated:
            for c in r.get("coefficients", []):
                if c["variable"] == exp_var:
                    labels.append(r.get("outcome_label", r["outcome"]))
                    coefs.append(c["coefficient"])
                    ses.append(c["std_error"])
                    sig.append(c["significant_05"])
        
        if not labels:
            ax.text(0.5, 0.5, "No estimates", transform=ax.transAxes,
                    ha="center", va="center")
            ax.set_title(EXPOSURE_LABELS.get(exp_var, exp_var))
            continue
        
        y_pos = range(len(labels))
        point_colors = [colors.get(exp_var, "#333") if s else "#aaa" for s in sig]
        for i in range(len(coefs)):
            ax.errorbar(coefs[i], y_pos[i], xerr=1.96 * ses[i], fmt="o",
                        color=point_colors[i], capsize=3, markersize=5,
                        ecolor="gray", elinewidth=0.8)
        ax.axvline(0, color="black", linewidth=0.7, linestyle="--", alpha=0.6)
        ax.set_yticks(list(y_pos))
        ax.set_yticklabels(labels, fontsize=7)
        ax.set_title(EXPOSURE_LABELS.get(exp_var, exp_var), fontsize=9)
        ax.grid(True, linestyle=":", alpha=0.3)
    
    title = f"Additional Event Regressions: {dataset_name}\n(Model C: Three-Bin Exposure + Weather Controls, Date-Clustered SEs)"
    plt.suptitle(title, fontsize=11, weight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(PLOTS_DIR / filename, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  [Plot] Saved {filename}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 70)
    print("Additional Event Regressions (Model C with Weather Controls)")
    print("=" * 70)
    
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    
    # -------------------------------------------------------------------
    # 1. Load Weather Data
    # -------------------------------------------------------------------
    print("\n--- Loading SFO Airport NOAA Weather ---")
    weather_df = load_weather_cache()
    if weather_df is None:
        print("ERROR: No NOAA weather data found. Cannot proceed with Model C.")
        return 1
    print(f"  Loaded {len(weather_df)} weather dates")
    print(f"  Columns: {list(weather_df.columns)}")
    
    # -------------------------------------------------------------------
    # 2. Load and prepare each panel
    # -------------------------------------------------------------------
    
    # --- PD Incidents ---
    print("\n--- PD Incidents Panel ---")
    inc_raw = pd.read_csv(INCIDENTS_PATH, low_memory=False)
    inc_raw["date"] = pd.to_datetime(inc_raw["date"])
    # Drop non-event window dates (where event_label is null)
    inc_raw = inc_raw.dropna(subset=["event_label"])
    # Drop 2017 events
    inc = inc_raw[~inc_raw["event_label"].isin(DROP_EVENTS_INCIDENTS_STOPS)].copy()
    print(f"  Raw: {len(inc_raw)} -> Filtered (no 2017): {len(inc)} rows")
    print(f"  Events: {sorted(inc['event_label'].dropna().unique())}")
    
    # --- RIPA Stops ---
    print("\n--- RIPA Stops Panel ---")
    stp_raw = pd.read_csv(STOPS_PATH, low_memory=False)
    stp_raw["date"] = pd.to_datetime(stp_raw["date"])
    # Drop non-event window dates (where event_label is null)
    stp_raw = stp_raw.dropna(subset=["event_label"])
    stp = stp_raw[~stp_raw["event_label"].isin(DROP_EVENTS_INCIDENTS_STOPS)].copy()
    print(f"  Raw: {len(stp_raw)} -> Filtered (no 2017): {len(stp)} rows")
    print(f"  Events: {sorted(stp['event_label'].dropna().unique())}")
    
    # --- Use of Force ---
    print("\n--- Use of Force Panel ---")
    uof_raw = pd.read_csv(UOF_PATH, low_memory=False)
    uof_raw["date"] = pd.to_datetime(uof_raw["date"])
    # Drop non-event window dates (where event_label is null) and copy
    uof = uof_raw.dropna(subset=["event_label"]).copy()  # keep all 6 events
    print(f"  Raw: {len(uof_raw)} -> Filtered: {len(uof)} rows")
    print(f"  Events: {sorted(uof['event_label'].dropna().unique())}")
    
    # -------------------------------------------------------------------
    # 3. Check weather coverage for each dataset
    # -------------------------------------------------------------------
    print("\n--- Weather Coverage Checks ---")
    for name, df in [("Incidents", inc), ("Stops", stp), ("UOF", uof)]:
        cov = check_weather_coverage(df["date"], weather_df)
        print(f"  {name}: {cov['covered_dates']}/{cov['panel_n_dates']} dates covered "
              f"({cov['coverage_pct']}%), missing={cov['missing_dates']}, "
              f"sufficient={cov['sufficient']}")
    
    # -------------------------------------------------------------------
    # 4. Process each dataset
    # -------------------------------------------------------------------
    all_feasibility = []
    all_regression_results = []
    
    # --- Incidents ---
    print("\n" + "=" * 70)
    print("PD Incidents: Screening & Estimation")
    print("=" * 70)
    inc_feasibility, inc_results = process_dataset(inc, INCIDENTS_OUTCOMES, "incidents", weather_df)
    all_feasibility.extend(inc_feasibility)
    all_regression_results.extend(inc_results)
    
    # --- Stops ---
    print("\n" + "=" * 70)
    print("RIPA Stops: Screening & Estimation")
    print("=" * 70)
    stp_feasibility, stp_results = process_dataset(stp, STOPS_OUTCOMES, "stops", weather_df)
    all_feasibility.extend(stp_feasibility)
    all_regression_results.extend(stp_results)
    
    # --- UOF ---
    print("\n" + "=" * 70)
    print("Use of Force: Screening & Estimation")
    print("=" * 70)
    uof_feasibility, uof_results = process_dataset(uof, UOF_OUTCOMES, "uof", weather_df)
    all_feasibility.extend(uof_feasibility)
    all_regression_results.extend(uof_results)
    
    # -------------------------------------------------------------------
    # 5. Save Outputs
    # -------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("Saving Outputs")
    print("=" * 70)
    
    # 5a. Coefficients table
    coef_rows = []
    for r in all_regression_results:
        for c in r.get("coefficients", []):
            coef_rows.append({
                "outcome": r["outcome"],
                "specification": r.get("specification", "model_c"),
                "variable": c["variable"],
                "coefficient": c["coefficient"],
                "std_error": c["std_error"],
                "t_statistic": c["t_statistic"],
                "p_value": c["p_value"],
                "ci_95_lower": c["ci_95_lower"],
                "ci_95_upper": c["ci_95_upper"],
                "significant_05": c["significant_05"],
                "n_observations": r.get("n_observations", 0),
                "r_squared_adj": r.get("r_squared_adj", None),
            })
    coef_df = pd.DataFrame(coef_rows)
    coef_path = OUTPUTS_DIR / "additional_regression_coefficients.csv"
    coef_df.to_csv(coef_path, index=False)
    print(f"  additional_regression_coefficients.csv: {len(coef_df)} estimates "
          f"({len(coef_df['outcome'].unique())} outcomes)")
    
    # 5b. Model summary / feasibility table
    summary_rows = []
    for r in all_regression_results:
        status = r.get("status", "error")
        n_nonzero = -1
        share_nonzero = -1.0
        # Look up feasibility
        for fs in all_feasibility:
            if fs["outcome"] == r["outcome"] and fs["dataset"] == r.get("dataset", ""):
                n_nonzero = fs.get("n_nonzero", -1)
                share_nonzero = fs.get("share_nonzero", -1.0)
                break
        summary_rows.append({
            "dataset": r.get("dataset", ""),
            "outcome": r["outcome"],
            "n_obs": r.get("n_observations", 0),
            "n_nonzero": n_nonzero,
            "share_nonzero": share_nonzero,
            "status": status,
            "r_squared_adj": r.get("r_squared_adj", None),
            "standard_error_method": r.get("standard_error_method", "not_applicable"),
            "warning": r.get("warning", ""),
        })
    summary_df = pd.DataFrame(summary_rows)
    summary_path = OUTPUTS_DIR / "additional_regression_model_summary.csv"
    summary_df.to_csv(summary_path, index=False)
    print(f"  additional_regression_model_summary.csv: {len(summary_df)} outcomes")
    
    # 5c. Metadata JSON
    metadata = {
        "run_timestamp_utc": now_utc_iso(),
        "specification": "model_c_three_bin_event_district_dow_my_fe_date_clustered_se_with_sfo_weather",
        "exposure_vars": EXPOSURE_VARS,
        "exposure_labels": EXPOSURE_LABELS,
        "reference_category": "Clean/Moderate (AQI <= 100)",
        "weather_controls": WEATHER_VARS,
        "weather_source": str(NOAA_WEATHER_DIR.relative_to(PROJECT_ROOT).as_posix()),
        "fixed_effects": ["event_by_supervisor_district", "day_of_week", "month_year"],
        "standard_errors": "date_clustered (fallback OLS if clustering fails)",
        "datasets": {
            "incidents": {
                "source": str(INCIDENTS_PATH.relative_to(PROJECT_ROOT).as_posix()),
                "source_hash": sha256_and_size(INCIDENTS_PATH).get("sha256", ""),
                "filtered_events_dropped": DROP_EVENTS_INCIDENTS_STOPS,
                "date_coverage": "2018-2021",
            },
            "stops": {
                "source": str(STOPS_PATH.relative_to(PROJECT_ROOT).as_posix()),
                "source_hash": sha256_and_size(STOPS_PATH).get("sha256", ""),
                "filtered_events_dropped": DROP_EVENTS_INCIDENTS_STOPS,
                "date_coverage": "2018-2021",
            },
            "uof": {
                "source": str(UOF_PATH.relative_to(PROJECT_ROOT).as_posix()),
                "source_hash": sha256_and_size(UOF_PATH).get("sha256", ""),
                "filtered_events_dropped": [],
                "date_coverage": "2017-2021",
            },
        },
        "weather_coverage": {
            "incidents": check_weather_coverage(inc["date"], weather_df),
            "stops": check_weather_coverage(stp["date"], weather_df),
            "uof": check_weather_coverage(uof["date"], weather_df),
        },
        "n_outcomes_total": len(all_regression_results),
        "n_outcomes_estimated": sum(1 for r in all_regression_results if r.get("status") == "estimated"),
        "n_outcomes_skipped": sum(1 for r in all_regression_results if r.get("status") != "estimated"),
        "privacy_note": "No raw CAD notes, RIPA notes, or UOF notes in outputs.",
        "language_note": "All outcomes are reported counts. Coefficients describe descriptive patterns, not causal effects.",
        "caveats": [
            "PD Incidents and RIPA Stops cover 2018-2021 (4 events); UOF covers 2017-2021 (6 events).",
            "COVID-era confounders affect 2020-2021 events.",
            "County-level AQI coarseness limits supervisor-district exposure inference.",
            "If date clustering fails, standard_error_method is recorded as OLS with a warning.",
            "Reporting behavior and help-seeking thresholds may vary with smoke conditions.",
        ],
    }
    meta_path = OUTPUTS_DIR / "additional_regression_metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2, default=str)
    print(f"  additional_regression_metadata.json saved")
    
    # -------------------------------------------------------------------
    # 6. Generate Plots
    # -------------------------------------------------------------------
    print("\n--- Generating Dot-and-Whisker Plots ---")
    
    inc_reg = [r for r in all_regression_results if r.get("dataset") == "incidents"]
    generate_additional_coefficient_plot(
        inc_reg, "PD Incidents",
        "additional_regression_incidents.png",
    )
    
    stp_reg = [r for r in all_regression_results if r.get("dataset") == "stops"]
    generate_additional_coefficient_plot(
        stp_reg, "RIPA Stops",
        "additional_regression_stops.png",
    )
    
    uof_reg = [r for r in all_regression_results if r.get("dataset") == "uof"]
    generate_additional_coefficient_plot(
        uof_reg, "Police Use of Force",
        "additional_regression_uof.png",
    )
    
    # -------------------------------------------------------------------
    # 7. Compile Markdown Report
    # -------------------------------------------------------------------
    print("\n--- Compiling Report ---")
    compile_report(all_regression_results, all_feasibility, inc, stp, uof, metadata)
    
    # -------------------------------------------------------------------
    # 8. Summary
    # -------------------------------------------------------------------
    n_estimated = sum(1 for r in all_regression_results if r.get("status") == "estimated")
    n_skipped = len(all_regression_results) - n_estimated
    n_errors = sum(1 for r in all_regression_results if r.get("status") == "error")
    
    print("\n" + "=" * 70)
    print("Additional Event Regressions Complete!")
    print(f"  Outcomes estimated: {n_estimated}")
    print(f"  Outcomes skipped (sparse/zero/collinear): {n_skipped}")
    print(f"  Errors: {n_errors}")
    print(f"  Outputs: {OUTPUTS_DIR}")
    print(f"  Plots:   {PLOTS_DIR}")
    print("=" * 70)
    
    return 0


# ---------------------------------------------------------------------------
# Report Compilation
# ---------------------------------------------------------------------------
def compile_report(
    all_results: List[dict],
    all_feasibility: List[dict],
    inc: pd.DataFrame,
    stp: pd.DataFrame,
    uof: pd.DataFrame,
    metadata: dict,
):
    """Generate markdown report with results summary."""
    
    report_path = EXPERIMENT_DIR / "additional_regression_report.md"
    
    lines = []
    def w(s=""):
        lines.append(s)
    
    w("# Additional Event Regressions: PD Incidents, RIPA Stops, and Police Use of Force")
    w()
    w(f"*Generated: {now_utc_iso()}*")
    w()
    
    # Executive Summary
    w("## Executive Summary")
    w()
    n_estimated = sum(1 for r in all_results if r.get("status") == "estimated")
    n_skipped = sum(1 for r in all_results if r.get("status") != "estimated")
    w(f"This analysis estimates daily supervisor-district panel fixed-effects regressions "
      f"(Model C) for three complementary datasets: PD Incident Reports, RIPA Stop Data, "
      f"and Police Use of Force Data. Of {len(all_results)} outcomes screened, "
      f"{n_estimated} passed feasibility checks and were estimated, while "
      f"{n_skipped} were skipped due to sparsity or other screening flags.")
    w()
    
    # Model Specification
    w("## Model Specification")
    w()
    w("**Model C** estimates the relationship between wildfire smoke exposure and "
      "public safety outcomes using a pooled events panel design:")
    w()
    w("$$")
    w("Y_{e,i,t} = \\beta_1 \\cdot \\text{is\\_moderate\\_smoke} + "
      "\\beta_2 \\cdot \\text{is\\_severe\\_smoke} + "
      "\\beta_3 \\cdot \\text{is\\_extreme\\_smoke} + "
      "\\gamma \\cdot W_t + "
      "\\alpha_{e,i} + \\lambda_{dow} + \\theta_{my} + \\epsilon")
    w("$$")
    w()
    w("Where:")
    w()
    w("- **Exposure Variables**:")
    w("  - `is_moderate_smoke`: $101 \\le \\text{AQI} \\le 150$")
    w("  - `is_severe_smoke`: $151 \\le \\text{AQI} \\le 200$")
    w("  - `is_extreme_smoke`: $\\text{AQI} > 200$")
    w("  - Reference category: Clean/Moderate ($\\text{AQI} \\le 100$)")
    w()
    w("- **Fixed Effects**:")
    w("  - Event-by-supervisor-district FE ($\\alpha_{e,i}$)")
    w("  - Day-of-week FE ($\\lambda_{dow}$)")
    w("  - Month-year FE ($\\theta_{my}$)")
    w()
    w("- **Weather Controls** ($W_t$, SFO Airport NOAA station USW00023234):")
    w("  - Maximum temperature (TMAX / 10.0)")
    w("  - Minimum temperature (TMIN / 10.0)")
    w("  - Precipitation (PRCP / 10.0)")
    w("  - Wind speed (AWND / 10.0)")
    w("  - Mean temperature (average of TMAX and TMIN)")
    w()
    w("- **Standard Errors**: Date-clustered (fallback to OLS if clustering fails, "
      "with warning logged)")
    w()
    w("- **Weather Coverage**:")
    for ds_name in ["incidents", "stops", "uof"]:
        cov = metadata["weather_coverage"].get(ds_name, {})
        w(f"  - {ds_name.capitalize()}: {cov.get('covered_dates', 'N/A')}/"
          f"{cov.get('panel_n_dates', 'N/A')} dates, "
          f"missing={cov.get('missing_dates', 'N/A')}")
    w()
    
    # Tabular Regression Results
    w("## Tabular Regression Results")
    w()
    
    for ds_name, ds_label in [("incidents", "PD Incidents"),
                               ("stops", "RIPA Stops"),
                               ("uof", "Police Use of Force")]:
        ds_results = [r for r in all_results if r.get("dataset") == ds_name]
        if not ds_results:
            continue
        w(f"### {ds_label}")
        w()
        w("| Outcome | Moderate Coef | Severe Coef | Extreme Coef | N | Adj R² |")
        w("|---------|--------------|-------------|--------------|---|--------|")
        for r in ds_results:
            lbl = r.get("outcome_label", r["outcome"])
            if r.get("status") != "estimated":
                w(f"| {lbl} | *{r.get('status', 'skipped')}* | | | {r.get('n_observations', 0)} | |")
                continue
            coefs = {c["variable"]: c for c in r.get("coefficients", [])}
            mod = coefs.get("is_moderate_smoke", {})
            sev = coefs.get("is_severe_smoke", {})
            ext = coefs.get("is_extreme_smoke", {})
            
            def fmt_coef(c):
                if not c:
                    return "-"
                sig = "*" if c.get("significant_05") else ""
                return f"{c['coefficient']:.4f}{sig} (SE={c['std_error']:.4f})"
            
            w(f"| {lbl} | {fmt_coef(mod)} | {fmt_coef(sev)} | {fmt_coef(ext)} | "
              f"{r.get('n_observations', 0)} | {r.get('r_squared_adj', 0):.4f} |")
        w()
        w("*\\* = significant at p < 0.05*")
        w()
    
    # Full detailed coefficient table
    w("### Complete Coefficient Estimates")
    w()
    w("See `outputs/additional_regression_coefficients.csv` for complete results.")
    w()
    
    # Feasibility and Sparsity Assessment
    w("## Feasibility and Sparsity Assessment")
    w()
    w("Each outcome was screened before estimation. Screening criteria:")
    w()
    w("1. **All-zero check**: Outcomes with zero non-zero values are flagged "
      "`not_estimated_all_zero`.")
    w("2. **Sparsity check**: Outcomes with fewer than 10 non-zero values are flagged "
      "`not_estimated_sparse_outcome`.")
    w("3. **Exposure support check**: Each exposure bin must have at least one "
      "observation in the filtered dataset.")
    w("4. **Within-cell variance check**: The outcome must have variation within "
      "event-by-supervisor-district cells.")
    w()
    
    for ds_name, ds_label in [("incidents", "PD Incidents"),
                               ("stops", "RIPA Stops"),
                               ("uof", "Police Use of Force")]:
        ds_feas = [f for f in all_feasibility if f["dataset"] == ds_name]
        if not ds_feas:
            continue
        w(f"### {ds_label}")
        w()
        w("| Outcome | Status | N Obs | N Nonzero | Share Nonzero |")
        w("|---------|--------|-------|-----------|---------------|")
        for f in ds_feas:
            lbl = OUTCOME_LABELS.get(f["outcome"], f["outcome"])
            status = f["status"]
            n_obs = f.get("n_obs", 0)
            n_nz = f.get("n_nonzero", 0)
            s_nz = f.get("share_nonzero", 0)
            status_display = status
            if status == "estimated":
                status_display = "**Estimated**"
            elif "sparse" in status:
                status_display = f"*{status}*"
            elif "zero" in status:
                status_display = f"*{status}*"
            w(f"| {lbl} | {status_display} | {n_obs} | {n_nz} | {s_nz:.4f} |")
        w()
    
    w("### Detailed Feasibility Metadata")
    w()
    w("See `outputs/additional_regression_model_summary.csv` for the complete "
      "per-outcome screening and model summary.")
    w()
    
    # Scope Warnings
    w("## Scope Warnings")
    w()
    w("- **PD Incidents and RIPA Stops**: Data covers 2018-2021 (4 wildfire smoke events). "
      "2017 events (`September 2017 Local Fires`, `October 2017 North Bay Fires`) were "
      "excluded because PD incident and RIPA stop data are not available before 2018.")
    w()
    w("- **Police Use of Force**: Data covers 2017-2021 (all 6 wildfire smoke events). "
      "The UOF panel includes the two 2017 events excluded from the incidents and "
      "stops panels.")
    w()
    w("- **Dataset size differences**: The UOF panel (n={:,}) is larger than ".format(len(uof)) +
      f"the incidents (n={len(inc):,}) and stops (n={len(stp):,}) panels due to the "
      "inclusion of 2017 events.")
    w()
    w("- **Missing weather values**: Observations with missing SFO NOAA weather values "
      "are dropped from OLS estimation, which may reduce sample sizes compared to "
      "the full panel.")
    w()
    w("- **Date clustering fallback**: If date-clustered standard errors fail "
      "numerically, the regression falls back to classical OLS standard errors "
      "and logs the event in the `standard_error_method` and `warning` fields.")
    w()
    
    # Discussion
    w("## Discussion")
    w()
    w("This analysis uses a fixed-effects panel design to examine descriptive patterns "
      "between wildfire smoke exposure and reported public safety outcomes. The event "
      "study framework compares supervisor-district-day cells within each wildfire "
      "smoke event window, controlling for temporal effects (day-of-week, month-year) "
      "and local weather conditions.")
    w()
    w("### Key Findings")
    w()
    for ds_name, ds_label in [("incidents", "PD Incidents"),
                               ("stops", "RIPA Stops"),
                               ("uof", "Police Use of Force")]:
        ds_results = [r for r in all_results if r.get("dataset") == ds_name
                      and r.get("status") == "estimated"]
        w(f"**{ds_label}** ({len(ds_results)} outcomes estimated):")
        w()
        significant_found = False
        for r in ds_results:
            sig_coefs = [c for c in r.get("coefficients", []) if c.get("significant_05")]
            if sig_coefs:
                significant_found = True
                lbl = r.get("outcome_label", r["outcome"])
                w(f"- **{lbl}**: ")
                for sc in sig_coefs:
                    direction = "increase" if sc["coefficient"] > 0 else "decrease"
                    w(f"  - {sc['variable_label']}: "
                      f"coefficient = {sc['coefficient']:.4f} "
                      f"(SE = {sc['std_error']:.4f}, p = {sc['p_value']:.4f}), "
                      f"consistent with a {direction} in reported calls")
        if not significant_found:
            w("- No statistically significant associations detected at the p < 0.05 level.")
        w()
    
    w("### Limitations and Confounders")
    w()
    w("- **COVID-19 period confounders**: The 2020 and 2021 events coincide with "
      "the COVID-19 pandemic, which substantially altered mobility patterns, "
      "help-seeking behavior, and public safety resource allocation.")
    w()
    w("- **County-level AQI coarseness**: AQI measurements are at the county level "
      "(San Francisco County), which may not capture fine-grained variation in "
      "smoke exposure across supervisor districts within the city.")
    w()
    w("- **Reporting behavior**: Observed changes in reported call counts may reflect "
      "changes in reporting or help-seeking behavior under smoke conditions rather "
      "than changes in underlying incident rates.")
    w()
    w("- **Small number of events**: With only 4-6 smoke events, the analysis has "
      "limited statistical power. Results should be interpreted as descriptive "
      "patterns rather than precisely estimated effects.")
    w()
    w("- **Redaction and suppression**: Sensitive calls (including some domestic "
      "violence categories) may be redacted or suppressed in public data releases, "
      "potentially affecting DV-related outcome counts.")
    w()
    w("- **Weather measurement**: SFO Airport weather may not perfectly represent "
      "conditions across all San Francisco supervisor districts.")
    w()
    w("- **Holiday effects**: Major holidays (e.g., Labor Day) may coincide with "
      "smoke events and affect reporting patterns.")
    w()
    w("### Language Note")
    w()
    w("This report uses descriptive, non-causal language throughout. All outcomes are "
      "reported counts from administrative data systems. Observed associations between "
      "smoke exposure and outcome measures should be interpreted as descriptive "
      "patterns that may be consistent with, or not consistent with, hypothesized "
      "relationships, rather than as causal effect estimates.")
    w()
    
    # Write report
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  Report saved: {report_path}")


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    sys.exit(main())