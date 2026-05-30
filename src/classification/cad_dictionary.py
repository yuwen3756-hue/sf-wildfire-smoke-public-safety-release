"""
cad_dictionary.py — Token dictionaries and mapping fallbacks for
deterministic dispatch classifications.

Provides the canonical ``CLASS_DICTIONARY`` (ordered dict mapping class
names → list of match tokens) and ``CLASS_LIST``, along with the core
``_normalize_text`` / ``_classify_cad_record`` helpers.

Extracted from ``build_sf_orange_sky_first_order_nlp_v3.py`` so other
scripts and notebooks can reuse the deterministic classification layer
without importing the full NLP pipeline.
"""

from __future__ import annotations

import math
import re
from collections import OrderedDict
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Canonical class dictionary (ordered)
# ---------------------------------------------------------------------------
CLASS_DICTIONARY: Dict[str, List[str]] = OrderedDict({
    "Assault / Threat / Fight": [
        "assault", "threat", "fight", "battery", "brandishing", "menacing",
        "intimidation", "road rage assault", "terrorist threats",
        "domestic violence", "dv", "domestic disturbance",
        "domestic viol", "restraining order",
    ],
    "Traffic / Vehicle": [
        "traffic", "collision", "hit and run", "reckless driving",
        "vehicle", "tow", "abandoned auto", "parking", "speeding",
        "dui", "driving under", "drunk", "carjacking",
        "stolen vehicle", "recovered vehicle", "vehicle violation",
        "traffic stop", "truck", "motorcycle", "bicycle",
    ],
    "Theft / Property": [
        "theft", "burglary", "robbery", "larceny", "stolen property",
        "shoplifting", "pickpocket", "embezzlement", "fraud",
        "vandalism", "graffiti", "trespasser", "trespassing",
        "property damage", "malicious mischief", "arson",
    ],
    "Alarm": [
        "alarm", "panic alarm", "holdup alarm",
    ],
    "Noise / Nuisance": [
        "noise", "nuisance", "loud", "music", "party", "disturbance",
        "neighbor dispute", "verbal dispute",
    ],
    "Suspicious": [
        "suspicious", "prowler", "lookout",
    ],
    "Welfare / Mental Health": [
        "welfare check", "mental health", "5150", "suicide", "suicidal",
        "psych", "sectioned", "wellbeing", "check on",
        "public assist", "assist public", "aid",
    ],
    "Weapons / Violence / Public Safety": [
        "weapon", "shooting", "shots fired", "person with a gun",
        "person with a knife", "homicide", "murder",
        "officer in trouble", "officer down", "pursuit",
        "hostage", "barricade", "swat", "bomb",
    ],
    "Medical / EMS": [
        "medical", "injury", "sick", "ambulance", "ems",
        "hospital", "cpr", "cardiac", "stroke",
        "overdose", "poisoning", "fall",
    ],
    "Fire / Smoke / Hazard": [
        "fire", "smoke", "hazard", "hazmat", "gas leak",
        "explosion", "spill", "carbon monoxide",
    ],
    "Administrative": [
        "admin", "follow up", "information", "message",
        "report", "copy", "citation", "warrant",
        "tow release", "property release",
        "directed patrol", "community policing",
    ],
    "Civil Standby": [
        "civil standby", "citizen standby", "civil dispute",
        "landlord tenant", "eviction", "standby",
        "keep the peace",
    ],
    "Missing Person / Child Custody": [
        "missing person", "missing juvenile", "runaway",
        "child custody", "custodial interference",
        "visitation violation", "amber alert",
    ],
    "Domestic / Family Conflict (Gendered DV / IPV / Conflict)": [
        "family disturbance", "family dispute", "child abuse",
        "elder abuse", "child neglect", "domestic dispute non violent",
    ],
})

CLASS_LIST: List[str] = list(CLASS_DICTIONARY.keys()) + ["Other"]


# ---------------------------------------------------------------------------
# Deterministic classification core
# ---------------------------------------------------------------------------

def normalize_text(text: Any) -> str:
    """Return a cleaned, lowercased string suitable for keyword matching."""
    if text is None:
        return ""
    if isinstance(text, float) and math.isnan(text):
        return ""
    s = str(text).strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


def classify_cad_record(
    record: Dict[str, str],
    class_dict: Optional[Dict[str, List[str]]] = None,
    class_list: Optional[List[str]] = None,
) -> Tuple[str, Optional[str]]:
    """
    Deterministic classification of a single CAD record.

    Parameters
    ----------
    record : dict
        A CAD record dict with at least ``call_type`` and ``call_type_group`` keys.
    class_dict : OrderedDict, optional
        Ordered dictionary mapping class_name → list of match-tokens.
    class_list : list of str, optional
        Ordered list of class names, ending with ``"Other"``.

    Returns
    -------
    (class_label, match_method) tuple.
        - class_label : str (one of the keys in class_dict or "Other")
        - match_method : str (the field that produced the match, or "unclassified")
    """
    if class_dict is None:
        class_dict = CLASS_DICTIONARY
    if class_list is None:
        class_list = CLASS_LIST

    call_type = normalize_text(record.get("call_type", ""))
    call_type_group = normalize_text(record.get("call_type_group", ""))

    for cls_name, tokens in class_dict.items():
        for token in tokens:
            if token in call_type:
                return (cls_name, "call_type")
            if call_type_group and token in call_type_group:
                return (cls_name, "call_type_group")
    return ("Other", "unclassified")


def classify_with_dictionary(
    df: "pd.DataFrame",
    class_dict: Optional[Dict[str, List[str]]] = None,
    class_list: Optional[List[str]] = None,
) -> "pd.DataFrame":
    """
    Apply deterministic dictionary classification to a CAD DataFrame.

    Adds columns:
        call_class          – first-order class name
        match_method        – which field triggered the match
        deterministic_only  – True if classified by dictionary alone

    Parameters
    ----------
    df : pd.DataFrame
        CAD records with ``call_type`` and ``call_type_group`` columns.
    class_dict : dict, optional
    class_list : list, optional

    Returns
    -------
    pd.DataFrame
        Same dataframe with ``call_class``, ``match_method``,
        and ``deterministic_only`` columns appended.
    """
    import pandas as pd

    if class_dict is None:
        class_dict = CLASS_DICTIONARY
    if class_list is None:
        class_list = CLASS_LIST

    result_df = df.copy()
    classes = []
    methods = []

    for _, row in result_df.iterrows():
        record = {
            "call_type": str(row.get("call_type", "")),
            "call_type_group": str(row.get("call_type_group", "")),
        }
        cls, method = classify_cad_record(record, class_dict, class_list)
        classes.append(cls)
        methods.append(method)

    result_df["call_class"] = classes
    result_df["match_method"] = methods
    result_df["deterministic_only"] = result_df["match_method"] != "unclassified"

    return result_df