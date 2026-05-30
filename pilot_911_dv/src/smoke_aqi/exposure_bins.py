"""
exposure_bins.py — Define AQI thresholds and assign exposure categories.

Provides functions to:
- Map daily median AQI values to EPA-breakpoint bin labels
- Collapse multi-monitor AQI data to daily summaries
- Build exposure-bin columns (smoke_day, moderate_plus_day, etc.)
- Assign event-window labels to dates

All functions accept parameterised breakpoints so they can be reused
for other cities or AQI standards.
"""

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from .source_registry import (
    AQI_GOOD, AQI_MODERATE, AQI_USG, AQI_UNHEALTHY,
    EVENT_WINDOWS,
)

logger = logging.getLogger("smoke_aqi.exposure_bins")

# ---------------------------------------------------------------------------
# Public API — bin assignment
# ---------------------------------------------------------------------------

def assign_aqi_bin(
    aqi: float,
    good: float = AQI_GOOD,
    moderate: float = AQI_MODERATE,
    usg: float = AQI_USG,
    unhealthy: float = AQI_UNHEALTHY,
) -> str:
    """
    Map a single daily-median AQI value to an EPA-breakpoint bin label.

    Parameters
    ----------
    aqi : float
        Daily median AQI value.
    good / moderate / usg / unhealthy : float
        Breakpoint thresholds.

    Returns
    -------
    str
        One of ``"good"``, ``"moderate"``, ``"usg"``, ``"unhealthy"``,
        or ``"missing"``.
    """
    if pd.isna(aqi):
        return "missing"
    aqi = float(aqi)
    if aqi <= good:
        return "good"
    if aqi <= moderate:
        return "moderate"
    if aqi <= usg:
        return "usg"
    return "unhealthy"


def assign_exposure_bins_dict(
    aqi: float,
    good: float = AQI_GOOD,
    moderate: float = AQI_MODERATE,
    usg: float = AQI_USG,
    unhealthy: float = AQI_UNHEALTHY,
) -> Dict[str, int]:
    """
    Return a dict mapping bin names → 0/1 for a single daily-median AQI value.

    Bin definitions:
        is_clean_or_good      AQI ≤ 50
        is_moderate_smoke     50 < AQI ≤ 100  (suppressed for now)
        is_severe_smoke       100 < AQI ≤ 150
        is_extreme_smoke      AQI > 150

    For missing AQI, all bins are 0.
    """
    bins = {
        "is_clean_or_good": 0,
        "is_moderate_smoke": 0,
        "is_severe_smoke": 0,
        "is_extreme_smoke": 0,
    }
    if pd.isna(aqi):
        return bins
    aqi = float(aqi)
    if aqi <= good:
        bins["is_clean_or_good"] = 1
    elif aqi <= moderate:
        bins["is_moderate_smoke"] = 1
    elif aqi <= usg:
        bins["is_severe_smoke"] = 1
    else:
        bins["is_extreme_smoke"] = 1
    return bins


# ---------------------------------------------------------------------------
# Public API — daily exposure building
# ---------------------------------------------------------------------------

def build_daily_exposure(
    aqi_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Collapse AQI data to one row per day (median/mean across monitors).

    The input ``aqi_df`` must have columns ``date``, ``aqi_value``, and
    optionally ``number_of_sites_reporting``.

    Returns a DataFrame with columns:
        date, aqi (median), aqi_mean, aqi_min, aqi_max, n_sites_reporting,
        aqi_bin, smoke_day, moderate_plus_day, and per-bin indicator columns.
    """
    daily = (
        aqi_df.groupby("date", as_index=False)
        .agg(
            aqi=("aqi_value", "median"),
            aqi_mean=("aqi_value", "mean"),
            aqi_min=("aqi_value", "min"),
            aqi_max=("aqi_value", "max"),
            n_sites_reporting=("number_of_sites_reporting", "max")
            if "number_of_sites_reporting" in aqi_df.columns
            else ("date", "count"),
        )
    )
    # Add exposure-bin columns
    bin_rows = daily["aqi"].apply(assign_exposure_bins_dict).apply(pd.Series)
    daily = pd.concat([daily, bin_rows], axis=1)
    daily["aqi_bin"] = daily["aqi"].apply(assign_aqi_bin)
    daily["smoke_day"] = (daily["aqi"] > AQI_USG).astype(int)
    daily["moderate_plus_day"] = (daily["aqi"] > AQI_MODERATE).astype(int)
    return daily


# ---------------------------------------------------------------------------
# Public API — event-window labelling
# ---------------------------------------------------------------------------

def assign_event_window(
    date_val,
    windows: Optional[Dict[str, Tuple[str, str]]] = None,
) -> str:
    """
    Return the event-window label for a given date.

    If ``date_val`` falls within a defined window, returns the window name.
    Otherwise returns ``"outside_event_windows"``.

    Parameters
    ----------
    date_val : str or date
        The date to check.
    windows : dict, optional
        Mapping of window name → (start, end).  Defaults to ``EVENT_WINDOWS``.

    Returns
    -------
    str
        Window label or ``"outside_event_windows"``.
    """
    if windows is None:
        windows = EVENT_WINDOWS
    date_str = str(date_val)
    for label, (start, end) in windows.items():
        if label == "Full_period_control_days":
            continue
        if start <= date_str <= end:
            return label
    return "outside_event_windows"