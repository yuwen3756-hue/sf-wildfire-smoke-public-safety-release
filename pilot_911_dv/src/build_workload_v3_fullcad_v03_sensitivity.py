#!/usr/bin/env python3
"""
Workload Index v3 - Full-CAD v0.3 Denominator Sensitivity Analysis.

Estimates the Workload Index v3 under four denominator tiers:
  Tier A - Full v0.3 baseline: all 155,341 rows
  Tier B - Exclude final-desc PASSING CALL: 122,690 rows (preferred)
  Tier C - Exclude admin_passing_call subclass: 122,549 rows
  Tier D - Exclude admin_passing_call + admin_meet_notification_transport: 116,518 rows

Reads the existing v0.3 full-CAD micro panel. Does NOT overwrite
existing workload outputs - writes sensitivity-specific files.

Subclass definitions are shared with eda_other_interpretable_v03.py
to prevent divergence between EDA and workload sensitivity analyses.

Required outputs:
  outputs/workload_v3_fullcad_v03_sensitivity_by_window.csv
  outputs/workload_v3_fullcad_v03_sensitivity_components.csv
  outputs/workload_v3_fullcad_v03_sensitivity_robust.csv
  plots/workload_v3_fullcad_v03_sensitivity_composite.png
  plots/workload_v3_fullcad_v03_sensitivity_components.png
  reports/workload_v3_fullcad_v03_sensitivity_report.md
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload"
OUTPUTS = EXP_DIR / "outputs"
PLOTS = EXP_DIR / "plots"
REPORTS = EXP_DIR / "reports"
METADATA = EXP_DIR / "metadata"

# v0.3 full-CAD micro panel (canonical 155,341 rows)
PANEL_PATH = EXP_DIR / "data" / "processed" / "micro_record_panel_hashed_no_text_v03_fullcad.csv"

# ---------------------------------------------------------------------------
# Event / control windows
# ---------------------------------------------------------------------------
EVENT_START = pd.Timestamp("2020-09-10")
EVENT_END = pd.Timestamp("2020-09-15")
CONTROL_START = pd.Timestamp("2020-08-01")
CONTROL_END = pd.Timestamp("2020-10-31")

# ---------------------------------------------------------------------------
# Workload v3 constants (mirrored from build_workload_v3.py)
# ---------------------------------------------------------------------------
HIGH_COMPLEXITY_CLASSES = {
    "assault_threat_fight", "weapons_violence_public_safety",
    "welfare_mental_health", "domestic_family_conflict",
    "medical_ems", "missing_person_child_custody", "fire_smoke_hazard",
}
FALLBACK_HIERARCHY: list[tuple[str, list[str]]] = [
    ("district_hour_dow", ["police_district", "hour_of_day", "day_of_week"]),
    ("district_hour", ["police_district", "hour_of_day"]),
    ("hour_dow", ["hour_of_day", "day_of_week"]),
    ("hour", ["hour_of_day"]),
    ("global", []),
]
MIN_BASELINE_OBS = 5

# ---------------------------------------------------------------------------
# Tier definitions
# ---------------------------------------------------------------------------
TIER_LABELS = {
    "A": "Full v0.3 baseline (155,341 rows)",
    "B": "Exclude final-desc PASSING CALL",
    "C": "Exclude admin_passing_call subclass",
    "D": "Exclude admin_passing_call + admin_meet_notification_transport",
}
# Expected denominator counts (validated at runtime)
EXPECTED_COUNTS = {"A": 155341, "B": 122690, "C": 122549, "D": 116518}

TIER_PREFERRED = "B"  # preferred main sensitivity
TIER_STRICT = "D"     # stricter robustness check

# ---------------------------------------------------------------------------
# Shared subclass assignment (mirrors eda_other_interpretable_v03.py)
# ---------------------------------------------------------------------------
def assign_admin_subclass(row: pd.Series) -> str:
    """
    Deterministic admin-subclass assignment for workload denominator filtering.

    Mirrors the ``admin_passing_call`` and ``admin_meet_notification_transport``
    rules from ``eda_other_interpretable_v03.py``. Applied to ALL rows so that
    Tier C/D exclude these subclasses from the full-CAD denominator.

    Returns:
      ``admin_passing_call`` - routine patrol/administrative activity
      ``admin_meet_notification_transport`` - non-emergency admin/logistics
      ``other`` - all remaining rows
    """
    orig = str(row.get("call_type_original_desc", "") or "").lower()
    fin = str(row.get("call_type_final_desc", "") or "").lower()
    combined = orig + " " + fin

    # admin_passing_call: PASSING CALL, ADMIN DETAIL
    if re.search(r"\bpassing\s*call\b", combined):
        return "admin_passing_call"
    if re.search(r"\badmin\s*detail\b", combined):
        return "admin_passing_call"

    # admin_meet_notification_transport
    if re.search(r"\bmeet\s*w/", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\bprisoner\s*transport\b", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\burgent\s*notification\b", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\bcit.*comm\s*engagement\b", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\barrest\s*made\b", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\bmuni\s*inspection\b", combined):
        return "admin_meet_notification_transport"

    return "other"


# ---------------------------------------------------------------------------
# utility helpers
# ---------------------------------------------------------------------------
def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _f(v: Any, fmt: str = ".3f") -> str:
    if isinstance(v, float) and pd.notna(v):
        return format(v, fmt)
    if pd.isna(v):
        return "NA"
    return str(v)


def _mt(df: pd.DataFrame, ff: str = ".3f") -> str:
    """Render a DataFrame as a Markdown pipe table."""
    if df is None or df.empty:
        return "No data."
    cols = list(df.columns)
    lines = [
        "| " + " | ".join(cols) + " |",
        "| " + " | ".join("---" for _ in cols) + " |",
    ]
    for _, row in df.iterrows():
        vals = []
        for c in cols:
            v = row[c]
            if isinstance(v, float) and pd.notna(v):
                vals.append(format(v, ff))
            elif pd.isna(v):
                vals.append("NA")
            else:
                vals.append(str(v))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Panel loading & tier masks
# ---------------------------------------------------------------------------
def load_fullcad_panel(path: Path = PANEL_PATH) -> pd.DataFrame:
    """Load the v0.3 full-CAD micro panel."""
    if not path.exists():
        raise FileNotFoundError(f"Panel not found: {path}")
    df = pd.read_csv(path)
    df["date_dt"] = pd.to_datetime(df["date"], errors="coerce")
    df["day_of_week"] = df["date_dt"].dt.dayofweek
    df["hour_of_day"] = df["hour_of_day"].fillna(0).astype(int)
    df["police_district"] = df["police_district"].fillna("UNKNOWN")
    return df


def assign_control_flag(date_val: Any) -> bool:
    """True if date is in the seasonal non-event control window."""
    try:
        d = pd.Timestamp(date_val)
    except Exception:
        return False
    if EVENT_START <= d <= EVENT_END:
        return False
    if pd.Timestamp("2020-09-16") <= d <= pd.Timestamp("2020-10-15"):
        return False
    return CONTROL_START <= d <= CONTROL_END


def build_tier_masks(df: pd.DataFrame) -> dict[str, pd.Series]:
    """
    Return a dict of boolean masks: True = KEEP the row.

    Tier logic (uses the shared assign_admin_subclass function):

    Tier A - keep all rows
    Tier B - exclude call_type_final_desc == "PASSING CALL" (exact match)
    Tier C - exclude admin_passing_call subclass only
             (as defined by assign_admin_subclass - PASSING CALL, ADMIN DETAIL)
    Tier D - exclude admin_passing_call + admin_meet_notification_transport
             (as defined by assign_admin_subclass)
    """
    n = len(df)

    # Tier A - keep all
    mask_a = pd.Series(True, index=df.index, name="tier_A")

    # Tier B - exclude call_type_final_desc == "PASSING CALL"
    passing_final = (
        df["call_type_final_desc"].astype(str).str.strip().str.upper() == "PASSING CALL"
    )
    mask_b = ~passing_final

    # Compute admin subclasses ONLY for other_interpretable rows
    # (mirroring eda_other_interpretable_v03.py which only classifies this subset)
    print("Computing admin subclasses (other_interpretable only) ...")
    is_oi = df["first_order_class"].astype(str).str.strip() == "other_interpretable"
    n_oi = int(is_oi.sum())
    print(f"  other_interpretable rows: {n_oi:,}")
    admin_subclass_oi = df.loc[is_oi].apply(assign_admin_subclass, axis=1)

    # Build full-length series of subclass labels
    admin_subclass = pd.Series("other", index=df.index)
    admin_subclass.loc[admin_subclass_oi.index] = admin_subclass_oi.values

    is_admin_passing = admin_subclass == "admin_passing_call"
    is_admin_meet = admin_subclass == "admin_meet_notification_transport"

    # Tier C - exclude only admin_passing_call subclass (other_interpretable rows matching the regex)
    mask_c = ~is_admin_passing

    # Tier D - exclude both admin subclasses (other_interpretable rows matching either regex)
    mask_d = ~(is_admin_passing | is_admin_meet)

    masks = {"A": mask_a, "B": mask_b, "C": mask_c, "D": mask_d}

    # Print tier summary
    print("\n=== Denominator Tier Summary ===")
    print(f"  Full panel: {n:,} rows")
    for tier in ["A", "B", "C", "D"]:
        kept = int(masks[tier].sum())
        excl = n - kept
        expected = EXPECTED_COUNTS[tier]
        label = TIER_LABELS[tier]
        flag = " (preferred)" if tier == TIER_PREFERRED else (" (strict)" if tier == TIER_STRICT else "")
        status = "OK" if kept == expected else f"MISMATCH (expected {expected:,}, got {kept:,})"
        print(f"  Tier {tier}{flag}: {label}")
        print(f"    -> {kept:,} kept / {excl:,} excluded  [{status}]")

    # Print admin subclass breakdown for transparency
    print(f"\n  Admin subclass breakdown (other_interpretable: {n_oi:,} rows):")
    for cls_name in ["admin_passing_call", "admin_meet_notification_transport", "other"]:
        cnt = int((admin_subclass == cls_name).sum())
        pct = cnt / n * 100
        oi_pct = cnt / n_oi * 100 if n_oi > 0 else 0
        print(f"    {cls_name}: {cnt:,} ({pct:.2f}% of panel, {oi_pct:.2f}% of OI)")
    print("=" * 40)

    return masks


def validate_denominators(masks: dict[str, pd.Series]) -> None:
    """
    Assert that tier denominators match the expected counts.
    Raises AssertionError with a clear message on mismatch.
    """
    for tier, expected in EXPECTED_COUNTS.items():
        actual = int(masks[tier].sum())
        if actual != expected:
            raise AssertionError(
                f"Tier {tier} denominator mismatch: "
                f"expected {expected:,}, got {actual:,} "
                f"(diff = {actual - expected:+,}). "
                f"Check tier mask logic and subclass definitions."
            )
    print("Denominator validation: PASS (all tiers match expected counts)")


# ---------------------------------------------------------------------------
# Workload v3 pipeline (one tier)
# ---------------------------------------------------------------------------
def run_tier_pipeline(df: pd.DataFrame, tier_id: str, mask: pd.Series) -> dict[str, pd.DataFrame]:
    """
    Run the full Workload v3 pipeline on the subset of *df* where *mask* is True.
    Returns a dict of DataFrames keyed by output name.
    """
    tier_df = df.loc[mask].copy()
    tier_df["is_control"] = tier_df["date"].apply(assign_control_flag)
    tier_df["is_high_complexity"] = (
        tier_df["first_order_class"].isin(HIGH_COMPLEXITY_CLASSES).astype(int)
    )
    tier_df["is_not_classifiable"] = (
        (tier_df["dv_nlp_label"] == "not_classifiable").astype(int)
    )

    # --- District-hour panel ---
    grp = tier_df.groupby(
        [
            "police_district", "date", "date_dt", "hour_of_day",
            "day_of_week", "source_window", "is_control",
        ],
        dropna=False,
    )

    def cell_agg(group: pd.DataFrame) -> pd.Series:
        n = len(group)
        high_n = int(group["is_high_complexity"].sum())
        rd = group["received_to_dispatch_minutes"].dropna()
        do = group["dispatch_to_onscene_minutes"].dropna()
        rc = group["received_to_close_minutes"].dropna()
        note_len = group["note_text_length_proxy"].dropna()
        not_cls = int(group["is_not_classifiable"].sum())
        dv_pos = int(
            group.get("dv_positive", pd.Series(0, index=group.index)).sum()
        )
        dv_unc = int(
            group.get("dv_uncertain", pd.Series(0, index=group.index)).sum()
        )
        return pd.Series(
            {
                "call_volume": n,
                "high_complexity_count": high_n,
                "complexity_share": high_n / n if n > 0 else 0.0,
                "mean_rd_minutes": float(rd.mean()) if len(rd) > 0 else np.nan,
                "mean_do_minutes": float(do.mean()) if len(do) > 0 else np.nan,
                "mean_rc_minutes": float(rc.mean()) if len(rc) > 0 else np.nan,
                "not_classifiable_share": not_cls / n if n > 0 else 0.0,
                "mean_note_length": float(note_len.mean()) if len(note_len) > 0 else np.nan,
                "dv_positive": dv_pos,
                "dv_uncertain": dv_unc,
            }
        )

    dh = grp.apply(cell_agg, include_groups=False).reset_index()
    dh["has_calls"] = (dh["call_volume"] > 0).astype(int)

    # --- Geographic panel ---
    city_hour = (
        dh.groupby(
            ["date", "hour_of_day", "day_of_week", "source_window", "is_control"],
            dropna=False,
        )
        .agg(city_volume=("call_volume", "sum"), district_count=("police_district", "nunique"))
        .reset_index()
    )

    def _max_share(grp: pd.DataFrame) -> float:
        s = grp["call_volume"].sum()
        m = grp["call_volume"].max()
        return m / s if s > 0 else np.nan

    max_shares = (
        dh.groupby(["date", "hour_of_day"])
        .apply(_max_share, include_groups=False)
        .reset_index(name="max_share")
    )
    # drop NA max_share rows before merge (sparse cells)
    max_shares = max_shares.dropna(subset=["max_share"])
    geo = city_hour.merge(max_shares, on=["date", "hour_of_day"], how="left")
    geo["has_calls_city"] = (geo["city_volume"] > 0).astype(int)

    # --- Baseline helper ---
    def baseline_stats(
        df_src: pd.DataFrame, metric_col: str, keys: list[str]
    ) -> pd.DataFrame:
        control = df_src[df_src["is_control"] == True].dropna(subset=[metric_col]).copy()
        actual_keys = [k for k in keys if k in control.columns]
        if not actual_keys:
            vals = control[metric_col]
            if len(vals) < MIN_BASELINE_OBS:
                return pd.DataFrame()
            mu = float(vals.mean())
            sigma = float(vals.std()) if len(vals) >= 2 and vals.std() != 0 else 1.0
            return pd.DataFrame(
                [{"__global__": 1, "mean": mu, "std": sigma, "count": len(vals)}]
            )
        grouped = control.groupby(actual_keys, dropna=False)[metric_col]
        out = grouped.agg(mean="mean", std="std", count="count").reset_index()
        out = out[out["count"] >= MIN_BASELINE_OBS].copy()
        out["std"] = out["std"].fillna(1.0).replace(0, 1.0)
        return out

    def build_fb(
        metric_col: str, src: pd.DataFrame
    ) -> list[tuple[str, list[str], pd.DataFrame]]:
        result = []
        for lvl_name, lvl_keys in FALLBACK_HIERARCHY:
            actual = [k for k in lvl_keys if k in src.columns]
            bdf = baseline_stats(src, metric_col, lvl_keys)
            if bdf.empty:
                continue
            result.append((lvl_name, actual, bdf))
        return result

    def compute_z(
        df_in: pd.DataFrame,
        metric_col: str,
        stats_by_level: list[tuple[str, list[str], pd.DataFrame]],
    ) -> pd.Series:
        result = pd.Series(0.0, index=df_in.index)
        matched = pd.Series(False, index=df_in.index)
        for _lvl_name, lvl_keys, baseline_df in stats_by_level:
            if baseline_df.empty:
                continue
            still_unmatched = df_in.loc[~matched]
            if "__global__" in baseline_df.columns:
                mu = float(baseline_df["mean"].iloc[0])
                sigma = float(baseline_df["std"].iloc[0])
                vals = still_unmatched[metric_col]
                result.loc[still_unmatched.index] = (vals - mu) / sigma
                matched.loc[still_unmatched.index] = True
                continue
            merged = still_unmatched.merge(
                baseline_df, on=lvl_keys, how="left", suffixes=("", "_bl")
            )
            ok = merged["mean"].notna()
            ok_idx = merged.loc[ok].index
            if len(ok_idx) == 0:
                continue
            vals = df_in.loc[ok_idx, metric_col]
            mu_s = merged.loc[ok_idx, "mean"]
            sigma_s = merged.loc[ok_idx, "std"]
            result.loc[ok_idx] = (vals.values - mu_s.values) / sigma_s.values
            matched.loc[ok_idx] = True
            if matched.all():
                break
        return result

    # --- Build fallback stat caches ---
    dh_calls = dh[dh["has_calls"] == 1].copy()
    vol_fb = build_fb("call_volume", dh)
    cplx_count_fb = build_fb("high_complexity_count", dh_calls)
    cplx_share_fb = build_fb("complexity_share", dh_calls)
    rd_fb = build_fb("mean_rd_minutes", dh_calls)
    do_fb = build_fb("mean_do_minutes", dh_calls)
    rc_fb = build_fb("mean_rc_minutes", dh_calls)
    doc_nc_fb = build_fb("not_classifiable_share", dh_calls)
    doc_nl_fb = build_fb("mean_note_length", dh_calls)
    geo_ctrl = geo[(geo["is_control"]) & (geo["has_calls_city"] == 1)]
    geo_fb = build_fb("max_share", geo_ctrl)

    # --- Apply subindices ---
    cols_keep = [
        "police_district", "date", "hour_of_day", "day_of_week",
        "source_window", "is_control", "call_volume", "has_calls",
        "high_complexity_count", "complexity_share",
        "mean_rd_minutes", "mean_do_minutes", "mean_rc_minutes",
        "not_classifiable_share", "mean_note_length",
        "dv_positive", "dv_uncertain",
    ]
    dh_out = dh[cols_keep].copy()

    # 1. Volume
    dh_out["volume_subindex"] = compute_z(dh_out, "call_volume", vol_fb)

    # 2. Complexity
    mask_has = dh_out["has_calls"] == 1
    dh_out["complexity_subindex"] = np.nan
    z_h = compute_z(dh_out.loc[mask_has], "high_complexity_count", cplx_count_fb)
    z_p = compute_z(dh_out.loc[mask_has], "complexity_share", cplx_share_fb)
    dh_out.loc[mask_has, "complexity_subindex"] = (z_h + z_p) / 2.0

    # 3. Delay
    dh_out["delay_subindex"] = np.nan
    z_rd = compute_z(dh_out.loc[mask_has], "mean_rd_minutes", rd_fb)
    z_do = compute_z(dh_out.loc[mask_has], "mean_do_minutes", do_fb)
    z_rc = compute_z(dh_out.loc[mask_has], "mean_rc_minutes", rc_fb)
    rd_avail = dh_out.loc[mask_has, "mean_rd_minutes"].notna().astype(int)
    do_avail = dh_out.loc[mask_has, "mean_do_minutes"].notna().astype(int)
    rc_avail = dh_out.loc[mask_has, "mean_rc_minutes"].notna().astype(int)
    n_avail = rd_avail + do_avail + rc_avail
    z_sum = z_rd.fillna(0) + z_do.fillna(0) + z_rc.fillna(0)
    dh_out.loc[mask_has, "delay_subindex"] = np.where(
        n_avail > 0, z_sum / n_avail, np.nan
    )

    # 4. Documentation
    dh_out["documentation_subindex"] = np.nan
    z_f = compute_z(dh_out.loc[mask_has], "not_classifiable_share", doc_nc_fb)
    z_l = compute_z(dh_out.loc[mask_has], "mean_note_length", doc_nl_fb)
    dh_out.loc[mask_has, "documentation_subindex"] = (z_f + (-z_l)) / 2.0

    # 5. Geographic
    z_geo = compute_z(geo, "max_share", geo_fb)
    geo_lookup = geo[["date", "hour_of_day", "max_share"]].copy()
    geo_lookup["geographic_subindex"] = z_geo.values
    dh_out = dh_out.merge(
        geo_lookup[["date", "hour_of_day", "geographic_subindex", "max_share"]],
        on=["date", "hour_of_day"],
        how="left",
    )
    dh_out = dh_out.rename(columns={"max_share": "geographic_max_share"})

    # Composite
    sub_cols = [
        "volume_subindex", "complexity_subindex", "delay_subindex",
        "documentation_subindex", "geographic_subindex",
    ]
    dh_out["composite_workload_index_v3"] = dh_out[sub_cols].mean(axis=1, skipna=True)
    dh_out["subindex_count"] = dh_out[sub_cols].notna().sum(axis=1)

    # --- Compute summary tables ---
    wins = ["seasonal_non_event_control", "pre_30", "event", "post_30"]
    components = sub_cols + ["composite_workload_index_v3"]

    # by_window
    rows_by_win = []
    for w in wins:
        sub = dh_out[dh_out["source_window"] == w]
        if len(sub) == 0:
            continue
        row = {"tier": tier_id, "source_window": w, "n_cells": len(sub)}
        for c in components:
            row[c] = float(sub[c].dropna().mean()) if sub[c].notna().any() else np.nan
        row["call_volume"] = int(sub["call_volume"].sum())
        row["dv_positive"] = int(sub["dv_positive"].sum())
        row["dv_uncertain"] = int(sub["dv_uncertain"].sum())
        rows_by_win.append(row)
    by_win = pd.DataFrame(rows_by_win)

    # robust
    ci_col = "composite_workload_index_v3"
    control_vals = dh_out[dh_out["is_control"] == True][ci_col].dropna()
    lower = (
        float(control_vals.quantile(0.05))
        if len(control_vals) >= 4
        else float(dh_out[ci_col].quantile(0.05))
    )
    upper = (
        float(control_vals.quantile(0.95))
        if len(control_vals) >= 4
        else float(dh_out[ci_col].quantile(0.95))
    )
    robust_rows = []
    for w in wins:
        sub = dh_out[dh_out["source_window"] == w]
        vals = sub[ci_col].dropna()
        if len(vals) == 0:
            continue
        wins_vals = vals.clip(lower=lower, upper=upper)
        s = vals.sort_values().to_numpy()
        tn = int(math.floor(len(s) * 0.2))
        trimmed = s[tn:-tn] if tn > 0 and len(s) > 2 * tn else s
        spike = int((sub[sub_cols].abs() > 2).any(axis=1).sum())
        robust_rows.append(
            {
                "tier": tier_id,
                "source_window": w,
                "n_cells": len(vals),
                "raw_mean": float(vals.mean()),
                "median": float(vals.median()),
                "trimmed_mean_20pct": float(np.mean(trimmed)),
                "winsorized_mean_5_95": float(wins_vals.mean()),
                "std": float(vals.std()),
                "spike_cells": spike,
            }
        )
    robust = pd.DataFrame(robust_rows)

    return {"by_window": by_win, "robust": robust, "dh_panel": dh_out}


# ---------------------------------------------------------------------------
# Aggregation helpers
# ---------------------------------------------------------------------------
def compute_component_table(
    all_by_win: dict[str, pd.DataFrame], tier_order: list[str]
) -> pd.DataFrame:
    """Pivot per-component means across tiers."""
    comps = [
        "volume_subindex", "complexity_subindex", "delay_subindex",
        "documentation_subindex", "geographic_subindex",
        "composite_workload_index_v3",
    ]
    rows = []
    for tier in tier_order:
        df = all_by_win.get(tier)
        if df is None:
            continue
        ev = df[df["source_window"] == "event"]
        ct = df[df["source_window"] == "seasonal_non_event_control"]
        if ev.empty or ct.empty:
            continue
        row: dict[str, Any] = {"tier": tier}
        for c in comps:
            ev_v = (
                float(ev[c].iloc[0])
                if c in ev.columns and pd.notna(ev[c].iloc[0])
                else np.nan
            )
            ct_v = (
                float(ct[c].iloc[0])
                if c in ct.columns and pd.notna(ct[c].iloc[0])
                else np.nan
            )
            row[c] = ev_v
            row[f"{c}_diff"] = (
                ev_v - ct_v if not np.isnan(ev_v) and not np.isnan(ct_v) else np.nan
            )
        rows.append(row)
    return pd.DataFrame(rows)


def compute_robust_table(
    all_robust: dict[str, pd.DataFrame], tier_order: list[str]
) -> pd.DataFrame:
    """Collect robust summaries (event window only) across tiers."""
    rows = []
    for tier in tier_order:
        df = all_robust.get(tier)
        if df is None:
            continue
        ev = df[df["source_window"] == "event"]
        if ev.empty:
            continue
        row: dict[str, Any] = {"tier": tier}
        for col in ev.columns:
            if col == "tier":
                continue
            row[col] = ev[col].iloc[0] if not pd.isna(ev[col].iloc[0]) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------
def plot_composite_by_tier(
    all_by_win: dict[str, pd.DataFrame], tier_order: list[str]
) -> Path:
    """Bar chart: composite workload index v3 by window for each tier."""
    wins = ["seasonal_non_event_control", "pre_30", "event", "post_30"]
    win_labels = ["Control", "Pre-30", "Event", "Post-30"]
    colors = ["#6b7280", "#3b82f6", "#ef4444", "#10b981"]
    n_tiers = len(tier_order)
    fig, axes = plt.subplots(
        1, n_tiers, figsize=(4.5 * n_tiers, 4.5), sharey=True
    )
    if n_tiers == 1:
        axes = [axes]
    for ax, tier in zip(axes, tier_order):
        df = all_by_win.get(tier)
        if df is None:
            continue
        vals = []
        for w in wins:
            row = df[df["source_window"] == w]
            v = (
                float(row["composite_workload_index_v3"].iloc[0])
                if not row.empty
                else 0.0
            )
            vals.append(v)
        ax.bar(win_labels, vals, color=colors, edgecolor="white")
        ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
        ax.set_title(f"Tier {tier}", fontsize=11, fontweight="bold")
        ax.set_ylabel("Composite v3" if ax is axes[0] else "")
        ax.tick_params(axis="x", rotation=25)
    fig.suptitle(
        "Composite Workload Index v3 - Denominator Sensitivity",
        fontsize=13,
        fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    path = PLOTS / "workload_v3_fullcad_v03_sensitivity_composite.png"
    plt.savefig(path, dpi=160)
    plt.close()
    return path


def plot_components_by_tier(
    all_by_win: dict[str, pd.DataFrame], tier_order: list[str]
) -> Path:
    """Grouped bar chart: 5 subindices + composite, event window, across tiers."""
    comps = [
        "volume_subindex", "complexity_subindex", "delay_subindex",
        "documentation_subindex", "geographic_subindex",
        "composite_workload_index_v3",
    ]
    labels = [
        "Volume", "Complexity", "Delay",
        "Documentation", "Geographic", "Composite",
    ]
    n_tiers = len(tier_order)
    x = np.arange(len(comps))
    width = 0.7 / n_tiers
    cmap = plt.cm.tab10
    fig, ax = plt.subplots(figsize=(12, 5.5))
    for i, tier in enumerate(tier_order):
        df = all_by_win.get(tier)
        if df is None:
            continue
        ev = df[df["source_window"] == "event"]
        if ev.empty:
            continue
        vals = [
            float(ev[c].iloc[0])
            if c in ev.columns and pd.notna(ev[c].iloc[0])
            else 0.0
            for c in comps
        ]
        ax.bar(
            x + i * width - width * (n_tiers - 1) / 2,
            vals,
            width,
            label=f"Tier {tier}",
            color=cmap(i),
            edgecolor="white",
        )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_ylabel("Mean standardized subindex (event window)")
    ax.set_title(
        "Workload v3 Component Subindices - Event Window, by Denominator Tier"
    )
    ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
    ax.legend(fontsize=8)
    fig.tight_layout()
    path = PLOTS / "workload_v3_fullcad_v03_sensitivity_components.png"
    plt.savefig(path, dpi=160)
    plt.close()
    return path


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def write_report(
    masks: dict[str, pd.Series],
    all_by_win: dict[str, pd.DataFrame],
    all_robust: dict[str, pd.DataFrame],
    comp_table: pd.DataFrame,
    robust_table: pd.DataFrame,
    tier_order: list[str],
    plot_paths: list[Path],
    full_n: int,
) -> Path:
    """Write the sensitivity analysis report."""
    lines: list[str] = []

    def w(line: str = "") -> None:
        lines.append(line)

    w("# Workload Index v3 - Denominator Sensitivity Analysis Report")
    w()
    w(f"**Generated:** {now_utc()}")
    w(
        f"**Input panel:** `micro_record_panel_hashed_no_text_v03_fullcad.csv` "
        f"({full_n:,} rows)"
    )
    w()
    w("---")
    w()
    w("## 1. Purpose")
    w()
    w(
        "This sensitivity analysis estimates the Workload Index v3 under four "
        "denominator tiers to assess whether the v0.3 results are driven by "
        "officer-initiated or admin On-View activity - particularly "
        "`PASSING CALL` records and related admin/notification/transport call types."
    )
    w()
    w(
        "Subclass definitions for Tiers C and D are shared with "
        "`eda_other_interpretable_v03.py` to ensure consistency between "
        "EDA diagnostics and workload sensitivity checks."
    )
    w()
    w("## 2. Denominator Tiers")
    w()
    w("| Tier | Description | Rows Kept | Rows Excluded |")
    w("|------|-------------|-----------|---------------|")
    for tier in tier_order:
        kept = int(masks[tier].sum())
        excl = full_n - kept
        flag = ""
        if tier == TIER_PREFERRED:
            flag = " **(preferred main)**"
        elif tier == TIER_STRICT:
            flag = " **(strict)**"
        w(f"| {tier}{flag} | {TIER_LABELS[tier]} | {kept:,} | {excl:,} |")
    w()

    w(
        "**Tier B** is the preferred main sensitivity specification. "
        "It removes the 32,651 `PASSING CALL` records - "
        "on-view officer activity that is *not* a citizen call for service."
    )
    w()
    w(
        "**Tier C** removes the `admin_passing_call` subclass only, "
        "as defined by the deterministic regex rules in "
        "`eda_other_interpretable_v03.py` (PASSING CALL, ADMIN DETAIL). "
        "This is slightly broader than Tier B because it uses combined "
        "original+final description matching and includes ADMIN DETAIL."
    )
    w()
    w(
        "**Tier D** is the stricter robustness check. It removes everything in "
        "Tier C plus `admin_meet_notification_transport` "
        "(MEET W/CITIZEN, MEET W/CITY EMPLOYEE, MEET W/OFFICER, "
        "PRISONER TRANSPORT, URGENT NOTIFICATION, CIT/COMM ENGAGEMENT, "
        "ARREST MADE, MUNI INSPECTION)."
    )
    w()
    w("## 3. Key Questions")
    w()
    w("1. **Does excluding PASSING CALL change the workload-index direction?**")
    w("2. **Does the Orange Sky event still show no robust composite workload surge?**")
    w("3. **Are v0.3 results driven by officer-initiated/admin On-View activity?**")
    w("4. **Which denominator should be treated as the preferred workload specification?**")
    w()
    w("## 4. Composite Workload Index v3 by Window")
    w()
    w(_mt(comp_table))
    w()
    w("## 5. Robust Summaries (Event Window)")
    w()
    w(_mt(robust_table))
    w()

    # Interpretation
    w("## 6. Interpretation")
    w()

    # Q1
    w("### 6a. Does excluding PASSING CALL change the workload-index direction?")
    w()
    if "A" in all_by_win and "B" in all_by_win:
        a_ev = all_by_win["A"][all_by_win["A"]["source_window"] == "event"]
        b_ev = all_by_win["B"][all_by_win["B"]["source_window"] == "event"]
        if not a_ev.empty and not b_ev.empty:
            a_c = float(a_ev["composite_workload_index_v3"].iloc[0])
            b_c = float(b_ev["composite_workload_index_v3"].iloc[0])
            a_dir = "positive" if a_c > 0 else "negative"
            b_dir = "positive" if b_c > 0 else "negative"
            if a_dir == b_dir:
                w(
                    f"The composite direction is unchanged: "
                    f"Tier A ({_f(a_c)}) and Tier B ({_f(b_c)}) are both {a_dir}. "
                    f"Excluding PASSING CALL does **not** flip the sign of the composite index."
                )
            else:
                w(
                    f"**Caution**: Tier A ({_f(a_c)}) is {a_dir}; "
                    f"Tier B ({_f(b_c)}) is {b_dir}. Direction flips."
                )
            w(f"Absolute difference: {abs(a_c - b_c):.4f} SD units.")
            w()
            if abs(a_c) < 0.5 and abs(b_c) < 0.5:
                w(
                    "Both estimates are within the +/-0.5 SD noise band, "
                    "consistent with no robust signal."
                )
    w()

    # Q2
    w("### 6b. Does the Orange Sky event still show no robust composite workload surge?")
    w()
    if "B" in all_robust:
        rb = all_robust["B"][all_robust["B"]["source_window"] == "event"]
        if not rb.empty:
            med = float(rb["median"].iloc[0])
            trim = float(rb["trimmed_mean_20pct"].iloc[0])
            winsor = float(rb["winsorized_mean_5_95"].iloc[0])
            w(
                f"**Tier B (preferred)**: median = {_f(med)}, "
                f"trimmed mean = {_f(trim)}, winsorized = {_f(winsor)}."
            )
            if abs(med) < 0.5 and abs(trim) < 0.5 and abs(winsor) < 0.5:
                w(
                    "All robust aggregators are within the noise band. "
                    "**No robust composite surge.**"
                )
            else:
                w(
                    "One or more robust aggregators exceed 0.5 SD. "
                    "**Possible signal - interpret cautiously.**"
                )
            w()
    if "D" in all_robust:
        rd = all_robust["D"][all_robust["D"]["source_window"] == "event"]
        if not rd.empty:
            med_d = float(rd["median"].iloc[0])
            trim_d = float(rd["trimmed_mean_20pct"].iloc[0])
            winsor_d = float(rd["winsorized_mean_5_95"].iloc[0])
            w(
                f"**Tier D (strict)**: median = {_f(med_d)}, "
                f"trimmed mean = {_f(trim_d)}, winsorized = {_f(winsor_d)}."
            )
            if abs(med_d) < 0.5 and abs(trim_d) < 0.5 and abs(winsor_d) < 0.5:
                w(
                    "All robust aggregators within noise band. "
                    "**Strict check confirms no surge.**"
                )
            else:
                w(
                    "One or more robust aggregators exceed 0.5 SD "
                    "under the strict denominator."
                )
            w()

    # Q3
    w("### 6c. Are v0.3 results driven by officer-initiated/admin On-View activity?")
    w()
    if "A" in all_by_win and "D" in all_by_win:
        a_ev = all_by_win["A"][all_by_win["A"]["source_window"] == "event"]
        d_ev = all_by_win["D"][all_by_win["D"]["source_window"] == "event"]
        if not a_ev.empty and not d_ev.empty:
            a_c = float(a_ev["composite_workload_index_v3"].iloc[0])
            d_c = float(d_ev["composite_workload_index_v3"].iloc[0])
            diff = a_c - d_c
            w(
                f"Tier A composite (all rows) = {_f(a_c)}; "
                f"Tier D (strict, no admin) = {_f(d_c)}."
            )
            w(f"Difference: {_f(diff)} SD units.")
            if abs(diff) < 0.3:
                w(
                    "The composite is essentially unchanged after removing "
                    "admin/On-View activity. This suggests that "
                    "**officer-initiated/admin calls are NOT driving the v0.3 result**."
                )
            elif abs(diff) < 0.5:
                w(
                    "The composite shifts modestly (< 0.5 SD) after removing "
                    "admin calls. On-View activity may contribute a small amount "
                    "to the composite signal."
                )
            else:
                w("Substantial change (> 0.5 SD) after removing admin calls.")
                w(
                    "**Caution**: officer-initiated/admin activity may be an "
                    "important driver of the workload signal."
                )
            w()

    # Q4
    w("### 6d. Which denominator should be treated as the preferred workload specification?")
    w()
    w(
        f"**Tier {TIER_PREFERRED}** (Exclude final-desc PASSING CALL) is the "
        "preferred main sensitivity specification because:"
    )
    w(
        "- PASSING CALL records represent officer-initiated on-view activity, "
        "not public calls for service;"
    )
    w(
        "- Excluding them removes a known source of non-citizen-driven workload variation;"
    )
    w(
        f"- The remaining 122,690 records preserve the full CAD taxonomy for "
        "other call types."
    )
    w()
    w(
        f"**Tier {TIER_STRICT}** (Exclude admin_passing_call + admin_meet_notification_transport) "
        "is the stricter robustness check. If the workload conclusions hold under "
        "this aggressive filter, they are unlikely to be artifacts of admin/On-View patterns."
    )
    w()

    w("## 7. Figures")
    for p in plot_paths:
        if p.exists():
            stem = p.relative_to(EXP_DIR).as_posix()
            w(f"- `../{stem}`")
    w()
    w("## 8. Limitations")
    w()
    w(
        "- This is a descriptive workload measurement framework, "
        "not a causal estimate."
    )
    w(
        "- Excluding call types changes the denominator; "
        "baseline z-scores are recomputed per tier."
    )
    w(
        "- Tier membership is defined solely by call-type description; "
        "some miscategorized records may remain or be incorrectly excluded."
    )
    w(
        "- The smaller denominator in Tiers C-D reduces statistical precision "
        "in sparse district-hour cells."
    )
    w(
        "- Tier C/D subclass definitions are deterministic regex rules shared "
        "with `eda_other_interpretable_v03.py`; any changes to those rules "
        "must be reflected in both scripts."
    )
    w()
    w("---")
    w("*End of Workload Index v3 Denominator Sensitivity Report.*")

    md = "\n".join(lines) + "\n"
    path = REPORTS / "workload_v3_fullcad_v03_sensitivity_report.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(md, encoding="utf-8")
    print(f"  Report -> {path}")
    return path


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    print("=== Workload v3 Full-CAD v0.3 Denominator Sensitivity ===")
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    PLOTS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    # 1. Load panel
    print("Loading full-CAD v0.3 micro panel ...")
    df = load_fullcad_panel()
    full_n = len(df)
    print(f"  {full_n:,} rows loaded")
    if full_n != 155341:
        print(
            f"  WARNING Expected 155,341 rows, got {full_n:,} - "
            "verify panel version"
        )

    # 2. Build tier masks
    masks = build_tier_masks(df)
    tier_order = ["A", "B", "C", "D"]

    # 3. Validate denominators (hard fail on mismatch)
    print("\n--- Validating denominators ---")
    validate_denominators(masks)

    # 4. Run pipeline per tier
    all_by_win: dict[str, pd.DataFrame] = {}
    all_robust: dict[str, pd.DataFrame] = {}
    for tier in tier_order:
        print(f"\n--- Tier {tier}: {TIER_LABELS[tier]} ---")
        results = run_tier_pipeline(df, tier, masks[tier])
        all_by_win[tier] = results["by_window"]
        all_robust[tier] = results["robust"]

        # Print key result
        ev = results["by_window"][results["by_window"]["source_window"] == "event"]
        if not ev.empty:
            ci = float(ev["composite_workload_index_v3"].iloc[0])
            nc = int(ev["n_cells"].iloc[0])
            cv = int(ev["call_volume"].iloc[0])
            print(f"  Event composite v3 = {ci:.4f}  (n_cells={nc}, calls={cv})")

    # 5. Aggregate
    print("\n--- Aggregating sensitivity tables ---")
    comp_table = compute_component_table(all_by_win, tier_order)
    robust_table = compute_robust_table(all_robust, tier_order)

    # 6. Write CSVs
    by_win_all = pd.concat(all_by_win.values(), ignore_index=True)
    by_win_path = OUTPUTS / "workload_v3_fullcad_v03_sensitivity_by_window.csv"
    by_win_all.to_csv(by_win_path, index=False)
    print(f"  {by_win_path.name}")

    comp_path = OUTPUTS / "workload_v3_fullcad_v03_sensitivity_components.csv"
    comp_table.to_csv(comp_path, index=False)
    print(f"  {comp_path.name}")

    robust_all = pd.concat(all_robust.values(), ignore_index=True)
    robust_path = OUTPUTS / "workload_v3_fullcad_v03_sensitivity_robust.csv"
    robust_all.to_csv(robust_path, index=False)
    print(f"  {robust_path.name}")

    # 7. Plots
    print("\n--- Generating plots ---")
    plot1 = plot_composite_by_tier(all_by_win, tier_order)
    print(f"  {plot1.name}")
    plot2 = plot_components_by_tier(all_by_win, tier_order)
    print(f"  {plot2.name}")

    # 8. Report
    print("\n--- Writing report ---")
    write_report(
        masks=masks,
        all_by_win=all_by_win,
        all_robust=all_robust,
        comp_table=comp_table,
        robust_table=robust_table,
        tier_order=tier_order,
        plot_paths=[plot1, plot2],
        full_n=full_n,
    )

    # 9. Summary
    print("\n=== Sensitivity Analysis Complete ===")
    print("Key results (event-window composite v3):")
    for tier in tier_order:
        bw = all_by_win[tier]
        ev_row = bw[bw["source_window"] == "event"]
        ct_row = bw[bw["source_window"] == "seasonal_non_event_control"]
        if not ev_row.empty and not ct_row.empty:
            ev_c = float(ev_row["composite_workload_index_v3"].iloc[0])
            ct_c = float(ct_row["composite_workload_index_v3"].iloc[0])
            flag = (
                " <- preferred"
                if tier == TIER_PREFERRED
                else (" <- strict" if tier == TIER_STRICT else "")
            )
            print(
                f"  Tier {tier}: event = {ev_c:+.4f}, "
                f"control = {ct_c:+.4f}, diff = {ev_c - ct_c:+.4f}{flag}"
            )


if __name__ == "__main__":
    main()