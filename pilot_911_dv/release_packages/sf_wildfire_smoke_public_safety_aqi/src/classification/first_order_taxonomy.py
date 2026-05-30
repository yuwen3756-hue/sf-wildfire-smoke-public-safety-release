"""
first_order_taxonomy.py — Structured definitions of first-order call classes.

Provides the canonical 15-class first-order operational taxonomy used
throughout the Orange Sky NLP pipeline, along with helper functions for
class label validation and the secondary DV signal layer definitions.

All definitions are importable constants usable by any classification or
panel-building module.
"""

from __future__ import annotations

from typing import List, Set

# ---------------------------------------------------------------------------
# 15-class controlled first-order operational taxonomy (v0.3)
# ---------------------------------------------------------------------------
FIRST_ORDER_CLASSES: List[str] = [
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

# ---------------------------------------------------------------------------
# High-discretion call classes (interpretation requires more officer judgment)
# ---------------------------------------------------------------------------
HIGH_DISCRETION_CLASSES: Set[str] = {
    "domestic_family_conflict",
    "welfare_mental_health",
    "noise_disturbance",
    "suspicious_trespass_security",
    "civil_standby_dispute",
    "missing_person_child_custody",
}

# ---------------------------------------------------------------------------
# Secondary DV signal layer — valid values
# ---------------------------------------------------------------------------
VALID_DV_NLP_LABELS: Set[str] = {"positive", "negative", "uncertain", "not_classifiable"}
VALID_DOMESTIC_SIGNALS: Set = {True, False, None}
VALID_LEGAL_PROTECTION_SIGNALS: Set = {True, False, None}
VALID_VIOLENCE_SIGNALS: Set = {True, False, None}
VALID_DV_REASON_CODES: Set[str] = {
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

# ---------------------------------------------------------------------------
# Control call class vocabulary (legacy — for backward compat)
# ---------------------------------------------------------------------------
CONTROL_CALL_CLASSES: List[str] = [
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
# Helpers
# ---------------------------------------------------------------------------

def is_valid_first_order_class(label: str) -> bool:
    """Return True if *label* is one of the canonical first-order classes."""
    return label in FIRST_ORDER_CLASSES


def sanitize_class_label(raw: str) -> str:
    """
    Normalize a raw class label to the canonical form.

    Strips whitespace, lowercases, and replaces spaces/hyphens with underscores.
    Returns the original if it already matches a canonical class.
    """
    normalized = raw.strip().lower().replace(" ", "_").replace("-", "_")
    if normalized in FIRST_ORDER_CLASSES:
        return normalized
    # Fuzzy match
    for cls_name in FIRST_ORDER_CLASSES:
        if cls_name in normalized or normalized in cls_name:
            return cls_name
    return "unclassifiable_code_context"