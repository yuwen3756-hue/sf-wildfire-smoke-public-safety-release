"""
panel_building.py — Core aggregation logic to build the district-day panel.

Provides a generic ``build_district_day_panel()`` that merges CAD call counts
with daily AQI exposure data and optional NOAA weather data.  Designed to be
reusable for any city with analogous supervisor-district / police-district
geography.

Causal-language note: all call counts are *reported* calls.  Associations
are descriptive patterns, not identified causal effects.
"""

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple, Any

import numpy as np
import pandas as pd

logger = logging.getLogger("smoke_aqi.panel_building")


def build_district_day_panel(
    cad_df: pd.DataFrame,
    daily_exposure: pd.DataFrame,
    districts: Optional[List[int]] = None,
    weather_df: Optional[pd.DataFrame] = None,
    district_col: str = "supervisor_district",
    date_col: str = "date",
    group_id_col: str = "district_id",
    event_label_col: str = "event_label",
    event_windows_fn=None,
    dv_keywords: Optional[List[str]] = None,
    class_cols: Optional[List[str]] = None,
    delay_metrics: Optional[List[str]] = None,
    high_discretion_types: Optional[set] = None,
) -> pd.DataFrame:
    """
    Build a balanced district × day panel with call counts, AQI exposure bins,
    optional weather data, and event-window indicators.

    Parameters
    ----------
    cad_df : pd.DataFrame
        CAD records with columns ``supervisor_district``, ``date``
        (or ``district_col``/``date_col`` overrides).
    daily_exposure : pd.DataFrame
        Daily AQI exposure, indexed by ``date``.
    districts : list of int, optional
        Districts to include. Defaults to SF 1–11.
    weather_df : pd.DataFrame, optional
        Daily weather data with a ``date`` column.
    district_col : str
        Column name for district identifier in ``cad_df``.
    date_col : str
        Column name for date in ``cad_df``.
    group_id_col : str
        Output column name for the district group ID.
    event_label_col : str
        Output column name for event-window label.
    event_windows_fn : callable, optional
        Function mapping a date → event label string.
    dv_keywords : list of str, optional
        Keywords for Beland-style structured DV keyword matching.
    class_cols : list of str, optional
        Pre-existing classification one-hot columns in ``cad_df`` to sum.
    delay_metrics : list of str, optional
        Timing columns (e.g. ``recd_to_disp_min``) to aggregate as median/winsor.
    high_discretion_types : set of str, optional
        Call classes treated as high-discretion.

    Returns
    -------
    pd.DataFrame
        Panel with columns: district_id, date, total_calls, onview_calls,
        onview_rate, high_discretion_calls, high_discretion_share,
        aqi, aqi_mean, exposure bins, weather columns (if merged),
        event_label, and time FE indicators.
    """
    if districts is None:
        districts = list(range(1, 12))  # SF default

    # ------------------------------------------------------------------
    # Sanitize & prepare CAD
    # ------------------------------------------------------------------
    cad = cad_df.dropna(subset=[district_col]).copy()
    cad[group_id_col] = cad[district_col].astype(int)
    cad = cad[cad[group_id_col].isin(districts)]
    cad[date_col] = pd.to_datetime(cad[date_col])

    # ------------------------------------------------------------------
    # Build classification indicators (if applicable)
    # ------------------------------------------------------------------
    known_classes = class_cols or []
    # Build onview flag
    if "call_final_disposition" in cad.columns:
        cad["onview_call"] = (
            cad["call_final_disposition"]
            .fillna("")
            .str.lower()
            .str.contains("on-view|on view", case=False)
            .astype(int)
        )
    else:
        cad["onview_call"] = 0

    # Build high-discretion flag
    ht = high_discretion_types or {
        "welfare_mental_health",
        "suspicious",
        "noise_nuisance",
        "civil_standby",
    }
    if "call_class" in cad.columns:
        cad["high_discretion_call"] = cad["call_class"].isin(ht).astype(int)
    else:
        cad["high_discretion_call"] = 0

    # ------------------------------------------------------------------
    # Aggregate CAD → district-day
    # ------------------------------------------------------------------
    agg_dict: Dict[str, Any] = {
        "total_calls": pd.NamedAgg(column=group_id_col, aggfunc="count"),
        "onview_calls": pd.NamedAgg(column="onview_call", aggfunc="sum"),
        "high_discretion_calls": pd.NamedAgg(column="high_discretion_call", aggfunc="sum"),
    }

    for cls_name in known_classes:
        if cls_name in cad.columns:
            agg_dict[cls_name] = pd.NamedAgg(column=cls_name, aggfunc="sum")

    # Delay metrics aggregation
    dm_list = delay_metrics or []
    for dm in dm_list:
        if dm in cad.columns:
            agg_dict[f"{dm}_median"] = pd.NamedAgg(column=dm, aggfunc="median")
            # Winsorize at 95th percentile within district-day
            p95 = cad.groupby([group_id_col, date_col])[dm].transform(
                lambda x: x.clip(upper=x.quantile(0.95))
            )
            cad[f"{dm}_winsor"] = p95
            agg_dict[f"{dm}_winsor"] = pd.NamedAgg(column=f"{dm}_winsor", aggfunc="mean")

    daily_counts = (
        cad.groupby([group_id_col, date_col], as_index=False)
        .agg(**agg_dict)
    )

    # Compute rates
    daily_counts["onview_rate"] = np.where(
        daily_counts["total_calls"] > 0,
        daily_counts["onview_calls"] / daily_counts["total_calls"],
        0.0,
    )
    daily_counts["high_discretion_share"] = np.where(
        daily_counts["total_calls"] > 0,
        daily_counts["high_discretion_calls"] / daily_counts["total_calls"],
        0.0,
    )
    # Unclassifiable calls
    if "call_class" in cad.columns:
        other_counts = (
            cad[cad["call_class"].isin(["Other", "unclassified", ""])]
            .groupby([group_id_col, date_col], as_index=False)
            .size()
            .rename(columns={"size": "unclassifiable_calls"})
        )
        daily_counts = daily_counts.merge(
            other_counts, on=[group_id_col, date_col], how="left"
        )
        daily_counts["unclassifiable_calls"] = daily_counts["unclassifiable_calls"].fillna(0).astype(int)
        daily_counts["unclassifiable_rate"] = np.where(
            daily_counts["total_calls"] > 0,
            daily_counts["unclassifiable_calls"] / daily_counts["total_calls"],
            0.0,
        )

    # ------------------------------------------------------------------
    # Balanced panel grid
    # ------------------------------------------------------------------
    all_dates = sorted(daily_exposure["date"].unique())
    panel_rows = [(d, dt) for d in districts for dt in all_dates]
    panel = pd.DataFrame(panel_rows, columns=[group_id_col, date_col])
    panel[date_col] = pd.to_datetime(panel[date_col])

    # Merge CAD counts
    panel = panel.merge(daily_counts, on=[group_id_col, date_col], how="left")

    # Fill missing count columns
    count_fill_cols = [
        "total_calls", "onview_calls", "high_discretion_calls",
        "onview_rate", "high_discretion_share",
        "unclassifiable_calls", "unclassifiable_rate",
    ]
    for col in count_fill_cols:
        if col in panel.columns:
            panel[col] = panel[col].fillna(0)
    for cls_name in known_classes:
        if cls_name in panel.columns:
            panel[cls_name] = panel[cls_name].fillna(0).astype(int)
    for dm in dm_list:
        for suffix in ["_median", "_winsor"]:
            col_name = f"{dm}{suffix}"
            if col_name in panel.columns:
                panel[col_name] = panel[col_name].fillna(0.0)

    # ------------------------------------------------------------------
    # Merge daily exposure
    # ------------------------------------------------------------------
    panel = panel.merge(daily_exposure, on="date", how="left")

    # ------------------------------------------------------------------
    # Merge weather (optional)
    # ------------------------------------------------------------------
    if weather_df is not None:
        panel["date_merge"] = panel[date_col].dt.date
        wc = weather_df.copy()
        wc["date_merge"] = wc["date"]
        weather_cols = [c for c in wc.columns if c not in ("date", "date_merge")]
        panel = panel.merge(wc[["date_merge"] + weather_cols], on="date_merge", how="left")
        panel.drop(columns=["date_merge"], inplace=True)
        logger.info("Merged weather data (%d columns)", len(weather_cols))

    # ------------------------------------------------------------------
    # Time / event indicators
    # ------------------------------------------------------------------
    panel["year"] = panel[date_col].dt.year
    panel["month"] = panel[date_col].dt.month
    panel["dow"] = panel[date_col].dt.dayofweek
    panel["month_year"] = panel[date_col].dt.strftime("%Y-%m")

    if event_windows_fn is not None:
        panel[event_label_col] = panel[date_col].apply(event_windows_fn)
    else:
        panel[event_label_col] = "unspecified"

    # ------------------------------------------------------------------
    # Structured DV keyword match (Beland-style)
    # ------------------------------------------------------------------
    if dv_keywords:
        dv_pattern = "|".join(dv_keywords)
        dv_mask = (
            cad["call_type"].fillna("").str.lower().str.contains(dv_pattern, case=False, na=False)
            | cad.get("call_type_group", pd.Series("", index=cad.index))
            .fillna("").str.lower().str.contains(dv_pattern, case=False, na=False)
        )
        dv_cad = cad[dv_mask].copy()
        dv_daily = (
            dv_cad.groupby([group_id_col, date_col], as_index=False)
            .size()
            .rename(columns={"size": "dv_structured_calls"})
        )
        panel = panel.merge(dv_daily, on=[group_id_col, date_col], how="left")
        panel["dv_structured_calls"] = panel["dv_structured_calls"].fillna(0).astype(int)
        panel["dv_structured_share"] = np.where(
            panel["total_calls"] > 0,
            panel["dv_structured_calls"] / panel["total_calls"],
            0.0,
        )

    # ------------------------------------------------------------------
    # Log
    # ------------------------------------------------------------------
    logger.info(
        "Panel built: %d rows, %d districts × %d days",
        len(panel),
        panel[group_id_col].nunique(),
        panel[date_col].nunique(),
    )
    return panel