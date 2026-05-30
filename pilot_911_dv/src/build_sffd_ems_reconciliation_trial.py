#!/usr/bin/env python3
"""Build the SFFD/EMS reconciliation trial for the Orange Sky window.

The trial pairs the already cached SFPD CAD stream (`2zdj-bwza`) with the
parallel Fire/EMS CAD stream (`nuek-vuh3`) to test whether medical-dispatch
activity moves differently from police call volume around September 2020.

All public-safety outcomes are administrative dispatch records / reported
public calls for service, not incidence measures.
"""

from __future__ import annotations

import hashlib
import json
import math
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2020-08-01_2020-10-15_sffd-ems-reconciliation"
DATA_RAW = EXPERIMENT_DIR / "data" / "raw"
DATA_PROCESSED = EXPERIMENT_DIR / "data" / "processed"
OUTPUTS = EXPERIMENT_DIR / "outputs"
TABLES = OUTPUTS / "tables"
OUTPUT_PLOTS = OUTPUTS / "plots"
PLOTS = EXPERIMENT_DIR / "plots"
METADATA = EXPERIMENT_DIR / "metadata"
NOTEBOOKS = EXPERIMENT_DIR / "notebooks"
DATA_INTERIM = EXPERIMENT_DIR / "data" / "interim"
REPORTS = EXPERIMENT_DIR / "reports"
SOURCE_EMS_DIR = PROJECT_ROOT / "source_data" / "socrata" / "sf_nuek-vuh3" / "2020"
SOURCE_POLICE_PATH = (
    PROJECT_ROOT
    / "source_data"
    / "socrata"
    / "sf_2zdj-bwza"
    / "2020"
    / "calls_2020-08-01_2020-10-15.json"
)
EMS_CACHE_PATH = SOURCE_EMS_DIR / "calls_2020-08-01_2020-10-15_minimal.json"
EMS_MANIFEST_PATH = SOURCE_EMS_DIR / "manifest_2020-08-01_2020-10-15_minimal.json"
NOAA_2020_PATH = PROJECT_ROOT / "source_data" / "noaa_weather" / "USW00023234" / "2020" / "sfo_weather_2020.json"

SFFD_URL = "https://data.sfgov.org/resource/nuek-vuh3.json"
SFPD_URL = "https://data.sfgov.org/resource/2zdj-bwza.json"
START_DATE = pd.Timestamp("2020-08-01")
END_DATE = pd.Timestamp("2020-10-15")
EVENT_START = pd.Timestamp("2020-09-10")
EVENT_END = pd.Timestamp("2020-09-14")
PLOT_START = pd.Timestamp("2020-08-15")
PLOT_END = pd.Timestamp("2020-09-30")

EMS_FIELDS = [
    "call_number",
    "incident_number",
    "call_type",
    "call_date",
    "received_dttm",
    "dispatch_dttm",
    "available_dttm",
    "unit_id",
    "unit_type",
    "call_type_group",
    "priority",
    "final_priority",
    "unit_sequence_in_call_dispatch",
    "data_as_of",
    "data_loaded_at",
]
MEDICAL_RESPIRATORY_TYPES = {
    "medical incident",
    "respiratory distress",
    "alarms",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def mkdirs() -> None:
    for path in [
        DATA_RAW,
        DATA_INTERIM,
        DATA_PROCESSED,
        TABLES,
        OUTPUT_PLOTS,
        PLOTS,
        METADATA,
        NOTEBOOKS,
        REPORTS,
        SOURCE_EMS_DIR,
    ]:
        path.mkdir(parents=True, exist_ok=True)


def socrata_fetch_all(url: str, query: dict[str, str], cache_path: Path) -> list[dict[str, Any]]:
    if cache_path.exists():
        with cache_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    rows: list[dict[str, Any]] = []
    offset = 0
    limit = 50000
    while True:
        params = dict(query)
        params["$limit"] = str(limit)
        params["$offset"] = str(offset)
        request_url = f"{url}?{urllib.parse.urlencode(params)}"
        with urllib.request.urlopen(request_url, timeout=300) as response:
            chunk = json.loads(response.read().decode("utf-8"))
        if not chunk:
            break
        rows.extend(chunk)
        if len(chunk) < limit:
            break
        offset += limit

    with cache_path.open("w", encoding="utf-8") as handle:
        json.dump(rows, handle, ensure_ascii=False)
    return rows


def write_ems_manifest(row_count: int) -> None:
    manifest = {
        "source_url": SFFD_URL,
        "about_data_url": "https://data.sfgov.org/Public-Safety/Fire-Department-and-Emergency-Medical-Services-Dis/nuek-vuh3/about_data",
        "query_parameters": {
            "$select": ",".join(EMS_FIELDS),
            "$where": "call_date >= '2020-08-01T00:00:00' and call_date <= '2020-10-15T23:59:59'",
            "$order": "call_date,call_number",
        },
        "download_timestamp_utc": now_utc(),
        "row_count": row_count,
        "file_size_bytes": EMS_CACHE_PATH.stat().st_size,
        "sha256_hash": sha256_file(EMS_CACHE_PATH),
        "downloader_script": "build_sffd_ems_reconciliation_trial.py",
        "api_limit_notes": "Minimal SFFD/EMS field extract for the 2020-08-01 to 2020-10-15 reconciliation trial.",
    }
    EMS_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def load_or_download_ems() -> pd.DataFrame:
    query = {
        "$select": ",".join(EMS_FIELDS),
        "$where": "call_date >= '2020-08-01T00:00:00' and call_date <= '2020-10-15T23:59:59'",
        "$order": "call_date,call_number",
    }
    rows = socrata_fetch_all(SFFD_URL, query, EMS_CACHE_PATH)
    if not EMS_MANIFEST_PATH.exists():
        write_ems_manifest(len(rows))
    return pd.DataFrame(rows)


def load_police() -> pd.DataFrame:
    with SOURCE_POLICE_PATH.open("r", encoding="utf-8") as handle:
        rows = json.load(handle)
    return pd.DataFrame(rows)


def load_weather() -> pd.DataFrame:
    if not NOAA_2020_PATH.exists():
        return pd.DataFrame()
    with NOAA_2020_PATH.open("r", encoding="utf-8") as handle:
        rows = json.load(handle)
    df = pd.DataFrame(rows)
    if df.empty or "DATE" not in df.columns:
        return pd.DataFrame()
    df["date"] = pd.to_datetime(df["DATE"], errors="coerce").dt.normalize()
    # NOAA daily summary temperatures are stored in tenths of degrees Celsius.
    for col in ["TMAX", "TMIN", "AWBT", "ADPT"]:
        if col in df.columns:
            df[f"{col.lower()}_c"] = pd.to_numeric(df[col].astype(str).str.strip(), errors="coerce") / 10.0
            df[f"{col.lower()}_f"] = df[f"{col.lower()}_c"] * 9.0 / 5.0 + 32.0
    keep = ["date"] + [c for c in df.columns if c.endswith("_c") or c.endswith("_f")]
    return df[keep].dropna(subset=["date"])


def date_spine() -> pd.DataFrame:
    df = pd.DataFrame({"date": pd.date_range(START_DATE, END_DATE, freq="D")})
    df["day_of_week"] = df["date"].dt.day_name()
    df["pre_event"] = (df["date"] < EVENT_START).astype(int)
    df["event_window"] = ((df["date"] >= EVENT_START) & (df["date"] <= EVENT_END)).astype(int)
    df["post_event"] = (df["date"] > EVENT_END).astype(int)
    return df


def build_police_daily(police: pd.DataFrame) -> pd.DataFrame:
    df = police.copy()
    df["date"] = pd.to_datetime(df["received_datetime"], errors="coerce").dt.normalize()
    df = df[(df["date"] >= START_DATE) & (df["date"] <= END_DATE)]
    call_id = "cad_number" if "cad_number" in df.columns else None
    if call_id:
        daily = df.groupby("date")[call_id].nunique().reset_index(name="total_daily_police_calls")
        row_counts = df.groupby("date").size().reset_index(name="police_row_count")
        daily = daily.merge(row_counts, on="date", how="left")
    else:
        daily = df.groupby("date").size().reset_index(name="total_daily_police_calls")
        daily["police_row_count"] = daily["total_daily_police_calls"]
    return daily


def build_ems_daily(ems: pd.DataFrame) -> pd.DataFrame:
    df = ems.copy()
    df["date"] = pd.to_datetime(df["call_date"], errors="coerce").dt.normalize()
    df = df[(df["date"] >= START_DATE) & (df["date"] <= END_DATE)]
    df["call_type_norm"] = df["call_type"].fillna("").str.strip().str.lower()
    df["is_medical_respiratory"] = df["call_type_norm"].isin(MEDICAL_RESPIRATORY_TYPES)

    calls = df.dropna(subset=["call_number"]).drop_duplicates("call_number").copy()
    calls["is_medical_respiratory"] = calls["call_type_norm"].isin(MEDICAL_RESPIRATORY_TYPES)

    total_calls = calls.groupby("date")["call_number"].nunique().reset_index(name="total_daily_ems_calls")
    med_calls = (
        calls[calls["is_medical_respiratory"]]
        .groupby("date")["call_number"]
        .nunique()
        .reset_index(name="medical_respiratory_calls")
    )
    row_counts = df.groupby("date").size().reset_index(name="ems_unit_response_rows")
    med_rows = (
        df[df["is_medical_respiratory"]]
        .groupby("date")
        .size()
        .reset_index(name="medical_respiratory_unit_response_rows")
    )
    out = total_calls.merge(med_calls, on="date", how="left")
    out = out.merge(row_counts, on="date", how="left").merge(med_rows, on="date", how="left")
    for col in ["medical_respiratory_calls", "ems_unit_response_rows", "medical_respiratory_unit_response_rows"]:
        out[col] = out[col].fillna(0).astype(int)
    return out


def build_daily_panel(police: pd.DataFrame, ems: pd.DataFrame) -> pd.DataFrame:
    panel = date_spine()
    panel = panel.merge(build_police_daily(police), on="date", how="left")
    panel = panel.merge(build_ems_daily(ems), on="date", how="left")
    count_cols = [
        "total_daily_police_calls",
        "police_row_count",
        "total_daily_ems_calls",
        "medical_respiratory_calls",
        "ems_unit_response_rows",
        "medical_respiratory_unit_response_rows",
    ]
    for col in count_cols:
        panel[col] = panel[col].fillna(0).astype(int)
    return panel


def assign_window(date: pd.Timestamp) -> str:
    if pd.isna(date):
        return "unknown"
    if date < EVENT_START:
        return "pre_event"
    if EVENT_START <= date <= EVENT_END:
        return "event_window"
    return "post_event"


def build_ems_call_level(ems: pd.DataFrame) -> pd.DataFrame:
    df = ems.copy()
    df["date"] = pd.to_datetime(df["call_date"], errors="coerce").dt.normalize()
    df["received_dt"] = pd.to_datetime(df["received_dttm"], errors="coerce")
    df = df[(df["date"] >= START_DATE) & (df["date"] <= END_DATE)]
    df["call_type_norm"] = df["call_type"].fillna("").str.strip().str.lower()
    df["is_medical_respiratory"] = df["call_type_norm"].isin(MEDICAL_RESPIRATORY_TYPES)
    grouped = df.groupby("call_number", dropna=True)
    call_level = grouped.agg(
        date=("date", "first"),
        received_dt=("received_dt", "min"),
        call_type=("call_type", "first"),
        call_type_group=("call_type_group", "first"),
        unit_response_rows=("unit_id", "size"),
        unique_units=("unit_id", "nunique"),
        is_medical_respiratory=("is_medical_respiratory", "max"),
        had_transport_time=("transport_dttm", "count") if "transport_dttm" in df.columns else ("unit_id", "size"),
    ).reset_index()
    if "transport_dttm" not in df.columns:
        call_level["had_transport_time"] = np.nan
    call_level["window"] = call_level["date"].apply(assign_window)
    return call_level


def build_bundling_diagnostics(ems: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    calls = build_ems_call_level(ems)
    daily = calls.groupby(["date", "window"], dropna=False).agg(
        ems_calls=("call_number", "nunique"),
        ems_unit_response_rows=("unit_response_rows", "sum"),
        mean_rows_per_call=("unit_response_rows", "mean"),
        median_rows_per_call=("unit_response_rows", "median"),
        p90_rows_per_call=("unit_response_rows", lambda s: float(s.quantile(0.90))),
        max_rows_per_call=("unit_response_rows", "max"),
        mean_unique_units_per_call=("unique_units", "mean"),
        medical_respiratory_calls=("is_medical_respiratory", "sum"),
        medical_respiratory_mean_rows_per_call=(
            "unit_response_rows",
            lambda s: float(s[calls.loc[s.index, "is_medical_respiratory"].astype(bool)].mean())
            if bool(calls.loc[s.index, "is_medical_respiratory"].any())
            else np.nan,
        ),
    ).reset_index()
    window = daily.groupby("window", dropna=False).agg(
        n_days=("date", "nunique"),
        mean_ems_calls=("ems_calls", "mean"),
        mean_unit_response_rows=("ems_unit_response_rows", "mean"),
        mean_rows_per_call=("mean_rows_per_call", "mean"),
        mean_p90_rows_per_call=("p90_rows_per_call", "mean"),
        max_rows_per_call=("max_rows_per_call", "max"),
        mean_unique_units_per_call=("mean_unique_units_per_call", "mean"),
        mean_medical_respiratory_rows_per_call=("medical_respiratory_mean_rows_per_call", "mean"),
    ).reset_index()
    order = {"pre_event": 0, "event_window": 1, "post_event": 2}
    window["_order"] = window["window"].map(order).fillna(99)
    window = window.sort_values("_order").drop(columns="_order")
    return daily, window


def build_hourly_panel(police: pd.DataFrame, ems: pd.DataFrame) -> pd.DataFrame:
    police_df = police.copy()
    police_df["received_dt"] = pd.to_datetime(police_df["received_datetime"], errors="coerce")
    police_df = police_df.dropna(subset=["received_dt"])
    police_df = police_df[
        (police_df["received_dt"] >= START_DATE)
        & (police_df["received_dt"] < END_DATE + pd.Timedelta(days=1))
    ]
    police_df["hour"] = police_df["received_dt"].dt.floor("h")

    ems_df = ems.copy()
    ems_df["received_dt"] = pd.to_datetime(ems_df["received_dttm"], errors="coerce")
    ems_df["call_type_norm"] = ems_df["call_type"].fillna("").str.strip().str.lower()
    ems_df["is_medical_respiratory"] = ems_df["call_type_norm"].isin(MEDICAL_RESPIRATORY_TYPES)
    ems_df = ems_df.dropna(subset=["received_dt"])
    ems_df = ems_df[
        (ems_df["received_dt"] >= START_DATE)
        & (ems_df["received_dt"] < END_DATE + pd.Timedelta(days=1))
    ]
    ems_df["hour"] = ems_df["received_dt"].dt.floor("h")
    ems_calls = ems_df.drop_duplicates("call_number")

    spine = pd.DataFrame({"hour": pd.date_range(START_DATE, END_DATE + pd.Timedelta(hours=23), freq="h")})
    police_hour = (
        police_df.groupby("hour")["cad_number"].nunique().reset_index(name="police_calls")
        if "cad_number" in police_df.columns
        else police_df.groupby("hour").size().reset_index(name="police_calls")
    )
    ems_hour = ems_calls.groupby("hour")["call_number"].nunique().reset_index(name="ems_calls")
    ems_rows_hour = ems_df.groupby("hour").size().reset_index(name="ems_unit_response_rows")
    med_hour = (
        ems_calls[ems_calls["is_medical_respiratory"]]
        .groupby("hour")["call_number"]
        .nunique()
        .reset_index(name="medical_respiratory_calls")
    )
    out = spine.merge(police_hour, on="hour", how="left")
    out = out.merge(ems_hour, on="hour", how="left")
    out = out.merge(ems_rows_hour, on="hour", how="left")
    out = out.merge(med_hour, on="hour", how="left")
    for col in ["police_calls", "ems_calls", "ems_unit_response_rows", "medical_respiratory_calls"]:
        out[col] = out[col].fillna(0).astype(int)
    out["combined_calls"] = out["police_calls"] + out["ems_calls"]
    out["combined_admin_rows"] = out["police_calls"] + out["ems_unit_response_rows"]
    out["date"] = out["hour"].dt.normalize()
    out["hour_of_day"] = out["hour"].dt.hour
    out["window"] = out["date"].apply(assign_window)
    return out


def build_hourly_saturation_summary(hourly: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for window, sub in hourly.groupby("window", dropna=False):
        if sub.empty:
            continue
        for metric in ["combined_calls", "combined_admin_rows", "police_calls", "ems_calls", "ems_unit_response_rows"]:
            vals = sub[metric].astype(float)
            rows.append(
                {
                    "window": window,
                    "metric": metric,
                    "n_hours": len(vals),
                    "mean": vals.mean(),
                    "sd": vals.std(ddof=1),
                    "coefficient_of_variation": vals.std(ddof=1) / vals.mean() if vals.mean() else np.nan,
                    "p90": vals.quantile(0.90),
                    "p95": vals.quantile(0.95),
                    "max": vals.max(),
                    "share_hours_at_95pct_of_window_max": (vals >= vals.max() * 0.95).mean() if vals.max() else np.nan,
                }
            )
    out = pd.DataFrame(rows)
    order = {"pre_event": 0, "event_window": 1, "post_event": 2}
    out["_order"] = out["window"].map(order).fillna(99)
    return out.sort_values(["_order", "metric"]).drop(columns="_order")


def build_weather_context(weather: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    if weather.empty:
        return pd.DataFrame(), pd.DataFrame()
    df = date_spine().merge(weather, on="date", how="left")
    df["window"] = df["date"].apply(assign_window)
    df["heat_reference_window"] = np.where(
        (df["date"] >= pd.Timestamp("2020-09-05")) & (df["date"] <= pd.Timestamp("2020-09-09")),
        "sep_05_09_heat_reference",
        df["window"],
    )
    summary = df.groupby("heat_reference_window", dropna=False).agg(
        n_days=("date", "nunique"),
        mean_tmax_c=("tmax_c", "mean"),
        mean_tmax_f=("tmax_f", "mean"),
        max_tmax_c=("tmax_c", "max"),
        max_tmax_f=("tmax_f", "max"),
        mean_tmin_c=("tmin_c", "mean"),
        mean_tmin_f=("tmin_f", "mean"),
    ).reset_index()
    order = {
        "pre_event": 0,
        "sep_05_09_heat_reference": 1,
        "event_window": 2,
        "post_event": 3,
    }
    summary["_order"] = summary["heat_reference_window"].map(order).fillna(99)
    summary = summary.sort_values("_order").drop(columns="_order")
    return df, summary


def fit_ols(panel: pd.DataFrame, outcome: str, label: str) -> list[dict[str, Any]]:
    df = panel.dropna(subset=[outcome]).copy()
    y = pd.to_numeric(df[outcome], errors="coerce")
    X = df[["pre_event", "event_window", "post_event"]].astype(float)
    dow = pd.get_dummies(df["day_of_week"], prefix="dow", drop_first=True, dtype=float)
    X = pd.concat([X, dow], axis=1)
    model = sm.OLS(y, X).fit(cov_type="HC1")

    rows: list[dict[str, Any]] = []
    for term in model.params.index:
        rows.append(
            {
                "outcome": outcome,
                "outcome_label": label,
                "term": term,
                "estimate": float(model.params[term]),
                "robust_se": float(model.bse[term]),
                "t_value": float(model.tvalues[term]),
                "p_value": float(model.pvalues[term]),
                "n_obs": int(model.nobs),
                "r_squared": float(model.rsquared),
                "standard_error_type": "HC1",
                "model": "OLS: outcome ~ 0 + pre_event + event_window + post_event + day_of_week fixed effects",
            }
        )
    return rows


def run_regressions(panel: pd.DataFrame) -> pd.DataFrame:
    outcomes = {
        "total_daily_police_calls": "Total daily police reported public calls for service",
        "total_daily_ems_calls": "Total daily Fire/EMS reported public calls for service",
        "medical_respiratory_calls": "Medical/respiratory Fire/EMS reported public calls for service",
    }
    rows: list[dict[str, Any]] = []
    for outcome, label in outcomes.items():
        rows.extend(fit_ols(panel, outcome, label))
    return pd.DataFrame(rows)


def plot_scissors(panel: pd.DataFrame) -> None:
    df = panel[(panel["date"] >= PLOT_START) & (panel["date"] <= PLOT_END)].copy()
    fig, ax1 = plt.subplots(figsize=(13, 7))
    ax2 = ax1.twinx()

    police_line = ax1.plot(
        df["date"],
        df["total_daily_police_calls"],
        color="#234f9a",
        linewidth=2.4,
        label="Police reported calls for service",
    )
    ems_line = ax2.plot(
        df["date"],
        df["medical_respiratory_calls"],
        color="#b13f2b",
        linewidth=2.4,
        label="Medical/respiratory Fire/EMS reported calls",
    )

    ax1.axvspan(EVENT_START, EVENT_END + pd.Timedelta(days=1), color="#f2c94c", alpha=0.25)
    ax1.set_title("Cross-Stream Public-Safety Dispatch Records Around Orange Sky", fontsize=15, pad=14)
    ax1.set_ylabel("Police reported calls for service", color="#234f9a")
    ax2.set_ylabel("Medical/respiratory Fire/EMS reported calls for service", color="#b13f2b")
    ax1.set_xlabel("Calendar date")
    ax1.tick_params(axis="y", labelcolor="#234f9a")
    ax2.tick_params(axis="y", labelcolor="#b13f2b")
    ax1.grid(axis="y", alpha=0.25)
    ax1.text(
        EVENT_START + pd.Timedelta(days=0.2),
        ax1.get_ylim()[1] * 0.98,
        "Sep 10-14 event window",
        va="top",
        fontsize=10,
        color="#5f4b00",
    )

    lines = police_line + ems_line
    labels = [line.get_label() for line in lines]
    ax1.legend(lines, labels, loc="upper left", frameon=False)
    fig.autofmt_xdate()
    fig.tight_layout()
    for path in [
        OUTPUT_PLOTS / "scissors_infrastructure_control.png",
        PLOTS / "scissors_infrastructure_control.png",
    ]:
        fig.savefig(path, dpi=300)
    plt.close(fig)


def plot_hourly_saturation(hourly: pd.DataFrame) -> None:
    df = hourly[(hourly["hour"] >= PLOT_START) & (hourly["hour"] < PLOT_END + pd.Timedelta(days=1))].copy()
    fig, ax = plt.subplots(figsize=(14, 6.5))
    ax.plot(df["hour"], df["combined_calls"], color="#3a3a3a", linewidth=1.8, label="Police + Fire/EMS call-level records")
    ax.plot(
        df["hour"],
        df["combined_admin_rows"],
        color="#8a4f15",
        linewidth=1.4,
        alpha=0.8,
        label="Police calls + Fire/EMS unit-response rows",
    )
    ax.axvspan(EVENT_START, EVENT_END + pd.Timedelta(days=1), color="#f2c94c", alpha=0.25)
    ax.set_title("Hourly Administrative Dispatch Records Around Orange Sky", fontsize=15, pad=12)
    ax.set_ylabel("Hourly administrative record count")
    ax.set_xlabel("Calendar hour")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper left", frameon=False)
    fig.autofmt_xdate()
    fig.tight_layout()
    for path in [
        OUTPUT_PLOTS / "hourly_combined_saturation_diagnostic.png",
        PLOTS / "hourly_combined_saturation_diagnostic.png",
    ]:
        fig.savefig(path, dpi=300)
    plt.close(fig)


def summarize_panel(panel: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, mask in {
        "pre_event": panel["pre_event"] == 1,
        "event_window": panel["event_window"] == 1,
        "post_event": panel["post_event"] == 1,
    }.items():
        sub = panel[mask]
        rows.append(
            {
                "window": name,
                "start_date": sub["date"].min().date().isoformat(),
                "end_date": sub["date"].max().date().isoformat(),
                "n_days": len(sub),
                "mean_police_reported_calls": sub["total_daily_police_calls"].mean(),
                "mean_ems_reported_calls": sub["total_daily_ems_calls"].mean(),
                "mean_medical_respiratory_ems_reported_calls": sub["medical_respiratory_calls"].mean(),
                "mean_ems_unit_response_rows": sub["ems_unit_response_rows"].mean(),
                "mean_medical_respiratory_unit_response_rows": sub[
                    "medical_respiratory_unit_response_rows"
                ].mean(),
            }
        )
    return pd.DataFrame(rows)


def write_diagnostics_report(
    summary: pd.DataFrame,
    bundling_window: pd.DataFrame,
    hourly_summary: pd.DataFrame,
    weather_summary: pd.DataFrame,
) -> None:
    lines = [
        "# SFFD/EMS Diagnostics Extension",
        "",
        "This report extends the first SFFD/EMS reconciliation trial with internal diagnostics suggested by the external critique.",
        "",
        "All outcomes remain administrative dispatch records or reported public calls for service, not incidence measures.",
        "",
        "## Window Means",
        "",
        summary.to_markdown(index=False),
        "",
        "## Incident Bundling Diagnostic",
        "",
        "Fire/EMS records are unit-response rows. If the event window had more response rows per unique DEM `call_number`, that would be consistent with more bundled unit burden per logged incident.",
        "",
        bundling_window.to_markdown(index=False),
        "",
        "## Hourly Saturation Shape",
        "",
        "This table summarizes whether combined hourly administrative records flatten near a window-specific ceiling. It is descriptive only; actual 911 trunk-line saturation requires DEM switchboard data.",
        "",
        hourly_summary.to_markdown(index=False),
        "",
        "## Weather Context",
        "",
        "SFO NOAA daily temperatures provide a local ground-weather check for the suggested cooling/solar-shield mechanism. The September 5-9 heat-reference window is shown separately from the broader pre-event period.",
        "",
        weather_summary.to_markdown(index=False) if not weather_summary.empty else "NOAA weather cache unavailable.",
        "",
        "## External-Data Limits",
        "",
        "- Mobility-freeze claims require a mobility source and are not tested here.",
        "- OEHHA, emergency-department, or hospital-utilization claims require external health data and are not tested here.",
        "- Switchboard saturation cannot be verified from CAD records alone because unanswered or dropped calls do not create CAD rows.",
    ]
    (REPORTS / "sffd_ems_diagnostics_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_config_and_docs(
    panel: pd.DataFrame,
    regression: pd.DataFrame,
    summary: pd.DataFrame,
    bundling_window: pd.DataFrame,
    hourly_summary: pd.DataFrame,
    weather_summary: pd.DataFrame,
) -> None:
    config = {
        "experiment_id": EXPERIMENT_DIR.name,
        "start_date": START_DATE.date().isoformat(),
        "end_date": END_DATE.date().isoformat(),
        "temporal_envelope": {
            "start_date": START_DATE.date().isoformat(),
            "end_date": END_DATE.date().isoformat(),
            "event_start": EVENT_START.date().isoformat(),
            "event_end": EVENT_END.date().isoformat(),
            "note": "Uses the incoming SFFD/EMS framework's Sep 10-14 window; older Orange Sky code often used Sep 10-15.",
        },
        "source_datasets": [
            {
                "name": "SF Law Enforcement Dispatched Calls for Service - Closed",
                "socrata_id": "2zdj-bwza",
                "cache_path": str(SOURCE_POLICE_PATH.relative_to(PROJECT_ROOT)),
            },
            {
                "name": "Fire Department and Emergency Medical Services Dispatched Calls for Service",
                "socrata_id": "nuek-vuh3",
                "cache_path": str(EMS_CACHE_PATH.relative_to(PROJECT_ROOT)),
            },
        ],
        "primary_identifier": {
            "police": "cad_number",
            "fire_ems": "call_number",
            "interpretation": "call-level metrics de-duplicate response rows by DEM call number.",
        },
        "medical_respiratory_call_types": sorted(MEDICAL_RESPIRATORY_TYPES),
        "diagnostics_added": [
            "Fire/EMS response-row-per-call incident bundling diagnostic",
            "Hourly combined administrative-record saturation-shape diagnostic",
            "SFO NOAA daily temperature context",
        ],
        "privacy_status": "Processed outputs aggregate to date-level records and do not export raw notes or addresses.",
        "causal_language_status": "Descriptive reported-call and administrative-dispatch language only.",
        "test_status": "Generated by build_sffd_ems_reconciliation_trial.py; full pytest status recorded separately.",
    }
    (EXPERIMENT_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    source_refs = {
        "created_utc": now_utc(),
        "sources": config["source_datasets"],
        "sffd_metadata_basis": {
            "description": "DataSF metadata states SFFD/EMS records are fire-unit responses to 911 CAD calls, with multiple records per call number.",
            "url": "https://data.sfgov.org/api/views/nuek-vuh3",
        },
        "row_counts": {
            "daily_panel_days": int(len(panel)),
            "regression_rows": int(regression["n_obs"].max()) if len(regression) else 0,
            "sffd_cache_rows": int(pd.read_json(EMS_CACHE_PATH).shape[0]) if EMS_CACHE_PATH.exists() else None,
        },
        "file_hashes": {
            "police_cache_sha256": sha256_file(SOURCE_POLICE_PATH),
            "ems_cache_sha256": sha256_file(EMS_CACHE_PATH),
            "daily_panel_sha256": sha256_file(DATA_PROCESSED / "ems_reconciliation_daily_panel.csv"),
            "regression_sha256": sha256_file(TABLES / "ems_reconciliation_regressions.csv"),
            "bundling_window_sha256": sha256_file(TABLES / "ems_bundling_window_summary.csv"),
            "hourly_summary_sha256": sha256_file(TABLES / "hourly_saturation_summary.csv"),
            "weather_summary_sha256": sha256_file(TABLES / "weather_context_summary.csv")
            if (TABLES / "weather_context_summary.csv").exists()
            else None,
        },
    }
    (METADATA / "source_references.json").write_text(json.dumps(source_refs, indent=2), encoding="utf-8")

    readme = f"""# SFFD/EMS Reconciliation Trial

This experiment adds the DataSF Fire/EMS CAD stream (`nuek-vuh3`) as a positive infrastructure-control stream for the September 2020 Orange Sky public-safety analysis.

The build treats Fire/EMS as a response-level dataset and de-duplicates to the DEM `call_number` for call-level outcomes. Unit-response row counts are retained as diagnostics.

## Outputs

- `data/processed/ems_reconciliation_daily_panel.csv`
- `outputs/tables/ems_reconciliation_regressions.csv`
- `outputs/tables/ems_reconciliation_window_summary.csv`
- `outputs/tables/ems_bundling_daily.csv`
- `outputs/tables/ems_bundling_window_summary.csv`
- `outputs/tables/hourly_saturation_summary.csv`
- `outputs/tables/weather_context_summary.csv`
- `outputs/plots/scissors_infrastructure_control.png`
- `outputs/plots/hourly_combined_saturation_diagnostic.png`
- `plots/scissors_infrastructure_control.png`
- `plots/hourly_combined_saturation_diagnostic.png`
- `reports/sffd_ems_diagnostics_report.md`

## Guardrails

All outcomes are reported public calls for service or administrative dispatch records. They are not interpreted as true medical, criminal, or domestic-violence incidence.
"""
    (EXPERIMENT_DIR / "README.md").write_text(readme, encoding="utf-8")

    memo = f"""# Memo

Built the SFFD/EMS reconciliation trial from the incoming framework.

Key descriptive window means:

{summary.to_markdown(index=False)}

Bundling diagnostic:

{bundling_window.to_markdown(index=False)}

Weather context:

{weather_summary.to_markdown(index=False) if not weather_summary.empty else "NOAA weather cache unavailable."}

The event window follows the incoming memo: September 10-14, 2020.
"""
    (EXPERIMENT_DIR / "memo.md").write_text(memo, encoding="utf-8")


def main() -> None:
    mkdirs()
    ems = load_or_download_ems()
    police = load_police()
    weather = load_weather()
    panel = build_daily_panel(police, ems)
    regression = run_regressions(panel)
    summary = summarize_panel(panel)
    bundling_daily, bundling_window = build_bundling_diagnostics(ems)
    hourly = build_hourly_panel(police, ems)
    hourly_summary = build_hourly_saturation_summary(hourly)
    weather_daily, weather_summary = build_weather_context(weather)

    panel.to_csv(DATA_PROCESSED / "ems_reconciliation_daily_panel.csv", index=False)
    hourly.to_csv(DATA_PROCESSED / "ems_reconciliation_hourly_panel.csv", index=False)
    if not weather_daily.empty:
        weather_daily.to_csv(DATA_PROCESSED / "weather_context_daily.csv", index=False)
    regression.to_csv(TABLES / "ems_reconciliation_regressions.csv", index=False)
    summary.to_csv(TABLES / "ems_reconciliation_window_summary.csv", index=False)
    bundling_daily.to_csv(TABLES / "ems_bundling_daily.csv", index=False)
    bundling_window.to_csv(TABLES / "ems_bundling_window_summary.csv", index=False)
    hourly_summary.to_csv(TABLES / "hourly_saturation_summary.csv", index=False)
    if not weather_summary.empty:
        weather_summary.to_csv(TABLES / "weather_context_summary.csv", index=False)
    plot_scissors(panel)
    plot_hourly_saturation(hourly)
    write_diagnostics_report(summary, bundling_window, hourly_summary, weather_summary)
    write_config_and_docs(panel, regression, summary, bundling_window, hourly_summary, weather_summary)

    print(f"Wrote {EXPERIMENT_DIR}")
    print(f"Daily panel days: {len(panel)}")
    print(f"Hourly panel hours: {len(hourly)}")
    print(f"SFFD/EMS source rows: {len(ems)}")
    print(f"Regression rows: {int(regression['n_obs'].max()) if len(regression) else 0}")


if __name__ == "__main__":
    main()
