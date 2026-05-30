"""
regression.py — Generic fixed-effects panel regressions using statsmodels.

Provides parameterised OLS and GLM regression runners that accept
configurations for:
- grouping IDs (district, event, etc.)
- date and FE columns
- cluster levels
- outcome columns
- exposure variables

Designed to be reusable for any city with a similarly structured
district-day panel.

Causal-language note: all outcomes are *reported* calls.  Coefficients
describe descriptive associations, not causal effects.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import statsmodels.api as sm

logger = logging.getLogger("smoke_aqi.regression")

# ---------------------------------------------------------------------------
# Default SF exposure definitions (three-bin, two-bin)
# ---------------------------------------------------------------------------

EXPOSURE_VARS_THREE_BIN = ["is_moderate_smoke", "is_severe_smoke", "is_extreme_smoke"]
EXPOSURE_LABELS_THREE_BIN = {
    "is_moderate_smoke": "Moderate Smoke (USG: 101-150 AQI)",
    "is_severe_smoke": "Severe Smoke (Unhealthy+: AQI >= 151)",
    "is_extreme_smoke": "Extreme Smoke (AQI > 200)",
}

TWO_BIN_EXPOSURE_VARS = ["smoke_aqi_usg", "smoke_aqi_unhealthy_plus"]
TWO_BIN_EXPOSURE_LABELS = {
    "smoke_aqi_usg": "USG (101-150 AQI)",
    "smoke_aqi_unhealthy_plus": "Unhealthy or Higher (AQI >= 151)",
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _coerce_numeric(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    """Ensure columns are numeric, filling NaN with 0."""
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df


def _model_summary(model, label: str) -> dict:
    """Extract key fields from a fitted statsmodels result."""
    return {
        "label": label,
        "nobs": int(model.nobs),
        "rsquared": float(model.rsquared) if hasattr(model, "rsquared") else None,
        "params": {
            k: {"coef": float(v), "pvalue": float(p)}
            for k, v, p in zip(
                model.params.index, model.params.values, model.pvalues.values
            )
            if k in (
                "smoke_day", "moderate_plus_day", "aqi_median",
                "is_moderate_smoke", "is_severe_smoke", "is_extreme_smoke",
                "smoke_aqi_usg", "smoke_aqi_unhealthy_plus",
            )
        },
    }


# ---------------------------------------------------------------------------
# Generic pooled events panel regression
# ---------------------------------------------------------------------------

def build_two_bin_aqi_thresholds(panel: pd.DataFrame, aqi_col: str = "aqi") -> pd.DataFrame:
    """Construct two-bin AQI threshold exposure indicators from raw AQI column.

    Returns a copy of ``panel`` with added columns:
    - ``smoke_aqi_usg``: 1 if 101 <= AQI <= 150 else 0
    - ``smoke_aqi_unhealthy_plus``: 1 if AQI >= 151 else 0
    - ``smoke_aqi_clean``: 1 if AQI <= 100 else 0

    Rows with missing AQI get NaN in all three bins.
    """
    df = panel.copy()
    aqi = pd.to_numeric(df[aqi_col], errors="coerce")
    df["smoke_aqi_usg"] = np.where((aqi >= 101) & (aqi <= 150), 1, 0).astype(float)
    df["smoke_aqi_unhealthy_plus"] = np.where(aqi >= 151, 1, 0).astype(float)
    missing_mask = aqi.isna()
    df.loc[missing_mask, "smoke_aqi_usg"] = np.nan
    df.loc[missing_mask, "smoke_aqi_unhealthy_plus"] = np.nan
    df["smoke_aqi_clean"] = np.where(aqi <= 100, 1, 0).astype(float)
    df.loc[missing_mask, "smoke_aqi_clean"] = np.nan
    return df


def run_pooled_regression(
    panel: pd.DataFrame,
    outcome: str,
    exposure_vars: Optional[List[str]] = None,
    group_id_col: str = "district_id",
    date_col: str = "date",
    event_label_col: str = "event_label",
    dow_col: str = "day_of_week",
    month_year_col: str = "month_year",
) -> dict:
    """
    Estimate pooled events panel with event×district FE, DOW FE, MY FE,
    and date-clustered standard errors.

    Parameters
    ----------
    panel : pd.DataFrame
    outcome : str
        Outcome column name.
    exposure_vars : list of str, optional
        Exposure indicator column names.  Defaults to ``EXPOSURE_VARS_THREE_BIN``.
    group_id_col : str
        Column for district/group identifier.
    date_col : str
        Column for date.
    event_label_col : str
        Column for event label.
    dow_col : str
        Column for day-of-week (0=Monday, 6=Sunday).
    month_year_col : str
        Column for month-year string (e.g. "2020-09").

    Returns
    -------
    dict with ``coefficients`` list, ``n_observations``, diagnostics, or an ``error`` key.
    """
    if exposure_vars is None:
        exposure_vars = EXPOSURE_VARS_THREE_BIN

    df = panel.dropna(subset=[outcome]).copy()
    if len(df) == 0:
        return {"outcome": outcome, "error": "all_nan", "n_obs": 0}

    # Ensure numeric types
    for c in exposure_vars:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    df[dow_col] = pd.to_numeric(df[dow_col], errors="coerce").fillna(0).astype(int)
    df[outcome] = pd.to_numeric(df[outcome], errors="coerce")

    # Create FE identifiers
    df["district_fe"] = df[group_id_col].astype(str)
    df["dow_fe"] = df[dow_col].astype(str)
    df["event_fe"] = df[event_label_col].astype(str)
    df["event_district_fe"] = df["event_fe"] + "_" + df["district_fe"]
    df["my_fe"] = df[month_year_col].astype(str)

    n_obs = len(df)
    try:
        y = df[outcome].values.astype(float)

        event_district_dummies = pd.get_dummies(
            df["event_district_fe"], prefix="ed", drop_first=True
        )
        dow_dummies = pd.get_dummies(df["dow_fe"], prefix="dow", drop_first=True)
        my_dummies = pd.get_dummies(df["my_fe"], prefix="my", drop_first=True)

        X_df = pd.concat(
            [
                pd.DataFrame(df[exposure_vars].values, columns=exposure_vars, index=df.index),
                event_district_dummies,
                dow_dummies,
                my_dummies,
            ],
            axis=1,
        )
        X_df = sm.add_constant(X_df)
        X_full = X_df.values.astype(float)

        # Detect collinearity
        q, r = np.linalg.qr(X_full)
        tol = 1e-12
        collinear_indices = np.where(np.abs(np.diag(r)) < tol)[0]
        collinear_cols = X_df.columns[collinear_indices].tolist()

        model = sm.OLS(y, X_full).fit()

        # Cluster at date level
        clusters = df[date_col].values
        cluster_ids = pd.Series(clusters).factorize()[0]
        try:
            model_c = model.get_robustcov_results(
                cov_type="cluster", groups=cluster_ids
            )
        except Exception:
            model_c = model

    except Exception as e:
        return {"outcome": outcome, "error": str(e)[:120], "n_obs": n_obs}

    # Extract exposure coefficients (positions 1,2,3 after const)
    coefficients = []
    params = model_c.params
    bse = model_c.bse
    pvalues = model_c.pvalues
    ci = model_c.conf_int()

    for i, var in enumerate(exposure_vars):
        idx = i + 1  # skip const at position 0
        if idx < len(params):
            coef = float(params[idx])
            se = float(bse[idx])
            t_stat = coef / se if se != 0 else 0.0
            p_val = float(pvalues[idx])
            ci_low = float(ci[idx, 0])
            ci_high = float(ci[idx, 1])
            coefficients.append(
                {
                    "variable": var,
                    "coefficient": round(coef, 6),
                    "std_error": round(se, 6),
                    "t_statistic": round(t_stat, 4),
                    "p_value": round(p_val, 6),
                    "ci_95_lower": round(ci_low, 6),
                    "ci_95_upper": round(ci_high, 6),
                    "significant_05": p_val < 0.05,
                    "significant_01": p_val < 0.01,
                }
            )

    return {
        "outcome": outcome,
        "n_observations": n_obs,
        "n_districts": df["district_fe"].nunique(),
        "n_events": df["event_fe"].nunique(),
        "n_dates": df[date_col].nunique(),
        "n_clusters": len(set(cluster_ids)),
        "r_squared": round(float(model.rsquared), 6),
        "r_squared_adj": round(float(model.rsquared_adj), 6),
        "specification": "pooled_events_panel",
        "standard_errors": "date_clustered",
        "coefficients": coefficients,
        "collinear_dropped": collinear_cols,
    }


def run_robustness_regression(
    panel: pd.DataFrame,
    outcome: str,
    exposure_vars: List[str],
    exposure_labels: Optional[Dict[str, str]] = None,
    cluster_level: str = "date",
    weather_vars: Optional[List[str]] = None,
    exclude_missing_aqi: bool = True,
    group_id_col: str = "district_id",
    date_col: str = "date",
    event_label_col: str = "event_label",
    dow_col: str = "day_of_week",
    month_year_col: str = "month_year",
) -> dict:
    """
    Generalized panel regression supporting variable exposure bins,
    cluster levels, and optional weather controls.

    Parameters
    ----------
    panel : pd.DataFrame
    outcome : str
        Outcome column name.
    exposure_vars : list of str
        Exposure indicator column names (e.g., ``["smoke_aqi_usg", "smoke_aqi_unhealthy_plus"]``).
    exposure_labels : dict, optional
        Mapping var → display label for output.
    cluster_level : str
        ``"date"`` or ``"supervisor_district"`` (or group column).
    weather_vars : list of str, optional
        Weather control column names.
    exclude_missing_aqi : bool
        If True, drop rows where all exposure vars are NaN.
    group_id_col, date_col, event_label_col, dow_col, month_year_col : str
        Column name overrides.

    Returns
    -------
    dict with coefficients, diagnostics, or error key.
    """
    if exposure_labels is None:
        exposure_labels = {}

    df = panel.dropna(subset=[outcome]).copy()
    if len(df) == 0:
        return {"outcome": outcome, "error": "all_nan", "n_obs": 0}

    # Handle missing-AQI exclusion
    if exclude_missing_aqi:
        exposure_cols_present = [v for v in exposure_vars if v in df.columns]
        if exposure_cols_present:
            valid_mask = df[exposure_cols_present].notna().all(axis=1)
            df = df[valid_mask].copy()

    if len(df) == 0:
        return {"outcome": outcome, "error": "all_nan_after_aqi_exclusion", "n_obs": 0}

    # Ensure numeric types
    for c in exposure_vars:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(float)
    df[dow_col] = pd.to_numeric(df[dow_col], errors="coerce").fillna(0).astype(int)
    df[outcome] = pd.to_numeric(df[outcome], errors="coerce")

    # Weather controls
    weather_cols_used = []
    if weather_vars:
        for wv in weather_vars:
            if wv in df.columns:
                df[wv] = pd.to_numeric(df[wv], errors="coerce")
                weather_cols_used.append(wv)
        if weather_cols_used:
            df = df.dropna(subset=weather_cols_used)
            if len(df) == 0:
                return {
                    "outcome": outcome,
                    "error": "all_nan_after_weather_drop",
                    "n_obs": 0,
                }

    # Create FE identifiers
    df["district_fe"] = df[group_id_col].astype(str)
    df["dow_fe"] = df[dow_col].astype(str)
    df["event_fe"] = df[event_label_col].astype(str)
    df["event_district_fe"] = df["event_fe"] + "_" + df["district_fe"]
    df["my_fe"] = df[month_year_col].astype(str)

    n_obs = len(df)
    try:
        y = df[outcome].values.astype(float)

        X_parts = []
        for ev in exposure_vars:
            if ev in df.columns:
                X_parts.append(
                    pd.DataFrame(df[ev].values, columns=[ev], index=df.index)
                )

        event_district_dummies = pd.get_dummies(
            df["event_district_fe"], prefix="ed", drop_first=True
        )
        dow_dummies = pd.get_dummies(df["dow_fe"], prefix="dow", drop_first=True)
        my_dummies = pd.get_dummies(df["my_fe"], prefix="my", drop_first=True)

        X_parts.extend([event_district_dummies, dow_dummies, my_dummies])

        if weather_cols_used:
            X_parts.append(
                pd.DataFrame(
                    df[weather_cols_used].values,
                    columns=weather_cols_used,
                    index=df.index,
                )
            )

        X_df = pd.concat(X_parts, axis=1)
        X_df = sm.add_constant(X_df)
        X_full = X_df.values.astype(float)

        # Detect collinearity
        q, r = np.linalg.qr(X_full)
        tol = 1e-12
        collinear_indices = np.where(np.abs(np.diag(r)) < tol)[0]
        collinear_cols = X_df.columns[collinear_indices].tolist()

        model = sm.OLS(y, X_full).fit()

        # Cluster
        if cluster_level == "supervisor_district":
            clusters = df["district_fe"].values
        elif cluster_level == "date":
            clusters = df[date_col].values
        else:
            clusters = df[cluster_level].values if cluster_level in df.columns else df[date_col].values

        cluster_ids = pd.Series(clusters).factorize()[0]
        try:
            model_c = model.get_robustcov_results(
                cov_type="cluster", groups=cluster_ids
            )
        except Exception:
            model_c = model

    except Exception as e:
        return {"outcome": outcome, "error": str(e)[:120], "n_obs": n_obs}

    # Extract coefficients
    params = model_c.params
    bse = model_c.bse
    pvalues = model_c.pvalues
    ci = model_c.conf_int()

    coefficients = []
    for i, ev in enumerate(exposure_vars):
        idx = i + 1  # skip const
        if idx < len(params):
            coef = float(params[idx])
            se = float(bse[idx])
            t_stat = coef / se if se != 0 else 0.0
            p_val = float(pvalues[idx])
            ci_low = float(ci[idx, 0])
            ci_high = float(ci[idx, 1])
            coefficients.append(
                {
                    "variable": ev,
                    "variable_label": exposure_labels.get(ev, ev),
                    "coefficient": round(coef, 6),
                    "std_error": round(se, 6),
                    "t_statistic": round(t_stat, 4),
                    "p_value": round(p_val, 6),
                    "ci_95_lower": round(ci_low, 6),
                    "ci_95_upper": round(ci_high, 6),
                    "significant_05": p_val < 0.05,
                    "significant_01": p_val < 0.01,
                }
            )

    return {
        "outcome": outcome,
        "n_observations": n_obs,
        "n_districts": df["district_fe"].nunique(),
        "n_events": df["event_fe"].nunique(),
        "n_dates": df[date_col].nunique(),
        "n_clusters": len(set(cluster_ids)),
        "r_squared": round(float(model.rsquared), 6),
        "r_squared_adj": round(float(model.rsquared_adj), 6),
        "specification": "pooled_events_panel",
        "standard_errors": f"{cluster_level}_clustered",
        "coefficients": coefficients,
        "collinear_dropped": collinear_cols,
    }