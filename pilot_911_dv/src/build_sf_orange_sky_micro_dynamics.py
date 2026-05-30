#!/usr/bin/env python3
"""
Build the Orange Sky micro-dynamics and workload measurement pack.

This script joins the verified Orange Sky first-order NLP labels to the cached
SF CAD source data and produces privacy-safe aggregate panels, plots, and a
professor-facing report. Raw CAD notes are read only to compute aggregate text
length proxies and are never exported.
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_SOC_DIR = PROJECT_ROOT / "source_data" / "socrata" / "sf_2zdj-bwza" / "2020"
LABEL_EXP = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"
LABEL_CSV = LABEL_EXP / "data" / "processed" / "orange_sky_first_order_labels_hashed_no_text.csv"
EXP_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload"
DATA_PROCESSED = EXP_DIR / "data" / "processed"
OUTPUTS = EXP_DIR / "outputs"
PLOTS = EXP_DIR / "plots"
REPORTS = EXP_DIR / "reports"
METADATA = EXP_DIR / "metadata"

HASH_SALT = "pilot_911_dv_orange_sky_first_order_v0_1"
EVENT_START = pd.Timestamp("2020-09-10")
EVENT_END = pd.Timestamp("2020-09-15")
PRE_EVENT_START = pd.Timestamp("2020-08-11")
PRE_EVENT_END = pd.Timestamp("2020-09-09")
POST_EVENT_START = pd.Timestamp("2020-09-16")
POST_EVENT_END = pd.Timestamp("2020-10-15")
CONTROL_START = pd.Timestamp("2020-08-01")
CONTROL_END = pd.Timestamp("2020-10-31")
MATCHED_CONTROL_DATES = {
    "2020-08-10",
    "2020-08-11",
    "2020-08-13",
    "2020-08-14",
    "2020-08-15",
    "2020-08-16",
}

COMPLEX_CLASSES = {
    "welfare_mental_health",
    "assault_threat_fight",
    "weapons_violence_public_safety",
    "domestic_family_conflict",
    "medical_ems",
    "missing_person_child_custody",
    "fire_smoke_hazard",
}
ADMIN_CLASSES = {
    "traffic_vehicle",
    "alarm_admin_service",
    "unclassifiable_code_context",
    "other_interpretable",
}
HIGH_DISCRETION_CLASSES = {
    "assault_threat_fight",
    "suspicious_trespass_security",
    "welfare_mental_health",
    "noise_disturbance",
    "domestic_family_conflict",
    "civil_standby_dispute",
}
VIOLENCE_PUBLIC_SAFETY_CLASSES = {
    "assault_threat_fight",
    "weapons_violence_public_safety",
    "suspicious_trespass_security",
    "welfare_mental_health",
    "noise_disturbance",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def safe_hash(value: Any) -> str:
    raw = f"{HASH_SALT}|{value}".encode("utf-8", errors="replace")
    return hashlib.sha256(raw).hexdigest()[:24]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def mkdirs() -> None:
    for path in [DATA_PROCESSED, OUTPUTS, PLOTS, REPORTS, METADATA, EXP_DIR / "data" / "raw", EXP_DIR / "data" / "interim", EXP_DIR / "notebooks"]:
        path.mkdir(parents=True, exist_ok=True)


def assign_source_window(date: pd.Timestamp) -> str | None:
    if EVENT_START <= date <= EVENT_END:
        return "event"
    if PRE_EVENT_START <= date <= PRE_EVENT_END:
        return "pre_30"
    if POST_EVENT_START <= date <= POST_EVENT_END:
        return "post_30"
    if CONTROL_START <= date <= CONTROL_END:
        return "seasonal_non_event_control"
    return None


def load_source() -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for path in sorted(SOURCE_SOC_DIR.glob("calls_2020*.json")):
        df = pd.read_json(path, convert_dates=False)
        if len(df) == 0:
            continue
        df["source_cache_path"] = str(path.relative_to(PROJECT_ROOT))
        frames.append(df)
    if not frames:
        raise RuntimeError(f"No source CAD cache files found under {SOURCE_SOC_DIR}")
    out = pd.concat(frames, ignore_index=True)
    out = out.drop_duplicates(subset=["cad_number"]).copy()
    out["record_id_hash"] = out["cad_number"].apply(safe_hash)
    return out


def parse_datetime(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce")


def minutes_between(end: pd.Series, start: pd.Series) -> pd.Series:
    diff = (end - start).dt.total_seconds() / 60.0
    return diff.where((diff >= 0) & (diff <= 7 * 24 * 60), np.nan)


def compute_note_length_proxy(df: pd.DataFrame) -> pd.Series:
    pieces = []
    for col in ["call_type_original_notes", "call_type_final_notes"]:
        if col in df.columns:
            s = df[col].where(df[col].notna(), "").astype(str).str.strip()
            s = s.mask(s.str.lower().isin({"", "nan", "none"}), "")
            pieces.append(s)
    if not pieces:
        return pd.Series(0, index=df.index, dtype="int64")
    text = pieces[0]
    for extra in pieces[1:]:
        text = np.where((text != "") & (extra != ""), text + " " + extra, text + extra)
    text_s = pd.Series(text, index=df.index).fillna("").astype(str)
    return text_s.str.len()


def build_record_panel() -> pd.DataFrame:
    labels = pd.read_csv(LABEL_CSV)
    src = load_source()
    keep_cols = [
        "record_id_hash",
        "cad_number",
        "received_datetime",
        "entry_datetime",
        "dispatch_datetime",
        "enroute_datetime",
        "onscene_datetime",
        "close_datetime",
        "agency",
        "priority_original",
        "priority_final",
        "disposition",
        "onview_flag",
        "sensitive_call",
        "police_district",
        "supervisor_district",
        "analysis_neighborhood",
        "source_cache_path",
        "call_type_original_notes",
        "call_type_final_notes",
    ]
    src_small = src[[c for c in keep_cols if c in src.columns]].copy()
    src_small["note_text_length_proxy"] = compute_note_length_proxy(src_small)
    src_small = src_small.drop(columns=[c for c in ["call_type_original_notes", "call_type_final_notes"] if c in src_small.columns])
    merged = labels.merge(src_small, on="record_id_hash", how="left", validate="one_to_one")

    for col in ["received_datetime", "entry_datetime", "dispatch_datetime", "enroute_datetime", "onscene_datetime", "close_datetime"]:
        if col in merged.columns:
            merged[col] = parse_datetime(merged[col])

    merged["received_hour"] = merged["received_datetime"].dt.floor("h")
    merged["hour_of_day"] = merged["received_datetime"].dt.hour
    merged["date"] = merged["received_datetime"].dt.strftime("%Y-%m-%d")
    merged["computed_source_window"] = merged["received_datetime"].dt.normalize().apply(assign_source_window)
    merged["source_window"] = merged["source_window"].fillna(merged["computed_source_window"])
    merged["matched_control_6day"] = merged["date"].isin(MATCHED_CONTROL_DATES).astype(int)

    # v0.3 not-classifiable secondary taxonomy deterministic reallocation crosswalk
    reallocation_rules = [
        ("R01", "assault_threat_fight", ["FIGHT", "ASSAULT", "BATTERY"], "Assault/Threat/Fight keyword match"),
        ("R02", "noise_disturbance", ["NOISE", "MUSIC", "PARTY", "NUISANCE"], "Noise/Disturbance keyword match"),
        ("R03", "suspicious_trespass_security", ["SUSPICIOUS", "TRESPASSER", "PROWLER", "SECURITY"], "Suspicious/Trespass/Security keyword match"),
        ("R04", "welfare_mental_health", ["WELL", "WELFARE", "SUICIDE"], "Welfare/Mental Health keyword match"),
        ("R05", "traffic_vehicle", ["TRAF", "VEHICLE", "AUTO", "TOW", "PARKING"], "Traffic/Vehicle keyword match"),
        ("R06", "property_theft_burglary", ["BURGLARY", "THEFT", "ROBBERY"], "Property/Theft/Burglary keyword match"),
    ]

    merged["original_first_order_class"] = merged["first_order_class"]

    orig_focs = merged["first_order_class"].values
    dvs = merged["dv_nlp_label"].values
    descs = merged["call_type_original_desc"].astype(str).str.upper().values

    reallocated_focs = []
    applieds = []
    rule_ids = []
    rule_labels = []
    source_fields = []
    target_classes = []

    for i in range(len(merged)):
        foc = orig_focs[i]
        dv = dvs[i]
        desc = descs[i]

        matched_rule = None
        if foc == "unclassifiable_code_context" or dv == "not_classifiable":
            for r_id, r_target, keywords, r_label in reallocation_rules:
                if any(kw in desc for kw in keywords):
                    matched_rule = (r_id, r_target, r_label)
                    break

        if matched_rule is not None:
            r_id, r_target, r_label = matched_rule
            reallocated_focs.append(r_target)
            applieds.append(1)
            rule_ids.append(r_id)
            rule_labels.append(r_label)
            source_fields.append("call_type_original_desc")
            target_classes.append(r_target)
        else:
            reallocated_focs.append(foc)
            applieds.append(0)
            rule_ids.append("none")
            rule_labels.append("none")
            source_fields.append("none")
            target_classes.append("none")

    merged["reallocated_first_order_class"] = reallocated_focs
    merged["first_order_class"] = reallocated_focs
    merged["reallocation_applied"] = applieds
    merged["reallocation_rule_id"] = rule_ids
    merged["reallocation_rule_label"] = rule_labels
    merged["reallocation_source_field"] = source_fields
    merged["reallocation_target_class"] = target_classes

    # Define secondary_not_classifiable_reason
    reasons = []
    dv_reasons = merged["dv_reason_code"].fillna("insufficient_text").values
    for i in range(len(merged)):
        foc = reallocated_focs[i]
        dv = dvs[i]
        if dv == "not_classifiable":
            reasons.append(dv_reasons[i])
        elif foc == "unclassifiable_code_context":
            reasons.append("unclassifiable_code_context")
        else:
            reasons.append("none")
    merged["secondary_not_classifiable_reason"] = reasons

    merged["first_order_classifiable"] = (merged["first_order_class"] != "unclassifiable_code_context").astype(int)
    merged["dv_classifiable"] = (merged["dv_nlp_label"] != "not_classifiable").astype(int)
    merged["dv_positive"] = (merged["dv_nlp_label"] == "positive").astype(int)
    merged["dv_uncertain"] = (merged["dv_nlp_label"] == "uncertain").astype(int)
    merged["received_to_entry_minutes"] = minutes_between(merged["entry_datetime"], merged["received_datetime"])
    merged["received_to_dispatch_minutes"] = minutes_between(merged["dispatch_datetime"], merged["received_datetime"])
    merged["dispatch_to_onscene_minutes"] = minutes_between(merged["onscene_datetime"], merged["dispatch_datetime"])
    merged["received_to_close_minutes"] = minutes_between(merged["close_datetime"], merged["received_datetime"])

    export_cols = [
        "record_id_hash",
        "source_window",
        "matched_control_6day",
        "date",
        "received_hour",
        "hour_of_day",
        "agency",
        "priority_original",
        "priority_final",
        "disposition",
        "onview_flag",
        "sensitive_call",
        "police_district",
        "supervisor_district",
        "analysis_neighborhood",
        "call_type_original_desc",
        "call_type_final_desc",
        "control_call_class",
        "text_available",
        "note_text_length_proxy",
        "original_first_order_class",
        "reallocated_first_order_class",
        "first_order_class",
        "reallocation_applied",
        "reallocation_rule_id",
        "reallocation_rule_label",
        "reallocation_source_field",
        "reallocation_target_class",
        "secondary_not_classifiable_reason",
        "first_order_classifiable",
        "dv_nlp_label",
        "dv_classifiable",
        "dv_positive",
        "dv_uncertain",
        "parse_status",
        "retry_count",
        "received_to_entry_minutes",
        "received_to_dispatch_minutes",
        "dispatch_to_onscene_minutes",
        "received_to_close_minutes",
        "source_cache_path",
    ]
    return merged[[c for c in export_cols if c in merged.columns]].copy()


def build_outputs(panel: pd.DataFrame) -> dict[str, Path]:
    outputs: dict[str, Path] = {}
    panel_path = DATA_PROCESSED / "micro_record_panel_hashed_no_text.csv"
    panel.to_csv(panel_path, index=False)
    outputs["micro_record_panel_hashed_no_text.csv"] = panel_path

    hourly = (
        panel.groupby(["source_window", "matched_control_6day", "received_hour", "hour_of_day", "first_order_class"], dropna=False)
        .agg(
            calls=("record_id_hash", "count"),
            dv_positive=("dv_positive", "sum"),
            dv_uncertain=("dv_uncertain", "sum"),
            note_text_length_mean=("note_text_length_proxy", "mean"),
            received_to_dispatch_median=("received_to_dispatch_minutes", "median"),
            dispatch_to_onscene_median=("dispatch_to_onscene_minutes", "median"),
            received_to_close_median=("received_to_close_minutes", "median"),
        )
        .reset_index()
    )
    hourly_path = OUTPUTS / "hourly_window_panel.csv"
    hourly.to_csv(hourly_path, index=False)
    outputs["hourly_window_panel.csv"] = hourly_path

    coverage = (
        panel.groupby(["source_window", "matched_control_6day", "received_hour", "hour_of_day"], dropna=False)
        .agg(
            total_calls=("record_id_hash", "count"),
            first_order_classifiable=("first_order_classifiable", "sum"),
            dv_classifiable=("dv_classifiable", "sum"),
            not_classifiable_dv=("dv_nlp_label", lambda s: int((s == "not_classifiable").sum())),
            unclassifiable_first_order=("first_order_class", lambda s: int((s == "unclassifiable_code_context").sum())),
            note_text_length_mean=("note_text_length_proxy", "mean"),
            note_text_length_median=("note_text_length_proxy", "median"),
            received_to_dispatch_median=("received_to_dispatch_minutes", "median"),
            dispatch_to_onscene_median=("dispatch_to_onscene_minutes", "median"),
            received_to_close_median=("received_to_close_minutes", "median"),
        )
        .reset_index()
    )
    coverage["first_order_classifiable_share"] = coverage["first_order_classifiable"] / coverage["total_calls"]
    coverage["dv_classifiable_share"] = coverage["dv_classifiable"] / coverage["total_calls"]
    coverage["dv_not_classifiable_share"] = coverage["not_classifiable_dv"] / coverage["total_calls"]
    coverage_path = OUTPUTS / "hourly_classification_coverage.csv"
    coverage.to_csv(coverage_path, index=False)
    outputs["hourly_classification_coverage.csv"] = coverage_path

    dv_hour = (
        panel.groupby(["source_window", "matched_control_6day", "received_hour", "hour_of_day"], dropna=False)
        .agg(
            all_rows=("record_id_hash", "count"),
            first_order_classifiable_rows=("first_order_classifiable", "sum"),
            dv_classifiable_rows=("dv_classifiable", "sum"),
            dv_positive=("dv_positive", "sum"),
            dv_uncertain=("dv_uncertain", "sum"),
            dv_negative=("dv_nlp_label", lambda s: int((s == "negative").sum())),
            dv_not_classifiable=("dv_nlp_label", lambda s: int((s == "not_classifiable").sum())),
        )
        .reset_index()
    )
    for denom in ["all_rows", "first_order_classifiable_rows", "dv_classifiable_rows"]:
        safe = dv_hour[denom].replace(0, np.nan)
        dv_hour[f"positive_rate_per_{denom}"] = dv_hour["dv_positive"] / safe
        dv_hour[f"uncertain_rate_per_{denom}"] = dv_hour["dv_uncertain"] / safe
    dv_path = OUTPUTS / "dv_denominator_sensitivity_by_hour.csv"
    dv_hour.to_csv(dv_path, index=False)
    outputs["dv_denominator_sensitivity_by_hour.csv"] = dv_path

    district = (
        panel.groupby(["source_window", "matched_control_6day", "police_district", "first_order_class"], dropna=False)
        .agg(
            calls=("record_id_hash", "count"),
            dv_positive=("dv_positive", "sum"),
            dv_uncertain=("dv_uncertain", "sum"),
            first_order_classifiable=("first_order_classifiable", "sum"),
            dv_classifiable=("dv_classifiable", "sum"),
            note_text_length_mean=("note_text_length_proxy", "mean"),
            received_to_dispatch_median=("received_to_dispatch_minutes", "median"),
            dispatch_to_onscene_median=("dispatch_to_onscene_minutes", "median"),
            received_to_close_median=("received_to_close_minutes", "median"),
        )
        .reset_index()
    )
    district_path = OUTPUTS / "district_window_panel.csv"
    district.to_csv(district_path, index=False)
    outputs["district_window_panel.csv"] = district_path

    delay = (
        panel.groupby(["source_window", "first_order_class"], dropna=False)
        .agg(
            calls=("record_id_hash", "count"),
            received_to_dispatch_median=("received_to_dispatch_minutes", "median"),
            received_to_dispatch_p75=("received_to_dispatch_minutes", lambda s: s.quantile(0.75)),
            dispatch_to_onscene_median=("dispatch_to_onscene_minutes", "median"),
            dispatch_to_onscene_p75=("dispatch_to_onscene_minutes", lambda s: s.quantile(0.75)),
            received_to_close_median=("received_to_close_minutes", "median"),
            received_to_close_p75=("received_to_close_minutes", lambda s: s.quantile(0.75)),
            note_text_length_mean=("note_text_length_proxy", "mean"),
        )
        .reset_index()
    )
    delay_path = OUTPUTS / "workload_delay_summary.csv"
    delay.to_csv(delay_path, index=False)
    outputs["workload_delay_summary.csv"] = delay_path

    # outputs/reallocation_crosswalk_v03.csv
    rule_to_patterns = {
        "R01": "FIGHT, ASSAULT, BATTERY",
        "R02": "NOISE, MUSIC, PARTY, NUISANCE",
        "R03": "SUSPICIOUS, TRESPASSER, PROWLER, SECURITY",
        "R04": "WELL, WELFARE, SUICIDE",
        "R05": "TRAF, VEHICLE, AUTO, TOW, PARKING",
        "R06": "BURGLARY, THEFT, ROBBERY",
    }
    realloc_df = panel[panel["reallocation_applied"] == 1]
    crosswalk = (
        realloc_df.groupby(["reallocation_rule_id", "original_first_order_class", "reallocated_first_order_class"])
        .size()
        .reset_index(name="moved_row_count")
    )
    crosswalk["keywords_patterns"] = crosswalk["reallocation_rule_id"].map(rule_to_patterns)
    crosswalk = crosswalk[[
        "reallocation_rule_id",
        "keywords_patterns",
        "original_first_order_class",
        "reallocated_first_order_class",
        "moved_row_count"
    ]]
    crosswalk_path = OUTPUTS / "reallocation_crosswalk_v03.csv"
    crosswalk.to_csv(crosswalk_path, index=False)
    outputs["reallocation_crosswalk_v03.csv"] = crosswalk_path

    # outputs/reallocated_first_order_distribution_v03.csv
    before = panel["original_first_order_class"].value_counts(dropna=False).rename("before_reallocation_count")
    after = panel["reallocated_first_order_class"].value_counts(dropna=False).rename("after_reallocation_count")
    dist = pd.concat([before, after], axis=1).fillna(0).astype(int)
    dist.index.name = "first_order_class"
    dist = dist.reset_index()
    dist["difference"] = dist["after_reallocation_count"] - dist["before_reallocation_count"]
    dist = dist.sort_values(by="after_reallocation_count", ascending=False)
    total_row = pd.DataFrame([{
        "first_order_class": "TOTAL",
        "before_reallocation_count": dist["before_reallocation_count"].sum(),
        "after_reallocation_count": dist["after_reallocation_count"].sum(),
        "difference": dist["difference"].sum()
    }])
    dist = pd.concat([dist, total_row], ignore_index=True)
    dist_path = OUTPUTS / "reallocated_first_order_distribution_v03.csv"
    dist.to_csv(dist_path, index=False)
    outputs["reallocated_first_order_distribution_v03.csv"] = dist_path

    # outputs/not_classifiable_secondary_reason_by_window.csv
    reason_by_window = (
        panel.groupby(["source_window", "secondary_not_classifiable_reason"], dropna=False)
        .size()
        .reset_index(name="count")
    )
    reason_by_window_path = OUTPUTS / "not_classifiable_secondary_reason_by_window.csv"
    reason_by_window.to_csv(reason_by_window_path, index=False)
    outputs["not_classifiable_secondary_reason_by_window.csv"] = reason_by_window_path

    # outputs/not_classifiable_secondary_reason_by_structured_desc_top100.csv
    not_class_df = panel[panel["secondary_not_classifiable_reason"] != "none"]
    desc_top100 = (
        not_class_df.groupby(["call_type_original_desc", "secondary_not_classifiable_reason"], dropna=False)
        .size()
        .reset_index(name="count")
        .sort_values(by="count", ascending=False)
        .head(100)
    )
    desc_top100_path = OUTPUTS / "not_classifiable_secondary_reason_by_structured_desc_top100.csv"
    desc_top100.to_csv(desc_top100_path, index=False)
    outputs["not_classifiable_secondary_reason_by_structured_desc_top100.csv"] = desc_top100_path

    # outputs/dv_denominator_sensitivity_v03.csv
    dv_sens = (
        panel.groupby(["source_window"], dropna=False)
        .agg(
            total_calls=("record_id_hash", "count"),
            first_order_classifiable_rows=("first_order_classifiable", "sum"),
            dv_classifiable_rows=("dv_classifiable", "sum"),
            dv_positive=("dv_positive", "sum"),
            dv_uncertain=("dv_uncertain", "sum"),
            dv_negative=("dv_nlp_label", lambda s: int((s == "negative").sum())),
            dv_not_classifiable=("dv_nlp_label", lambda s: int((s == "not_classifiable").sum())),
        )
        .reset_index()
    )
    total_row_sens = pd.DataFrame([{
        "source_window": "TOTAL",
        "total_calls": dv_sens["total_calls"].sum(),
        "first_order_classifiable_rows": dv_sens["first_order_classifiable_rows"].sum(),
        "dv_classifiable_rows": dv_sens["dv_classifiable_rows"].sum(),
        "dv_positive": dv_sens["dv_positive"].sum(),
        "dv_uncertain": dv_sens["dv_uncertain"].sum(),
        "dv_negative": dv_sens["dv_negative"].sum(),
        "dv_not_classifiable": dv_sens["dv_not_classifiable"].sum(),
    }])
    dv_sens = pd.concat([dv_sens, total_row_sens], ignore_index=True)
    for denom in ["total_calls", "first_order_classifiable_rows", "dv_classifiable_rows"]:
        safe = dv_sens[denom].replace(0, np.nan)
        dv_sens[f"positive_rate_per_{denom}"] = dv_sens["dv_positive"] / safe
        dv_sens[f"uncertain_rate_per_{denom}"] = dv_sens["dv_uncertain"] / safe
    dv_sens_path = OUTPUTS / "dv_denominator_sensitivity_v03.csv"
    dv_sens.to_csv(dv_sens_path, index=False)
    outputs["dv_denominator_sensitivity_v03.csv"] = dv_sens_path

    def _entropy(values: pd.Series) -> float:
        counts = values.value_counts()
        if counts.empty:
            return 0.0
        p = counts / counts.sum()
        return float(-(p * np.log(p)).sum())

    def _safe_z_by_keys(df: pd.DataFrame, metric: str, keys: list[str], baseline_mask: pd.Series) -> pd.Series:
        baseline = df.loc[baseline_mask, keys + [metric]].dropna(subset=[metric]).copy()
        global_vals = baseline[metric].dropna()
        global_mean = float(global_vals.mean()) if len(global_vals) else 0.0
        global_std = float(global_vals.std()) if len(global_vals) > 1 and global_vals.std() != 0 else 1.0
        if baseline.empty:
            return (df[metric] - global_mean) / global_std

        stats = baseline.groupby(keys, dropna=False)[metric].agg(["mean", "std"]).reset_index()
        stats = stats.rename(columns={"mean": f"{metric}_baseline_mean", "std": f"{metric}_baseline_std"})
        out = df[keys + [metric]].merge(stats, on=keys, how="left")
        mean_col = f"{metric}_baseline_mean"
        std_col = f"{metric}_baseline_std"
        means = out[mean_col].fillna(global_mean)
        stds = out[std_col].replace(0, np.nan).fillna(global_std)
        return (df[metric] - means) / stds

    def _cell_metrics(group: pd.DataFrame) -> pd.Series:
        n = len(group)
        complex_count = int(group["first_order_class"].isin(COMPLEX_CLASSES).sum())
        admin_count = int(group["first_order_class"].isin(ADMIN_CLASSES).sum())
        high_discretion_count = int(group["first_order_class"].isin(HIGH_DISCRETION_CLASSES).sum())
        violence_count = int(group["first_order_class"].isin(VIOLENCE_PUBLIC_SAFETY_CLASSES).sum())
        dv_not_classifiable = int((group["dv_nlp_label"] == "not_classifiable").sum())
        return pd.Series({
            "call_volume": n,
            "log_call_volume": math.log1p(n),
            "complex_count": complex_count,
            "log_complex_count": math.log1p(complex_count),
            "admin_count": admin_count,
            "complexity_ratio": complex_count / (admin_count + 1),
            "complex_share": complex_count / n if n else 0.0,
            "high_discretion_share": high_discretion_count / n if n else 0.0,
            "violence_share": violence_count / n if n else 0.0,
            "entropy": _entropy(group["first_order_class"]),
            "rec_to_disp_median": group["received_to_dispatch_minutes"].median(),
            "disp_to_onscene_median": group["dispatch_to_onscene_minutes"].median(),
            "rec_to_close_median": group["received_to_close_minutes"].median(),
            "log_rec_to_disp_median": math.log1p(float(group["received_to_dispatch_minutes"].median())) if pd.notna(group["received_to_dispatch_minutes"].median()) else np.nan,
            "log_disp_to_onscene_median": math.log1p(float(group["dispatch_to_onscene_minutes"].median())) if pd.notna(group["dispatch_to_onscene_minutes"].median()) else np.nan,
            "log_rec_to_close_median": math.log1p(float(group["received_to_close_minutes"].median())) if pd.notna(group["received_to_close_minutes"].median()) else np.nan,
            "median_note_length": group["note_text_length_proxy"].median(),
            "short_note_signal": -math.log1p(float(group["note_text_length_proxy"].median())) if pd.notna(group["note_text_length_proxy"].median()) else np.nan,
            "not_classifiable_count": dv_not_classifiable,
            "not_classifiable_rate": dv_not_classifiable / n if n else 0.0,
            "classification_gap_rate": 1 - (group["dv_classifiable"].sum() / n) if n else 0.0,
            "dv_positive": int(group["dv_positive"].sum()),
            "dv_uncertain": int(group["dv_uncertain"].sum()),
        })

    work = panel.copy()
    work["date_dt"] = pd.to_datetime(work["date"])
    work["day_of_week"] = work["date_dt"].dt.dayofweek
    work["police_district"] = work["police_district"].fillna("UNKNOWN")

    # Strategy A: district-day algebraic index from the external methods memo.
    strategy_a = (
        work.groupby(["police_district", "date", "source_window", "matched_control_6day"], dropna=False)
        .apply(_cell_metrics)
        .reset_index()
    )
    a_base = strategy_a["source_window"] == "seasonal_non_event_control"
    strategy_a["z_volume_demand"] = _safe_z_by_keys(strategy_a, "log_call_volume", ["police_district"], a_base)
    strategy_a["z_complexity_mix"] = _safe_z_by_keys(strategy_a, "complexity_ratio", ["police_district"], a_base)
    strategy_a["z_received_to_dispatch"] = _safe_z_by_keys(strategy_a, "log_rec_to_disp_median", ["police_district"], a_base)
    strategy_a["z_dispatch_to_onscene"] = _safe_z_by_keys(strategy_a, "log_disp_to_onscene_median", ["police_district"], a_base)
    strategy_a["z_timing_burden"] = strategy_a[["z_received_to_dispatch", "z_dispatch_to_onscene"]].mean(axis=1)
    strategy_a["z_documentation_friction"] = _safe_z_by_keys(strategy_a, "not_classifiable_rate", ["police_district"], a_base)
    strategy_a["workload_index_strategy_a"] = strategy_a[[
        "z_volume_demand",
        "z_complexity_mix",
        "z_timing_burden",
        "z_documentation_friction",
    ]].mean(axis=1)
    strategy_a_path = OUTPUTS / "workload_strategy_a_district_day.csv"
    strategy_a.to_csv(strategy_a_path, index=False)
    outputs["workload_strategy_a_district_day.csv"] = strategy_a_path

    # Strategy B: district-hour dashboard-first specification from the second memo.
    strategy_b = (
        work.groupby(["police_district", "received_hour", "date", "source_window", "matched_control_6day", "hour_of_day", "day_of_week"], dropna=False)
        .apply(_cell_metrics)
        .reset_index()
    )
    b_base = strategy_b["source_window"] == "seasonal_non_event_control"
    b_keys = ["police_district", "hour_of_day", "day_of_week"]
    strategy_b["z_demand_volume"] = _safe_z_by_keys(strategy_b, "log_call_volume", b_keys, b_base)
    strategy_b["z_complex_count"] = _safe_z_by_keys(strategy_b, "log_complex_count", b_keys, b_base)
    strategy_b["z_complex_share"] = _safe_z_by_keys(strategy_b, "complex_share", b_keys, b_base)
    strategy_b["complexity_subindex"] = strategy_b[["z_complex_count", "z_complex_share"]].mean(axis=1)
    strategy_b["z_rd_timing"] = _safe_z_by_keys(strategy_b, "log_rec_to_disp_median", b_keys, b_base)
    strategy_b["z_do_timing"] = _safe_z_by_keys(strategy_b, "log_disp_to_onscene_median", b_keys, b_base)
    strategy_b["z_rc_timing"] = _safe_z_by_keys(strategy_b, "log_rec_to_close_median", b_keys, b_base)
    strategy_b["timing_subindex"] = strategy_b[["z_rd_timing", "z_do_timing", "z_rc_timing"]].mean(axis=1)
    strategy_b["z_not_classifiable"] = _safe_z_by_keys(strategy_b, "not_classifiable_rate", b_keys, b_base)
    strategy_b["z_classification_gap"] = _safe_z_by_keys(strategy_b, "classification_gap_rate", b_keys, b_base)
    strategy_b["z_short_note"] = _safe_z_by_keys(strategy_b, "short_note_signal", b_keys, b_base)
    strategy_b["friction_subindex"] = strategy_b[["z_not_classifiable", "z_classification_gap", "z_short_note"]].mean(axis=1)
    strategy_b["workload_index_strategy_b"] = strategy_b[[
        "z_demand_volume",
        "complexity_subindex",
        "timing_subindex",
        "friction_subindex",
    ]].mean(axis=1)
    strategy_b_path = OUTPUTS / "workload_strategy_b_district_hour.csv"
    strategy_b.to_csv(strategy_b_path, index=False)
    outputs["workload_strategy_b_district_hour.csv"] = strategy_b_path

    def _summarize_strategy(df: pd.DataFrame, index_col: str, strategy_label: str) -> pd.DataFrame:
        out = (
            df.groupby("source_window", dropna=False)
            .agg(
                cells=("source_window", "size"),
                call_volume=("call_volume", "sum"),
                mean_calls_per_cell=("call_volume", "mean"),
                demand_subindex=("z_demand_volume" if "z_demand_volume" in df.columns else "z_volume_demand", "mean"),
                complexity_subindex=("complexity_subindex" if "complexity_subindex" in df.columns else "z_complexity_mix", "mean"),
                timing_subindex=("timing_subindex" if "timing_subindex" in df.columns else "z_timing_burden", "mean"),
                friction_subindex=("friction_subindex" if "friction_subindex" in df.columns else "z_documentation_friction", "mean"),
                workload_index=(index_col, "mean"),
                high_discretion_share=("high_discretion_share", "mean"),
                violence_share=("violence_share", "mean"),
                not_classifiable_rate=("not_classifiable_rate", "mean"),
                median_note_length=("median_note_length", "mean"),
                rec_to_disp_median=("rec_to_disp_median", "median"),
                disp_to_onscene_median=("disp_to_onscene_median", "median"),
                rec_to_close_median=("rec_to_close_median", "median"),
                dv_positive=("dv_positive", "sum"),
            )
            .reset_index()
        )
        out["strategy"] = strategy_label
        return out

    a_by_window = _summarize_strategy(strategy_a, "workload_index_strategy_a", "A_district_day_algebraic")
    b_by_window = _summarize_strategy(strategy_b, "workload_index_strategy_b", "B_district_hour_matched")
    a_window_path = OUTPUTS / "workload_strategy_a_by_window.csv"
    b_window_path = OUTPUTS / "workload_strategy_b_by_window.csv"
    a_by_window.to_csv(a_window_path, index=False)
    b_by_window.to_csv(b_window_path, index=False)
    outputs["workload_strategy_a_by_window.csv"] = a_window_path
    outputs["workload_strategy_b_by_window.csv"] = b_window_path

    strategy_comparison = pd.concat([a_by_window, b_by_window], ignore_index=True)
    comparison_path = OUTPUTS / "workload_strategy_comparison_by_window.csv"
    strategy_comparison.to_csv(comparison_path, index=False)
    outputs["workload_strategy_comparison_by_window.csv"] = comparison_path

    # --- Workload Index Implementation ---
    def calculate_raw_metrics(group: pd.DataFrame) -> pd.Series:
        n = len(group)
        if n == 0:
            return pd.Series({
                "call_volume": 0,
                "entropy": 0.0,
                "high_discretion_share": 0.0,
                "violence_share": 0.0,
                "rec_to_disp_median": np.nan,
                "rec_to_disp_p75": np.nan,
                "disp_to_onscene_median": np.nan,
                "disp_to_onscene_p75": np.nan,
                "rec_to_close_median": np.nan,
                "rec_to_close_p75": np.nan,
                "mean_note_length": np.nan,
                "note_sparsity": np.nan,
                "not_classifiable_rate": 0.0,
                "district_dispersion": 0.0
            })
        
        call_volume = n
        
        # Diversity / Entropy
        counts = group["first_order_class"].value_counts()
        p = counts / counts.sum()
        entropy = -float(np.sum(p * np.log(p))) if len(p) > 0 else 0.0
        
        # High discretion share
        high_discr_count = group["first_order_class"].isin(["traffic_vehicle", "suspicious_trespass_security", "noise_disturbance"]).sum()
        high_discretion_share = float(high_discr_count / n)
        
        # Violence share
        violence_count = group["first_order_class"].isin([
            "assault_threat_fight", 
            "weapons_violence_public_safety", 
            "suspicious_trespass_security", 
            "welfare_mental_health", 
            "noise_disturbance"
        ]).sum()
        violence_share = float(violence_count / n)
        
        # Durations
        rec_to_disp = group["received_to_dispatch_minutes"].dropna()
        rec_to_disp_median = float(rec_to_disp.median()) if len(rec_to_disp) > 0 else np.nan
        rec_to_disp_p75 = float(rec_to_disp.quantile(0.75)) if len(rec_to_disp) > 0 else np.nan
        
        disp_to_onscene = group["dispatch_to_onscene_minutes"].dropna()
        disp_to_onscene_median = float(disp_to_onscene.median()) if len(disp_to_onscene) > 0 else np.nan
        disp_to_onscene_p75 = float(disp_to_onscene.quantile(0.75)) if len(disp_to_onscene) > 0 else np.nan
        
        rec_to_close = group["received_to_close_minutes"].dropna()
        rec_to_close_median = float(rec_to_close.median()) if len(rec_to_close) > 0 else np.nan
        rec_to_close_p75 = float(rec_to_close.quantile(0.75)) if len(rec_to_close) > 0 else np.nan
        
        # Note sparsity
        note_len = group["note_text_length_proxy"].dropna()
        mean_note_length = float(note_len.mean()) if len(note_len) > 0 else np.nan
        note_sparsity = -mean_note_length if pd.notna(mean_note_length) else np.nan
        
        # Not classifiable rate
        not_class_count = (group["dv_nlp_label"] == "not_classifiable").sum()
        not_classifiable_rate = float(not_class_count / n)
        
        # District dispersion
        districts = group["police_district"].dropna().nunique()
        district_dispersion = float(districts)
        
        return pd.Series({
            "call_volume": call_volume,
            "entropy": entropy,
            "high_discretion_share": high_discretion_share,
            "violence_share": violence_share,
            "rec_to_disp_median": rec_to_disp_median,
            "rec_to_disp_p75": rec_to_disp_p75,
            "disp_to_onscene_median": disp_to_onscene_median,
            "disp_to_onscene_p75": disp_to_onscene_p75,
            "rec_to_close_median": rec_to_close_median,
            "rec_to_close_p75": rec_to_close_p75,
            "mean_note_length": mean_note_length,
            "note_sparsity": note_sparsity,
            "not_classifiable_rate": not_classifiable_rate,
            "district_dispersion": district_dispersion
        })

    def z_score_metrics(df: pd.DataFrame) -> pd.DataFrame:
        baseline_mask = df["source_window"].isin(["pre_30", "seasonal_non_event_control"])
        if not baseline_mask.any():
            baseline_mask = pd.Series(True, index=df.index)
            
        metrics = [
            "call_volume",
            "entropy",
            "high_discretion_share",
            "violence_share",
            "rec_to_disp_median",
            "rec_to_disp_p75",
            "disp_to_onscene_median",
            "disp_to_onscene_p75",
            "rec_to_close_median",
            "rec_to_close_p75",
            "note_sparsity",
            "not_classifiable_rate",
            "district_dispersion"
        ]
        
        z_cols = []
        for metric in metrics:
            baseline_vals = df.loc[baseline_mask, metric].dropna()
            mean_val = baseline_vals.mean()
            std_val = baseline_vals.std()
            
            z_col = f"z_{metric}"
            z_cols.append(z_col)
            
            if pd.isna(mean_val) or pd.isna(std_val) or std_val == 0:
                df[z_col] = 0.0
            else:
                df[z_col] = (df[metric] - mean_val) / std_val
                
        df["workload_index"] = df[z_cols].mean(axis=1)
        return df

    # 1. Hourly
    hourly_raw = panel.groupby(["received_hour", "source_window", "matched_control_6day", "hour_of_day"], dropna=False).apply(calculate_raw_metrics).reset_index()
    hourly_raw = hourly_raw.sort_values(by="received_hour").reset_index(drop=True)
    hourly_workload = z_score_metrics(hourly_raw)
    hourly_workload_path = OUTPUTS / "workload_index_hourly.csv"
    hourly_workload.to_csv(hourly_workload_path, index=False)
    outputs["workload_index_hourly.csv"] = hourly_workload_path

    # 2. Daily
    daily_raw = panel.groupby(["date", "source_window"], dropna=False).apply(calculate_raw_metrics).reset_index()
    daily_raw = daily_raw.sort_values(by="date").reset_index(drop=True)
    daily_workload = z_score_metrics(daily_raw)
    daily_workload_path = OUTPUTS / "workload_index_daily.csv"
    daily_workload.to_csv(daily_workload_path, index=False)
    outputs["workload_index_daily.csv"] = daily_workload_path

    # 3. By Window
    window_raw = panel.groupby(["source_window"], dropna=False).apply(calculate_raw_metrics).reset_index()
    window_workload = z_score_metrics(window_raw)
    window_workload_path = OUTPUTS / "workload_index_by_window.csv"
    window_workload.to_csv(window_workload_path, index=False)
    outputs["workload_index_by_window.csv"] = window_workload_path

    # 4. Workload Components By Window
    rows = []
    metrics = [
        "call_volume",
        "entropy",
        "high_discretion_share",
        "violence_share",
        "rec_to_disp_median",
        "rec_to_disp_p75",
        "disp_to_onscene_median",
        "disp_to_onscene_p75",
        "rec_to_close_median",
        "rec_to_close_p75",
        "note_sparsity",
        "not_classifiable_rate",
        "district_dispersion"
    ]
    for _, r in window_workload.iterrows():
        win = r["source_window"]
        for m in metrics:
            rows.append({
                "source_window": win,
                "metric": m,
                "raw_value": r[m],
                "z_score": r[f"z_{m}"]
            })
    components_df = pd.DataFrame(rows)
    components_path = OUTPUTS / "workload_components_by_window.csv"
    components_df.to_csv(components_path, index=False)
    outputs["workload_components_by_window.csv"] = components_path

    # 5. Workload DV Overlay
    dv_daily = panel.groupby("date").agg(
        dv_positive_count=("dv_positive", "sum"),
        dv_uncertain_count=("dv_uncertain", "sum"),
        dv_classifiable_count=("dv_classifiable", "sum"),
        total_calls=("record_id_hash", "count")
    ).reset_index()
    dv_daily["dv_positive_rate_all"] = dv_daily["dv_positive_count"] / dv_daily["total_calls"]
    dv_daily["dv_positive_rate_classifiable"] = dv_daily["dv_positive_count"] / dv_daily["dv_classifiable_count"].replace(0, np.nan)
    
    overlay_df = daily_workload.merge(dv_daily, on="date", how="left")
    overlay_path = OUTPUTS / "workload_vs_dv_overlay.png" # wait, overlay_path CSV was named workload_dv_overlay.csv
    # Let's check original line 695: overlay_path = OUTPUTS / "workload_dv_overlay.csv"
    overlay_path = OUTPUTS / "workload_dv_overlay.csv"
    overlay_df.to_csv(overlay_path, index=False)
    outputs["workload_dv_overlay.csv"] = overlay_path

    # --- v2 Workload Index implementation ---
    def z_score_metrics_v2(df_raw: pd.DataFrame, lvl: str) -> tuple[pd.DataFrame, pd.DataFrame]:
        df_copy = df_raw.copy()
        baseline_mask = df_copy["source_window"].isin(["pre_30", "seasonal_non_event_control"])
        if not baseline_mask.any():
            baseline_mask = pd.Series(True, index=df_copy.index)
            
        v2_metrics = [
            "call_volume",
            "entropy",
            "high_discretion_share",
            "violence_share",
            "rec_to_disp_median",
            "rec_to_disp_p75",
            "disp_to_onscene_median",
            "disp_to_onscene_p75",
            "rec_to_close_median",
            "rec_to_close_p75",
            "mean_note_length",
            "not_classifiable_rate",
            "district_dispersion"
        ]
        
        descriptions = {
            "call_volume": "Total volume of CAD calls received",
            "entropy": "Call-type entropy/diversity of first-order classes",
            "high_discretion_share": "Share of high discretion calls (traffic, suspicious, noise)",
            "violence_share": "Share of violence-related calls",
            "rec_to_disp_median": "Median received to dispatch delay",
            "rec_to_disp_p75": "75th percentile received to dispatch delay",
            "disp_to_onscene_median": "Median dispatch to onscene delay",
            "disp_to_onscene_p75": "75th percentile dispatch to onscene delay",
            "rec_to_close_median": "Median received to close duration",
            "rec_to_close_p75": "75th percentile received to close duration",
            "mean_note_length": "Mean character length of note text proxy",
            "not_classifiable_rate": "Unclassifiable rate for domestic violence notes",
            "district_dispersion": "Distinct count of police districts active"
        }
        
        z_cols = []
        deriv_rows = []
        for metric in v2_metrics:
            baseline_vals = df_copy.loc[baseline_mask, metric].dropna()
            mean_val = baseline_vals.mean()
            std_val = baseline_vals.std()
            
            z_col = f"z_{metric}"
            z_cols.append(z_col)
            
            if pd.isna(mean_val) or pd.isna(std_val) or std_val == 0:
                df_copy[z_col] = 0.0
            else:
                df_copy[z_col] = (df_copy[metric] - mean_val) / std_val
                
            deriv_rows.append({
                "component_name": metric,
                "level": lvl,
                "baseline_mean": mean_val if pd.notna(mean_val) else 0.0,
                "baseline_std": std_val if pd.notna(std_val) else 1.0,
                "description": descriptions.get(metric, "")
            })
            
        df_copy["workload_index"] = df_copy[z_cols].mean(axis=1)
        deriv_df = pd.DataFrame(deriv_rows)
        return df_copy, deriv_df

    # 1. Hourly v2
    hourly_wl_v2, hourly_deriv = z_score_metrics_v2(hourly_raw, "hourly")
    hourly_wl_v2_path = OUTPUTS / "workload_index_hourly_v2.csv"
    hourly_wl_v2.to_csv(hourly_wl_v2_path, index=False)
    outputs["workload_index_hourly_v2.csv"] = hourly_wl_v2_path

    # 2. Daily v2
    daily_wl_v2, daily_deriv = z_score_metrics_v2(daily_raw, "daily")
    daily_wl_v2_path = OUTPUTS / "workload_index_daily_v2.csv"
    daily_wl_v2.to_csv(daily_wl_v2_path, index=False)
    outputs["workload_index_daily_v2.csv"] = daily_wl_v2_path

    # 3. Derivation components
    deriv_df = pd.concat([daily_deriv, hourly_deriv], ignore_index=True)
    deriv_path = OUTPUTS / "workload_index_derivation_components.csv"
    deriv_df.to_csv(deriv_path, index=False)
    outputs["workload_index_derivation_components.csv"] = deriv_path

    # 4. By window v2 (mean of daily standardized index metrics)
    cols_to_agg = [c for c in daily_wl_v2.columns if c not in ["date", "source_window", "call_volume"]]
    agg_dict = {c: "mean" for c in cols_to_agg}
    agg_dict["call_volume"] = "sum"  # Keep sum of call_volume to reconcile to 43,222
    
    window_wl_v2 = daily_wl_v2.groupby("source_window", dropna=False).agg(agg_dict).reset_index()
    window_wl_v2_path = OUTPUTS / "workload_index_by_window_v2.csv"
    window_wl_v2.to_csv(window_wl_v2_path, index=False)
    outputs["workload_index_by_window_v2.csv"] = window_wl_v2_path

    # Replace the first-pass v2 files with the safer district-hour normalized
    # strategy. Window rows are summaries of standardized hourly/daily cells,
    # never z-scores computed after aggregating unequal window lengths.
    preferred_hourly = strategy_b.copy()
    preferred_hourly["workload_index"] = preferred_hourly["workload_index_strategy_b"]
    preferred_hourly["demand_subindex"] = preferred_hourly["z_demand_volume"]
    preferred_hourly_path = OUTPUTS / "workload_index_hourly_v2.csv"
    preferred_hourly.to_csv(preferred_hourly_path, index=False)
    outputs["workload_index_hourly_v2.csv"] = preferred_hourly_path

    daily_pref = (
        preferred_hourly.groupby(["date", "source_window"], dropna=False)
        .agg(
            call_volume=("call_volume", "sum"),
            mean_calls_per_district_hour=("call_volume", "mean"),
            demand_subindex=("demand_subindex", "mean"),
            complexity_subindex=("complexity_subindex", "mean"),
            timing_subindex=("timing_subindex", "mean"),
            friction_subindex=("friction_subindex", "mean"),
            workload_index=("workload_index", "mean"),
            high_discretion_share=("high_discretion_share", "mean"),
            violence_share=("violence_share", "mean"),
            not_classifiable_rate=("not_classifiable_rate", "mean"),
            median_note_length=("median_note_length", "mean"),
            rec_to_disp_median=("rec_to_disp_median", "median"),
            disp_to_onscene_median=("disp_to_onscene_median", "median"),
            rec_to_close_median=("rec_to_close_median", "median"),
            dv_positive=("dv_positive", "sum"),
        )
        .reset_index()
    )
    daily_pref_path = OUTPUTS / "workload_index_daily_v2.csv"
    daily_pref.to_csv(daily_pref_path, index=False)
    outputs["workload_index_daily_v2.csv"] = daily_pref_path

    window_pref = (
        daily_pref.groupby("source_window", dropna=False)
        .agg(
            days=("date", "nunique"),
            call_volume=("call_volume", "sum"),
            mean_daily_calls=("call_volume", "mean"),
            demand_subindex=("demand_subindex", "mean"),
            complexity_subindex=("complexity_subindex", "mean"),
            timing_subindex=("timing_subindex", "mean"),
            friction_subindex=("friction_subindex", "mean"),
            workload_index=("workload_index", "mean"),
            high_discretion_share=("high_discretion_share", "mean"),
            violence_share=("violence_share", "mean"),
            not_classifiable_rate=("not_classifiable_rate", "mean"),
            median_note_length=("median_note_length", "mean"),
            rec_to_disp_median=("rec_to_disp_median", "median"),
            disp_to_onscene_median=("disp_to_onscene_median", "median"),
            rec_to_close_median=("rec_to_close_median", "median"),
            dv_positive=("dv_positive", "sum"),
        )
        .reset_index()
    )
    window_pref_path = OUTPUTS / "workload_index_by_window_v2.csv"
    window_pref.to_csv(window_pref_path, index=False)
    outputs["workload_index_by_window_v2.csv"] = window_pref_path

    robust_components = [
        "demand_subindex",
        "complexity_subindex",
        "timing_subindex",
        "friction_subindex",
    ]
    robust_daily = daily_pref.copy()
    control_daily = robust_daily[robust_daily["source_window"] == "seasonal_non_event_control"]
    for col in robust_components:
        base = control_daily[col].dropna()
        if len(base) >= 4:
            lower = float(base.quantile(0.05))
            upper = float(base.quantile(0.95))
        else:
            lower = float(robust_daily[col].quantile(0.05))
            upper = float(robust_daily[col].quantile(0.95))
        if lower > upper:
            lower, upper = upper, lower
        robust_daily[f"{col}_winsorized"] = robust_daily[col].clip(lower=lower, upper=upper)
        robust_daily[f"{col}_winsor_lower"] = lower
        robust_daily[f"{col}_winsor_upper"] = upper
    winsor_cols = [f"{c}_winsorized" for c in robust_components]
    robust_daily["workload_index_raw"] = robust_daily["workload_index"]
    robust_daily["workload_index_winsorized"] = robust_daily[winsor_cols].mean(axis=1)
    robust_daily["spike_component_count"] = (robust_daily[robust_components].abs() > 2).sum(axis=1)
    robust_daily["max_abs_component"] = robust_daily[robust_components].abs().max(axis=1)
    robust_daily["is_spike_day"] = (robust_daily["spike_component_count"] > 0).astype(int)
    robust_daily_path = OUTPUTS / "workload_index_robust_daily.csv"
    robust_daily.to_csv(robust_daily_path, index=False)
    outputs["workload_index_robust_daily.csv"] = robust_daily_path

    def _trimmed_mean(series: pd.Series, trim_prop: float = 0.2) -> float:
        vals = series.dropna().sort_values().to_numpy()
        if len(vals) == 0:
            return float("nan")
        trim_n = int(math.floor(len(vals) * trim_prop))
        if trim_n > 0 and len(vals) > 2 * trim_n:
            vals = vals[trim_n:-trim_n]
        return float(np.mean(vals))

    robust_rows = []
    for win, sub in robust_daily.groupby("source_window", dropna=False):
        row = {
            "source_window": win,
            "days": int(sub["date"].nunique()),
            "call_volume": float(sub["call_volume"].sum()),
            "mean_daily_calls": float(sub["call_volume"].mean()),
            "raw_mean_workload_index": float(sub["workload_index_raw"].mean()),
            "median_workload_index": float(sub["workload_index_raw"].median()),
            "trimmed_mean_workload_index": _trimmed_mean(sub["workload_index_raw"]),
            "winsorized_mean_workload_index": float(sub["workload_index_winsorized"].mean()),
            "spike_days": int(sub["is_spike_day"].sum()),
            "max_abs_component": float(sub["max_abs_component"].max()),
        }
        for col in robust_components:
            row[f"median_{col}"] = float(sub[col].median())
            row[f"trimmed_mean_{col}"] = _trimmed_mean(sub[col])
            row[f"winsorized_mean_{col}"] = float(sub[f"{col}_winsorized"].mean())
        robust_rows.append(row)
    robust_window = pd.DataFrame(robust_rows)
    robust_window_path = OUTPUTS / "workload_index_robust_by_window.csv"
    robust_window.to_csv(robust_window_path, index=False)
    outputs["workload_index_robust_by_window.csv"] = robust_window_path

    event_daily = robust_daily[robust_daily["source_window"] == "event"].copy()
    loo_rows = []
    if not event_daily.empty:
        full_raw = float(event_daily["workload_index_raw"].mean())
        full_winsor = float(event_daily["workload_index_winsorized"].mean())
        for _, removed in event_daily.iterrows():
            keep = event_daily[event_daily["date"] != removed["date"]]
            loo_rows.append({
                "removed_date": removed["date"],
                "removed_raw_workload_index": float(removed["workload_index_raw"]),
                "removed_timing_subindex": float(removed["timing_subindex"]),
                "remaining_days": int(len(keep)),
                "full_event_raw_mean": full_raw,
                "leave_one_out_raw_mean": float(keep["workload_index_raw"].mean()) if len(keep) else np.nan,
                "raw_mean_change": float(keep["workload_index_raw"].mean() - full_raw) if len(keep) else np.nan,
                "full_event_winsorized_mean": full_winsor,
                "leave_one_out_winsorized_mean": float(keep["workload_index_winsorized"].mean()) if len(keep) else np.nan,
                "winsorized_mean_change": float(keep["workload_index_winsorized"].mean() - full_winsor) if len(keep) else np.nan,
            })
    loo_df = pd.DataFrame(loo_rows)
    loo_path = OUTPUTS / "workload_index_leave_one_day_out.csv"
    loo_df.to_csv(loo_path, index=False)
    outputs["workload_index_leave_one_day_out.csv"] = loo_path

    spike_daily = robust_daily[[
        "date",
        "source_window",
        "workload_index_raw",
        "workload_index_winsorized",
        "demand_subindex",
        "complexity_subindex",
        "timing_subindex",
        "friction_subindex",
        "spike_component_count",
        "max_abs_component",
        "is_spike_day",
    ]].copy()
    spike_daily_path = OUTPUTS / "workload_index_spike_diagnostics.csv"
    spike_daily.to_csv(spike_daily_path, index=False)
    outputs["workload_index_spike_diagnostics.csv"] = spike_daily_path

    derivation_rows = [
        {
            "strategy": "A_district_day_algebraic",
            "unit": "district_day",
            "component": "volume_demand",
            "formula": "z(log(1 + district-day calls))",
            "baseline": "seasonal_non_event_control within police district",
            "higher_value_interpretation": "higher reported-call demand",
        },
        {
            "strategy": "A_district_day_algebraic",
            "unit": "district_day",
            "component": "complexity_mix",
            "formula": "z(complex calls / (administrative calls + 1))",
            "baseline": "seasonal_non_event_control within police district",
            "higher_value_interpretation": "more complex reported-call mix",
        },
        {
            "strategy": "A_district_day_algebraic",
            "unit": "district_day",
            "component": "timing_burden",
            "formula": "mean of z(log(1 + received-to-dispatch median)) and z(log(1 + dispatch-to-onscene median))",
            "baseline": "seasonal_non_event_control within police district",
            "higher_value_interpretation": "longer operational timing intervals",
        },
        {
            "strategy": "A_district_day_algebraic",
            "unit": "district_day",
            "component": "documentation_friction",
            "formula": "z(not-classifiable rate)",
            "baseline": "seasonal_non_event_control within police district",
            "higher_value_interpretation": "less semantically classifiable public CAD text",
        },
        {
            "strategy": "B_district_hour_matched",
            "unit": "district_hour",
            "component": "demand_volume",
            "formula": "z(log(1 + district-hour calls))",
            "baseline": "seasonal_non_event_control matched by police district, hour of day, and day of week with fallback",
            "higher_value_interpretation": "higher reported-call demand for comparable district-hour cells",
        },
        {
            "strategy": "B_district_hour_matched",
            "unit": "district_hour",
            "component": "complexity",
            "formula": "mean of z(log(1 + complex calls)) and z(complex-call share)",
            "baseline": "seasonal_non_event_control matched by police district, hour of day, and day of week with fallback",
            "higher_value_interpretation": "more complex reported-call composition",
        },
        {
            "strategy": "B_district_hour_matched",
            "unit": "district_hour",
            "component": "timing",
            "formula": "mean of z(log timing medians): received-to-dispatch, dispatch-to-onscene, received-to-close",
            "baseline": "seasonal_non_event_control matched by police district, hour of day, and day of week with fallback",
            "higher_value_interpretation": "longer response or incident-processing timing",
        },
        {
            "strategy": "B_district_hour_matched",
            "unit": "district_hour",
            "component": "observability_friction",
            "formula": "mean of z(not-classifiable rate), z(classification-gap rate), and z(short-note signal)",
            "baseline": "seasonal_non_event_control matched by police district, hour of day, and day of week with fallback",
            "higher_value_interpretation": "lower public-data semantic observability",
        },
    ]
    derivation_path = OUTPUTS / "workload_index_derivation_components.csv"
    pd.DataFrame(derivation_rows).to_csv(derivation_path, index=False)
    outputs["workload_index_derivation_components.csv"] = derivation_path

    return outputs


def plot_outputs(panel: pd.DataFrame) -> dict[str, Path]:
    paths: dict[str, Path] = {}
    order = ["seasonal_non_event_control", "pre_30", "event", "post_30"]
    event_panel = panel.copy()
    event_panel["date_dt"] = pd.to_datetime(event_panel["date"])

    daily = event_panel.groupby(["date_dt", "source_window"]).size().reset_index(name="calls")
    plt.figure(figsize=(10, 4))
    for window in order:
        sub = daily[daily["source_window"] == window]
        if not sub.empty:
            plt.plot(sub["date_dt"], sub["calls"], marker="o", linewidth=1.5, label=window)
    plt.axvspan(EVENT_START, EVENT_END, color="#f4a261", alpha=0.25, label="Orange Sky event")
    plt.title("Daily reported CAD calls")
    plt.ylabel("Calls")
    plt.legend(fontsize=8)
    plt.tight_layout()
    path = PLOTS / "daily_total_calls.png"
    plt.savefig(path, dpi=160)
    plt.close()
    paths[path.name] = path

    top_classes = panel["first_order_class"].value_counts().head(8).index.tolist()
    comp = (
        panel[panel["first_order_class"].isin(top_classes)]
        .groupby(["source_window", "first_order_class"])
        .size()
        .unstack(fill_value=0)
        .reindex(order)
    )
    comp_share = comp.div(comp.sum(axis=1), axis=0)
    ax = comp_share.plot(kind="bar", stacked=True, figsize=(10, 5), colormap="tab20")
    ax.set_title("First-order call composition by window")
    ax.set_ylabel("Share of top-class calls")
    ax.legend(fontsize=7, bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    path = PLOTS / "window_class_composition.png"
    plt.savefig(path, dpi=160)
    plt.close()
    paths[path.name] = path

    coverage = event_panel.groupby(["date_dt", "source_window"]).agg(
        total=("record_id_hash", "count"),
        not_class=("dv_nlp_label", lambda s: int((s == "not_classifiable").sum())),
        first_unclass=("first_order_class", lambda s: int((s == "unclassifiable_code_context").sum())),
    ).reset_index()
    coverage["dv_not_class_share"] = coverage["not_class"] / coverage["total"]
    coverage["first_order_unclass_share"] = coverage["first_unclass"] / coverage["total"]
    plt.figure(figsize=(10, 4))
    plt.plot(coverage["date_dt"], coverage["dv_not_class_share"], label="DV not classifiable", linewidth=1.5)
    plt.plot(coverage["date_dt"], coverage["first_order_unclass_share"], label="First-order unclassifiable", linewidth=1.5)
    plt.axvspan(EVENT_START, EVENT_END, color="#f4a261", alpha=0.25)
    plt.title("Classification coverage as a measurement outcome")
    plt.ylabel("Share")
    plt.legend(fontsize=8)
    plt.tight_layout()
    path = PLOTS / "classification_coverage_daily.png"
    plt.savefig(path, dpi=160)
    plt.close()
    paths[path.name] = path

    delay = event_panel.groupby("date_dt").agg(
        received_to_dispatch=("received_to_dispatch_minutes", "median"),
        dispatch_to_onscene=("dispatch_to_onscene_minutes", "median"),
        received_to_close=("received_to_close_minutes", "median"),
    ).reset_index()
    plt.figure(figsize=(10, 4))
    for col in ["received_to_dispatch", "dispatch_to_onscene", "received_to_close"]:
        plt.plot(delay["date_dt"], delay[col], marker=".", linewidth=1.2, label=col)
    plt.axvspan(EVENT_START, EVENT_END, color="#f4a261", alpha=0.25)
    plt.title("Median operational time intervals")
    plt.ylabel("Minutes")
    plt.legend(fontsize=8)
    plt.tight_layout()
    path = PLOTS / "daily_operational_delays.png"
    plt.savefig(path, dpi=160)
    plt.close()
    paths[path.name] = path

    dv = panel.groupby(["source_window"]).agg(
        all_rows=("record_id_hash", "count"),
        first_order_classifiable=("first_order_classifiable", "sum"),
        dv_classifiable=("dv_classifiable", "sum"),
        dv_positive=("dv_positive", "sum"),
        dv_uncertain=("dv_uncertain", "sum"),
    ).reindex(order)
    denom = pd.DataFrame(
        {
            "all_rows": dv["dv_positive"] / dv["all_rows"].replace(0, np.nan),
            "first_order_classifiable": dv["dv_positive"] / dv["first_order_classifiable"].replace(0, np.nan),
            "dv_classifiable": dv["dv_positive"] / dv["dv_classifiable"].replace(0, np.nan),
        }
    )
    ax = denom.plot(kind="bar", figsize=(8, 4))
    ax.set_title("Reported DV-positive share by denominator")
    ax.set_ylabel("Share")
    plt.tight_layout()
    path = PLOTS / "dv_denominator_sensitivity.png"
    plt.savefig(path, dpi=160)
    plt.close()
    paths[path.name] = path

    district = panel.groupby(["police_district", "source_window"]).size().unstack(fill_value=0)
    district = district.reindex(columns=[c for c in order if c in district.columns])
    if not district.empty:
        fig, ax = plt.subplots(figsize=(8, max(4, len(district) * 0.35)))
        im = ax.imshow(district.values, aspect="auto", cmap="YlGnBu")
        ax.set_yticks(range(len(district.index)))
        ax.set_yticklabels(district.index, fontsize=7)
        ax.set_xticks(range(len(district.columns)))
        ax.set_xticklabels(district.columns, rotation=30, ha="right")
        ax.set_title("District call volume by window")
        fig.colorbar(im, ax=ax, label="Calls")
        plt.tight_layout()
        path = PLOTS / "district_window_heatmap.png"
        plt.savefig(path, dpi=160)
        plt.close()
        paths[path.name] = path

    # --- Workload Plotting Implementation ---
    try:
        # Load workload CSVs
        daily_wl = pd.read_csv(OUTPUTS / "workload_index_daily.csv")
        comp_df = pd.read_csv(OUTPUTS / "workload_components_by_window.csv")
        overlay_df = pd.read_csv(OUTPUTS / "workload_dv_overlay.csv")

        # 1. workload_index_daily.png
        plt.figure(figsize=(10, 4))
        daily_wl_sorted = daily_wl.sort_values("date").copy()
        daily_wl_sorted["date_dt"] = pd.to_datetime(daily_wl_sorted["date"])
        plt.plot(daily_wl_sorted["date_dt"], daily_wl_sorted["workload_index"], marker="o", color="#1d4ed8", linewidth=1.5, label="Workload Index")
        plt.axvspan(pd.Timestamp("2020-09-10"), pd.Timestamp("2020-09-15"), color="#f4a261", alpha=0.25, label="Orange Sky event")
        plt.title("Daily Police Operational/Cognitive Workload Index")
        plt.ylabel("Workload Index (Z-Score Mean)")
        plt.legend(fontsize=8)
        plt.tight_layout()
        wl_daily_plot_path = PLOTS / "workload_index_daily.png"
        plt.savefig(wl_daily_plot_path, dpi=160)
        plt.close()
        paths[wl_daily_plot_path.name] = wl_daily_plot_path

        # 2. workload_components_by_window.png
        comp_pivot = comp_df.pivot(index="metric", columns="source_window", values="z_score")
        order = [c for c in ["seasonal_non_event_control", "pre_30", "event", "post_30"] if c in comp_pivot.columns]
        comp_pivot = comp_pivot[order]
        fig, ax = plt.subplots(figsize=(12, 6))
        comp_pivot.plot(kind="bar", ax=ax, width=0.8)
        ax.set_title("Z-Scored Workload Components by Source Window")
        ax.set_ylabel("Z-Score")
        ax.set_xlabel("Workload Component")
        ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
        plt.xticks(rotation=45, ha="right")
        plt.legend(fontsize=8)
        plt.tight_layout()
        wl_comp_plot_path = PLOTS / "workload_components_by_window.png"
        plt.savefig(wl_comp_plot_path, dpi=160)
        plt.close()
        paths[wl_comp_plot_path.name] = wl_comp_plot_path

        # 3. workload_vs_dv_overlay.png
        fig, ax1 = plt.subplots(figsize=(10, 5))
        overlay_sorted = overlay_df.sort_values("date").copy()
        overlay_sorted["date_dt"] = pd.to_datetime(overlay_sorted["date"])
        color = "#2563eb"
        ax1.set_xlabel("Date")
        ax1.set_ylabel("Daily Workload Index", color=color)
        ax1.plot(overlay_sorted["date_dt"], overlay_sorted["workload_index"], color=color, marker="o", linewidth=1.5, label="Workload Index")
        ax1.tick_params(axis="y", labelcolor=color)
        ax2 = ax1.twinx()
        color = "#dc2626"
        ax2.set_ylabel("DV Positive Rate (All calls)", color=color)
        ax2.plot(overlay_sorted["date_dt"], overlay_sorted["dv_positive_rate_all"], color=color, marker="x", linestyle="--", linewidth=1.2, label="DV Positive Rate")
        ax2.tick_params(axis="y", labelcolor=color)
        plt.axvspan(pd.Timestamp("2020-09-10"), pd.Timestamp("2020-09-15"), color="#f4a261", alpha=0.15)
        plt.title("Daily Workload Index vs. DV Positive Rate Overlay")
        fig.tight_layout()
        wl_overlay_plot_path = PLOTS / "workload_vs_dv_overlay.png"
        plt.savefig(wl_overlay_plot_path, dpi=160)
        plt.close()
        paths[wl_overlay_plot_path.name] = wl_overlay_plot_path

        # 4. workload_vs_not_classifiable.png
        fig, ax = plt.subplots(figsize=(8, 6))
        colors_map = {
            "event": "#ef4444",
            "pre_30": "#3b82f6",
            "post_30": "#10b981",
            "seasonal_non_event_control": "#6b7280"
        }
        for win, grp in daily_wl.groupby("source_window"):
            ax.scatter(
                grp["not_classifiable_rate"], 
                grp["workload_index"], 
                label=win, 
                color=colors_map.get(win, "#000000"),
                alpha=0.8,
                edgecolors="none",
                s=50
            )
        ax.set_title("Daily Workload Index vs. Not-Classifiable Rate")
        ax.set_xlabel("Not-Classifiable Rate")
        ax.set_ylabel("Workload Index")
        ax.legend(fontsize=8)
        ax.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        wl_not_class_plot_path = PLOTS / "workload_vs_not_classifiable.png"
        plt.savefig(wl_not_class_plot_path, dpi=160)
        plt.close()
        paths[wl_not_class_plot_path.name] = wl_not_class_plot_path

        # === New workload v2 plots ===
        # 1. workload_index_daily_v2.png
        daily_wl_v2 = pd.read_csv(OUTPUTS / "workload_index_daily_v2.csv")
        plt.figure(figsize=(10, 4))
        daily_wl_v2_sorted = daily_wl_v2.sort_values("date").copy()
        daily_wl_v2_sorted["date_dt"] = pd.to_datetime(daily_wl_v2_sorted["date"])
        plt.plot(daily_wl_v2_sorted["date_dt"], daily_wl_v2_sorted["workload_index"], marker="o", color="#10b981", linewidth=1.5, label="Operational workload proxy v2")
        plt.axvspan(pd.Timestamp("2020-09-10"), pd.Timestamp("2020-09-15"), color="#f4a261", alpha=0.25, label="Orange Sky event")
        plt.title("Daily normalized operational workload proxy (v2)")
        plt.ylabel("Mean standardized component score")
        plt.legend(fontsize=8)
        plt.tight_layout()
        wl_daily_v2_plot_path = PLOTS / "workload_index_daily_v2.png"
        plt.savefig(wl_daily_v2_plot_path, dpi=160)
        plt.close()
        paths[wl_daily_v2_plot_path.name] = wl_daily_v2_plot_path

        # 2. workload_components_window_v2.png (shows standardized component values by window)
        window_wl_v2 = pd.read_csv(OUTPUTS / "workload_index_by_window_v2.csv")
        component_cols = [
            "demand_subindex",
            "complexity_subindex",
            "timing_subindex",
            "friction_subindex",
            "workload_index",
        ]
        melted = window_wl_v2.melt(id_vars=["source_window"], value_vars=component_cols, var_name="metric", value_name="z_score")
        comp_pivot_v2 = melted.pivot(index="metric", columns="source_window", values="z_score")
        order_v2 = [c for c in ["seasonal_non_event_control", "pre_30", "event", "post_30"] if c in comp_pivot_v2.columns]
        comp_pivot_v2 = comp_pivot_v2[order_v2]
        fig, ax = plt.subplots(figsize=(12, 6))
        comp_pivot_v2.plot(kind="bar", ax=ax, width=0.8)
        ax.set_title("Mean standardized workload components by source window (v2)")
        ax.set_ylabel("Mean standardized score")
        ax.set_xlabel("Component")
        ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
        plt.xticks(rotation=45, ha="right")
        plt.legend(fontsize=8)
        plt.tight_layout()
        wl_comp_v2_plot_path = PLOTS / "workload_components_window_v2.png"
        plt.savefig(wl_comp_v2_plot_path, dpi=160)
        plt.close()
        paths[wl_comp_v2_plot_path.name] = wl_comp_v2_plot_path

        # 3. beland_mechanism_diagnostic.png (compares daily call volume and PM2.5/smoke timing)
        aqi_path = PROJECT_ROOT / "experiments" / "sf_2020-08-01_2020-10-15_wildfire_smoke" / "data" / "interim" / "sf_aqi_2020_clean.csv"
        if aqi_path.exists():
            aqi_df = pd.read_csv(aqi_path)
            aqi_df["Date"] = pd.to_datetime(aqi_df["Date"])
            daily_wl_v2_df = pd.read_csv(OUTPUTS / "workload_index_daily_v2.csv")
            daily_wl_v2_df["Date"] = pd.to_datetime(daily_wl_v2_df["date"])
            
            merged_aqi = pd.merge(daily_wl_v2_df, aqi_df, on="Date", how="inner")
            merged_aqi = merged_aqi.sort_values("Date")
            
            fig, ax1 = plt.subplots(figsize=(10, 5))
            color = "#1e3a8a"
            ax1.set_xlabel("Date")
            ax1.set_ylabel("Daily CAD Call Volume", color=color)
            ax1.plot(merged_aqi["Date"], merged_aqi["call_volume"], color=color, marker="o", linewidth=1.5, label="Call Volume")
            ax1.tick_params(axis="y", labelcolor=color)
            
            ax2 = ax1.twinx()
            color = "#b91c1c"
            ax2.set_ylabel("Daily PM2.5 AQI", color=color)
            ax2.plot(merged_aqi["Date"], merged_aqi["AQI"], color=color, marker="s", linestyle="--", linewidth=1.2, label="PM2.5 AQI")
            ax2.tick_params(axis="y", labelcolor=color)
            
            plt.axvspan(pd.Timestamp("2020-09-10"), pd.Timestamp("2020-09-15"), color="#f4a261", alpha=0.25, label="Orange Sky Event")
            plt.title("Daily CAD Call Volume vs. PM2.5 Smoke Timing (Beland Diagnostic)")
            
            lines1, labels1 = ax1.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=8)
            
            fig.tight_layout()
            beland_plot_path = PLOTS / "beland_mechanism_diagnostic.png"
            plt.savefig(beland_plot_path, dpi=160)
            plt.close()
            paths[beland_plot_path.name] = beland_plot_path

        robust_daily = pd.read_csv(OUTPUTS / "workload_index_robust_daily.csv")
        robust_daily["date_dt"] = pd.to_datetime(robust_daily["date"])
        robust_daily = robust_daily.sort_values("date_dt")
        plt.figure(figsize=(10, 4))
        plt.plot(
            robust_daily["date_dt"],
            robust_daily["workload_index_raw"],
            color="#94a3b8",
            linewidth=1.0,
            alpha=0.7,
            label="Raw daily proxy",
        )
        plt.plot(
            robust_daily["date_dt"],
            robust_daily["workload_index_winsorized"],
            color="#0f766e",
            marker="o",
            markersize=3,
            linewidth=1.5,
            label="Winsorized daily proxy",
        )
        spikes = robust_daily[robust_daily["is_spike_day"] == 1]
        if not spikes.empty:
            plt.scatter(
                spikes["date_dt"],
                spikes["workload_index_raw"],
                color="#dc2626",
                s=35,
                zorder=3,
                label="Spike diagnostic day",
            )
        plt.axvspan(EVENT_START, EVENT_END, color="#f4a261", alpha=0.25, label="Orange Sky event")
        plt.title("Robust daily operational workload proxy")
        plt.ylabel("Standardized score")
        plt.legend(fontsize=8)
        plt.tight_layout()
        robust_daily_plot = PLOTS / "workload_index_robust_daily.png"
        plt.savefig(robust_daily_plot, dpi=160)
        plt.close()
        paths[robust_daily_plot.name] = robust_daily_plot

        loo = pd.read_csv(OUTPUTS / "workload_index_leave_one_day_out.csv")
        if not loo.empty:
            loo_sorted = loo.sort_values("removed_date")
            x = np.arange(len(loo_sorted))
            width = 0.35
            fig, ax = plt.subplots(figsize=(9, 4))
            ax.bar(x - width / 2, loo_sorted["leave_one_out_raw_mean"], width, label="Raw leave-one-out")
            ax.bar(x + width / 2, loo_sorted["leave_one_out_winsorized_mean"], width, label="Winsorized leave-one-out")
            ax.axhline(float(loo_sorted["full_event_raw_mean"].iloc[0]), color="#64748b", linestyle="--", linewidth=1, label="Full raw mean")
            ax.axhline(float(loo_sorted["full_event_winsorized_mean"].iloc[0]), color="#0f766e", linestyle=":", linewidth=1.2, label="Full winsorized mean")
            ax.set_xticks(x)
            ax.set_xticklabels(loo_sorted["removed_date"], rotation=30, ha="right")
            ax.set_ylabel("Event-window mean proxy")
            ax.set_title("Leave-one-event-day-out workload sensitivity")
            ax.legend(fontsize=7)
            plt.tight_layout()
            loo_plot = PLOTS / "workload_index_leave_one_day_out.png"
            plt.savefig(loo_plot, dpi=160)
            plt.close()
            paths[loo_plot.name] = loo_plot

        robust_window = pd.read_csv(OUTPUTS / "workload_index_robust_by_window.csv")
        order_rw = [w for w in ["seasonal_non_event_control", "pre_30", "event", "post_30"] if w in set(robust_window["source_window"])]
        robust_window = robust_window.set_index("source_window").loc[order_rw].reset_index()
        x = np.arange(len(robust_window))
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.plot(x, robust_window["raw_mean_workload_index"], marker="o", color="#94a3b8", label="Raw mean")
        ax.plot(x, robust_window["median_workload_index"], marker="s", color="#2563eb", label="Median")
        ax.plot(x, robust_window["trimmed_mean_workload_index"], marker="^", color="#7c3aed", label="Trimmed mean")
        ax.plot(x, robust_window["winsorized_mean_workload_index"], marker="D", color="#0f766e", label="Winsorized mean")
        ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
        ax.set_xticks(x)
        ax.set_xticklabels(robust_window["source_window"], rotation=20, ha="right")
        ax.set_ylabel("Standardized workload proxy")
        ax.set_title("Robust workload summaries by window")
        ax.legend(fontsize=8)
        plt.tight_layout()
        robust_window_plot = PLOTS / "workload_index_robust_by_window.png"
        plt.savefig(robust_window_plot, dpi=160)
        plt.close()
        paths[robust_window_plot.name] = robust_window_plot

    except Exception as e:
        print(f"Warning: Failed to generate workload plots: {e}")

    return paths


def pct(value: float | int | None) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "NA"
    return f"{100 * float(value):.1f}%"


def write_report(panel: pd.DataFrame, plot_paths: dict[str, Path], output_paths: dict[str, Path]) -> tuple[Path, Path]:
    total = len(panel)
    event_n = int((panel["source_window"] == "event").sum())
    dv_not = int((panel["dv_nlp_label"] == "not_classifiable").sum())
    first_unclass = int((panel["first_order_class"] == "unclassifiable_code_context").sum())
    fallback = int(panel["parse_status"].isin(["fallback_default", "empty_model_content"]).sum())
    mean_note = panel["note_text_length_proxy"].mean()

    window_summary = panel.groupby("source_window").agg(
        records=("record_id_hash", "count"),
        first_order_classifiable=("first_order_classifiable", "sum"),
        dv_classifiable=("dv_classifiable", "sum"),
        dv_positive=("dv_positive", "sum"),
        dv_uncertain=("dv_uncertain", "sum"),
        median_received_to_dispatch=("received_to_dispatch_minutes", "median"),
        median_dispatch_to_onscene=("dispatch_to_onscene_minutes", "median"),
        median_received_to_close=("received_to_close_minutes", "median"),
        mean_note_length=("note_text_length_proxy", "mean"),
    ).reset_index()
    window_summary["first_order_classifiable_share"] = window_summary["first_order_classifiable"] / window_summary["records"]
    window_summary["dv_classifiable_share"] = window_summary["dv_classifiable"] / window_summary["records"]

    def md_table(df: pd.DataFrame, cols: list[str], floatfmt: str = ".3f") -> str:
        if df.empty:
            return "No rows available."
        use = [c for c in cols if c in df.columns]
        lines = [
            "| " + " | ".join(use) + " |",
            "| " + " | ".join("---" for _ in use) + " |",
        ]
        for _, row in df[use].iterrows():
            vals = []
            for col in use:
                val = row[col]
                if isinstance(val, float):
                    vals.append(format(val, floatfmt))
                elif pd.isna(val):
                    vals.append("NA")
                else:
                    vals.append(str(val))
            lines.append("| " + " | ".join(vals) + " |")
        return "\n".join(lines)

    rows = []
    for _, r in window_summary.iterrows():
        rows.append(
            "| {source_window} | {records:,} | {first_order_classifiable_share} | {dv_classifiable_share} | {dv_positive:,} | {dv_uncertain:,} | {dispatch} | {onscene} | {close} |".format(
                source_window=r["source_window"],
                records=int(r["records"]),
                first_order_classifiable_share=pct(r["first_order_classifiable_share"]),
                dv_classifiable_share=pct(r["dv_classifiable_share"]),
                dv_positive=int(r["dv_positive"]),
                dv_uncertain=int(r["dv_uncertain"]),
                dispatch=f"{r['median_received_to_dispatch']:.1f}" if pd.notna(r["median_received_to_dispatch"]) else "NA",
                onscene=f"{r['median_dispatch_to_onscene']:.1f}" if pd.notna(r["median_dispatch_to_onscene"]) else "NA",
                close=f"{r['median_received_to_close']:.1f}" if pd.notna(r["median_received_to_close"]) else "NA",
            )
        )

    strategy_table = "Strategy comparison table unavailable."
    strategy_path = OUTPUTS / "workload_strategy_comparison_by_window.csv"
    if strategy_path.exists():
        strategy_df = pd.read_csv(strategy_path)
        keep = [
            "strategy",
            "source_window",
            "call_volume",
            "mean_calls_per_cell",
            "demand_subindex",
            "complexity_subindex",
            "timing_subindex",
            "friction_subindex",
            "workload_index",
        ]
        cols = [c for c in keep if c in strategy_df.columns]
        strategy_table = md_table(strategy_df, cols)

    v2_window_table = "Normalized v2 window table unavailable."
    v2_window_path = OUTPUTS / "workload_index_by_window_v2.csv"
    if v2_window_path.exists():
        v2_df = pd.read_csv(v2_window_path)
        keep = [
            "source_window",
            "days",
            "call_volume",
            "mean_daily_calls",
            "demand_subindex",
            "complexity_subindex",
            "timing_subindex",
            "friction_subindex",
            "workload_index",
            "not_classifiable_rate",
        ]
        cols = [c for c in keep if c in v2_df.columns]
        v2_window_table = md_table(v2_df, cols)

    robust_window_table = "Robust workload table unavailable."
    robust_path = OUTPUTS / "workload_index_robust_by_window.csv"
    if robust_path.exists():
        robust_df = pd.read_csv(robust_path)
        keep = [
            "source_window",
            "days",
            "mean_daily_calls",
            "raw_mean_workload_index",
            "median_workload_index",
            "trimmed_mean_workload_index",
            "winsorized_mean_workload_index",
            "spike_days",
            "max_abs_component",
        ]
        cols = [c for c in keep if c in robust_df.columns]
        robust_window_table = md_table(robust_df, cols)

    loo_table = "Leave-one-day-out table unavailable."
    loo_path = OUTPUTS / "workload_index_leave_one_day_out.csv"
    if loo_path.exists():
        loo_df = pd.read_csv(loo_path)
        keep = [
            "removed_date",
            "removed_raw_workload_index",
            "removed_timing_subindex",
            "leave_one_out_raw_mean",
            "raw_mean_change",
            "leave_one_out_winsorized_mean",
            "winsorized_mean_change",
        ]
        cols = [c for c in keep if c in loo_df.columns]
        loo_table = md_table(loo_df, cols)

    derivation_table = "Derivation table unavailable."
    derivation_path = OUTPUTS / "workload_index_derivation_components.csv"
    if derivation_path.exists():
        deriv_df = pd.read_csv(derivation_path)
        cols = [c for c in ["strategy", "unit", "component", "formula", "baseline"] if c in deriv_df.columns]
        derivation_table = md_table(deriv_df, cols)

    primary_plots = [
        "beland_mechanism_diagnostic.png",
        "workload_index_robust_by_window.png",
        "workload_index_robust_daily.png",
        "workload_index_leave_one_day_out.png",
        "workload_index_daily_v2.png",
        "workload_components_window_v2.png",
        "daily_total_calls.png",
        "window_class_composition.png",
        "daily_operational_delays.png",
        "classification_coverage_daily.png",
        "district_window_heatmap.png",
    ]
    plot_md = "\n".join(f"![{name}](../plots/{name})" for name in primary_plots if name in plot_paths)
    report = f"""# Orange Sky Micro-Dynamics and Workload Measurement Pack

Generated: `{now_utc()}`

## Status

- Source: verified Orange Sky v0.2 first-order NLP labels joined to cached SF CAD source data.
- Rows in panel: `{total:,}`.
- Event-window rows: `{event_n:,}`.
- Secondary DV `not_classifiable` rows: `{dv_not:,}`.
- First-order `unclassifiable_code_context` rows: `{first_unclass:,}`.
- Parser fallback or empty-content rows: `{fallback:,}`.
- Mean note-length proxy: `{mean_note:.1f}` characters.
- Privacy status: no raw CAD notes are exported.

## Executive Diagnosis

This report treats Orange Sky as a descriptive test of **public-safety
production under an environmental shock**, following the Beland-style workload
anchor. The primary research object is not a DV/non-DV split. It is the
emergency-response environment observed through reported-call demand, operational
composition, response timing, geographic spread, and public-data observability.

The earlier composite index that compared raw 6-day event totals with 30-day
window totals is retired as a main evidentiary object. The corrected workload
section below uses normalized daily and district-hour cells first, then derives
window summaries from those standardized cells. This prevents the event window
from being mechanically pushed downward simply because it is shorter.

The current evidence should be read honestly against the Beland framework. If
total reported-call volume does not rise during Orange Sky, the result is not a
Beland-style demand surge. The remaining question is whether the smoke window
shows altered operational composition, longer timing intervals, or greater
public-data observability friction. The daily index is also spike-sensitive, so
robust summaries are now reported before any interpretation. Reported
DV-related labels remain a secondary appendix layer because they are rare
relative to total CAD workload.

## Window Summary

| Window | Records | First-order classifiable | DV classifiable | DV positive | DV uncertain | Median received-to-dispatch min | Median dispatch-to-onscene min | Median received-to-close min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

## Beland Mechanism Crosswalk

| Beland-style mechanism | SF CAD proxy in this pack | Interpretation guardrail |
| --- | --- | --- |
| Emergency demand | Total reported calls by hour/day | Reported call workload, not population-level harm |
| Workload composition | First-order operational class shares | Public safety mix during event-window comparison |
| Resource or routing strain | Received-to-dispatch, dispatch-to-onscene, received-to-close intervals | Descriptive operational timing, not a causal estimate |
| Measurement quality | First-order and DV classification coverage, note-length proxy | Public-data observability and documentation friction |
| DV measurement | Secondary DV labels under multiple denominators | Text-augmented reported-call measure conditional on observability |

## Workload Index Derivation

The workload construct is implemented in two separate specifications so the
choice of algebra does not disappear inside a polished dashboard.

**Strategy A: district-day algebraic index.** This follows the first external
memo. It standardizes demand volume, complexity mix, timing burden, and
documentation friction against seasonal non-event district baselines.

**Strategy B: district-hour matched index.** This follows the second external
memo and is the preferred professor-facing specification. It standardizes
district-hour cells against comparable seasonal non-event cells matched by
district, hour of day, and day of week when available. Window summaries are then
means of standardized daily or hourly cells.

No DV label is used inside either workload index.

### Formula Registry

{derivation_table}

### Preferred v2 Window Summary

{v2_window_table}

## Robust Spike Sensitivity

The daily normalized workload proxy is not treated as final evidence by itself.
The event-window mean is sensitive to one high-leverage timing day, so the main
diagnostic table reports raw mean, median, trimmed mean, winsorized mean, and
spike-day counts.

{robust_window_table}

### Leave-One-Event-Day-Out Sensitivity

{loo_table}

### Strategy Comparison

{strategy_table}

## Figures

{plot_md}

## DV Appendix Status

DV denominator sensitivity outputs are retained as secondary appendix files.
They are not used to define the workload index, and they should not anchor the
main professor-facing story.

## Produced Data Files

{chr(10).join(f'- `{path.relative_to(EXP_DIR)}`' for path in output_paths.values())}

## Interpretation Guardrails

- Use `reported calls`, `event-window comparison`, `operational stress`, and
  `measurement friction`.
- Do not describe these outputs as population-level harm or causal effects.
- Do not interpret `not_classifiable` rows as hidden DV.
- Treat structured descriptions as controlled metadata, not individual stories.

## Methodological Implementation (v0.3 Reallocation)

- Deterministic reallocation (v0.3) is fully implemented to improve classification coverage.
- Reallocation rules are based strictly on safe structured metadata descriptions (specifically, call type original descriptions) and do not use raw note text or exact locations.
- Reallocation is designed to update the first-order operational classification (e.g., assigning previously unclassifiable code contexts or not classifiable DV cases with clear structured keywords to their respective first-order classes). It does not alter the underlying secondary DV labels.
- Remaining `not_classifiable` DV labels are treated as measurement-friction/observability limits rather than administrative or modeling failures.

## Next Coordination Steps

1. Use the v2 normalized workload tables as the only main workload-index evidence.
2. Treat legacy workload tables as backward-compatible diagnostics only.
3. Keep DV outputs in an appendix until the workload story is stable.
"""
    md_path = REPORTS / "professor_micro_dynamics_report.md"
    md_path.write_text(report, encoding="utf-8")

    import markdown
    html_body = markdown.markdown(
        report,
        extensions=["fenced_code", "tables"]
    )
    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Orange Sky Micro-Dynamics Report</title>
  
  <!-- Premium Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  
  <style>
    :root {{
      --bg-primary: #f8fafc;
      --bg-panel: #ffffff;
      --text-primary: #0f172a;
      --text-secondary: #475569;
      --accent: #2563eb;
      --accent-hover: #1d4ed8;
      --border: #e2e8f0;
      --table-header: #f1f5f9;
      --table-row-alt: #f8fafc;
      --shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -4px rgba(0, 0, 0, 0.05);
    }}
    
    [data-theme="dark"] {{
      --bg-primary: #0f172a;
      --bg-panel: #1e293b;
      --text-primary: #f8fafc;
      --text-secondary: #94a3b8;
      --accent: #3b82f6;
      --accent-hover: #60a5fa;
      --border: #334155;
      --table-header: #1e293b;
      --table-row-alt: #0f172a;
      --shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3), 0 4px 6px -4px rgba(0, 0, 0, 0.3);
    }}
    
    * {{
      box-sizing: border-box;
      transition: background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease;
    }}
    
    body {{
      margin: 0;
      padding: 40px 20px;
      background-color: var(--bg-primary);
      color: var(--text-primary);
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      line-height: 1.6;
      font-size: 16px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}
    
    .panel {{
      max-width: 1000px;
      width: 100%;
      background-color: var(--bg-panel);
      padding: 48px;
      border-radius: 12px;
      box-shadow: var(--shadow);
      border: 1px solid var(--border);
      position: relative;
    }}
    
    .theme-toggle {{
      position: absolute;
      top: 32px;
      right: 48px;
      background: var(--table-header);
      border: 1px solid var(--border);
      color: var(--text-primary);
      padding: 8px 16px;
      border-radius: 9999px;
      font-family: 'Outfit', sans-serif;
      font-weight: 500;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.85rem;
    }}
    
    .theme-toggle:hover {{
      background: var(--border);
    }}
    
    h1, h2, h3, h4 {{
      font-family: 'Outfit', sans-serif;
      font-weight: 700;
      margin-top: 1.8rem;
      margin-bottom: 0.8rem;
      letter-spacing: -0.02em;
    }}
    
    h1 {{
      font-size: 2.2rem;
      border-bottom: 2px solid var(--border);
      padding-bottom: 12px;
      margin-top: 0;
      padding-right: 120px; /* Space for theme toggle */
    }}
    
    h2 {{
      font-size: 1.6rem;
      border-bottom: 1px solid var(--border);
      padding-bottom: 8px;
      margin-top: 2.5rem;
    }}
    
    h3 {{
      font-size: 1.3rem;
    }}
    
    p {{
      margin: 0 0 1.2rem;
      color: var(--text-primary);
    }}
    
    ul, ol {{
      margin: 0 0 1.5rem;
      padding-left: 24px;
    }}
    
    li {{
      margin-bottom: 6px;
    }}
    
    a {{
      color: var(--accent);
      text-decoration: none;
    }}
    
    a:hover {{
      color: var(--accent-hover);
      text-decoration: underline;
    }}
    
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 24px 0;
      border-radius: 8px;
      overflow: hidden;
      border: 1px solid var(--border);
      font-size: 0.9rem;
    }}
    
    th, td {{
      padding: 12px 16px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }}
    
    th {{
      background-color: var(--table-header);
      font-weight: 600;
      color: var(--text-primary);
      text-transform: uppercase;
      font-size: 0.8rem;
      letter-spacing: 0.05em;
    }}
    
    tr:nth-child(even) {{
      background-color: var(--table-row-alt);
    }}
    
    code {{
      font-family: Consolas, Monaco, monospace;
      background-color: var(--table-header);
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 0.9em;
    }}
    
    pre {{
      background-color: #0f172a;
      color: #f8fafc;
      padding: 16px;
      border-radius: 8px;
      overflow-x: auto;
      border: 1px solid #1e293b;
    }}
    
    pre code {{
      background-color: transparent;
      padding: 0;
      color: inherit;
    }}
    
    img {{
      max-width: 100%;
      height: auto;
      display: block;
      margin: 32px auto;
      border-radius: 8px;
      box-shadow: var(--shadow);
      border: 1px solid var(--border);
    }}
  </style>
</head>
<body>
  <div class="panel">
    <button class="theme-toggle" onclick="toggleTheme()">
      <span id="theme-icon">🌙</span> <span id="theme-text">Dark Mode</span>
    </button>
    {html_body}
  </div>

  <script>
    function toggleTheme() {{
      const body = document.body;
      const currentTheme = body.getAttribute("data-theme");
      const icon = document.getElementById("theme-icon");
      const text = document.getElementById("theme-text");
      
      if (currentTheme === "dark") {{
        body.removeAttribute("data-theme");
        icon.innerText = "🌙";
        text.innerText = "Dark Mode";
        localStorage.setItem("theme", "light");
      }} else {{
        body.setAttribute("data-theme", "dark");
        icon.innerText = "☀️";
        text.innerText = "Light Mode";
        localStorage.setItem("theme", "dark");
      }}
    }}
    
    // Load theme on startup
    window.onload = function() {{
      const savedTheme = localStorage.getItem("theme");
      if (savedTheme === "dark") {{
        document.body.setAttribute("data-theme", "dark");
        document.getElementById("theme-icon").innerText = "☀️";
        document.getElementById("theme-text").innerText = "Light Mode";
      }}
    }}
  </script>
</body>
</html>
"""
    html_path = REPORTS / "professor_micro_dynamics_report.html"
    html_path.write_text(html_doc, encoding="utf-8")
    return md_path, html_path


def write_metadata(output_paths: dict[str, Path], plot_paths: dict[str, Path], report_paths: tuple[Path, Path], panel: pd.DataFrame) -> None:
    config = {
        "experiment_id": EXP_DIR.name,
        "created_at_utc": now_utc(),
        "start_date": "2020-09-10",
        "end_date": "2020-09-15",
        "city": "sf",
        "purpose": "micro-dynamics-workload",
        "source_experiment": str(LABEL_EXP.relative_to(PROJECT_ROOT)),
        "source_label_csv": str(LABEL_CSV.relative_to(PROJECT_ROOT)),
        "source_cache_glob": str(SOURCE_SOC_DIR.relative_to(PROJECT_ROOT) / "calls_2020*.json"),
        "event_window": {"start": "2020-09-10", "end": "2020-09-15"},
        "privacy": {
            "raw_notes_exported": False,
            "record_ids_hashed": True,
            "exact_addresses_exported": False,
            "note_text_length_proxy_is_aggregate_safe": True,
        },
        "research_language": "descriptive_reported_call_measurement",
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    source_refs = {
        "classification_dataset": str(LABEL_CSV.relative_to(PROJECT_ROOT)),
        "source_cad_cache_files": sorted(str(p.relative_to(PROJECT_ROOT)) for p in SOURCE_SOC_DIR.glob("calls_2020*.json")),
        "brainstorm_inputs": [
            "pilot_911_dv/Brainstorms/20280528/20260528_Gemini_Brainstorm.md",
            "pilot_911_dv/Brainstorms/20280528/RA_2026 - Privacy-safe WebAI Review.pdf",
        ],
    }
    (METADATA / "source_references.json").write_text(json.dumps(source_refs, indent=2), encoding="utf-8")

    files = []
    for dir_path in [DATA_PROCESSED, OUTPUTS, PLOTS, REPORTS, METADATA]:
        if dir_path.exists():
            for p in dir_path.rglob("*"):
                if p.is_file() and p.name != "run_manifest.json":
                    files.append(p)
    if (EXP_DIR / "config.json").exists():
        files.append(EXP_DIR / "config.json")
    notebook_path = EXP_DIR / "notebooks" / "orange_sky_micro_dynamics_overview.ipynb"
    if notebook_path.exists():
        files.append(notebook_path)

    # Deduplicate and sort files list to keep it deterministic
    files = sorted(list(set(files)))

    manifest = {
        "created_at_utc": now_utc(),
        "row_count": int(len(panel)),
        "outputs": [
            {
                "path": str(path.relative_to(EXP_DIR)).replace("\\", "/"),
                "size_bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
            for path in files
        ],
        "privacy_status": "PASS_NO_RAW_NOTES_EXPORTED",
        "language_status": "DESCRIPTIVE_REPORTED_CALL_LANGUAGE",
    }
    (METADATA / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def write_readme() -> None:
    readme = """# Orange Sky Micro-Dynamics and Workload Measurement

This experiment turns the verified Orange Sky first-order NLP dataset into a
professor-facing micro-dynamics pack. It focuses on reported-call workload,
first-order call composition, classification coverage, and operational timing
intervals.

Raw CAD notes are not exported. The script reads note fields only to compute
aggregate-safe text length proxies.

Main report:

- `reports/professor_micro_dynamics_report.md`
- `reports/professor_micro_dynamics_report.html`

Validation:

```powershell
C:\\Users\\zhuyw\\anaconda3\\python.exe pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
C:\\Users\\zhuyw\\anaconda3\\python.exe pilot_911_dv/src/check_project_harness.py
```
"""
    (EXP_DIR / "README.md").write_text(readme, encoding="utf-8")
    memo = """# Memo

This pack implements the WebAI brainstorm's recommended shift from a narrow
reported-DV event result toward micro-level emergency-response workload and
measurement-friction dynamics.

It should be used as a descriptive professor-facing milestone, not as a causal
design.
"""
    (EXP_DIR / "memo.md").write_text(memo, encoding="utf-8")


def main() -> None:
    mkdirs()
    panel = build_record_panel()
    output_paths = build_outputs(panel)
    plot_paths = plot_outputs(panel)
    report_paths = write_report(panel, plot_paths, output_paths)
    write_metadata(output_paths, plot_paths, report_paths, panel)
    write_readme()
    print(f"Built {EXP_DIR}")
    print(f"Rows: {len(panel):,}")
    print(f"Report: {report_paths[0]}")


if __name__ == "__main__":
    main()
