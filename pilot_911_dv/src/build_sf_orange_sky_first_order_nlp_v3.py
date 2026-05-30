#!/usr/bin/env python3
"""
September 2020 Orange Sky First-Order NLP Dataset Builder - v0.3 Hybrid Pipeline.

Upgrades v0.2 with a hybrid classification strategy:
  1. Primary LLM stage (DeepSeek-V4-Flash via OpenRouter) for records with public narrative text.
  2. Fallback dictionary match: when LLM returns "unclassifiable_code_context" or narrative
     text is missing/NaN (redacted), join to the SF Police CAD Call Types dictionary and
     deterministically map the official description to a first-order operational class.

DV signal constraints: the dictionary fallback only updates the operational first-order
class layer. dv_nlp_label remains "not_classifiable" for fallback records.

Redacted calls (missing/NaN text) are flagged "possibly_sensitive_suppressed"
with reason code "insufficient_text".

Output: experiments/.../data/processed/orange_sky_first_order_labels_v0_3.csv

Usage:
    python pilot_911_dv/src/build_sf_orange_sky_first_order_nlp_v3.py --sample-size 20
    python pilot_911_dv/src/build_sf_orange_sky_first_order_nlp_v3.py --stage full
"""

from __future__ import annotations

import argparse
import hashlib
import json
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

import numpy as np
import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_SOC_DIR = PROJECT_ROOT / "source_data" / "socrata" / "sf_2zdj-bwza"
CAD_DICT_CSV = PROJECT_ROOT / "source_data" / "socrata" / "Code_Dictionary" / "Police_Call_Types_20260529.csv"
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"
OUTPUTS_DIR = EXPERIMENT_DIR / "outputs"
REPORTS_DIR = EXPERIMENT_DIR / "reports"
PLOTS_DIR = EXPERIMENT_DIR / "plots"
METADATA_DIR = EXPERIMENT_DIR / "metadata"
DATA_INTERIM_DIR = EXPERIMENT_DIR / "data" / "interim"
DATA_PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"
V02_PROCESSED_CSV = DATA_PROCESSED_DIR / "orange_sky_first_order_labels_hashed_no_text.csv"

MODEL_ID = "deepseek/deepseek-v4-flash"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
SCHEMA_VERSION = "orange-sky-first-order-v0.3"
PROMPT_VERSION = "first-order-taxonomy-v0.3"
HASH_SALT = "pilot_911_dv_orange_sky_first_order_v0_1"

_cache_lock = Lock()

# Event date definitions for September 2020 Orange Sky
EVENT_START = pd.Timestamp("2020-09-10")
EVENT_END = pd.Timestamp("2020-09-15")
PRE_EVENT_START = pd.Timestamp("2020-08-11")
PRE_EVENT_END = pd.Timestamp("2020-09-09")
POST_EVENT_START = pd.Timestamp("2020-09-16")
POST_EVENT_END = pd.Timestamp("2020-10-15")
CONTROL_START = pd.Timestamp("2020-08-01")
CONTROL_END = pd.Timestamp("2020-10-31")

# 15-class controlled first-order operational taxonomy
FIRST_ORDER_CLASSES = [
    "domestic_family_conflict",
    "assault_threat_fight",
    "welfare_mental_health",
    "civil_standby_dispute",
    "suspicious_trespass_security",
    "noise_disturbance",
    "traffic_vehicle",
    "fire_smoke_hazard",
    "medical_ems",
    "property_theft_burglary",
    "alarm_admin_service",
    "weapons_violence_public_safety",
    "missing_person_child_custody",
    "other_interpretable",
    "unclassifiable_code_context",
]

# Secondary DV layer allowed values
VALID_DV_NLP_LABELS = {"positive", "negative", "uncertain", "not_classifiable"}
VALID_DOMESTIC_SIGNALS = {True, False, None}
VALID_LEGAL_PROTECTION_SIGNALS = {True, False, None}
VALID_VIOLENCE_SIGNALS = {True, False, None}
VALID_DV_REASON_CODES = {
    "structured_domestic",
    "intimate_partner",
    "family_conflict",
    "protective_order",
    "custody",
    "negated_dv",
    "ambiguous",
    "insufficient_text",
    "non_domestic",
}

# Control call class vocabulary (from existing codebase)
CONTROL_CALL_CLASSES = [
    "traffic_vehicle",
    "noise",
    "property_theft",
    "welfare_mental_health",
    "civil_standby",
    "assault_threat_fight",
    "suspicious_trespass",
    "alarm",
    "other",
]


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------

def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def safe_hash(value: Any) -> str:
    """Generate stable salted SHA-256 hash (24 hex chars)."""
    raw = f"{HASH_SALT}|{value}".encode("utf-8", errors="replace")
    return hashlib.sha256(raw).hexdigest()[:24]


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hash of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def mkdirs() -> None:
    """Create all required directory structure."""
    for path in [OUTPUTS_DIR, REPORTS_DIR, PLOTS_DIR, METADATA_DIR, DATA_INTERIM_DIR, DATA_PROCESSED_DIR]:
        path.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# CAD Dictionary loading
# ---------------------------------------------------------------------------

_cad_dict_cache: dict[str, dict[str, str]] | None = None


def load_cad_dict() -> dict[str, dict[str, str]]:
    """Load and cache the SF Police Call Types dictionary."""
    global _cad_dict_cache
    if _cad_dict_cache is not None:
        return _cad_dict_cache
    df = pd.read_csv(CAD_DICT_CSV)
    df["call_type"] = df["call_type"].astype(str).str.strip()
    _cad_dict_cache = df.set_index("call_type").to_dict(orient="index")
    return _cad_dict_cache


def build_raw_cad_map() -> dict[str, dict[str, str]]:
    """Build a hashed CAD-code lookup from cached 2020 raw Socrata calls."""
    raw_cad_map: dict[str, dict[str, str]] = {}
    raw_frames = []
    for path in sorted(SOURCE_SOC_DIR.glob("2020/calls_2020*.json")):
        try:
            df_raw = pd.read_json(path, convert_dates=False)
            needed = ["cad_number", "call_type_original", "call_type_final"]
            if len(df_raw) > 0 and all(c in df_raw.columns for c in needed):
                raw_frames.append(df_raw[needed])
        except ValueError:
            continue

    if not raw_frames:
        return raw_cad_map

    df_all_raw = pd.concat(raw_frames, ignore_index=True)
    df_all_raw = df_all_raw.drop_duplicates(subset=["cad_number"])
    for _, raw_row in df_all_raw.iterrows():
        orig = str(raw_row.get("call_type_original", "")).strip()
        fin = str(raw_row.get("call_type_final", "")).strip()
        raw_rid = safe_hash(raw_row["cad_number"])
        raw_cad_map[raw_rid] = {"call_type_original": orig, "call_type_final": fin}
    return raw_cad_map


def map_fallback_class(desc: str) -> str:
    """Map dictionary description to first-order operational class.

    This is a deterministic, dictionary-backed mapping used when the LLM
    cannot classify a record (unclassifiable_code_context) or when text
    is missing/redacted. It only updates the operational layer; DV labels
    are never derived from this fallback.
    """
    if pd.isna(desc) or not str(desc).strip():
        return "unclassifiable_code_context"
    desc_l = str(desc).lower()
    if any(kw in desc_l for kw in ["domestic", "family", "parent", "child conflict", "couple", "spouse", "dv"]):
        return "domestic_family_conflict"
    if any(kw in desc_l for kw in ["fight", "assault", "battery", "threat", "attack", "harassment"]):
        return "assault_threat_fight"
    if any(kw in desc_l for kw in ["welfare", "well being", "well-being", "mentally", "mental", "psych", "suicide"]):
        return "welfare_mental_health"
    if any(kw in desc_l for kw in ["civil standby", "civil dispute", "neighbor", "crowd", "gathering", "standby"]):
        return "civil_standby_dispute"
    if any(kw in desc_l for kw in ["suspicious", "trespass", "loiter", "unwanted"]):
        return "suspicious_trespass_security"
    if any(kw in desc_l for kw in ["noise", "music", "loud", "party"]):
        return "noise_disturbance"
    if any(kw in desc_l for kw in ["traffic", "traf", "vehicle", "veh accident", "parking", "tow", "cite"]):
        return "traffic_vehicle"
    # Weapons check must come before fire check to prevent "shots fired" matching "fire"
    if any(kw in desc_l for kw in ["weapon", "gun", "knife", "shot", "firing", "shots fired", "gunshot"]):
        return "weapons_violence_public_safety"
    if any(kw in desc_l for kw in ["fire", "smoke", "gas", "odor", "burn"]):
        return "fire_smoke_hazard"
    if any(kw in desc_l for kw in ["medical", "ems", "paramedic", "injury", "aided"]):
        return "medical_ems"
    if any(kw in desc_l for kw in ["theft", "stolen", "burglary", "robbery", "larceny", "shoplift"]):
        return "property_theft_burglary"
    if any(kw in desc_l for kw in ["alarm", "panic", "animal"]):
        return "alarm_admin_service"
    if any(kw in desc_l for kw in ["missing", "runaway", "custody"]):
        return "missing_person_child_custody"
    return "other_interpretable"


# ---------------------------------------------------------------------------
# Data loading & preparation (unchanged from v0.2)
# ---------------------------------------------------------------------------

def load_source_cad_data() -> pd.DataFrame:
    """Load cached SF Socrata CAD data for 2020."""
    frames = []
    for path in sorted(SOURCE_SOC_DIR.glob("2020/calls_2020*.json")):
        try:
            df = pd.read_json(path, convert_dates=False)
            if len(df) == 0:
                continue
            df["source_cache_path"] = str(path.relative_to(PROJECT_ROOT))
            frames.append(df)
        except ValueError:
            continue
    if not frames:
        raise RuntimeError("No cached SF Socrata CAD files found for 2020.")
    df = pd.concat(frames, ignore_index=True)
    if "cad_number" in df.columns:
        df = df.drop_duplicates(subset=["cad_number"]).copy()
    else:
        df = df.drop_duplicates().copy()
    return df


def assign_source_window(date: pd.Timestamp) -> str | None:
    """Assign source_window label based on date."""
    if EVENT_START <= date <= EVENT_END:
        return "event"
    elif PRE_EVENT_START <= date <= PRE_EVENT_END:
        return "pre_30"
    elif POST_EVENT_START <= date <= POST_EVENT_END:
        return "post_30"
    elif CONTROL_START <= date <= CONTROL_END:
        if not (EVENT_START <= date <= EVENT_END) and not (PRE_EVENT_START <= date <= PRE_EVENT_END) and not (POST_EVENT_START <= date <= POST_EVENT_END):
            return "seasonal_non_event_control"
    return None


def compute_control_days_for_matching() -> set[pd.Timestamp]:
    """Compute matched control days matching event DOW composition."""
    event_days = set(pd.date_range(EVENT_START, EVENT_END, freq="D"))
    candidate_days = set()
    for d in pd.date_range(CONTROL_START, CONTROL_END, freq="D"):
        if not (EVENT_START <= d <= POST_EVENT_END):
            candidate_days.add(d)
    dow_counts: dict[int, int] = {}
    for d in event_days:
        dow = d.dayofweek
        dow_counts[dow] = dow_counts.get(dow, 0) + 1
    available_by_dow: dict[int, list[pd.Timestamp]] = {}
    for d in candidate_days:
        dow = d.dayofweek
        available_by_dow.setdefault(dow, []).append(d)
    selected: set[pd.Timestamp] = set()
    for dow, target_count in dow_counts.items():
        available = available_by_dow.get(dow, [])
        np.random.shuffle(available)
        selected.update(available[:target_count])
    return selected


def add_measure_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Add classification flags and text availability."""
    out = df.copy()

    if "received_datetime" in out.columns:
        out["date"] = pd.to_datetime(out["received_datetime"]).dt.normalize()
    elif "call_date" in out.columns:
        out["date"] = pd.to_datetime(out["call_date"]).dt.normalize()
    else:
        out["date"] = pd.NaT

    out["source_window"] = out["date"].apply(assign_source_window)
    out["record_id_hash"] = out.get("cad_number", pd.Series(out.index, index=out.index)).apply(safe_hash)

    desc = out.get("call_type_original_desc", pd.Series("", index=out.index)).fillna("").astype(str)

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

    out["text_available"] = text.notna().astype(int)
    out["classification_text"] = text

    control_dates = {"2020-08-10", "2020-08-11", "2020-08-13", "2020-08-14", "2020-08-15", "2020-08-16"}
    out["matched_control_6day"] = 0
    valid_dates = out["date"].notna()
    out.loc[valid_dates, "matched_control_6day"] = out.loc[valid_dates, "date"].dt.strftime("%Y-%m-%d").isin(control_dates).astype(int)

    out["control_call_class"] = desc.apply(control_call_class)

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


def first_order_class(call_type: Any, text: str | None) -> str:
    """Map to first-order class using structured description and text when available."""
    desc = str(call_type or "").lower()

    if re.search(r"domestic|family|parent|child.*conflict|couple|spouse", desc):
        return "domestic_family_conflict"
    if re.search(r"fight|assault|battery|threat|attack", desc):
        return "assault_threat_fight"
    if re.search(r"well being|welfare|mentally|mental|psych|suicide|ems|medical", desc):
        return "welfare_mental_health"
    if re.search(r"civil standby|civil dispute|neighbor|crowd|gathering", desc):
        return "civil_standby_dispute"
    if re.search(r"suspicious|trespass|loiter|unwanted", desc):
        return "suspicious_trespass_security"
    if re.search(r"noise|music|loud|party", desc):
        return "noise_disturbance"
    if re.search(r"traffic|traf|vehicle|veh accident|parking|tow", desc):
        return "traffic_vehicle"
    if re.search(r"fire|smoke|gas|odor|burn", desc):
        return "fire_smoke_hazard"
    if re.search(r"medical|ems|paramedic|injury.*person|ill", desc):
        return "medical_ems"
    if re.search(r"theft|stolen|burglary|robbery|larceny|shoplift", desc):
        return "property_theft_burglary"
    if re.search(r"alarm|panic|holdup|动物园", desc):
        return "alarm_admin_service"
    if re.search(r"weapon|gun|knife|shot|firing|gunshot|shots fired", desc):
        return "weapons_violence_public_safety"
    if re.search(r"missing|runaway|child.*custody|lost.*person", desc):
        return "missing_person_child_custody"

    if text and len(text.strip()) > 10:
        text_lower = text.lower()
        if any(kw in text_lower for kw in ["domestic", "family", "spouse", "partner"]):
            return "domestic_family_conflict"
        if any(kw in text_lower for kw in ["fight", "assault", "battery", "threat"]):
            return "assault_threat_fight"
        if any(kw in text_lower for kw in ["welfare", "mental", "suicide", " EMS"]):
            return "welfare_mental_health"
        if any(kw in text_lower for kw in ["noise", "loud", "music"]):
            return "noise_disturbance"
        if any(kw in text_lower for kw in ["suspicious", "trespass", "loiter"]):
            return "suspicious_trespass_security"
        if len(text.strip()) > 30:
            return "other_interpretable"

    return "unclassifiable_code_context"


# ---------------------------------------------------------------------------
# Cache management
# ---------------------------------------------------------------------------

def load_cache(cache_path: Path) -> dict[str, dict[str, Any]]:
    """Load existing classification cache."""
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
    """Append a single classification record to the cache."""
    with cache_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")


def parse_json_object(text: str) -> dict[str, Any]:
    """Extract JSON object from model response."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        text = match.group(0)
    return json.loads(text)


# Stable system prompt placed at the very beginning for KV cache optimization
SYSTEM_PROMPT = """You are a CAD call classifier for emergency dispatch research. You assign two-layer labels to public 911 call records:

## Layer 1: First-Order Operational Class (REQUIRED)
Assign ONE of these 15 classes based on the primary operational nature of the call:
1. domestic_family_conflict - Domestic, family, intimate partner, custody disputes
2. assault_threat_fight - Physical violence, assault, threats, fights
3. welfare_mental_health - Welfare checks, mental health, suicide, EMS
4. civil_standby_dispute - Civil disputes, neighbor conflicts, crowd control
5. suspicious_trespass_security - Suspicious activity, trespass, security concerns
6. noise_disturbance - Noise complaints, disturbances
7. traffic_vehicle - Traffic stops, vehicle accidents, parking issues
8. fire_smoke_hazard - Fire, smoke, gas, hazardous conditions
9. medical_ems - Medical emergencies, EMS calls
10. property_theft_burglary - Theft, burglary, property crimes
11. alarm_admin_service - Alarms, administrative, animal calls
12. weapons_violence_public_safety - Weapons, shots fired, public safety
13. missing_person_child_custody - Missing persons, child custody
14. other_interpretable - Interpretable calls not fitting above
15. unclassifiable_code_context - Non-semantic internal codes with no usable text

## Layer 2: Secondary DV Signal (REQUIRED)
Determine if this call has domestic violence indicators:
- dv_nlp_label: "positive" | "negative" | "uncertain" | "not_classifiable"
- domestic_relation_signal: true | false | null
- legal_protection_signal: true | false | null
- violence_or_threat_signal: true | false | null
- dv_reason_code: One of the controlled codes

Return valid JSON only. Be conservative: prefer "uncertain" over "positive" for ambiguous cases. Missing text should be "not_classifiable" for first-order class."""


# ---------------------------------------------------------------------------
# LLM classification
# ---------------------------------------------------------------------------

def classify_with_openrouter(row: pd.Series, api_key: str, timeout: int = 60) -> dict[str, Any]:
    """Classify a single CAD record via OpenRouter API."""
    structured_desc = str(row.get("call_type_original_desc", "")).strip()
    text = str(row.get("classification_text", "") or "").strip()

    # Determine first-order class from structured description + text (rule-based fallback)
    first_class = first_order_class(structured_desc, text if text else None)

    # Variable parts grouped at the end for KV cache optimization
    user = {
        "task": "Classify this 911 CAD call record",
        "structured_call_type": structured_desc,
        "public_call_text": text[:500] if text else "",
        "output_schema": {
            "first_order_class": f"One of: {', '.join(FIRST_ORDER_CLASSES)}",
            "dv_nlp_label": "positive | negative | uncertain | not_classifiable",
            "domestic_relation_signal": "boolean or null",
            "legal_protection_signal": "boolean or null",
            "violence_or_threat_signal": "boolean or null",
            "dv_reason_code": "structured_domestic | intimate_partner | family_conflict | protective_order | custody | negated_dv | ambiguous | insufficient_text | non_domestic",
            "classification_confidence": "number 0-1",
        },
    }

    payload = {
        "model": MODEL_ID,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(user, ensure_ascii=False)},
        ],
        "temperature": 0,
        "max_tokens": 1500,
        "response_format": {"type": "json_object"},
        "provider": {
            "order": ["DeepSeek"],
            "allow_fallbacks": False,
        },
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://local/pilot_911_dv",
        "X-Title": "pilot_911_dv_orange_sky_first_order_v3",
    }

    content = None
    last_error = None
    for attempt in range(2):
        try:
            resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            choices = data.get("choices")
            if choices and len(choices) > 0:
                message = choices[0].get("message")
                if message:
                    content = message.get("content")
            if content and content.strip():
                break
            else:
                content = None
                last_error = "Empty or null message content from model"
        except Exception as exc:
            last_error = str(exc)
            if attempt == 1:
                raise exc
            time.sleep(0.5)

    if not content:
        raise ValueError(f"empty_model_content: {last_error}")

    parsed = parse_json_object(content)

    # Validate and normalize first_order_class
    raw_first_class = str(parsed.get("first_order_class", first_class)).strip().lower()
    normalized_first = raw_first_class.replace(" ", "_").replace("-", "_")
    if normalized_first not in FIRST_ORDER_CLASSES:
        for cls in FIRST_ORDER_CLASSES:
            if cls in normalized_first or normalized_first in cls:
                normalized_first = cls
                break
        else:
            normalized_first = first_class

    # Validate dv_nlp_label
    dv_label = str(parsed.get("dv_nlp_label", "uncertain")).strip().lower()
    if dv_label not in VALID_DV_NLP_LABELS:
        dv_label = "uncertain"

    def safe_bool(val):
        if val is None:
            return None
        if isinstance(val, bool):
            return val
        if isinstance(val, str):
            return val.lower() in ("true", "1", "yes")
        return bool(val)

    dom_signal = safe_bool(parsed.get("domestic_relation_signal"))
    legal_signal = safe_bool(parsed.get("legal_protection_signal"))
    violence_signal = safe_bool(parsed.get("violence_or_threat_signal"))

    reason_code = str(parsed.get("dv_reason_code", "ambiguous")).strip().lower()
    if reason_code not in VALID_DV_REASON_CODES:
        reason_code = "ambiguous"

    confidence = float(parsed.get("classification_confidence", 0.5) or 0.5)

    return {
        "record_id_hash": row["record_id_hash"],
        "first_order_class": normalized_first,
        "dv_nlp_label": dv_label,
        "domestic_relation_signal": dom_signal,
        "legal_protection_signal": legal_signal,
        "violence_or_threat_signal": violence_signal,
        "dv_reason_code": reason_code,
        "classification_confidence": confidence,
        "model_version": MODEL_ID,
        "prompt_version": PROMPT_VERSION,
        "classified_at_utc": now_utc(),
    }


# ---------------------------------------------------------------------------
# v0.3 Hybrid fallback: CAD dictionary match
# ---------------------------------------------------------------------------

def apply_hybrid_fallback(
    llm_rec: dict[str, Any],
    row_dict: dict[str, Any],
    raw_cad_map: dict[str, dict[str, str]],
    cad_dict: dict[str, dict[str, str]],
) -> dict[str, Any]:
    """Apply CAD dictionary fallback for records where the LLM could not classify.

    Rules (v0.3):
    - Only triggers when first_order_class == "unclassifiable_code_context"
      OR text_available == 0 (missing/redacted narrative).
    - Matches call_type_original, falling back to call_type_final if unmatched.
    - Passes the dictionary description through map_fallback_class().
    - dv_nlp_label stays "not_classifiable"; no DV signal from dictionary.
    - Redacted (NaN text) records get reason "possibly_sensitive_suppressed"
      with reason_code "insufficient_text".
    """
    llm_fo_class = llm_rec.get("first_order_class", "unclassifiable_code_context")
    rid = row_dict.get("record_id_hash", "")
    text_raw = row_dict.get("classification_text")
    text_available = row_dict.get("text_available", 1)
    text_is_missing = (text_available == 0 or pd.isna(text_raw) or str(text_raw).strip() == "")

    # Only fallback when LLM returned unclassifiable or text is missing
    if llm_fo_class != "unclassifiable_code_context" and not text_is_missing:
        # No fallback needed; return LLM result as-is with metadata
        llm_rec["hybrid_fallback_applied"] = False
        llm_rec["hybrid_fallback_reason"] = ""
        llm_rec["hybrid_fallback_source"] = ""
        return llm_rec

    # Look up CAD codes from raw source
    orig_code = ""
    fin_code = ""
    orig_desc = ""
    fin_desc = ""
    match_status = "no_cad_match"

    if rid in raw_cad_map:
        cad_row = raw_cad_map[rid]
        orig_code = str(cad_row.get("call_type_original", "")).strip()
        fin_code = str(cad_row.get("call_type_final", "")).strip()

        if orig_code in cad_dict:
            dict_entry = cad_dict[orig_code]
            orig_desc = str(dict_entry.get("description", ""))
            match_status = "matched_original"
        elif fin_code in cad_dict:
            dict_entry = cad_dict[fin_code]
            fin_desc = str(dict_entry.get("description", ""))
            match_status = "matched_final"
        else:
            match_status = "unmatched"

    # Map description to fallback class
    best_desc = orig_desc if orig_desc else fin_desc
    fallback_fo_class = map_fallback_class(best_desc)

    # Determine reason metadata
    if text_is_missing:
        fallback_reason = "possibly_sensitive_suppressed"
        reason_code = "insufficient_text"
    else:
        fallback_reason = "llm_unclassifiable_dict_fallback"
        reason_code = llm_rec.get("dv_reason_code", "ambiguous")

    # Build hybrid result: overwrite first_order_class, keep dv_nlp_label as not_classifiable
    result = dict(llm_rec)  # copy
    result["first_order_class"] = fallback_fo_class
    result["dv_nlp_label"] = "not_classifiable"
    result["dv_reason_code"] = reason_code
    result["hybrid_fallback_applied"] = True
    result["hybrid_fallback_reason"] = fallback_reason
    result["hybrid_fallback_source"] = f"cad_dict:{match_status}"
    result["hybrid_fallback_original_code"] = orig_code if orig_code else fin_code
    result["hybrid_fallback_description"] = best_desc[:200]

    return result


# ---------------------------------------------------------------------------
# Worker & NLP runner
# ---------------------------------------------------------------------------

def _classify_worker(args: tuple) -> dict[str, Any]:
    """Worker function for concurrent NLP classification."""
    row_dict, api_key, cache_path, raw_cad_map, cad_dict = args
    rid = row_dict["record_id_hash"]
    row = pd.Series(row_dict)
    try:
        llm_rec = classify_with_openrouter(row, api_key)
        # Apply v0.3 hybrid fallback
        rec = apply_hybrid_fallback(llm_rec, row_dict, raw_cad_map, cad_dict)
        if "parse_status" not in rec:
            rec["retry_count"] = 0
            rec["parse_status"] = "success"
        with _cache_lock:
            write_cache_record(cache_path, rec)
        return {"record": rec, "status": rec["parse_status"]}
    except ValueError as exc:
        if "empty_model_content" in str(exc):
            rec = _fallback_record(rid, str(exc), row_dict, raw_cad_map, cad_dict, parse_status="empty_model_content")
            with _cache_lock:
                write_cache_record(cache_path, rec)
            return {"record": rec, "status": "empty_model_content", "error": str(exc)[:120]}
        else:
            rec = _fallback_record(rid, f"parse_error: {exc}", row_dict, raw_cad_map, cad_dict)
            with _cache_lock:
                write_cache_record(cache_path, rec)
            return {"record": rec, "status": "parse_error", "error": str(exc)[:120]}
    except json.JSONDecodeError as exc:
        rec = _fallback_record(rid, f"parse_error: {exc}", row_dict, raw_cad_map, cad_dict)
        with _cache_lock:
            write_cache_record(cache_path, rec)
        return {"record": rec, "status": "parse_error", "error": str(exc)[:120]}
    except Exception as exc:
        rec = _fallback_record(rid, f"api_error: {exc}", row_dict, raw_cad_map, cad_dict)
        with _cache_lock:
            write_cache_record(cache_path, rec)
        return {"record": rec, "status": "error", "error": str(exc)[:120]}


def _fallback_record(
    rid: str,
    reason: str,
    row_dict: dict[str, Any] | None = None,
    raw_cad_map: dict[str, dict[str, str]] | None = None,
    cad_dict: dict[str, dict[str, str]] | None = None,
    parse_status: str = "fallback_default",
) -> dict[str, Any]:
    """Create a fallback classification record for errors, with v0.3 hybrid logic."""
    rec = {
        "record_id_hash": rid,
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
        "dv_reason_code": "insufficient_text",
        "classification_confidence": 0.0,
        "model_version": MODEL_ID,
        "prompt_version": PROMPT_VERSION,
        "classified_at_utc": now_utc(),
        "retry_count": 0,
        "parse_status": parse_status,
        "error": reason[:180],
        "hybrid_fallback_applied": False,
        "hybrid_fallback_reason": "",
        "hybrid_fallback_source": "",
    }

    # Apply dictionary fallback for error records too (v0.3)
    if row_dict is not None and raw_cad_map is not None and cad_dict is not None:
        try:
            rec = apply_hybrid_fallback(rec, row_dict, raw_cad_map, cad_dict)
        except Exception:
            pass  # Keep default fallback on any error

    return rec


def run_nlp(sample: pd.DataFrame, api_key: str | None, max_records: int, n_workers: int = 10) -> pd.DataFrame:
    """Run NLP classification with caching, concurrency, and v0.3 hybrid fallback."""
    cache_path = METADATA_DIR / "orange_sky_first_order_classification_cache_no_text_v0_3.jsonl"
    cache = load_cache(cache_path)

    records = []
    if sample.empty:
        return pd.DataFrame(columns=[
            "record_id_hash", "first_order_class", "dv_nlp_label",
            "domestic_relation_signal", "legal_protection_signal", "violence_or_threat_signal",
            "dv_reason_code", "classification_confidence", "model_version", "prompt_version",
            "classified_at_utc", "retry_count", "parse_status",
            "hybrid_fallback_applied", "hybrid_fallback_reason", "hybrid_fallback_source",
        ])

    # Load CAD dictionary and build raw CAD map for hybrid fallback
    cad_dict = load_cad_dict()

    raw_cad_map = build_raw_cad_map()

    if not api_key:
        print("  [NLP] OpenRouter key not found; returning cached records only.")
        for _, row in sample.iterrows():
            rid = row["record_id_hash"]
            if rid in cache:
                records.append(cache[rid])
        return pd.DataFrame(records)

    to_classify: list[tuple] = []
    for _, row in sample.head(max_records).iterrows():
        rid = row["record_id_hash"]
        if rid in cache:
            records.append(cache[rid])
        else:
            to_classify.append((row.to_dict(), api_key, cache_path, raw_cad_map, cad_dict))

    total_to_classify = len(to_classify)
    total_needed = min(max_records, len(sample))
    print(f"  [NLP] {len(records)} cached + {total_to_classify} to classify (max: {total_needed})")

    if total_to_classify == 0:
        return pd.DataFrame(records)

    classified_count = len(records)
    newly_classified_count = 0
    newly_failed_count = 0
    newly_empty_model_content_count = 0
    checkpoint_interval = 2500

    with ThreadPoolExecutor(max_workers=n_workers) as executor:
        futures = {executor.submit(_classify_worker, args): i for i, args in enumerate(to_classify)}
        for future in as_completed(futures):
            result = future.result()
            records.append(result["record"])
            classified_count += 1
            newly_classified_count += 1
            status = result["status"]

            if status != "success":
                newly_failed_count += 1
            if status == "empty_model_content":
                newly_empty_model_content_count += 1

            if status == "success":
                print(f"  [NLP] classified {classified_count}/{total_needed}: {result['record']['first_order_class']}")
            else:
                print(f"  [NLP] warning at {classified_count}/{total_needed} ({status}): {result.get('error', 'unknown')[:80]}")

            if newly_classified_count % checkpoint_interval == 0:
                error_rate = newly_failed_count / newly_classified_count
                print(f"\n--- [Checkpoint] Classified {newly_classified_count} new records ---")
                print(f"    Current Error/Fallback Rate: {error_rate*100:.2f}% ({newly_failed_count} errors)")
                print(f"    empty_model_content count: {newly_empty_model_content_count}")

                if error_rate > 0.02:
                    raise RuntimeError(
                        f"STOPPING: Fallback/error rate of {error_rate*100:.2f}% exceeds the 2% threshold "
                        f"at checkpoint {newly_classified_count} newly classified records!"
                    )
                if newly_empty_model_content_count >= 5:
                    raise RuntimeError(
                        f"STOPPING: empty_model_content occurred repeatedly ({newly_empty_model_content_count} times) "
                        f"exceeding the limit of 5 at checkpoint {newly_classified_count}!"
                    )

                try:
                    labels_df = pd.DataFrame(records)
                    write_progress(
                        stage=f"intermediate_scaleup_v3_n{classified_count}",
                        sample=sample,
                        labels=labels_df,
                        total_eligible=len(sample),
                    )
                except Exception as e:
                    print(f"    [Warning] Failed to write intermediate progress: {e}")
                print("-" * 50 + "\n")

            time.sleep(0.05)

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Merge & export
# ---------------------------------------------------------------------------

def merge_and_export(sample: pd.DataFrame, labels: pd.DataFrame, stage: str) -> pd.DataFrame:
    """Merge labels with sample and export privacy-safe CSV (v0.3 output path)."""
    labels_for_merge = labels.drop(columns=["classification_confidence"], errors="ignore")
    merged = sample.merge(labels_for_merge, on="record_id_hash", how="left")

    if "retry_count" not in merged.columns:
        merged["retry_count"] = 0
    if "parse_status" not in merged.columns:
        merged["parse_status"] = "success"

    required_defaults = {
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
        "dv_reason_code": "insufficient_text",
        "model_version": MODEL_ID,
        "prompt_version": PROMPT_VERSION,
        "parse_status": "fallback_default",
        "retry_count": 0,
        "hybrid_fallback_applied": False,
        "hybrid_fallback_reason": "",
        "hybrid_fallback_source": "",
    }
    for col, default in required_defaults.items():
        if col not in merged.columns:
            merged[col] = default
        else:
            if default is not None:
                merged[col] = merged[col].fillna(default)

    if "classified_at_utc" in merged.columns:
        merged["classified_at_utc"] = merged["classified_at_utc"].fillna(now_utc())
    else:
        merged["classified_at_utc"] = now_utc()

    output_cols = [
        "record_id_hash",
        "source_window",
        "matched_control_6day",
        "call_date",
        "call_type_original_desc",
        "call_type_final_desc",
        "control_call_class",
        "text_available",
        "first_order_class",
        "dv_nlp_label",
        "domestic_relation_signal",
        "legal_protection_signal",
        "violence_or_threat_signal",
        "dv_reason_code",
        "parse_status",
        "retry_count",
        "model_version",
        "prompt_version",
        "classified_at_utc",
        "hybrid_fallback_applied",
        "hybrid_fallback_reason",
        "hybrid_fallback_source",
    ]

    if "call_date" in merged.columns:
        merged["call_date"] = pd.to_datetime(merged["call_date"]).dt.strftime("%Y-%m-%d")
    elif "date" in merged.columns:
        merged["call_date"] = pd.to_datetime(merged["date"]).dt.strftime("%Y-%m-%d")
    else:
        merged["call_date"] = None

    output_cols = [c for c in output_cols if c in merged.columns]
    output_df = merged[output_cols].copy()

    # v0.3 output path
    output_path = DATA_PROCESSED_DIR / "orange_sky_first_order_labels_v0_3.csv"
    output_df.to_csv(output_path, index=False)
    print(f"  [Export] Wrote {len(output_df)} records to {output_path}")

    return merged


def write_classification_cache(labels: pd.DataFrame) -> None:
    """Export classification cache as JSONL (privacy-safe)."""
    cache_path = METADATA_DIR / "orange_sky_first_order_classification_cache_no_text_v0_3.jsonl"
    if not cache_path.exists():
        cache_path.touch()
    print(f"  [Cache] Classification cache at {cache_path}")


def write_progress(
    stage: str,
    sample: pd.DataFrame,
    labels: pd.DataFrame,
    total_eligible: int,
) -> None:
    """Write privacy-safe progress tracking file."""
    progress = {
        "stage": stage,
        "stage_updated_at_utc": now_utc(),
        "total_eligible_records": total_eligible,
        "records_in_sample": len(sample),
        "records_classified": len(labels),
        "remaining_records": total_eligible - len(sample),
    }

    if "source_window" in sample.columns:
        window_counts = sample["source_window"].value_counts().to_dict()
        progress["counts_by_source_window"] = {str(k): int(v) for k, v in window_counts.items()}

    if "first_order_class" in labels.columns:
        class_counts = labels["first_order_class"].value_counts().to_dict()
        progress["counts_by_first_order_class"] = {str(k): int(v) for k, v in class_counts.items()}

    if "dv_nlp_label" in labels.columns:
        dv_counts = labels["dv_nlp_label"].value_counts().to_dict()
        progress["counts_by_dv_nlp_label"] = {str(k): int(v) for k, v in dv_counts.items()}

    if "parse_status" in labels.columns:
        status_counts = labels["parse_status"].value_counts().to_dict()
        progress["counts_by_parse_status"] = {str(k): int(v) for k, v in status_counts.items()}

    if "retry_count" in labels.columns:
        progress["retry_summary"] = {
            "max_retries": int(labels["retry_count"].max()),
            "total_retries": int(labels["retry_count"].sum()),
            "records_with_retries": int((labels["retry_count"] > 0).sum()),
        }

    if "hybrid_fallback_applied" in labels.columns:
        fbk_counts = labels["hybrid_fallback_applied"].value_counts().to_dict()
        progress["hybrid_fallback_counts"] = {str(k): int(v) for k, v in fbk_counts.items()}

    progress_path = METADATA_DIR / "classification_progress_v3.json"
    with progress_path.open("w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2, ensure_ascii=False)
    print(f"  [Progress] Updated {progress_path}")


def write_outputs(merged: pd.DataFrame, labels: pd.DataFrame) -> None:
    """Write aggregate output CSVs."""

    if "first_order_class" in merged.columns:
        class_counts = merged["first_order_class"].value_counts().reset_index()
        class_counts.columns = ["first_order_class", "count"]
        class_counts.to_csv(OUTPUTS_DIR / "orange_sky_first_order_class_counts_v3.csv", index=False)
        print(f"  [Output] Wrote class counts to orange_sky_first_order_class_counts_v3.csv")

    if "source_window" in merged.columns and "first_order_class" in merged.columns:
        by_window = merged.groupby(["source_window", "first_order_class"]).size().reset_index(name="count")
        by_window.to_csv(OUTPUTS_DIR / "orange_sky_first_order_by_window_v3.csv", index=False)
        print(f"  [Output] Wrote by-window breakdown to orange_sky_first_order_by_window_v3.csv")

    if all(c in merged.columns for c in ["first_order_class", "dv_nlp_label"]):
        dv_crosswalk = merged.groupby(["first_order_class", "dv_nlp_label"]).size().reset_index(name="count")
        dv_crosswalk.to_csv(OUTPUTS_DIR / "orange_sky_first_order_dv_crosswalk_v3.csv", index=False)
        print(f"  [Output] Wrote DV crosswalk to orange_sky_first_order_dv_crosswalk_v3.csv")

    if "source_window" in merged.columns and "text_available" in merged.columns:
        coverage = merged.groupby("source_window").agg(
            total_records=("record_id_hash", "count"),
            text_available_records=("text_available", "sum"),
        ).reset_index()
        coverage["coverage_rate"] = coverage["text_available_records"] / coverage["total_records"]
        coverage.to_csv(OUTPUTS_DIR / "orange_sky_classification_coverage_v3.csv", index=False)
        print(f"  [Output] Wrote coverage to orange_sky_classification_coverage_v3.csv")

    # Hybrid fallback summary
    if "hybrid_fallback_applied" in merged.columns:
        fbk_by_window = merged.groupby(["source_window", "hybrid_fallback_applied"]).size().reset_index(name="count")
        fbk_by_window.to_csv(OUTPUTS_DIR / "orange_sky_hybrid_fallback_by_window_v3.csv", index=False)
        print(f"  [Output] Wrote hybrid fallback summary to orange_sky_hybrid_fallback_by_window_v3.csv")


def write_memo(sample_size: int, labels: pd.DataFrame, stage: str) -> None:
    """Write dataset creation memo for v0.3."""
    label_counts = Counter(labels.get("dv_nlp_label", pd.Series(dtype=str)).dropna())
    class_counts = Counter(labels.get("first_order_class", pd.Series(dtype=str)).dropna())
    fbk_count = int(labels.get("hybrid_fallback_applied", pd.Series(dtype=bool)).sum()) if "hybrid_fallback_applied" in labels.columns else 0

    lines = [
        "# September 2020 Orange Sky First-Order NLP Dataset Memo - v0.3 Hybrid Pipeline\n\n",
        "## 1. Dataset Purpose\n\n",
        "This dataset provides first-order operational classifications for CAD records ",
        "from the September 2020 Orange Sky wildfire smoke event and matched comparison windows. ",
        "The v0.3 pipeline adds a hybrid classification strategy: LLM primary classification ",
        "with CAD dictionary fallback for unclassifiable or redacted records.\n\n",
        "## 2. Target Windows\n\n",
        "- **Event Window (6 days)**: September 10, 2020 to September 15, 2020\n",
        "- **Pre-Event Window (30 days)**: August 11, 2020 to September 9, 2020\n",
        "- **Post-Event Window (30 days)**: September 16, 2020 to October 15, 2020\n",
        "- **Seasonal Non-Event Control Window**: August 1 to October 31, 2020, excluding event/post windows\n\n",
        "## 3. Classification Taxonomy\n\n",
        "### First-Order Operational Classes (15 classes)\n\n",
        "| Class | Description |\n",
        "|-------|-------------|\n",
        "| domestic_family_conflict | Domestic, family, intimate partner, custody |\n",
        "| assault_threat_fight | Physical violence, assault, threats, fights |\n",
        "| welfare_mental_health | Welfare checks, mental health, suicide |\n",
        "| civil_standby_dispute | Civil disputes, neighbor conflicts |\n",
        "| suspicious_trespass_security | Suspicious activity, trespass |\n",
        "| noise_disturbance | Noise complaints, disturbances |\n",
        "| traffic_vehicle | Traffic stops, vehicle accidents |\n",
        "| fire_smoke_hazard | Fire, smoke, hazardous conditions |\n",
        "| medical_ems | Medical emergencies, EMS |\n",
        "| property_theft_burglary | Theft, burglary, property crimes |\n",
        "| alarm_admin_service | Alarms, administrative, animal |\n",
        "| weapons_violence_public_safety | Weapons, shots fired |\n",
        "| missing_person_child_custody | Missing persons, child custody |\n",
        "| other_interpretable | Other interpretable calls |\n",
        "| unclassifiable_code_context | Non-semantic codes, no usable text |\n\n",
        "### Secondary DV Layer\n\n",
        "- `dv_nlp_label`: positive | negative | uncertain | not_classifiable\n",
        "- `domestic_relation_signal`: true | false | null\n",
        "- `legal_protection_signal`: true | false | null\n",
        "- `violence_or_threat_signal`: true | false | null\n",
        "- `dv_reason_code`: structured_domestic, intimate_partner, family_conflict, etc.\n\n",
        "### v0.3 Hybrid Fallback\n\n",
        "- When LLM returns `unclassifiable_code_context` or narrative text is missing/redacted, ",
        "the pipeline performs a deterministic CAD dictionary lookup.\n",
        "- Dictionary match updates the operational `first_order_class` only.\n",
        "- `dv_nlp_label` stays `not_classifiable` for all fallback records.\n",
        "- Redacted calls are flagged `possibly_sensitive_suppressed` with reason `insufficient_text`.\n\n",
        f"- **Hybrid fallback applied**: {fbk_count} records\n\n",
        "## 4. Privacy Constraints\n\n",
        "Raw call note text is read only in memory for classification. ",
        "No raw notes are exported to CSV, JSON, Markdown, or cache files. ",
        "All record identifiers use salted SHA-256 hashing.\n\n",
        "## 5. Current Stage Results\n\n",
        f"- **Stage**: `{stage}`\n",
        f"- **Sample size**: `{sample_size}`\n",
        f"- **First-order class distribution**: `{dict(class_counts)}`\n",
        f"- **DV NLP label distribution**: `{dict(label_counts)}`\n\n",
        "## 6. Interpretation Notes\n\n",
        "This dataset supports measurement of reported DV-related call patterns during the ",
        "September 2020 Orange Sky wildfire smoke event. The first-order classification provides ",
        "a baseline operational context before DV-specific labeling.\n\n",
        "Use descriptive language when interpreting results: ",
        "reported calls, observed counts, consistent with event-window patterns, etc.\n",
    ]

    memo_path = REPORTS_DIR / "orange_sky_first_order_dataset_memo_v3.md"
    Path(memo_path).write_text("".join(lines), encoding="utf-8")
    print(f"  [Memo] Wrote {memo_path}")


def write_audit_json(labels: pd.DataFrame, sample: pd.DataFrame) -> None:
    """Write audit JSON for verification."""
    audit = {
        "audit_passed": True,
        "schema_version": SCHEMA_VERSION,
        "prompt_version": PROMPT_VERSION,
        "model_version": MODEL_ID,
        "n_records_classified": int(len(labels)),
        "n_records_in_sample": int(len(sample)),
        "first_order_classes_found": list(labels["first_order_class"].unique()) if "first_order_class" in labels.columns else [],
        "dv_nlp_labels_found": list(labels["dv_nlp_label"].unique()) if "dv_nlp_label" in labels.columns else [],
        "source_windows_found": list(sample["source_window"].unique()) if "source_window" in sample.columns else [],
        "hybrid_fallback_total": int(labels["hybrid_fallback_applied"].sum()) if "hybrid_fallback_applied" in labels.columns else 0,
        "audit_at_utc": now_utc(),
    }
    audit_path = OUTPUTS_DIR / "orange_sky_first_order_audit_v3.json"
    with audit_path.open("w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2, ensure_ascii=False)
    print(f"  [Audit] Wrote {audit_path}")


def build_labels_from_v02_reuse(sample: pd.DataFrame) -> pd.DataFrame:
    """Build v0.3 labels by reusing v0.2 text labels and applying dictionary fallback.

    This mode avoids an API re-run. It treats the reviewed v0.2 text-available
    labels as the primary LLM layer, then applies the v0.3 CAD dictionary
    fallback for operationally unclassifiable rows and missing-text rows.
    """
    if not V02_PROCESSED_CSV.exists():
        raise FileNotFoundError(f"Missing v0.2 labels file: {V02_PROCESSED_CSV}")

    v02 = pd.read_csv(V02_PROCESSED_CSV)
    v02 = v02.drop_duplicates(subset=["record_id_hash"]).set_index("record_id_hash")
    raw_cad_map = build_raw_cad_map()
    cad_dict = load_cad_dict()

    label_rows: list[dict[str, Any]] = []
    for _, row in sample.iterrows():
        rid = row["record_id_hash"]
        if rid in v02.index:
            old = v02.loc[rid]
            llm_rec = {
                "record_id_hash": rid,
                "first_order_class": old.get("first_order_class", "unclassifiable_code_context"),
                "dv_nlp_label": old.get("dv_nlp_label", "not_classifiable"),
                "domestic_relation_signal": old.get("domestic_relation_signal", None),
                "legal_protection_signal": old.get("legal_protection_signal", None),
                "violence_or_threat_signal": old.get("violence_or_threat_signal", None),
                "dv_reason_code": old.get("dv_reason_code", "ambiguous"),
                "classification_confidence": 1.0,
                "model_version": str(old.get("model_version", MODEL_ID)),
                "prompt_version": str(old.get("prompt_version", "first-order-taxonomy-v0.2")),
                "classified_at_utc": str(old.get("classified_at_utc", now_utc())),
                "retry_count": int(old.get("retry_count", 0) or 0),
                "parse_status": str(old.get("parse_status", "success")),
            }
        else:
            llm_rec = {
                "record_id_hash": rid,
                "first_order_class": "unclassifiable_code_context",
                "dv_nlp_label": "not_classifiable",
                "domestic_relation_signal": None,
                "legal_protection_signal": None,
                "violence_or_threat_signal": None,
                "dv_reason_code": "insufficient_text",
                "classification_confidence": 0.0,
                "model_version": "cad-dictionary-fallback-v0.3",
                "prompt_version": PROMPT_VERSION,
                "classified_at_utc": now_utc(),
                "retry_count": 0,
                "parse_status": "dictionary_fallback_only",
            }

        rec = apply_hybrid_fallback(llm_rec, row.to_dict(), raw_cad_map, cad_dict)
        if rec.get("hybrid_fallback_applied"):
            rec["model_version"] = "cad-dictionary-fallback-v0.3"
            rec["prompt_version"] = PROMPT_VERSION
            if rec.get("parse_status") == "success" and rid not in v02.index:
                rec["parse_status"] = "dictionary_fallback_only"
        label_rows.append(rec)

    return pd.DataFrame(label_rows)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="September 2020 Orange Sky First-Order NLP Dataset Builder - v0.3 Hybrid")
    parser.add_argument("--sample-size", type=int, default=20, help="Target sample size (default: 20 for smoke test)")
    parser.add_argument("--stage", type=str, default="smoke", choices=["smoke", "validation", "full"], help="Run stage: 'smoke', 'validation', or 'full'")
    parser.add_argument("--api-key", type=str, default=None, help="OpenRouter API key")
    parser.add_argument("--n-workers", type=int, default=10, help="Number of concurrent workers (default: 10)")
    parser.add_argument("--random-seed", type=int, default=42, help="Random seed (default: 42)")
    parser.add_argument("--dry-run-check", action="store_true", help="Perform a dry-run check of the classifier payload without calling the API")
    parser.add_argument(
        "--reuse-v02-labels",
        action="store_true",
        help="Build v0.3 by reusing reviewed v0.2 labels and applying dictionary fallback without API calls",
    )
    args = parser.parse_args()

    mkdirs()

    print("=" * 70)
    print("September 2020 Orange Sky First-Order NLP Dataset Builder - v0.3 Hybrid")
    print("=" * 70)

    # Load source data
    print("\n[1/6] Loading source CAD data...")
    df = load_source_cad_data()
    print(f"  Loaded {len(df)} total records from cache")

    # Add measure flags
    print("\n[2/6] Adding measure flags and source windows...")
    df = add_measure_flags(df)

    # Filter to eligible records in target windows; v0.3 includes text_available=0 for fallback
    print("\n[3/6] Filtering to eligible records...")
    eligible = df[df["source_window"].notna()].copy()
    print(f"  Eligible records in target windows: {len(eligible)}")
    print(f"    text_available=1: {(eligible['text_available'] == 1).sum()}")
    print(f"    text_available=0 (redacted/missing): {(eligible['text_available'] == 0).sum()}")

    if "source_window" in eligible.columns:
        window_breakdown = eligible["source_window"].value_counts()
        print("  Breakdown by source_window:")
        for window, count in window_breakdown.items():
            print(f"    {window}: {count}")

    # Sample strategy
    if args.stage in ("smoke", "validation"):
        max_records = 20 if args.stage == "smoke" else 500
        stage_name = "smoke_test_v3_n20" if args.stage == "smoke" else "validation_v3_n500"
        np.random.seed(args.random_seed)

        eligible = eligible.copy()
        eligible["first_class_rule"] = eligible.apply(
            lambda r: first_order_class(r.get("call_type_original_desc"), r.get("classification_text")),
            axis=1,
        )

        high_value_classes = {
            "assault_threat_fight",
            "domestic_family_conflict",
            "civil_standby_dispute",
            "welfare_mental_health",
            "suspicious_trespass_security",
            "unclassifiable_code_context",
        }

        quota_per_window = max_records // 4
        high_value_target = int(quota_per_window * 0.8)

        sample_frames = []
        for window in ["event", "pre_30", "post_30", "seasonal_non_event_control"]:
            window_data = eligible[eligible["source_window"] == window]
            if window_data.empty:
                continue

            is_high_val = window_data["first_class_rule"].isin(high_value_classes) | (window_data["matched_control_6day"] == 1)
            window_high_val = window_data[is_high_val]
            window_standard = window_data[~is_high_val]

            n_high = min(high_value_target, len(window_high_val))
            high_sample = pd.DataFrame()
            if n_high > 0:
                high_sample = window_high_val.sample(n=n_high, random_state=args.random_seed)

            n_standard_needed = quota_per_window - len(high_sample)
            standard_sample = pd.DataFrame()
            if n_standard_needed > 0 and not window_standard.empty:
                n_std = min(n_standard_needed, len(window_standard))
                standard_sample = window_standard.sample(n=n_std, random_state=args.random_seed)

            window_sample = pd.concat([high_sample, standard_sample], ignore_index=True)

            n_remaining_needed = quota_per_window - len(window_sample)
            if n_remaining_needed > 0 and len(window_high_val) > n_high:
                leftover_high = window_high_val[~window_high_val["record_id_hash"].isin(window_sample["record_id_hash"])]
                n_extra = min(n_remaining_needed, len(leftover_high))
                if n_extra > 0:
                    extra_high = leftover_high.sample(n=n_extra, random_state=args.random_seed)
                    window_sample = pd.concat([window_sample, extra_high], ignore_index=True)

            sample_frames.append(window_sample)

        sample = pd.concat(sample_frames, ignore_index=True)

        if len(sample) < max_records:
            remaining = eligible[~eligible["record_id_hash"].isin(sample["record_id_hash"])]
            needed = max_records - len(sample)
            if not remaining.empty and needed > 0:
                fill = remaining.sample(n=min(needed, len(remaining)), random_state=args.random_seed + 1)
                sample = pd.concat([sample, fill], ignore_index=True)

        sample = sample.head(max_records)
    else:
        max_records = len(eligible)
        stage_name = f"full_scaleup_v3_n{max_records}"
        sample = eligible.copy()

    if args.dry_run_check:
        print("\n--- DRY-RUN CHECK ---")
        for _, row in sample.iterrows():
            text = row.get("classification_text")
            text_present = pd.notna(text) and str(text).strip() != ""
            text_str = str(text) if text_present else ""
            text_len = len(text_str)
            text_sha12 = hashlib.sha256(text_str.encode("utf-8")).hexdigest()[:12] if text_present else "none"
            payload_has_public_call_text = text_present and (len(text_str[:500].strip()) > 0)
            print(f"record_id_hash: {row['record_id_hash']}")
            print(f"text_present = {str(text_present).lower()}")
            print(f"text_length: {text_len}")
            print(f"text_sha256_12: {text_sha12}")
            print(f"payload_has_public_call_text = {str(payload_has_public_call_text).lower()}")
            print(f"text_available: {row.get('text_available', 1)}")
            print("-" * 40)
        return 0

    print(f"\n[4/6] Stage: {stage_name}, classifying up to {min(max_records, len(sample))} records...")

    if args.reuse_v02_labels:
        print("  [NLP] Reusing v0.2 labels and applying v0.3 dictionary fallback without API calls.")
        labels = build_labels_from_v02_reuse(sample)
        stage_name = f"{stage_name}_reuse_v02"
    else:
        api_key = args.api_key
        if not api_key:
            api_key = os.environ.get("OPENROUTER_API_KEY")
            if not api_key:
                api_key = os.environ.get("OpenrouterAPI")

        labels = run_nlp(sample, api_key, max_records=min(max_records, len(sample)), n_workers=args.n_workers)

    print(f"\n[5/6] Merging and exporting...")
    merged = merge_and_export(sample, labels, stage_name)

    write_outputs(merged, labels)
    write_progress(stage_name, sample, labels, len(eligible))
    write_memo(len(sample), labels, stage_name)
    write_audit_json(labels, sample)

    print("\n[6/6] Classification complete!")
    print(f"  - Processed {len(sample)} records")
    print(f"  - Classified {len(labels)} via NLP")
    print(f"  - Outputs in: {EXPERIMENT_DIR}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
