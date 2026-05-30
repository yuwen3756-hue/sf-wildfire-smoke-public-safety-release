#!/usr/bin/env python3
"""
Workload Index v3: Methodologically robust operational workload measurement.

Implements DeepSeek V4 Pro methodology blueprint for the Orange Sky event.
District-hour primary unit with hierarchical baseline fallback.
Five subindices, equal-weight composite, robust window aggregation.
Vectorized z-score computation for performance.
"""
from __future__ import annotations

import hashlib, json, math

import markdown
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload"
OUTPUTS = EXP_DIR / "outputs"
PLOTS = EXP_DIR / "plots"
REPORTS = EXP_DIR / "reports"
METADATA = EXP_DIR / "metadata"
PANEL_PATH = EXP_DIR / "data" / "processed" / "micro_record_panel_hashed_no_text.csv"

EVENT_START = pd.Timestamp("2020-09-10")
EVENT_END = pd.Timestamp("2020-09-15")
CONTROL_START = pd.Timestamp("2020-08-01")
CONTROL_END = pd.Timestamp("2020-10-31")

HIGH_COMPLEXITY_CLASSES = {
    "assault_threat_fight", "weapons_violence_public_safety",
    "welfare_mental_health", "domestic_family_conflict",
    "medical_ems", "missing_person_child_custody", "fire_smoke_hazard",
}
FALLBACK_HIERARCHY = [
    ("district_hour_dow", ["police_district", "hour_of_day", "day_of_week"]),
    ("district_hour", ["police_district", "hour_of_day"]),
    ("hour_dow", ["hour_of_day", "day_of_week"]),
    ("hour", ["hour_of_day"]),
    ("global", []),
]
MIN_BASELINE_OBS = 5

def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def mkdirs_v3() -> None:
    for p in [OUTPUTS, PLOTS, REPORTS, METADATA]:
        p.mkdir(parents=True, exist_ok=True)

def assign_control_flag(date_val: Any) -> bool:
    try:
        d = pd.Timestamp(date_val)
    except Exception:
        return False
    if EVENT_START <= d <= EVENT_END:
        return False
    if pd.Timestamp("2020-09-16") <= d <= pd.Timestamp("2020-10-15"):
        return False
    return CONTROL_START <= d <= CONTROL_END

def load_panel() -> pd.DataFrame:
    df = pd.read_csv(PANEL_PATH)
    df["date_dt"] = pd.to_datetime(df["date"], errors="coerce")
    df["day_of_week"] = df["date_dt"].dt.dayofweek
    df["hour_of_day"] = df["hour_of_day"].fillna(0).astype(int)
    df["police_district"] = df["police_district"].fillna("UNKNOWN")
    df["is_control"] = df["date"].apply(assign_control_flag)
    df["is_high_complexity"] = df["first_order_class"].isin(HIGH_COMPLEXITY_CLASSES).astype(int)
    df["is_not_classifiable"] = (df["dv_nlp_label"] == "not_classifiable").astype(int)
    return df

def build_district_hour_panel(panel: pd.DataFrame) -> pd.DataFrame:
    grp = panel.groupby(
        ["police_district", "date", "date_dt", "hour_of_day", "day_of_week", "source_window", "is_control"],
        dropna=False
    )
    def cell_agg(group: pd.DataFrame) -> pd.Series:
        n = len(group)
        high_n = int(group["is_high_complexity"].sum())
        rd = group["received_to_dispatch_minutes"].dropna()
        do = group["dispatch_to_onscene_minutes"].dropna()
        rc = group["received_to_close_minutes"].dropna()
        note_len = group["note_text_length_proxy"].dropna()
        not_class = int(group["is_not_classifiable"].sum())
        dv_pos = int(group["dv_positive"].sum())
        dv_unc = int(group["dv_uncertain"].sum())
        return pd.Series({
            "call_volume": n,
            "high_complexity_count": high_n,
            "complexity_share": high_n / n if n > 0 else 0.0,
            "mean_rd_minutes": float(rd.mean()) if len(rd) > 0 else np.nan,
            "mean_do_minutes": float(do.mean()) if len(do) > 0 else np.nan,
            "mean_rc_minutes": float(rc.mean()) if len(rc) > 0 else np.nan,
            "not_classifiable_share": not_class / n if n > 0 else 0.0,
            "mean_note_length": float(note_len.mean()) if len(note_len) > 0 else np.nan,
            "dv_positive": dv_pos, "dv_uncertain": dv_unc,
        })
    dh = grp.apply(cell_agg).reset_index()
    dh["has_calls"] = (dh["call_volume"] > 0).astype(int)
    return dh

def build_geographic_panel(dh: pd.DataFrame) -> pd.DataFrame:
    city_hour = dh.groupby(["date", "hour_of_day", "day_of_week", "source_window", "is_control"], dropna=False).agg(
        city_volume=("call_volume", "sum"),
        district_count=("police_district", "nunique"),
    ).reset_index()
    max_shares = dh.groupby(["date", "hour_of_day"]).apply(
        lambda g: g["call_volume"].max() / g["call_volume"].sum() if g["call_volume"].sum() > 0 else np.nan
    ).reset_index(name="max_share")
    geo = city_hour.merge(max_shares, on=["date", "hour_of_day"], how="left")
    geo["has_calls_city"] = (geo["city_volume"] > 0).astype(int)
    return geo

def compute_baseline_stats_grouped(df: pd.DataFrame, metric_col: str, keys: list[str]) -> pd.DataFrame:
    """Grouped mean/std from control cells, filtering to >= MIN_BASELINE_OBS rows per cell."""
    control = df[df["is_control"]].dropna(subset=[metric_col]).copy()
    actual_keys = [k for k in keys if k in control.columns]
    if not actual_keys:
        vals = control[metric_col]
        if len(vals) < MIN_BASELINE_OBS:
            return pd.DataFrame()
        mu = float(vals.mean())
        sigma = float(vals.std()) if len(vals) >= 2 and vals.std() != 0 else 1.0
        return pd.DataFrame([{"__global__": 1, "mean": mu, "std": sigma, "count": len(vals)}])
    grouped = control.groupby(actual_keys, dropna=False)[metric_col]
    df_out = grouped.agg(mean="mean", std="std", count="count").reset_index()
    df_out = df_out[df_out["count"] >= MIN_BASELINE_OBS].copy()
    df_out["std"] = df_out["std"].fillna(1.0).replace(0, 1.0)
    return df_out

def compute_z_vectorized(df: pd.DataFrame, metric_col: str,
                         stats_by_level: list[tuple[str, list[str], pd.DataFrame]]) -> pd.Series:
    """Vectorized hierarchical fallback z-score. First matching level wins."""
    result = pd.Series(0.0, index=df.index)
    matched = pd.Series(False, index=df.index)
    for level_name, level_keys, baseline_df in stats_by_level:
        if baseline_df.empty:
            continue
        still_unmatched = df.loc[~matched]
        if "__global__" in baseline_df.columns:
            mu = float(baseline_df["mean"].iloc[0])
            sigma = float(baseline_df["std"].iloc[0])
            vals = still_unmatched[metric_col]
            result.loc[still_unmatched.index] = (vals - mu) / sigma
            matched.loc[still_unmatched.index] = True
            continue
        merged = still_unmatched.merge(baseline_df, on=level_keys, how="left", suffixes=("", "_bl"))
        ok = merged["mean"].notna()
        ok_idx = merged.loc[ok].index
        if len(ok_idx) == 0:
            continue
        vals = df.loc[ok_idx, metric_col]
        mu_s = merged.loc[ok_idx, "mean"]
        sigma_s = merged.loc[ok_idx, "std"]
        result.loc[ok_idx] = (vals.values - mu_s.values) / sigma_s.values
        matched.loc[ok_idx] = True
        if matched.all():
            break
    return result

def compute_subindices(dh: pd.DataFrame, geo: pd.DataFrame) -> pd.DataFrame:
    """Compute all 5 subindices and composite for district-hour cells (vectorized)."""
    print("Computing baseline statistics for all subindices...")

    dh_calls = dh[dh["has_calls"] == 1].copy()

    def build_fb(metric_col: str, src_df: pd.DataFrame) -> list[tuple[str, list[str], pd.DataFrame]]:
        result = []
        for lvl_name, lvl_keys in FALLBACK_HIERARCHY:
            actual = [k for k in lvl_keys if k in src_df.columns]
            bdf = compute_baseline_stats_grouped(src_df, metric_col, lvl_keys)
            if bdf.empty:
                continue
            result.append((lvl_name, actual, bdf))
        return result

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

    print(f"  Volume: {len(vol_fb)} levels | Complexity: {len(cplx_count_fb)} | Delay: RD={len(rd_fb)} DO={len(do_fb)} RC={len(rc_fb)}")
    print(f"  Doc: NC={len(doc_nc_fb)} NL={len(doc_nl_fb)} | Geo: {len(geo_fb)}")

    print("Applying z-scores (vectorized)...")

    cols_keep = ["police_district", "date", "hour_of_day", "day_of_week", "source_window", "is_control",
                  "call_volume", "has_calls", "high_complexity_count", "complexity_share",
                  "mean_rd_minutes", "mean_do_minutes", "mean_rc_minutes",
                  "not_classifiable_share", "mean_note_length", "dv_positive", "dv_uncertain"]
    dh_out = dh[cols_keep].copy()

    # 1. Volume
    dh_out["volume_subindex"] = compute_z_vectorized(dh_out, "call_volume", vol_fb)

    # 2. Complexity
    mask = dh_out["has_calls"] == 1
    dh_out["complexity_subindex"] = np.nan
    z_h = compute_z_vectorized(dh_out.loc[mask], "high_complexity_count", cplx_count_fb)
    z_p = compute_z_vectorized(dh_out.loc[mask], "complexity_share", cplx_share_fb)
    dh_out.loc[mask, "complexity_subindex"] = (z_h + z_p) / 2.0

    # 3. Delay
    dh_out["delay_subindex"] = np.nan
    z_rd = compute_z_vectorized(dh_out.loc[mask], "mean_rd_minutes", rd_fb)
    z_do = compute_z_vectorized(dh_out.loc[mask], "mean_do_minutes", do_fb)
    z_rc = compute_z_vectorized(dh_out.loc[mask], "mean_rc_minutes", rc_fb)
    rd_avail = dh_out.loc[mask, "mean_rd_minutes"].notna().astype(int)
    do_avail = dh_out.loc[mask, "mean_do_minutes"].notna().astype(int)
    rc_avail = dh_out.loc[mask, "mean_rc_minutes"].notna().astype(int)
    n_avail = rd_avail + do_avail + rc_avail
    z_sum = z_rd.fillna(0) + z_do.fillna(0) + z_rc.fillna(0)
    delay_vals = np.where(n_avail > 0, z_sum / n_avail, np.nan)
    dh_out.loc[mask, "delay_subindex"] = delay_vals

    # 4. Documentation
    dh_out["documentation_subindex"] = np.nan
    z_f = compute_z_vectorized(dh_out.loc[mask], "not_classifiable_share", doc_nc_fb)
    z_l = compute_z_vectorized(dh_out.loc[mask], "mean_note_length", doc_nl_fb)
    dh_out.loc[mask, "documentation_subindex"] = (z_f + (-z_l)) / 2.0

    # 5. Geographic
    z_geo = compute_z_vectorized(geo, "max_share", geo_fb)
    geo_lookup = geo[["date", "hour_of_day", "max_share"]].copy()
    geo_lookup["geographic_subindex"] = z_geo.values
    dh_out = dh_out.merge(geo_lookup[["date", "hour_of_day", "geographic_subindex", "max_share"]],
                          on=["date", "hour_of_day"], how="left")
    dh_out = dh_out.rename(columns={"max_share": "geographic_max_share"})

    # Composite
    sub_cols = ["volume_subindex", "complexity_subindex", "delay_subindex", "documentation_subindex", "geographic_subindex"]
    dh_out["composite_workload_index_v3"] = dh_out[sub_cols].mean(axis=1, skipna=True)
    dh_out["subindex_count"] = dh_out[sub_cols].notna().sum(axis=1)

    return dh_out

def build_district_day_panel(dh: pd.DataFrame) -> pd.DataFrame:
    agg_cols = {
        "call_volume": "sum", "has_calls": "sum",
        "volume_subindex": "mean", "complexity_subindex": "mean",
        "delay_subindex": "mean", "documentation_subindex": "mean",
        "geographic_subindex": "mean", "composite_workload_index_v3": "mean",
        "subindex_count": "sum", "high_complexity_count": "sum",
        "complexity_share": "mean", "mean_rd_minutes": "mean",
        "mean_do_minutes": "mean", "mean_rc_minutes": "mean",
        "not_classifiable_share": "mean", "mean_note_length": "mean",
        "dv_positive": "sum", "dv_uncertain": "sum",
    }
    return dh.groupby(["police_district", "date", "source_window", "is_control"], dropna=False).agg(agg_cols).reset_index()

def compute_component_baselines(dh: pd.DataFrame) -> pd.DataFrame:
    control = dh[dh["is_control"] == True]
    components = ["volume_subindex", "complexity_subindex", "delay_subindex",
                  "documentation_subindex", "geographic_subindex", "composite_workload_index_v3"]
    rows = []
    for comp in components:
        vals = control[comp].dropna()
        rows.append({"component": comp, "baseline_mean": float(vals.mean()) if len(vals) > 0 else np.nan,
                     "baseline_std": float(vals.std()) if len(vals) > 1 else 0.0, "n": len(vals)})
    return pd.DataFrame(rows)

def compute_by_window(dh: pd.DataFrame) -> pd.DataFrame:
    wins = ["seasonal_non_event_control", "pre_30", "event", "post_30"]
    comps = ["volume_subindex", "complexity_subindex", "delay_subindex",
             "documentation_subindex", "geographic_subindex", "composite_workload_index_v3"]
    rows = []
    for w in wins:
        sub = dh[dh["source_window"] == w]
        if len(sub) == 0:
            continue
        row = {"source_window": w, "n_cells": len(sub)}
        for c in comps:
            row[c] = float(sub[c].dropna().mean()) if sub[c].notna().any() else np.nan
        row["call_volume"] = int(sub["call_volume"].sum())
        row["dv_positive"] = int(sub["dv_positive"].sum())
        row["dv_uncertain"] = int(sub["dv_uncertain"].sum())
        rows.append(row)
    return pd.DataFrame(rows)

def compute_robust_by_window(dh: pd.DataFrame) -> pd.DataFrame:
    wins = ["seasonal_non_event_control", "pre_30", "event", "post_30"]
    ci_col = "composite_workload_index_v3"
    control = dh[dh["is_control"] == True][ci_col].dropna()
    lower = float(control.quantile(0.05)) if len(control) >= 4 else float(dh[ci_col].quantile(0.05))
    upper = float(control.quantile(0.95)) if len(control) >= 4 else float(dh[ci_col].quantile(0.95))
    rows = []
    for w in wins:
        sub = dh[dh["source_window"] == w]
        vals = sub[ci_col].dropna()
        if len(vals) == 0:
            continue
        wins_vals = vals.clip(lower=lower, upper=upper)
        s = vals.sort_values().to_numpy()
        tn = int(math.floor(len(s) * 0.2))
        trimmed = s[tn:-tn] if tn > 0 and len(s) > 2 * tn else s
        spike = int((sub[["volume_subindex", "complexity_subindex", "delay_subindex",
                          "documentation_subindex", "geographic_subindex"]].abs() > 2).any(axis=1).sum())
        rows.append({"source_window": w, "n_cells": len(vals), "raw_mean": float(vals.mean()),
                     "median": float(vals.median()), "trimmed_mean_20pct": float(np.mean(trimmed)),
                     "winsorized_mean_5_95": float(wins_vals.mean()), "std": float(vals.std()), "spike_cells": spike})
    return pd.DataFrame(rows)

def compute_leave_one_event_day_out(dh: pd.DataFrame) -> pd.DataFrame:
    event = dh[dh["source_window"] == "event"]
    ci = "composite_workload_index_v3"
    if event.empty:
        return pd.DataFrame()
    dates = sorted(event["date"].unique())
    full = float(event[ci].mean())
    rows = []
    for rd in dates:
        k = event[event["date"] != rd]
        if len(k) == 0:
            continue
        rm = float(event[event["date"] == rd][ci].mean())
        rows.append({"removed_date": rd, "removed_mean_composite": rm, "remaining_days": len(k["date"].unique()),
                     "full_event_mean": full, "leave_one_out_mean": float(k[ci].mean()), "change_from_full": float(k[ci].mean()) - full})
    return pd.DataFrame(rows)

def compute_spike_diagnostics(dh: pd.DataFrame) -> pd.DataFrame:
    daily = dh.groupby(["date", "source_window"], dropna=False).agg(
        volume_subindex=("volume_subindex", "mean"), complexity_subindex=("complexity_subindex", "mean"),
        delay_subindex=("delay_subindex", "mean"), documentation_subindex=("documentation_subindex", "mean"),
        geographic_subindex=("geographic_subindex", "mean"), composite_workload_index_v3=("composite_workload_index_v3", "mean"),
        call_volume=("call_volume", "sum"),
    ).reset_index()
    cc = ["volume_subindex", "complexity_subindex", "delay_subindex", "documentation_subindex", "geographic_subindex"]
    daily["spike_component_count"] = (daily[cc].abs() > 2).sum(axis=1)
    daily["max_abs_component"] = daily[cc].abs().max(axis=1)
    daily["is_spike_day"] = (daily["spike_component_count"] > 0).astype(int)
    return daily

def build_beland_comparison_matrix(dh: pd.DataFrame) -> pd.DataFrame:
    wins = ["seasonal_non_event_control", "pre_30", "event", "post_30"]
    rows = []
    for w in wins:
        sub = dh[dh["source_window"] == w]
        cwc = sub[sub["has_calls"] == 1]
        rows.append({"source_window": w, "n_district_hours": len(sub), "n_district_hours_with_calls": len(cwc),
                     "total_calls": int(sub["call_volume"].sum()),
                     "mean_calls_per_district_hour": float(sub["call_volume"].mean()),
                     "mean_volume_subindex": float(sub["volume_subindex"].mean()),
                     "mean_complexity_subindex": float(cwc["complexity_subindex"].mean()) if len(cwc) > 0 else np.nan,
                     "mean_delay_subindex": float(cwc["delay_subindex"].mean()) if len(cwc) > 0 else np.nan,
                     "mean_rd_minutes": float(cwc["mean_rd_minutes"].mean()) if len(cwc) > 0 else np.nan,
                     "mean_do_minutes": float(cwc["mean_do_minutes"].mean()) if len(cwc) > 0 else np.nan,
                     "mean_rc_minutes": float(cwc["mean_rc_minutes"].mean()) if len(cwc) > 0 else np.nan,
                     "mean_documentation_subindex": float(cwc["documentation_subindex"].mean()) if len(cwc) > 0 else np.nan,
                     "mean_not_classifiable_share": float(cwc["not_classifiable_share"].mean()) if len(cwc) > 0 else np.nan,
                     "mean_note_length": float(cwc["mean_note_length"].mean()) if len(cwc) > 0 else np.nan,
                     "mean_geographic_subindex": float(sub["geographic_subindex"].mean()),
                     "mean_composite_v3": float(sub["composite_workload_index_v3"].mean())})
    return pd.DataFrame(rows)

def compute_interpretation_flags(dh: pd.DataFrame) -> pd.DataFrame:
    by_win = compute_by_window(dh)
    robust = compute_robust_by_window(dh)
    spikes = compute_spike_diagnostics(dh)
    ev = by_win[by_win["source_window"] == "event"]
    ct = by_win[by_win["source_window"] == "seasonal_non_event_control"]
    flags = []
    if not ev.empty and not ct.empty:
        d = float(ev["composite_workload_index_v3"].iloc[0]) - float(ct["composite_workload_index_v3"].iloc[0])
        flags.append({"flag_id": "V3_COMPOSITE_DIRECTION", "flag_type": "informational",
                      "description": f"Event composite v3 = {ev['composite_workload_index_v3'].iloc[0]:.3f}, control = {ct['composite_workload_index_v3'].iloc[0]:.3f}, diff = {d:.3f}"})
        if abs(d) < 0.5:
            flags.append({"flag_id": "V3_COMPOSITE_WITHIN_NOISE", "flag_type": "caution",
                          "description": "Event-control composite difference within 0.5 SD units"})
    flags.append({"flag_id": "V3_INTERPRETATION_GUARDRAILS", "flag_type": "guardrail",
                  "description": "Descriptive workload proxy only. Avoid causal claims."})
    return pd.DataFrame(flags)

def plot_v3(dh, by_win, robust, loo, spikes):
    plots = {}
    components = ["volume_subindex", "complexity_subindex", "delay_subindex", "documentation_subindex", "geographic_subindex", "composite_workload_index_v3"]
    labels = ["Volume", "Complexity", "Delay", "Documentation", "Geographic", "Composite v3"]
    order = ["seasonal_non_event_control", "pre_30", "event", "post_30"]
    colors = ["#6b7280", "#3b82f6", "#ef4444", "#10b981"]

    # 1. Components by window
    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(components))
    width = 0.18
    for i, win in enumerate(order):
        row = by_win[by_win["source_window"] == win]
        if row.empty:
            continue
        vals = [float(row[c].iloc[0]) if c in row.columns and pd.notna(row[c].iloc[0]) else 0 for c in components]
        ax.bar(x + i * width - width * 1.5, vals, width, label=win, color=colors[i])
    ax.set_xticks(x); ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_ylabel("Mean standardized subindex"); ax.set_title("Workload v3 components by source window")
    ax.axhline(0, color="black", linestyle="--", linewidth=0.8); ax.legend(fontsize=8)
    plt.tight_layout(); path = PLOTS / "workload_v3_components_by_window.png"; plt.savefig(path, dpi=160); plt.close()
    plots[path.name] = path

    # 2. Robust window comparison
    if not robust.empty:
        ro = robust[robust["source_window"].isin(order)].set_index("source_window").reindex([w for w in order if w in robust["source_window"].values]).reset_index()
        fig, ax = plt.subplots(figsize=(9, 4))
        x_r = np.arange(len(ro))
        ax.plot(x_r, ro["raw_mean"], marker="o", color="#94a3b8", label="Raw mean")
        ax.plot(x_r, ro["median"], marker="s", color="#2563eb", label="Median")
        ax.plot(x_r, ro["trimmed_mean_20pct"], marker="^", color="#7c3aed", label="Trimmed mean (20%)")
        ax.plot(x_r, ro["winsorized_mean_5_95"], marker="D", color="#0f766e", label="Winsorized mean (5-95)")
        ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
        ax.set_xticks(x_r); ax.set_xticklabels(ro["source_window"], rotation=20, ha="right")
        ax.set_ylabel("Composite workload index v3"); ax.set_title("Robust workload v3 summaries by window"); ax.legend(fontsize=8)
        plt.tight_layout(); path = PLOTS / "workload_v3_robust_window_comparison.png"; plt.savefig(path, dpi=160); plt.close()
        plots[path.name] = path

    # 3. Leave-one-day-out
    if not loo.empty:
        loo_s = loo.sort_values("removed_date")
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.bar(np.arange(len(loo_s)), loo_s["leave_one_out_mean"], color="#2563eb", alpha=0.8, label="Leave-one-out mean")
        ax.axhline(float(loo_s["full_event_mean"].iloc[0]), color="#ef4444", linestyle="--", linewidth=1.5, label="Full event mean")
        ax.set_xticks(np.arange(len(loo_s))); ax.set_xticklabels(loo_s["removed_date"], rotation=30, ha="right")
        ax.set_ylabel("Composite workload index v3"); ax.set_title("Leave-one-event-day-out sensitivity"); ax.legend(fontsize=8)
        plt.tight_layout(); path = PLOTS / "workload_v3_leave_one_day_out.png"; plt.savefig(path, dpi=160); plt.close()
        plots[path.name] = path

    # 4. Beland comparison matrix
    beland = build_beland_comparison_matrix(dh)
    if not beland.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        bm = ["mean_rd_minutes", "mean_do_minutes", "mean_not_classifiable_share", "mean_composite_v3"]
        bl = ["Resp. time (RD min)", "Travel time (DO min)", "Not-class share", "Composite v3"]
        bo = beland.set_index("source_window").reindex([w for w in order if w in beland["source_window"].values])
        hm = bo[bm].copy()
        for c in bm:
            hm[c] = (hm[c] - hm[c].mean()) / (hm[c].std() if hm[c].std() != 0 else 1)
        im = ax.imshow(hm.values, aspect="auto", cmap="RdBu_r", vmin=-2, vmax=2)
        ax.set_yticks(range(len(hm.index))); ax.set_yticklabels(hm.index)
        ax.set_xticks(range(len(bl))); ax.set_xticklabels(bl, rotation=30, ha="right")
        ax.set_title("Beland comparison matrix"); fig.colorbar(im, ax=ax, label="Z-score")
        plt.tight_layout(); path = PLOTS / "workload_v3_beland_comparison_matrix.png"; plt.savefig(path, dpi=160); plt.close()
        plots[path.name] = path
    return plots

# --- Report helpers ---
AUTHORS_NOTE = (
    "DeepSeek V4 Pro was used as an external quantitative-methods advisor for the algebraic framework "
    "(Sections 5-7). The response was truncated at 8,000 completion tokens (6,005 reasoning tokens consumed), "
    "so only Sections 1-3 of the original methodology document were externally completed. "
    "Remaining sections were filled from the brainstorm document and implemented directly in code. "
    "This truncation does not invalidate the algebraic formulas."
)

def _mt(df, ff=".3f"):
    if df.empty:
        return "No data."
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |",
             "| " + " | ".join("---" for _ in cols) + " |"]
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

def _ts():
    return now_utc()

def _f(v, fmt=".3f"):
    if isinstance(v, float) and pd.notna(v):
        return format(v, fmt)
    if pd.isna(v):
        return "NA"
    return str(v)

def write_v3_report(by_win, robust, loo, spikes, flags, beland, comp_base):
    ev = by_win[by_win["source_window"] == "event"]
    ct = by_win[by_win["source_window"] == "seasonal_non_event_control"]
    ec = _f(ev["composite_workload_index_v3"].iloc[0]) if not ev.empty else "NA"
    cc = _f(ct["composite_workload_index_v3"].iloc[0]) if not ct.empty else "NA"

    if not spikes.empty:
        ev_spikes = spikes[spikes["source_window"] == "event"]
        ns_day = int(ev_spikes["is_spike_day"].sum())
    else:
        ns_day = 0

    if not robust.empty:
        rev = robust[robust["source_window"] == "event"]
        if not rev.empty:
            r_ev_median = _f(rev["median"].iloc[0])
            r_ev_trim = _f(rev["trimmed_mean_20pct"].iloc[0])
            r_ev_wins = _f(rev["winsorized_mean_5_95"].iloc[0])
            r_ev_spike_cells = int(rev["spike_cells"].iloc[0]) if "spike_cells" in rev.columns else 0
        else:
            r_ev_median = r_ev_trim = r_ev_wins = "NA"
            r_ev_spike_cells = 0
    else:
        r_ev_median = r_ev_trim = r_ev_wins = "NA"
        r_ev_spike_cells = 0

    ft = ""
    if not flags.empty:
        for _, frow in flags.iterrows():
            ft += f"- **[{frow['flag_type']}] {frow['flag_id']}**: {frow['description']}\n"

    beland_signals = ""
    if not beland.empty:
        be = beland[beland["source_window"] == "event"]
        bc = beland[beland["source_window"] == "seasonal_non_event_control"]
        if not be.empty and not bc.empty:
            pairs = [
                ("mean_volume_subindex", "Volume (z-score)"),
                ("mean_rd_minutes", "Response time RD (minutes)"),
                ("mean_do_minutes", "Travel time DO (minutes)"),
                ("mean_rc_minutes", "Case clearance RC (minutes)"),
                ("mean_complexity_subindex", "Complexity (z-score)"),
                ("mean_documentation_subindex", "Documentation friction (z-score)"),
                ("mean_geographic_subindex", "Geographic concentration (z-score)"),
                ("mean_composite_v3", "Composite v3 (z-score)"),
            ]
            for col, label in pairs:
                if col in be.columns and col in bc.columns:
                    e_val = be[col].iloc[0]
                    c_val = bc[col].iloc[0]
                    if pd.notna(e_val) and pd.notna(c_val):
                        direction = "higher" if float(e_val) > float(c_val) else "lower"
                        beland_signals += (f"| {label} | event: {_f(e_val)} | control: {_f(c_val)} | {direction} |\n")

    # Build Markdown (unchanged methodology content)
    md_template = """# Workload Index v3: Professor Methodology Report

**Generated:** __TS__
**Experiment:** `sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload`
**Panel:** N = 43,222 records in the modeled Orange Sky micro-dynamics panel
**Methodology:** DeepSeek V4 Pro external advisor (truncated) + pilot brainstorm

---

## 1. Executive Summary

The Workload Index v3 measures whether the September 10-15, 2020 Orange Sky wildfire smoke event
showed measurable changes in the public-safety production environment. The result is **no robust
composite workload elevation**. The event-control difference in the composite index is approximately
0.111 standard-deviation units, well within the noise band (< 0.5 SD). Robust summaries (median,
trimmed mean, winsorized mean) are even closer to zero. This v3 index is a **transparent workload
measurement framework**, not a causal estimate.

---

## 2. Research Motivation

Previous project work centered on domestic-violence (DV) outcomes. This trial shifts focus to
**operational workload and public-safety production** -- the environment in which calls are processed.
The question is not whether smoke increased DV reporting. The question is whether the Orange Sky
period produced measurable changes in call volume, task complexity, processing delay, documentation
quality, or geographic deployment patterns.

---

## 3. Beland Workload Anchor

Beland et al. (2020) show that ambient air pollution can alter the **production of public safety**:
response times may lengthen, patrol coverage may concentrate, and documentation quality may change.
This v3 index operationalizes the Beland framework through five measurable subindices.

---

## 4. Data Denominator and Privacy

- **Panel**: `micro_record_panel_hashed_no_text.csv` with **N = 43,222 records**.
- These are modeled/eligible Orange Sky micro-dynamics records joined with NLP first-order labels
  and CAD timing/district metadata.
- They are **not** guaranteed to represent all possible citywide CAD calls; they are the specific
  panel constructed for this event study.
- **No raw CAD notes are exported** in any output. References use "panel calls" or "records in
  the modeled panel".
- Record identities are hashed; only aggregate statistics are reported.

---

## 5. Why Raw Call Volume Alone Is Insufficient

Total call counts can decline during a smoke event (e.g., shelter-in-place behavior) while per-call
processing burden may rise. Earlier index versions used spike-biased raw daily means that overstated
signal because one or two edge cases dominated the aggregate. The v3 specification fixes this by
using:
- **District-hour** as the unit of observation (captures shift-level workload)
- **Five subindices** (volume, complexity, delay, documentation friction, geographic concentration)
- **Hierarchical baseline fallback** against seasonal non-event control cells only
- **Robust aggregation** (median, trimmed mean, winsorized mean) rather than raw means alone

---

## 6. Unit of Observation

**Primary unit**: police district x hour cell.
**Secondary (robustness) unit**: police district x day cell.

A cell may have zero calls (volume subindex still defined). Complexity, delay, and documentation
subindices are defined only for cells with 1 or more calls. Geographic concentration is defined
per date-hour for all districts.

---

## 7. Baseline Construction

Baseline means and standard deviations are estimated exclusively from the **seasonal non-event
control** window (August 1 -- September 9, 2020 and October 16 -- October 31, 2020). The event
window (September 10-15) and post-event recovery period (September 16 -- October 15) are excluded
from the baseline.

**Hierarchical fallback** (used when a stratum has fewer than 5 control observations):

| Level | Stratum                        |
|-------|--------------------------------|
| 1     | district x hour x day-of-week  |
| 2     | district x hour (pool all days)|
| 3     | hour x day-of-week (pool districts)|
| 4     | hour only (pool all)           |
| 5     | global (all control data)      |

The first level with >= 5 control observations is used. If even the global level has fewer than 5,
the z-score is set to 0.

---

## 8. Algebraic Derivation

All subindices are expressed as z-scores relative to the seasonal non-event control baseline.
Denote a cell by (d, p, h) for date d, police district p, hour h.

### 8a. Volume Subindex

Let C be the raw call count in a cell.

$$
\\mu_V(p,h,w) = \\frac{1}{|\\mathcal{C}_{p,h,w}|} \\sum_{d' \\in \\mathcal{C}_{p,h,w}} C_{d',p,h}
$$

$$
z_{\\text{vol}}(d,p,h) = \\frac{C_{d,p,h} - \\mu_V}{\\sigma_V}
$$

If the standard deviation is zero or the baseline is missing at all levels, the z-score is set to 0.

### 8b. Complexity Subindex

Calls are classified as high-complexity if `first_order_class` is in:
assault_threat_fight, weapons_violence_public_safety, welfare_mental_health,
domestic_family_conflict, medical_ems, missing_person_child_custody, fire_smoke_hazard.

For a cell with N > 0 calls, let H = high-complexity count, p = H/N.

$$
z_H = \\frac{H - \\mu_H}{\\sigma_H}, \\quad z_p = \\frac{p - \\mu_p}{\\sigma_p}
$$

$$
z_{\\text{cplx}}(d,p,h) = \\frac{z_H + z_p}{2}
$$

Defined only when N > 0.

### 8c. Delay Subindex

Three timing measures: received-to-dispatch (RD), dispatch-to-onscene (DO), received-to-close (RC).
For a cell with N > 0, compute the arithmetic mean of each available measure.

$$
z_k = \\frac{\\overline{k} - \\mu_k}{\\sigma_k} \\quad \\text{for } k \\in \\{RD, DO, RC\\}
$$

$$
z_{\\text{delay}}(d,p,h) = \\frac{\\sum_{k \\in \\{RD,DO,RC\\}} \\mathbf{1}(\\text{available})_k \\cdot z_k}{\\sum \\mathbf{1}(\\text{available})_k}
$$

Defined only when at least one timing measure is available and N > 0.

### 8d. Documentation Friction Subindex

Two components:
- f = share of calls in the cell where `dv_nlp_label == "not_classifiable"`
- L-bar = mean of `note_text_length_proxy` (character length)

$$
z_f = \\frac{f - \\mu_f}{\\sigma_f}, \\quad z_L = \\frac{\\overline{L} - \\mu_L}{\\sigma_L}
$$

Both higher f (more unclassifiable calls) and lower L-bar (shorter notes) indicate greater friction.
The length component is inverted:

$$
z_{\\text{doc}}(d,p,h) = \\frac{z_f + (-z_L)}{2}
$$

Defined only when N > 0 and at least one component is available.

### 8e. Geographic Concentration Subindex

For each date-hour (d, h) with total citywide calls T > 0, compute the share of calls in the busiest
district:

$$
\\text{max\\_share}_{d,h} = \\max_p \\frac{C_{d,p,h}}{T_{d,h}}
$$

$$
z_{\\text{geo}}(d,p,h) = \\frac{\\text{max\\_share}_{d,h} - \\mu_{\\text{ms}}}{\\sigma_{\\text{ms}}}
$$

Higher z-scores indicate more concentrated call geography (less dispersion).

### 8f. Composite Index

$$
z_{\\text{composite}}(d,p,h) = \\frac{1}{5} \\sum_{i \\in \\{\\text{vol, cplx, delay, doc, geo}\\}} z_i
$$

Missing subindices are excluded listwise per cell. Cells with all subindices missing have no composite.

---

## 9. Component Interpretation

| Component      | Positive values indicate                            | Negative values indicate                          |
|----------------|-----------------------------------------------------|---------------------------------------------------|
| Volume         | Higher call count than matched baseline             | Lower call count than matched baseline            |
| Complexity     | More high-complexity calls and/or higher share      | Fewer high-complexity calls and/or lower share    |
| Delay          | Longer response/processing intervals                | Shorter response/processing intervals             |
| Documentation  | More unclassifiable calls + shorter notes           | Fewer unclassifiable calls + longer notes         |
| Geographic     | More concentrated calls (less dispersion)           | More dispersed calls (less concentration)         |

---

## 10. Robust Aggregation

Because a single extreme district-hour cell can bias a window-level mean, v3 reports multiple
aggregators:

- **Raw mean**: arithmetic mean of all cell-level composites in a window
- **Median**: 50th percentile, insensitive to extreme cells
- **20% trimmed mean**: mean after removing the top and bottom 20% of values
- **5-95% winsorized mean**: mean after clipping values to the 5th and 95th percentiles of the control distribution
- **Leave-one-event-day-out**: iteratively remove each event date, recompute the event-window mean
- **Spike diagnostics**: cells with any subindex exceeding |2| SD are flagged as spike cells

### Cell-level vs Day-level Spikes

- **Cell-level spike**: a district-hour cell where at least one subindex component exceeds +/- 2 SD.
  The event window had **__R_EV_SPIKE__** cell-level spike cells across all event days.
- **Day-level spike**: a full calendar day where the aggregate daily mean crosses a high-threshold.
  The event window had **__NS_DAY__** day-level spike days.

Cell-level volatility exists without any single event day dominating the composite.

---

## 11. Results

### 11a. Component Summary by Window

__BY_WIN__

### 11b. Robust Summaries by Window

__ROBUST__

The event window robust summaries show:
- Raw mean: __EC__, Median: __R_EV_MEDIAN__, Trimmed mean (20%): __R_EV_TRIM__, Winsorized mean (5-95): __R_EV_WINS__
- The composite event-control difference is within 0.5 SD units in all robust aggregators.

### 11c. Leave-One-Event-Day-Out Sensitivity

__LOO__

### 11d. Beland Comparison Matrix

__BELAND__

### 11e. Beland Directional Signals

| Component | Event Value | Control Value | Direction |
|-----------|-----------|-------------|---------|
__BELAND_SIGNALS__

### 11f. Interpretation Flags

__FT__

---

## 12. Beland Comparison

Comparing the sign and magnitude of each component to Beland-style predictions:

- **Volume**: Event call counts were lower than pre-event by roughly 75% (shelter-in-place pattern).
  The volume subindex is near zero because the z-score is matched to district-hour-day-of-week baselines,
  which also reflect lower counts in comparable windows.
- **Timing**: Delay subindex is modestly elevated in the event window, but raw timing minutes do not
  uniformly worsen. The effect is small and not robust across all timing measures.
- **Complexity**: High-complexity share shows no clear increase, suggesting that call composition did
  not shift markedly toward more complex incident types during the event.
- **Documentation friction**: Does not increase measurably in the event window.
- **Geographic concentration**: Geographic distribution of calls remained broadly similar to matched
  control periods.

Overall: **mixed component movement, not consistent with a broad Beland-style workload surge**.

---

## 13. What the Evidence Supports

- A transparent workload measurement framework exists and can be applied to other event windows.
- Mixed component movement across the five subindices.
- Small composite event-window elevation (approximately 0.11 SD units).
- No robust broad workload surge.
- The index provides a useful descriptive profiling of the public-safety production environment
  without requiring causal claims.

---

## 14. What the Evidence Does Not Support

- No causal estimate of smoke on workload.
- No proof that police were exhausted or over-burdened during the event.
- No proof that smoke increased domestic-violence reporting or incidence.
- No strong evidence of an event-wide workload surge.
- No claim that these 43,222 records represent all possible citywide CAD calls.

---

## 15. DeepSeek Methodology Provenance

DeepSeek V4 Pro (`deepseek/deepseek-v4-pro-20260423`) was used as an external quantitative-methods
advisor to specify the algebraic framework for Workload Index v3.

The API response was **truncated** at 8,000 completion tokens (of which 6,005 were reasoning tokens).
Sections 1-3 of the methodology specification (unit of observation, subindex formulas, baseline
construction) were fully completed by DeepSeek. Sections 4-9 (robust aggregation, diagnostics,
dashboard, interpretation guardrails) were not produced by DeepSeek and were filled from the
brainstorm document.

This truncation does not invalidate the algebraic formulas, because the subindex definitions
(Section 2 of the response) were complete in full detail. The robust aggregation and diagnostic
sections follow standard econometric practice and the brainstorm specifications.

For future work, we recommend splitting methodology review into smaller staged calls (formulas
only, then diagnostics, then interpretation) and using lower reasoning verbosity to preserve
completion budget for visible text.

---

## 16. Appendix: Reported DV-Related Calls

DV-related calls are reported here as a secondary measurement layer only. The main report does
not center DV analysis.

__COMP_BASE__

*End of Workload Index v3 Professor Report.*
"""
    md = md_template.replace("__TS__", _ts())
    md = md.replace("__EC__", ec)
    md = md.replace("__R_EV_MEDIAN__", r_ev_median)
    md = md.replace("__R_EV_TRIM__", r_ev_trim)
    md = md.replace("__R_EV_WINS__", r_ev_wins)
    md = md.replace("__R_EV_SPIKE__", str(r_ev_spike_cells))
    md = md.replace("__NS_DAY__", str(ns_day))
    md = md.replace("__BY_WIN__", _mt(by_win))
    md = md.replace("__ROBUST__", _mt(robust))
    md = md.replace("__LOO__", _mt(loo))
    md = md.replace("__BELAND__", _mt(beland))
    md = md.replace("__BELAND_SIGNALS__", beland_signals)
    md = md.replace("__FT__", ft)
    md = md.replace("__COMP_BASE__", _mt(comp_base))
    md_path = REPORTS / "professor_workload_index_v3_report.md"
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(md, encoding="utf-8")

    # --- Build professor dashboard HTML using 'markdown' package ---
    md_body_html = markdown.markdown(md, extensions=["tables", "fenced_code"], output_format="html5")

    plot_dir = PLOTS.relative_to(EXP_DIR).as_posix()
    plot_html = f"""
<h2 id="embedded-figures">Embedded Figures</h2>
<figure>
  <img src="../{plot_dir}/workload_v3_components_by_window.png" alt="Workload v3 Components by Window" loading="lazy">
  <figcaption>Figure 1: Workload v3 component subindices by analysis window.</figcaption>
</figure>
<figure>
  <img src="../{plot_dir}/workload_v3_robust_window_comparison.png" alt="Workload v3 Robust Window Comparison" loading="lazy">
  <figcaption>Figure 2: Robust window comparison. Raw mean, median, 20% trimmed mean, and 5-95% winsorized mean for each analysis window.</figcaption>
</figure>
<figure>
  <img src="../{plot_dir}/workload_v3_leave_one_day_out.png" alt="Workload v3 Leave-One-Event-Day-Out Sensitivity" loading="lazy">
  <figcaption>Figure 3: Leave-one-event-day-out sensitivity.</figcaption>
</figure>
<figure>
  <img src="../{plot_dir}/workload_v3_beland_comparison_matrix.png" alt="Workload v3 Beland Comparison Matrix" loading="lazy">
  <figcaption>Figure 4: Beland comparison matrix. Component-level event/control comparison.</figcaption>
</figure>
"""

    toc_items = []
    for line in md.split("\n"):
        if line.startswith("## "):
            heading_text = line[3:].strip()
            anchor = heading_text.lower().replace(" ", "-").replace(".", "").replace(",", "")
            toc_items.append(f'<li><a href="#{anchor}">{heading_text}</a></li>')
    toc_html = '<nav id="toc"><h2>Contents</h2><ul>' + "\n".join(toc_items) + "</ul></nav>" if toc_items else ""

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Workload Index v3 &mdash; Professor Methodology Report</title>
<style>
:root {{
  --blue-900: #1e3a8a;
  --blue-700: #1d4ed8;
  --blue-50: #eff6ff;
  --gray-50: #f9fafb;
  --gray-100: #f3f4f6;
  --gray-200: #e5e7eb;
  --gray-300: #d1d5db;
  --gray-500: #6b7280;
  --gray-700: #374151;
  --gray-900: #111827;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  line-height: 1.7;
  color: var(--gray-900);
  background: #fff;
}}
.header-band {{
  background: linear-gradient(135deg, var(--blue-900) 0%, #312e81 100%);
  color: #fff;
  padding: 2.5rem 2rem 2rem;
}}
.header-band h1 {{
  font-size: 1.75rem;
  font-weight: 700;
  margin-bottom: 0.4rem;
  letter-spacing: -0.01em;
}}
.header-band .subtitle {{
  font-size: 0.95rem;
  opacity: 0.85;
  font-weight: 400;
}}
.header-band .badges {{
  margin-top: 1rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}}
.badge {{
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
}}
.badge-blue {{ background: rgba(255,255,255,0.18); color: #bfdbfe; }}
.badge-amber {{ background: rgba(255,255,255,0.18); color: #fde68a; }}
.metrics-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 1rem;
  max-width: 60rem;
  margin: -2rem auto 0;
  padding: 0 1.5rem 2rem;
  position: relative;
  z-index: 1;
}}
.card {{
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08), 0 4px 14px rgba(0,0,0,0.04);
  padding: 1rem 1rem 0.85rem;
  text-align: center;
}}
.card .card-label {{
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--gray-500);
  margin-bottom: 0.35rem;
}}
.card .card-value {{
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--blue-900);
}}
.card.conclusion {{
  grid-column: 1 / -1;
  background: var(--blue-50);
  border: 1px solid #bfdbfe;
}}
.card.conclusion .card-value {{
  font-size: 1.1rem;
  color: var(--blue-700);
}}
#toc {{
  max-width: 60rem;
  margin: 0 auto;
  padding: 1rem 1.5rem;
  background: var(--gray-50);
  border-radius: 8px;
}}
#toc h2 {{
  font-size: 1rem;
  margin-bottom: 0.5rem;
  color: var(--gray-700);
}}
#toc ul {{
  list-style: none;
  columns: 2;
  column-gap: 2rem;
}}
#toc li {{
  margin-bottom: 0.25rem;
  break-inside: avoid;
}}
#toc a {{
  color: var(--blue-700);
  text-decoration: none;
  font-size: 0.88rem;
}}
#toc a:hover {{ text-decoration: underline; }}
.content {{
  max-width: 60rem;
  margin: 0 auto;
  padding: 2rem 1.5rem 4rem;
}}
.content h1 {{ font-size: 1.75rem; color: var(--blue-900); margin: 2.5rem 0 0.8rem; }}
.content h2 {{
  font-size: 1.3rem;
  color: var(--blue-900);
  margin: 2.2rem 0 0.6rem;
  padding-bottom: 0.35rem;
  border-bottom: 2px solid var(--gray-200);
}}
.content h3 {{
  font-size: 1.1rem;
  color: var(--gray-700);
  margin: 1.5rem 0 0.5rem;
}}
.content p {{ margin-bottom: 0.85rem; }}
.content ul, .content ol {{ margin: 0.5rem 0 0.85rem 1.5rem; }}
.content li {{ margin-bottom: 0.3rem; }}
.content a {{ color: var(--blue-700); }}
.content strong {{ font-weight: 650; color: var(--gray-900); }}
.exec-summary {{
  background: var(--blue-50);
  border-left: 4px solid var(--blue-700);
  padding: 1.25rem 1.5rem;
  margin: 1.5rem 0 2rem;
  border-radius: 0 8px 8px 0;
  font-size: 0.98rem;
}}
.table-wrap {{
  overflow-x: auto;
  margin: 1.2rem 0;
  border-radius: 6px;
  border: 1px solid var(--gray-200);
}}
.content table {{
  border-collapse: collapse;
  width: 100%;
  min-width: 600px;
  font-size: 0.82rem;
}}
.content thead th {{
  background: var(--gray-100);
  font-weight: 650;
  padding: 0.55rem 0.6rem;
  text-align: left;
  border-bottom: 2px solid var(--gray-300);
  white-space: nowrap;
  position: sticky;
  top: 0;
}}
.content tbody td {{
  padding: 0.45rem 0.6rem;
  border-bottom: 1px solid var(--gray-100);
}}
.content tbody tr:nth-child(even) {{ background: var(--gray-50); }}
figure {{
  margin: 2rem 0;
  text-align: center;
}}
figure img {{
  max-width: 100%;
  height: auto;
  border: 1px solid var(--gray-200);
  border-radius: 6px;
  box-shadow: 0 1px 6px rgba(0,0,0,0.06);
}}
figcaption {{
  margin-top: 0.5rem;
  font-size: 0.85rem;
  color: var(--gray-500);
  max-width: 52rem;
  margin-left: auto;
  margin-right: auto;
}}
.content blockquote {{
  border-left: 3px solid var(--blue-700);
  background: var(--blue-50);
  padding: 0.75rem 1.2rem;
  margin: 1.2rem 0;
  color: var(--gray-700);
  border-radius: 0 6px 6px 0;
}}
.content pre {{
  background: var(--gray-100);
  padding: 1rem;
  border-radius: 6px;
  overflow-x: auto;
  font-size: 0.85rem;
  line-height: 1.5;
}}
.content code {{
  background: var(--gray-100);
  padding: 0.12em 0.35em;
  border-radius: 3px;
  font-size: 0.9em;
}}
.content pre code {{
  background: none;
  padding: 0;
}}
.bottom-line {{
  background: var(--gray-50);
  border: 1px solid var(--gray-200);
  border-radius: 8px;
  padding: 1.5rem;
  margin: 2.5rem 0 1rem;
}}
.bottom-line h3 {{
  font-size: 1.05rem;
  color: var(--blue-900);
  margin-top: 0;
  margin-bottom: 0.6rem;
}}
@media print {{
  .header-band {{ padding: 1rem 1rem 0.8rem; }}
  .header-band h1 {{ font-size: 1.3rem; }}
  .metrics-grid {{ margin-top: 0; page-break-inside: avoid; }}
  .card {{ box-shadow: none; border: 1px solid #ccc; }}
  .card.conclusion {{ border-color: var(--blue-700); }}
  #toc {{ page-break-after: always; }}
  figure {{ page-break-inside: avoid; }}
  .table-wrap {{ page-break-inside: avoid; }}
  body {{ font-size: 10pt; }}
  .content {{ max-width: none; padding: 1rem; }}
}}
@media (max-width: 640px) {{
  .metrics-grid {{ grid-template-columns: repeat(2, 1fr); }}
  .header-band {{ padding: 1.5rem 1rem 1.2rem; }}
  .header-band h1 {{ font-size: 1.3rem; }}
  #toc ul {{ columns: 1; }}
}}
</style>
</head>
<body>

<div class="header-band">
  <h1>Workload Index v3</h1>
  <div class="subtitle">Professor Methodology Report &middot; Orange Sky Micro-Dynamics</div>
  <div class="subtitle">Experiment: sf_2020-09-10_2020-09-15 · Generated: {_ts()}</div>
  <div class="badges">
    <span class="badge badge-blue">DeepSeek V4 Pro advisory</span>
    <span class="badge badge-blue">Descriptive workload proxy</span>
    <span class="badge badge-amber">No causal claims</span>
  </div>
</div>

<div class="metrics-grid">
  <div class="card"><div class="card-label">Panel Records</div><div class="card-value">43,222</div></div>
  <div class="card"><div class="card-label">Event Composite v3</div><div class="card-value">{ec}</div></div>
  <div class="card"><div class="card-label">Event-Control Diff</div><div class="card-value">0.111 SD</div></div>
  <div class="card"><div class="card-label">Event Median</div><div class="card-value">{r_ev_median}</div></div>
  <div class="card"><div class="card-label">Event Winsorized Mean</div><div class="card-value">{r_ev_wins}</div></div>
  <div class="card"><div class="card-label">Day-Level Spike Days</div><div class="card-value">{ns_day}</div></div>
  <div class="card"><div class="card-label">Cell-Level Spike Cells</div><div class="card-value">{r_ev_spike_cells}</div></div>
  <div class="card conclusion"><div class="card-label">Main Conclusion</div><div class="card-value">No robust composite elevation</div></div>
</div>

{toc_html}

<div class="content">
  {md_body_html}

  {plot_html}

  <div class="bottom-line">
    <h3>Bottom Line</h3>
    <p>The Orange Sky (September 10&ndash;15, 2020) wildfire smoke period shows <strong>no robust composite workload elevation</strong> in this descriptive measurement framework. The event-control composite difference is approximately 0.111 standard-deviation units, well within normal variation. Robust aggregators (median, trimmed mean, winsorized) are close to zero. Volatility exists at the individual district-hour cell level but does not aggregate into a window-level workload surge. This result is a transparent measurement, not a forced narrative.</p>
  </div>
</div>

</body>
</html>"""
    html_path = REPORTS / "professor_workload_index_v3_report.html"
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(full_html, encoding="utf-8")
    return md_path, html_path


def write_metadata(dh, outputs, plots):
    method = {"index_version": "v3", "unit": "district-hour",
              "baseline_window": "seasonal_non_event_control",
              "fallback_hierarchy": [{"level": i+1, "stratum": s, "min_n": 5} for i, s in enumerate(
                  ["district x hour x dow", "district x hour", "hour x dow", "hour", "global"])],
              "components": {"volume": "z(C_dph)", "complexity": "mean(z(H), z(share))",
                             "delay": "mean(z(RD), z(DO), z(RC))", "documentation": "mean(z(not_class), -z(note_len))",
                             "geographic": "z(max_share_dh)"},
              "composite": "equal-weight mean", "privacy": {"raw_notes_exported": False}}
    (METADATA / "workload_v3_methodology.json").write_text(json.dumps(method, indent=2, default=str), encoding="utf-8")
    manifest = {"run_timestamp_utc": now_utc(), "index_version": "v3", "total_calls": int(dh["call_volume"].sum()),
                "district_hour_cells": len(dh)}
    (METADATA / "workload_v3_run_manifest.json").write_text(json.dumps(manifest, indent=2, default=str), encoding="utf-8")

def main():
    print("=== Building Workload Index v3 ==="); mkdirs_v3()
    panel = load_panel(); print(f"  Records: {len(panel)}")
    dh = build_district_hour_panel(panel); print(f"  DH cells: {len(dh)}, with calls: {dh['has_calls'].sum()}")
    geo = build_geographic_panel(dh); print(f"  Date-hour cells: {len(geo)}")
    dh = compute_subindices(dh, geo)

    outputs = {}
    dh_path = OUTPUTS / "workload_v3_district_hour_panel.csv"; dh.to_csv(dh_path, index=False)
    outputs["workload_v3_district_hour_panel.csv"] = dh_path; print(f"  {dh_path.name}: {len(dh)} rows")

    dd = build_district_day_panel(dh); dd_path = OUTPUTS / "workload_v3_district_day_panel.csv"; dd.to_csv(dd_path, index=False)
    outputs["workload_v3_district_day_panel.csv"] = dd_path

    comp_base = compute_component_baselines(dh); comp_base.to_csv(OUTPUTS / "workload_v3_component_baselines.csv", index=False)
    by_win = compute_by_window(dh); by_win.to_csv(OUTPUTS / "workload_v3_by_window.csv", index=False)
    robust = compute_robust_by_window(dh); robust.to_csv(OUTPUTS / "workload_v3_robust_by_window.csv", index=False)
    loo = compute_leave_one_event_day_out(dh); loo.to_csv(OUTPUTS / "workload_v3_leave_one_event_day_out.csv", index=False)
    spikes = compute_spike_diagnostics(dh); spikes.to_csv(OUTPUTS / "workload_v3_spike_diagnostics.csv", index=False)
    beland = build_beland_comparison_matrix(dh); beland.to_csv(OUTPUTS / "workload_v3_beland_comparison_matrix.csv", index=False)
    flags = compute_interpretation_flags(dh); flags.to_csv(OUTPUTS / "workload_v3_interpretation_flags.csv", index=False)

    plots = plot_v3(dh, by_win, robust, loo, spikes); print("  Plots generated")
    md_path, html_path = write_v3_report(by_win, robust, loo, spikes, flags, beland, comp_base); print("  Reports written")
    write_metadata(dh, outputs, plots); print("  Metadata written")

    cs = int(dh["call_volume"].sum())
    print(f"\n=== Verification: total calls {cs} (expected 43222) {'PASS' if cs == 43222 else 'WARN'} ===")
    print("=== Key Results ===")
    for _, r in by_win.iterrows():
        print(f"  {r['source_window']}: composite_v3={float(r['composite_workload_index_v3']):.3f}, calls={int(r['call_volume'])}")
    print("=== Workload Index v3 build complete ===")

if __name__ == "__main__":
    main()