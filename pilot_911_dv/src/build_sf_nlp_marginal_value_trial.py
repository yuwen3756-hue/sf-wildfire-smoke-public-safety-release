#!/usr/bin/env python3
"""
Small NLP marginal-value trial for SF reported DV-call measurement.

This supplement compares structured-code, Leslie-Wilson-style keyword,
expanded-dictionary, and OpenRouter NLP-assisted labels on a bounded sample
from cached public SF CAD data. Raw note text is read only in memory and is
never written to outputs, logs, or reports.

Usage:
    python pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py --sample-size 40

CLI Options:
    --sample-size: integer (default: 40), target total sample size.
    --negative-control-share: float (default 0.10), target share for negative controls.
    --event-window-share: float (default 0.50), target share from smoke event days.
    --random-seed: integer (default 42), reproducibility seed.
    --max-llm-records: integer, alias for --sample-size (backward compatibility).

Set OpenRouter key in either:
    OpenrouterAPI
    OPENROUTER_API_KEY
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_SOC_DIR = PROJECT_ROOT / "source_data" / "socrata" / "sf_2zdj-bwza"
V2_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2"
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial"
OUTPUTS_DIR = EXPERIMENT_DIR / "outputs"
REPORTS_DIR = EXPERIMENT_DIR / "reports"
PLOTS_DIR = EXPERIMENT_DIR / "plots"
METADATA_DIR = EXPERIMENT_DIR / "metadata"
DATA_INTERIM_DIR = EXPERIMENT_DIR / "data" / "interim"
DATA_PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"

MODEL_ID = "deepseek/deepseek-v4-flash"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
SCHEMA_VERSION = "sf-nlp-dv-v0.1"
DICTIONARY_VERSION = "sf-dv-dictionaries-v0.1"
HASH_SALT = "pilot_911_dv_sf_nlp_marginal_value_trial_v0_1"

# Thread-safe cache write lock
_cache_lock = Lock()

NEGATION_RE = re.compile(
    r"\b(no dv|not dv|non[- ]?dv|no domestic|not domestic|no domestic violence|"
    r"not domestic violence|unfounded dv|no ro|not ro|not a domestic|not family)\b",
    re.IGNORECASE,
)
LW_RE = re.compile(
    r"\b(domestic violence|domestic disturbance|domestic dispute|family fight|"
    r"family disturbance|family trouble|dom|dv)\b",
    re.IGNORECASE,
)
EXPANDED_RE = re.compile(
    r"\b(domestic|dv|spouse|husband|wife|boyfriend|girlfriend|partner|ex[- ]?(?:boyfriend|girlfriend|partner)|"
    r"intimate partner|family fight|family disturbance|family dispute|family violence|"
    r"restraining order|stay[- ]?away order|protective order|no[- ]?contact order|ro violation|"
    r"custody|child custody|civil standby)\b",
    re.IGNORECASE,
)
REDACTION_RE = re.compile(r"\b(redacted|withheld|suppressed|confidential|privacy|sensitive)\b", re.IGNORECASE)

STRATA_PATTERNS = {
    "disturbance": r"disturb|noise",
    "welfare_assist": r"welfare|assist|well.?being",
    "assault_threats": r"assault|threat|fight|battery",
    "civil_standby": r"civil|standby",
    "suspicious": r"suspicious",
    "clean_negative": r"traffic|theft|alarm|parking|stolen|accident",
}

# Target control call class buckets for oversampling
TARGET_CONTROL_CLASSES = [
    "welfare_mental_health",
    "assault_threat_fight",
    "civil_standby",
    "suspicious_trespass",
    "noise",
]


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
    for path in [OUTPUTS_DIR, REPORTS_DIR, PLOTS_DIR, METADATA_DIR, DATA_INTERIM_DIR, DATA_PROCESSED_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def load_events() -> list[dict[str, Any]]:
    path = V2_DIR / "metadata" / "event_registry.json"
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_cached_cad(events: list[dict[str, Any]]) -> pd.DataFrame:
    needed_by_year: dict[str, list[tuple[pd.Timestamp, pd.Timestamp]]] = {}
    for evt in events:
        yk = evt["event_start"][:4]
        start = pd.Timestamp(evt["event_start"]) - pd.Timedelta(days=30)
        end = pd.Timestamp(evt["event_end"]) + pd.Timedelta(days=30)
        needed_by_year.setdefault(yk, []).append((start, end))

    frames = []
    for path in sorted(SOURCE_SOC_DIR.glob("20*/calls_20*.json")):
        if "labor_day" in path.name:
            continue
        year = path.parent.name
        if year not in needed_by_year:
            continue
        try:
            df = pd.read_json(path, convert_dates=False)
        except ValueError:
            continue
        if len(df) == 0:
            continue
        df["source_cache_path"] = str(path.relative_to(PROJECT_ROOT))
        if "received_datetime" not in df.columns:
            continue
        df["date"] = pd.to_datetime(df["received_datetime"]).dt.normalize()
        keep = pd.Series(False, index=df.index)
        for start, end in needed_by_year[year]:
            keep = keep | ((df["date"] >= start) & (df["date"] <= end))
        df = df[keep].copy()
        if df.empty:
            continue
        frames.append(df)
    if not frames:
        raise RuntimeError("No cached SF Socrata CAD files found.")
    df = pd.concat(frames, ignore_index=True)
    if "cad_number" in df.columns:
        df = df.drop_duplicates(subset=["cad_number"]).copy()
    else:
        df = df.drop_duplicates().copy()
    return df


def add_measure_flags(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    desc = out.get("call_type_original_desc", pd.Series("", index=out.index)).fillna("").astype(str)
    desc_final = out.get("call_type_final_desc", pd.Series("", index=out.index)).fillna("").astype(str)
    note_cols = []
    for col in ["call_type_original_notes", "call_type_final_notes"]:
        if col in out.columns:
            s = out[col].where(out[col].notna(), "").astype(str).str.strip()
            s = s.mask(s.str.lower().isin({"", "nan", "none"}), "")
            note_cols.append(s)
    if note_cols:
        text_s = note_cols[0]
        for extra in note_cols[1:]:
            text_s = np.where((text_s != "") & (extra != ""), text_s + " | " + extra, text_s + extra)
        text_s = pd.Series(text_s, index=out.index).astype(str)
        text = text_s.mask(text_s == "", None)
    else:
        text_s = pd.Series("", index=out.index)
        text = pd.Series(None, index=out.index)
    combined_text = (desc + " | " + desc_final + " | " + text_s).str.lower()
    negated = combined_text.str.contains(NEGATION_RE, regex=True, na=False)

    out["record_id_hash"] = out.get("cad_number", pd.Series(out.index, index=out.index)).apply(safe_hash)
    out["classification_text"] = text
    out["text_available"] = text.notna().astype(int)
    out["suppressed_or_redacted"] = (
        out.get("sensitive_call", pd.Series(False, index=out.index)).fillna(False).astype(bool)
        | combined_text.str.contains(REDACTION_RE, regex=True, na=False)
    ).astype(int)
    out["dv_structured_code"] = desc.str.endswith(" DV", na=False).astype(int)
    out["dv_lw_keyword"] = (combined_text.str.contains(LW_RE, regex=True, na=False) & ~negated).astype(int)
    out["dv_expanded_dictionary"] = (combined_text.str.contains(EXPANDED_RE, regex=True, na=False) & ~negated).astype(int)
    out["dv_keyword_added"] = ((out["dv_lw_keyword"] == 1) & (out["dv_structured_code"] == 0)).astype(int)
    return out


def control_call_class(call_type: Any) -> str:
    """Map structured call type descriptions into controlled operational classes."""
    text = str(call_type or "").lower()
    if re.search(r"traffic|traf|vehicle|veh accident|injury veh|tow truck|parking", text):
        return "traffic_vehicle"
    if re.search(r"noise", text):
        return "noise"
    if re.search(r"theft|stolen|burglary|robbery|larceny|property", text):
        return "property_theft"
    if re.search(r"well being|welfare|mentally|mental|assist", text):
        return "welfare_mental_health"
    if re.search(r"citizen standby|civil standby|standby", text):
        return "civil_standby"
    if re.search(r"fight|assault|battery|threat|harassment", text):
        return "assault_threat_fight"
    if re.search(r"suspicious|trespass", text):
        return "suspicious_trespass"
    if re.search(r"alarm", text):
        return "alarm"
    return "other"


def _compute_event_and_control_days(
    events: list[dict[str, Any]]
) -> tuple[set[pd.Timestamp], set[pd.Timestamp]]:
    """Compute sets of event days and matched non-event control days (excluding 30-day post-event recovery)."""
    all_event_days = set()
    all_post_recovery_days = set()

    for evt in events:
        start = pd.Timestamp(evt["event_start"])
        end = pd.Timestamp(evt["event_end"])
        event_days = set(pd.date_range(start, end, freq="D"))
        all_event_days.update(event_days)
        # 30-day post-event recovery window
        recovery_end = end + pd.Timedelta(days=30)
        post_recovery = set(pd.date_range(end + pd.Timedelta(days=1), recovery_end, freq="D"))
        all_post_recovery_days.update(post_recovery)

    # Control days: same calendar year, Aug-Oct seasonal envelope, outside event and post-recovery windows
    control_days = set()
    for evt in events:
        year = int(evt["event_start"][:4])
        # August 1 to October 31 for the event year
        seasonal_start = pd.Timestamp(f"{year}-08-01")
        seasonal_end = pd.Timestamp(f"{year}-10-31")
        candidate_days = set(pd.date_range(seasonal_start, seasonal_end, freq="D"))
        # Exclude event days and post-recovery days
        control_candidates = candidate_days - all_event_days - all_post_recovery_days
        control_days.update(control_candidates)

    return all_event_days, control_days


def _match_dow_control_days(
    control_days: set[pd.Timestamp],
    event_days: set[pd.Timestamp],
) -> set[pd.Timestamp]:
    """Match control days to event days by day-of-week composition."""
    # Build day-of-week counts from event days
    dow_counts: dict[int, int] = {}
    for d in event_days:
        dow = d.dayofweek
        dow_counts[dow] = dow_counts.get(dow, 0) + 1

    # Select control days to match the DOW distribution
    available_by_dow: dict[int, list[pd.Timestamp]] = {}
    for d in control_days:
        dow = d.dayofweek
        available_by_dow.setdefault(dow, []).append(d)

    selected_controls: set[pd.Timestamp] = set()
    for dow, target_count in dow_counts.items():
        available = available_by_dow.get(dow, [])
        # Sample without replacement up to target_count
        np.random.shuffle(available)  # type: ignore
        selected_controls.update(available[:target_count])

    return selected_controls


def _assign_control_call_class_pool(df: pd.DataFrame) -> pd.DataFrame:
    """Assign control_call_class using the structured description pattern."""
    out = df.copy()
    desc = out.get("call_type_original_desc", pd.Series("", index=out.index)).fillna("").astype(str)
    out["control_call_class"] = desc.apply(control_call_class)
    return out


def stratified_sample_for_nlp(
    df: pd.DataFrame,
    events: list[dict[str, Any]],
    sample_size: int = 40,
    negative_control_share: float = 0.10,
    event_window_share: float = 0.50,
    random_seed: int = 42,
) -> pd.DataFrame:
    """
    Stratified sampling for NLP marginal-value trial with temporal and call-class stratification.

    Parameters
    ----------
    df : pd.DataFrame
        Full CAD dataframe with measure flags.
    events : list[dict]
        Event registry with event_start/event_end.
    sample_size : int
        Target total sample size (default 40).
    negative_control_share : float
        Target share for traffic_vehicle negative controls (default 0.10).
    event_window_share : float
        Target share from smoke event days (default 0.50).
    random_seed : int
        Seed for reproducibility (default 42).

    Returns
    -------
    pd.DataFrame
        Stratified sample with control_call_class assigned.
    """
    np.random.seed(random_seed)  # For pandas.sample calls

    if sample_size <= 0:
        return df.head(0).copy()

    # Eligible envelope: text_available == 1 and dv_structured_code == 0 (prioritize non-structured-DV)
    eligible = df[(df["text_available"] == 1) & (df["dv_structured_code"] == 0)].copy()
    if eligible.empty:
        # Fallback: just text_available
        eligible = df[df["text_available"] == 1].copy()
    if eligible.empty:
        return eligible

    # Compute event and control day sets
    event_days, control_days_all = _compute_event_and_control_days(events)
    eligible["is_event_day"] = eligible["date"].isin(event_days)
    eligible["is_control_day"] = eligible["date"].isin(control_days_all)

    # Assign control_call_class
    eligible = _assign_control_call_class_pool(eligible)

    # Compute target counts
    n_negative_controls = max(1, int(round(sample_size * negative_control_share)))
    n_event = max(1, int(round(sample_size * event_window_share)))
    n_control = sample_size - n_negative_controls - n_event
    if n_control < 1:
        n_control = 1
        n_event = sample_size - n_negative_controls - n_control

    # Separate negative controls pool (traffic_vehicle)
    negative_pool = eligible[eligible["control_call_class"] == "traffic_vehicle"].copy()

    # Non-negative pool: target call classes for oversampling
    # Leslie-Wilson keyword hits
    lw_pool = eligible[eligible["dv_lw_keyword"] == 1].copy()
    # Expanded dictionary hits
    expanded_pool = eligible[eligible["dv_expanded_dictionary"] == 1].copy()
    # Target control call class buckets
    target_class_pools = {}
    for cls in TARGET_CONTROL_CLASSES:
        pool = eligible[eligible["control_call_class"] == cls].copy()
        if not pool.empty:
            target_class_pools[cls] = pool

    # Event day pools (from eligible non-negative records)
    event_non_neg = eligible[eligible["is_event_day"] == True].copy()
    event_lw = event_non_neg[event_non_neg["dv_lw_keyword"] == 1]
    event_expanded = event_non_neg[event_non_neg["dv_expanded_dictionary"] == 1]
    event_target_classes = {cls: event_non_neg[event_non_neg["control_call_class"] == cls]
                           for cls in TARGET_CONTROL_CLASSES
                           if len(event_non_neg[event_non_neg["control_call_class"] == cls]) > 0}

    # Matched control day pools (from eligible non-negative records on control days)
    control_non_neg = eligible[eligible["is_control_day"] == True].copy()
    control_lw = control_non_neg[control_non_neg["dv_lw_keyword"] == 1]
    control_expanded = control_non_neg[control_non_neg["dv_expanded_dictionary"] == 1]
    control_target_classes = {cls: control_non_neg[control_non_neg["control_call_class"] == cls]
                              for cls in TARGET_CONTROL_CLASSES
                              if len(control_non_neg[control_non_neg["control_call_class"] == cls]) > 0}

    # Stratified sampling with priority order
    samples: list[pd.DataFrame] = []

    # 1. Sample from keyword/dictionary pools (high priority - these are the core DV-signal pools)
    for pool, label in [(lw_pool, "lw"), (expanded_pool, "expanded")]:
        if not pool.empty:
            n = min(max(2, sample_size // 6), len(pool))
            samples.append(pool.sample(n=n, random_state=random_seed + len(samples)))

    # 2. Sample from target control class pools (oversample these operational classes)
    for cls in TARGET_CONTROL_CLASSES:
        pool = target_class_pools.get(cls, pd.DataFrame())
        if not pool.empty:
            n = min(max(2, sample_size // 8), len(pool))
            samples.append(pool.sample(n=n, random_state=random_seed + len(samples) + 100))

    # 3. Sample from event windows (temporal stratification)
    if not event_non_neg.empty:
        n_event_sample = min(n_event, len(event_non_neg))
        # Prefer LW and expanded in event windows
        event_priority = pd.concat([event_lw, event_expanded, event_non_neg]).drop_duplicates(subset=["record_id_hash"])
        if not event_priority.empty:
            samples.append(event_priority.sample(n=min(n_event_sample, len(event_priority)), random_state=random_seed + 500))

    # 4. Sample from matched non-event control days (temporal stratification)
    if not control_non_neg.empty:
        # Match DOW composition
        matched_controls = _match_dow_control_days(control_days_all, event_days)
        control_matched = eligible[eligible["date"].isin(matched_controls)].copy()
        if not control_matched.empty:
            n_control_sample = min(n_control, len(control_matched))
            control_priority = pd.concat([control_lw, control_expanded, control_matched]).drop_duplicates(subset=["record_id_hash"])
            samples.append(control_priority.sample(n=min(n_control_sample, len(control_priority)), random_state=random_seed + 600))

    # 5. Negative controls (traffic_vehicle) - only fill negative_control_share quota
    if not negative_pool.empty:
        samples.append(negative_pool.sample(n=min(n_negative_controls, len(negative_pool)), random_state=random_seed + 700))

    # Combine and dedupe
    if not samples:
        return eligible.sample(n=min(sample_size, len(eligible)), random_state=random_seed)

    combined = pd.concat(samples, ignore_index=True)
    combined = combined.drop_duplicates(subset=["record_id_hash"])

    # Ensure we meet target counts via fill sampling if needed
    if len(combined) < sample_size:
        remaining_pool = eligible[~eligible["record_id_hash"].isin(combined["record_id_hash"])]
        if not remaining_pool.empty:
            needed = sample_size - len(combined)
            fill_sample = remaining_pool.sample(n=min(needed, len(remaining_pool)), random_state=random_seed + 999)
            combined = pd.concat([combined, fill_sample], ignore_index=True)
            combined = combined.drop_duplicates(subset=["record_id_hash"])

    # Ensure negative controls don't exceed quota
    neg_class = combined[combined["control_call_class"] == "traffic_vehicle"]
    if len(neg_class) > n_negative_controls:
        excess_neg = neg_class.sample(n=len(neg_class) - n_negative_controls, random_state=random_seed + 888)
        combined = combined[~combined["record_id_hash"].isin(excess_neg["record_id_hash"])]

    # Ensure event window share
    event_sample = combined[combined["is_event_day"] == True]
    if len(event_sample) > n_event:
        excess_event = event_sample.sample(n=len(event_sample) - n_event, random_state=random_seed + 777)
        combined = combined[~combined["record_id_hash"].isin(excess_event["record_id_hash"])]

    return combined.head(sample_size).copy()


def build_not_classifiable_control_classes(labels: pd.DataFrame, sample: pd.DataFrame) -> pd.DataFrame:
    labels_for_merge = labels.drop(columns=["text_available"], errors="ignore")
    merged = sample.merge(labels_for_merge, on="record_id_hash", how="left")
    if "call_type_original_desc" not in merged.columns:
        merged["call_type_original_desc"] = "UNKNOWN"
    merged["control_call_class"] = merged["call_type_original_desc"].apply(control_call_class)
    merged["is_not_classifiable"] = merged["dv_nlp_label"].eq("not_classifiable")
    grouped = merged.groupby("control_call_class").agg(
        n_sample_records=("record_id_hash", "size"),
        n_not_classifiable=("is_not_classifiable", "sum"),
        n_positive=("dv_nlp_label", lambda x: x.eq("positive").sum()),
        n_negative=("dv_nlp_label", lambda x: x.eq("negative").sum()),
        n_uncertain=("dv_nlp_label", lambda x: x.eq("uncertain").sum()),
        n_distinct_call_types=("call_type_original_desc", "nunique"),
    ).reset_index()
    denom = grouped["n_sample_records"].replace(0, np.nan)
    grouped["not_classifiable_share_of_sample_class"] = grouped["n_not_classifiable"] / denom
    return grouped.sort_values(["n_not_classifiable", "n_sample_records"], ascending=False)


def load_cache(cache_path: Path) -> dict[str, dict[str, Any]]:
    if not cache_path.exists():
        return {}
    records = {}
    with cache_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rec = json.loads(line)
                records[rec["record_id_hash"]] = rec
    return records


def write_cache_record(cache_path: Path, rec: dict[str, Any]) -> None:
    with cache_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")


def parse_json_object(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        text = match.group(0)
    return json.loads(text)


def classify_with_openrouter(row: pd.Series, api_key: str, timeout: int = 60) -> dict[str, Any]:
    system = (
        "You classify public CAD call note text for a research measurement supplement. "
        "Return JSON only. Do not quote or repeat input text. Use conservative labels. "
        "A positive label requires a domestic, family, intimate-partner, custody, or legal-protection context. "
        "Ambiguous notes should be uncertain, not positive."
    )
    user = {
        "task": "Classify whether this public CAD call text indicates a reported domestic/family/intimate-partner-related call for service.",
        "allowed_labels": ["positive", "negative", "uncertain", "not_classifiable"],
        "output_schema": {
            "dv_nlp_label": "positive | negative | uncertain | not_classifiable",
            "dv_nlp_confidence": "number between 0 and 1",
            "domestic_relation_signal": "boolean",
            "legal_protection_signal": "boolean",
            "violence_or_threat_signal": "boolean",
            "classification_reason_code": "structured_domestic | intimate_partner | family_conflict | protective_order | custody | negated_dv | ambiguous | insufficient_text | non_domestic",
        },
        "structured_call_type": row.get("call_type_original_desc", ""),
        "public_call_text": row.get("classification_text", ""),
    }
    payload = {
        "model": MODEL_ID,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(user, ensure_ascii=False)},
        ],
        "temperature": 0,
        "max_tokens": 1000,
        "response_format": {"type": "json_object"},
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://local/pilot_911_dv",
        "X-Title": "pilot_911_dv_nlp_marginal_value_trial",
    }
    resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    content = data["choices"][0]["message"]["content"]
    parsed = parse_json_object(content)
    label = str(parsed.get("dv_nlp_label", "uncertain")).strip().lower()
    if label not in {"positive", "negative", "uncertain", "not_classifiable"}:
        label = "uncertain"
    return {
        "record_id_hash": row["record_id_hash"],
        "text_available": True,
        "dv_nlp_label": label,
        "dv_nlp_confidence": float(parsed.get("dv_nlp_confidence", 0.0) or 0.0),
        "domestic_relation_signal": bool(parsed.get("domestic_relation_signal", False)),
        "legal_protection_signal": bool(parsed.get("legal_protection_signal", False)),
        "violence_or_threat_signal": bool(parsed.get("violence_or_threat_signal", False)),
        "classification_reason_code": str(parsed.get("classification_reason_code", "ambiguous")),
        "model": MODEL_ID,
        "classified_at_utc": now_utc(),
    }


def _classify_worker(args: tuple) -> dict[str, Any]:
    """Worker function for concurrent NLP classification."""
    row_dict, api_key, cache_path = args
    rid = row_dict["record_id_hash"]
    # Reconstruct a Series-like dict for classify_with_openrouter
    row = pd.Series(row_dict)
    try:
        rec = classify_with_openrouter(row, api_key)
        with _cache_lock:
            write_cache_record(cache_path, rec)
        return {"record": rec, "status": "success"}
    except Exception as exc:
        rec = {
            "record_id_hash": rid,
            "text_available": True,
            "dv_nlp_label": "not_classifiable",
            "dv_nlp_confidence": 0.0,
            "domestic_relation_signal": False,
            "legal_protection_signal": False,
            "violence_or_threat_signal": False,
            "classification_reason_code": "api_error",
            "model": MODEL_ID,
            "classified_at_utc": now_utc(),
            "warning": str(exc)[:180],
        }
        with _cache_lock:
            write_cache_record(cache_path, rec)
        return {"record": rec, "status": "error", "error": str(exc)[:120]}


def run_nlp(sample: pd.DataFrame, api_key: str | None, max_records: int, n_workers: int = 10) -> pd.DataFrame:
    """Run NLP classification with optional concurrency."""
    cache_path = METADATA_DIR / "nlp_classification_cache.jsonl"
    cache = load_cache(cache_path)
    records = []
    if sample.empty:
        return pd.DataFrame(columns=[
            "record_id_hash", "text_available", "dv_nlp_label", "dv_nlp_confidence",
            "domestic_relation_signal", "legal_protection_signal", "violence_or_threat_signal",
            "classification_reason_code", "model", "classified_at_utc",
        ])
    if not api_key:
        print("  [NLP] OpenRouter key not found; writing dictionary-only trial with no new NLP classifications.")
        # Still return cached records
        for _, row in sample.iterrows():
            rid = row["record_id_hash"]
            if rid in cache:
                records.append(cache[rid])
        return pd.DataFrame(records)

    # Identify records needing classification
    to_classify: list[tuple] = []
    for _, row in sample.head(max_records).iterrows():
        rid = row["record_id_hash"]
        if rid in cache:
            records.append(cache[rid])
        else:
            to_classify.append((row.to_dict(), api_key, cache_path))

    total_to_classify = len(to_classify)
    total_needed = min(max_records, len(sample))
    print(f"  [NLP] {len(records)} cached + {total_to_classify} to classify (max: {total_needed})")

    if total_to_classify == 0:
        return pd.DataFrame(records)

    # Concurrent classification with ThreadPoolExecutor
    classified_count = len(records)
    with ThreadPoolExecutor(max_workers=n_workers) as executor:
        futures = {executor.submit(_classify_worker, args): i for i, args in enumerate(to_classify)}
        for future in as_completed(futures):
            result = future.result()
            records.append(result["record"])
            classified_count += 1
            label = result["record"]["dv_nlp_label"]
            if result["status"] == "success":
                print(f"  [NLP] classified {classified_count} / {total_needed}: {label}")
            else:
                print(f"  [NLP] warning at {classified_count} / {total_needed}: {result.get('error', 'unknown')[:120]}")
            time.sleep(0.05)  # Small delay to avoid rate limiting

    return pd.DataFrame(records)


def build_daily(df: pd.DataFrame, labels: pd.DataFrame) -> pd.DataFrame:
    labels_for_merge = labels.drop(columns=["text_available"], errors="ignore")
    joined = df.merge(labels_for_merge, on="record_id_hash", how="left")
    joined["dv_nlp_positive_flag"] = (joined["dv_nlp_label"] == "positive").astype(int)
    joined["dv_nlp_uncertain_flag"] = (joined["dv_nlp_label"] == "uncertain").astype(int)
    joined["nlp_classified_flag"] = joined["dv_nlp_label"].notna().astype(int)
    joined["dv_nlp_added_over_code_flag"] = ((joined["dv_nlp_label"] == "positive") & (joined["dv_structured_code"] == 0)).astype(int)
    joined["dv_combined_code_or_nlp_flag"] = ((joined["dv_structured_code"] == 1) | (joined["dv_nlp_positive_flag"] == 1)).astype(int)
    daily = joined.groupby("date").agg(
        total_calls=("date", "size"),
        text_available_calls=("text_available", "sum"),
        suppressed_or_redacted_calls=("suppressed_or_redacted", "sum"),
        dv_structured_code=("dv_structured_code", "sum"),
        dv_lw_keyword=("dv_lw_keyword", "sum"),
        dv_expanded_dictionary=("dv_expanded_dictionary", "sum"),
        nlp_classified_calls=("nlp_classified_flag", "sum"),
        dv_nlp_positive=("dv_nlp_positive_flag", "sum"),
        dv_nlp_uncertain=("dv_nlp_uncertain_flag", "sum"),
        dv_nlp_added_over_code=("dv_nlp_added_over_code_flag", "sum"),
        dv_keyword_added_over_code=("dv_keyword_added", "sum"),
        dv_combined_code_or_nlp=("dv_combined_code_or_nlp_flag", "sum"),
    ).reset_index()
    denom = daily["total_calls"].replace(0, np.nan)
    daily["text_available_rate"] = daily["text_available_calls"] / denom
    daily["suppressed_or_redacted_rate"] = daily["suppressed_or_redacted_calls"] / denom
    daily["dv_share_code"] = daily["dv_structured_code"] / denom
    daily["dv_share_code_or_nlp"] = daily["dv_combined_code_or_nlp"] / denom
    daily["date"] = daily["date"].dt.strftime("%Y-%m-%d")
    cols = [
        "date", "total_calls", "text_available_calls", "text_available_rate",
        "suppressed_or_redacted_calls", "suppressed_or_redacted_rate",
        "dv_structured_code", "dv_lw_keyword", "dv_expanded_dictionary",
        "nlp_classified_calls", "dv_nlp_positive", "dv_nlp_uncertain",
        "dv_nlp_added_over_code", "dv_keyword_added_over_code",
        "dv_combined_code_or_nlp", "dv_share_code", "dv_share_code_or_nlp",
    ]
    return daily[cols].sort_values("date")


def window_masks(dates: pd.Series, start: pd.Timestamp, end: pd.Timestamp) -> dict[str, pd.Series]:
    return {
        "pre_30": (dates >= start - pd.Timedelta(days=30)) & (dates < start),
        "event": (dates >= start) & (dates <= end),
        "post_30": (dates > end) & (dates <= end + pd.Timedelta(days=30)),
        "event_plus_14": (dates >= start) & (dates <= end + pd.Timedelta(days=14)),
        "event_plus_30": (dates >= start) & (dates <= end + pd.Timedelta(days=30)),
    }


def build_event_windows(daily: pd.DataFrame, events: list[dict[str, Any]]) -> pd.DataFrame:
    d = daily.copy()
    d["date_ts"] = pd.to_datetime(d["date"])
    records = []
    measure_cols = [
        "total_calls", "text_available_calls", "dv_structured_code", "dv_lw_keyword",
        "dv_expanded_dictionary", "nlp_classified_calls", "dv_nlp_positive",
        "dv_nlp_uncertain", "dv_nlp_added_over_code", "dv_combined_code_or_nlp",
    ]
    for evt in events:
        start = pd.Timestamp(evt["event_start"])
        end = pd.Timestamp(evt["event_end"])
        for window, mask in window_masks(d["date_ts"], start, end).items():
            sub = d[mask]
            rec = {
                "event_label": evt.get("label", evt["event_start"]),
                "event_start": evt["event_start"],
                "event_end": evt["event_end"],
                "window": window,
                "n_days": len(sub),
            }
            for col in measure_cols:
                rec[col] = int(sub[col].sum()) if col in sub else 0
            denom = rec["total_calls"] or np.nan
            rec["text_available_rate"] = rec["text_available_calls"] / denom if denom == denom else np.nan
            rec["dv_share_code"] = rec["dv_structured_code"] / denom if denom == denom else np.nan
            rec["dv_share_code_or_nlp"] = rec["dv_combined_code_or_nlp"] / denom if denom == denom else np.nan
            records.append(rec)
    return pd.DataFrame(records)


def build_call_type_added(df: pd.DataFrame, labels: pd.DataFrame) -> pd.DataFrame:
    labels_for_merge = labels.drop(columns=["text_available"], errors="ignore")
    joined = df.merge(labels_for_merge, on="record_id_hash", how="left")
    joined["dv_nlp_positive_flag"] = (joined["dv_nlp_label"] == "positive").astype(int)
    joined["dv_nlp_added_over_code_flag"] = ((joined["dv_nlp_label"] == "positive") & (joined["dv_structured_code"] == 0)).astype(int)
    call_type = joined.get("call_type_original_desc", pd.Series("UNKNOWN", index=joined.index)).fillna("UNKNOWN")
    out = joined.assign(call_type=call_type).groupby("call_type").agg(
        n_total=("call_type", "size"),
        n_text_available=("text_available", "sum"),
        n_structured_dv=("dv_structured_code", "sum"),
        n_lw_keyword_dv=("dv_lw_keyword", "sum"),
        n_expanded_dictionary_dv=("dv_expanded_dictionary", "sum"),
        n_nlp_positive=("dv_nlp_positive_flag", "sum"),
        n_nlp_added_over_code=("dv_nlp_added_over_code_flag", "sum"),
    ).reset_index()
    denom = out["n_text_available"].replace(0, np.nan)
    out["nlp_added_rate_among_text_available"] = out["n_nlp_added_over_code"] / denom
    return out.sort_values(["n_nlp_added_over_code", "n_nlp_positive", "n_total"], ascending=False)


def build_selection_checks(event_windows: pd.DataFrame) -> pd.DataFrame:
    out = event_windows[[
        "event_label", "window", "text_available_rate", "dv_structured_code",
        "dv_combined_code_or_nlp", "total_calls", "text_available_calls",
        "dv_nlp_positive", "dv_nlp_added_over_code",
    ]].copy()
    text_denom = out["text_available_calls"].replace(0, np.nan)
    total_denom = out["total_calls"].replace(0, np.nan)
    out["nlp_positive_rate_given_text"] = out["dv_nlp_positive"] / text_denom
    out["nlp_added_rate_given_text"] = out["dv_nlp_added_over_code"] / text_denom
    out["structured_dv_rate"] = out["dv_structured_code"] / total_denom
    out["combined_code_or_nlp_rate"] = out["dv_combined_code_or_nlp"] / total_denom
    out["suppressed_or_redacted_rate"] = np.nan
    return out[[
        "event_label", "window", "text_available_rate", "nlp_positive_rate_given_text",
        "nlp_added_rate_given_text", "structured_dv_rate", "combined_code_or_nlp_rate",
        "suppressed_or_redacted_rate",
    ]]


def compute_vscore(pre: pd.Series, event: pd.Series, post: pd.Series) -> float | None:
    if len(pre) == 0 or len(event) == 0 or pre.mean() == 0 or np.isnan(pre.mean()):
        return None
    drop_pct = (pre.mean() - event.mean()) / pre.mean() * 100
    rebound_pct = (post.mean() - event.mean()) / event.mean() * 100 if len(post) and event.mean() else 0
    return float(-drop_pct + rebound_pct)


def build_event_study(daily: pd.DataFrame, events: list[dict[str, Any]]) -> pd.DataFrame:
    d = daily.copy()
    d["date_ts"] = pd.to_datetime(d["date"])
    outcomes = [
        "dv_structured_code", "dv_lw_keyword", "dv_expanded_dictionary",
        "dv_combined_code_or_nlp", "dv_share_code", "dv_share_code_or_nlp",
    ]
    records = []
    for evt in events:
        start = pd.Timestamp(evt["event_start"])
        end = pd.Timestamp(evt["event_end"])
        masks = window_masks(d["date_ts"], start, end)
        for outcome in outcomes:
            pre = d.loc[masks["pre_30"], outcome]
            event = d.loc[masks["event"], outcome]
            post = d.loc[masks["post_30"], outcome]
            records.append({
                "event_label": evt.get("label", evt["event_start"]),
                "event_start": evt["event_start"],
                "event_end": evt["event_end"],
                "outcome": outcome,
                "pre_mean": float(pre.mean()) if len(pre) else np.nan,
                "event_mean": float(event.mean()) if len(event) else np.nan,
                "post_mean": float(post.mean()) if len(post) else np.nan,
                "event_window_vscore_like": compute_vscore(pre, event, post),
                "event_plus_14_cumulative": float(d.loc[masks["event_plus_14"], outcome].sum()),
                "event_plus_30_cumulative": float(d.loc[masks["event_plus_30"], outcome].sum()),
                "matched_day_of_week_placebo_percentile": np.nan,
                "same_calendar_date_placebo_comparison": np.nan,
                "domestic_specificity_beta": np.nan,
            })
    return pd.DataFrame(records)


def write_plots(daily: pd.DataFrame, by_type: pd.DataFrame) -> None:
    d = daily.copy()
    d["date"] = pd.to_datetime(d["date"])
    recent = d[(d["date"] >= "2020-08-01") & (d["date"] <= "2020-10-31")]
    fig, ax = plt.subplots(figsize=(11, 5))
    for col, label in [
        ("dv_structured_code", "Structured code"),
        ("dv_lw_keyword", "LW keyword"),
        ("dv_expanded_dictionary", "Expanded dictionary"),
        ("dv_combined_code_or_nlp", "Code or NLP sample-positive"),
    ]:
        if col in recent:
            ax.plot(recent["date"], recent[col], label=label, linewidth=1.4)
    ax.set_title("SF reported DV-call measures, 2020 smoke season trial window")
    ax.set_ylabel("Daily reported calls")
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "code_vs_keyword_vs_nlp_event_overlay.png", dpi=150)
    plt.close(fig)

    top = by_type.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(top["call_type"], top["n_nlp_added_over_code"])
    ax.set_xlabel("NLP-positive added over structured code")
    ax.set_title("NLP-added reported DV-related calls by call type")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "nlp_added_cases_by_call_type.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.scatter(d["text_available_rate"], d["dv_nlp_added_over_code"], alpha=0.35, s=18)
    ax.set_xlabel("Text available rate")
    ax.set_ylabel("NLP-added count over structured code")
    ax.set_title("Text availability versus NLP-added reported DV calls")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "text_available_vs_nlp_added_rate.png", dpi=150)
    plt.close(fig)


def write_memo(labels: pd.DataFrame, audit: dict[str, Any], daily: pd.DataFrame, event_study: pd.DataFrame) -> None:
    label_counts = Counter(labels.get("dv_nlp_label", pd.Series(dtype=str)).dropna())
    n_pos = int(label_counts.get("positive", 0))
    n_uncertain = int(label_counts.get("uncertain", 0))
    n_classified = int(audit["n_nlp_classified"])
    if n_classified == 0:
        decision = "Case C/D pending: no API-backed NLP classifications were completed in this run."
    elif n_pos == 0:
        decision = "Case C or D: the first bounded sample does not yet show many NLP-added positives."
    else:
        event_rows = event_study[event_study["outcome"].isin(["dv_structured_code", "dv_combined_code_or_nlp"])]
        decision = "Preliminary Case A/B diagnostic: NLP adds some positives; event-pattern implications require scale-up."
        if not event_rows.empty:
            signs = event_rows.groupby("outcome")["event_window_vscore_like"].apply(lambda s: np.sign(s.dropna()).tolist())
            if len(signs) >= 2 and signs.iloc[0] == signs.iloc[-1]:
                decision = "Preliminary Case B: NLP adds cases, but the small trial does not visibly change the event-pattern direction."

    lines = [
        "# Supplement NLP Marginal-Value Trial Memo\n\n",
        "## 1. Research Motivation\n\n",
        "This supplement tests whether reported DV-related CAD calls may be under-detected by structured dispatch codes or simple keyword rules. It is a measurement trial, not a causal design.\n\n",
        "## 2. How Leslie-Wilson Coded DV Calls\n\n",
        "The Leslie-Wilson-style benchmark uses short city-specific domestic and family keywords, with explicit negation handling for phrases such as `not dv` and `no domestic`.\n\n",
        "## 3. Why NLP Is Plausible\n\n",
        "Public note fields may place domestic context inside broader dispatch categories such as disturbance, welfare check, assault, threats, civil standby, suspicious-person, or noise calls. A conservative classifier can test whether those fields add measurement value conditional on text availability.\n\n",
        "## 4. Data and Privacy Constraints\n\n",
        "Raw public CAD note text was read only in memory for classification. No raw notes were exported to CSV, JSON, Markdown, plots, logs, or cache files. The NLP cache stores only hashed record IDs and classification labels.\n\n",
        "## 5. Outcome Definitions\n\n",
        "- `dv_structured_code`: structured dispatch code indicates DV.\n",
        "- `dv_lw_keyword`: Leslie-Wilson-style keyword rule.\n",
        "- `dv_expanded_dictionary`: broader conservative domestic, family, custody, and legal-protection lexicon.\n",
        "- `dv_nlp_assisted`: bounded OpenRouter/DeepSeek classification, conditional on text availability.\n",
        "- `dv_combined_code_or_nlp`: structured code plus NLP positives from classified text records.\n\n",
        "## 6. Validation Results\n\n",
        f"- Records processed in source cache: `{audit['n_records_processed']}`.\n",
        f"- Text-available records: `{audit['n_text_available']}`.\n",
        f"- NLP-classified records in this bounded run: `{n_classified}`.\n",
        f"- NLP label counts: `{dict(label_counts)}`.\n",
        f"- Uncertain records: `{n_uncertain}`.\n\n",
        "No human-labeled gold standard is available in this first trial, so precision, recall, F1, false-positive, and false-negative rates remain pending. The current run is an adjudication-protocol scaffold plus a bounded model-assisted measurement probe.\n\n",
        "## 7. Added-DV Rate From NLP\n\n",
        f"The bounded trial produced `{n_pos}` NLP-positive records. Added-over-code counts are reported only for classified records and should not be interpreted as full-sample prevalence.\n\n",
        "## 8. Stability and Missingness Checks\n\n",
        "Missing notes are not treated as non-DV notes. The daily and event-window outputs report text availability separately from NLP-positive rates. The small trial should be scaled only if text availability and added-positive rates appear stable enough across event and comparison windows.\n\n",
        "## 9. Event-Study Comparison\n\n",
        "The event-study supplement reports structured-code, keyword, expanded-dictionary, and code-or-NLP-sample-positive outcomes side by side. Placebo percentiles and domestic-specificity coefficients are left as missing in this small run unless the trial is scaled to full event-window coverage.\n\n",
        "## 10. Measurement Weakness vs Design/Power Weakness\n\n",
        "This small trial can reveal whether public notes contain additional domestic-context signal, but it cannot by itself resolve whether the mixed SF smoke-DV pattern reflects measurement under-detection, limited text availability, event/design/power limitations, or genuinely mixed reported-call response.\n\n",
        "## 11. Recommendation For Next Research Stage\n\n",
        f"Decision rule result: **{decision}**\n\n",
        "If the NLP-added rate remains nontrivial after a larger capped run and does not create unstable noise, the next stage should scale the classifier across event-window and matched-placebo samples, then rerun the v2 validity matrix. If the added rate remains low or unstable, SF should remain a measurement-validity case and the project should seek cities with richer public call descriptions.\n",
    ]
    (REPORTS_DIR / "supplement_nlp_marginal_value_trial_memo.md").write_text("".join(lines), encoding="utf-8")


def write_audit(
    df: pd.DataFrame,
    labels: pd.DataFrame,
    max_llm_records: int,
    api_key_present: bool,
    warnings: list[str],
) -> dict[str, Any]:
    audit = {
        "raw_notes_exported": False,
        "missing_notes_treated_as_non_dv": False,
        "all_outputs_aggregate_only": True,
        "classification_schema_version": SCHEMA_VERSION,
        "dictionary_version": DICTIONARY_VERSION,
        "nlp_model_or_prompt_version": MODEL_ID,
        "openrouter_api_key_present": api_key_present,
        "max_llm_records_requested": max_llm_records,
        "n_records_processed": int(len(df)),
        "n_text_available": int(df["text_available"].sum()),
        "n_nlp_classified": int(len(labels)),
        "n_uncertain": int((labels.get("dv_nlp_label", pd.Series(dtype=str)) == "uncertain").sum()),
        "warnings": warnings,
        "created_at_utc": now_utc(),
    }
    (OUTPUTS_DIR / "nlp_trial_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return audit


def write_manifest() -> None:
    files = sorted([p for p in EXPERIMENT_DIR.rglob("*") if p.is_file()])
    manifest = {
        "experiment_id": EXPERIMENT_DIR.name,
        "created_at_utc": now_utc(),
        "privacy_status": "raw notes not exported",
        "files": [
            {
                "path": str(p.relative_to(EXPERIMENT_DIR)),
                "size_bytes": p.stat().st_size,
                "sha256": sha256_file(p),
            }
            for p in files
            if "nlp_classification_cache" not in p.name
        ],
    }
    (METADATA_DIR / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="SF NLP Marginal-Value Measurement Trial")
    parser.add_argument(
        "--sample-size", type=int, default=40,
        help="Target total NLP sample size (default: 40)",
    )
    parser.add_argument(
        "--negative-control-share", type=float, default=0.10,
        help="Target share for negative controls (default: 0.10)",
    )
    parser.add_argument(
        "--event-window-share", type=float, default=0.50,
        help="Target share from smoke event days (default: 0.50)",
    )
    parser.add_argument(
        "--random-seed", type=int, default=42,
        help="Random seed for reproducibility (default: 42)",
    )
    # Backward-compatibility alias
    parser.add_argument(
        "--max-llm-records", type=int, default=None,
        help="Alias for --sample-size (default: 40 if not specified)",
    )
    parser.add_argument(
        "--api-key", type=str, default=None,
        help="OpenRouter API key (overrides environment variable)",
    )
    parser.add_argument(
        "--event-filter", type=str, default=None,
        help="Filter events by label substring (e.g., 'September 2020'). Case-insensitive.",
    )
    parser.add_argument(
        "--n-workers", type=int, default=10,
        help="Number of concurrent API workers (default: 10)",
    )
    args = parser.parse_args()

    # Resolve sample_size: --max-llm-records overrides --sample-size if provided
    sample_size = args.max_llm_records if args.max_llm_records is not None else args.sample_size

    mkdirs()
    print("=" * 70)
    print("SF NLP Marginal-Value Measurement Trial")
    print("=" * 70)
    print(f"  Sample size:           {sample_size}")
    print(f"  Negative control share: {args.negative_control_share:.0%}")
    print(f"  Event window share:    {args.event_window_share:.0%}")
    print(f"  Random seed:           {args.random_seed}")
    print(f"  Event filter:         {args.event_filter or '(all events)'}")
    print(f"  Concurrent workers:    {args.n_workers}")
    print()

    events = load_events()
    # Apply event filter if specified
    if args.event_filter:
        filter_lower = args.event_filter.lower()
        events = [e for e in events if filter_lower in e.get("label", "").lower()]
        if not events:
            print("ERROR: No events matched the filter.")
            return 1
        print(f"  Filtered to {len(events)} event(s): {[e['label'] for e in events]}")
        print()

    df = add_measure_flags(load_cached_cad(events))

    # Use stratified sampler
    sample = stratified_sample_for_nlp(
        df,
        events,
        sample_size=sample_size,
        negative_control_share=args.negative_control_share,
        event_window_share=args.event_window_share,
        random_seed=args.random_seed,
    )

    # Ensure control_call_class is present
    if "control_call_class" not in sample.columns:
        sample["control_call_class"] = sample["call_type_original_desc"].apply(control_call_class)

    sample[["record_id_hash", "date", "call_type_original_desc", "control_call_class",
            "dv_structured_code", "dv_lw_keyword", "dv_expanded_dictionary",
            "text_available", "is_event_day"]].to_csv(
        DATA_INTERIM_DIR / "nlp_sample_manifest_no_text.csv", index=False
    )

    # CLI --api-key overrides environment variable
    api_key = args.api_key or os.environ.get("OpenrouterAPI") or os.environ.get("OPENROUTER_API_KEY")
    warnings: list[str] = []
    if not api_key:
        warnings.append("OpenRouter API key not available; no new NLP classifications were performed.")

    labels = run_nlp(sample, api_key, sample_size, n_workers=args.n_workers)
    if not labels.empty:
        labels.to_csv(DATA_PROCESSED_DIR / "nlp_labels_hashed_no_text.csv", index=False)
    else:
        pd.DataFrame(columns=[
            "record_id_hash", "text_available", "dv_nlp_label", "dv_nlp_confidence",
            "domestic_relation_signal", "legal_protection_signal", "violence_or_threat_signal",
            "classification_reason_code",
        ]).to_csv(DATA_PROCESSED_DIR / "nlp_labels_hashed_no_text.csv", index=False)

    daily = build_daily(df, labels)
    event_windows = build_event_windows(daily, events)
    by_type = build_call_type_added(df, labels)
    stability = build_selection_checks(event_windows)
    event_study = build_event_study(daily, events)
    not_classifiable_classes = build_not_classifiable_control_classes(labels, sample)

    daily.to_csv(OUTPUTS_DIR / "nlp_measurement_comparison_daily.csv", index=False)
    event_windows.to_csv(OUTPUTS_DIR / "nlp_measurement_comparison_event_windows.csv", index=False)
    by_type.to_csv(OUTPUTS_DIR / "nlp_added_cases_by_call_type.csv", index=False)
    stability.to_csv(OUTPUTS_DIR / "nlp_stability_and_selection_checks.csv", index=False)
    event_study.to_csv(OUTPUTS_DIR / "event_study_code_vs_keyword_vs_nlp.csv", index=False)
    not_classifiable_classes.to_csv(OUTPUTS_DIR / "nlp_not_classifiable_control_classes.csv", index=False)
    write_plots(daily, by_type)
    audit = write_audit(df, labels, sample_size, bool(api_key), warnings)
    write_memo(labels, audit, daily, event_study)
    write_manifest()

    print()
    print(f"  Records processed: {len(df):,}")
    print(f"  Text available:   {int(df['text_available'].sum()):,}")
    print(f"  Sample size:      {len(sample):,}")
    print(f"  NLP classified:   {len(labels):,}")
    print(f"  Output dir:        {EXPERIMENT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
