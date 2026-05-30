"""
validation.py — Verification checks for structural validation of
classification outputs.

Provides ``validate_classified_output()`` and
``compute_classification_audit()`` so that any script that classifies
CAD records can verify:
- Required columns are present
- No null class labels
- Class labels are in the expected set
- Match-method values are valid
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Set

logger = logging.getLogger("classification.validation")

# Valid match-method values
_VALID_MATCH_METHODS: Set[str] = {
    "call_type",
    "call_type_group",
    "llm",
    "unclassified",
}


def compute_classification_audit(df: "pd.DataFrame") -> Dict[str, Any]:
    """
    Compute classification audit statistics for a classified DataFrame.

    Returns per-class counts, match-method breakdown, and coverage stats.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain at least ``call_class`` and ``match_method`` columns.

    Returns
    -------
    dict
        Keys: ``total_records``, ``classification_summary``,
        ``match_method_summary``, ``unique_call_types``,
        ``top_call_types``.
    """
    import pandas as pd

    audit: Dict[str, Any] = {
        "total_records": len(df),
        "classification_summary": {},
        "match_method_summary": {},
    }

    if "call_class" in df.columns:
        class_counts = df["call_class"].value_counts().to_dict()
        audit["classification_summary"] = {
            k: {"count": int(v), "pct": round(v / max(len(df), 1) * 100, 1)}
            for k, v in class_counts.items()
        }

    if "match_method" in df.columns:
        method_counts = df["match_method"].value_counts().to_dict()
        audit["match_method_summary"] = {
            k: {"count": int(v), "pct": round(v / max(len(df), 1) * 100, 1)}
            for k, v in method_counts.items()
        }

    if "call_type" in df.columns:
        audit["unique_call_types"] = int(df["call_type"].nunique())
        audit["top_call_types"] = (
            df["call_type"].value_counts().head(20).to_dict()
        )

    return audit


def validate_classified_output(
    df: "pd.DataFrame",
    expected_classes: list = None,
) -> Dict[str, Any]:
    """
    Structural validation of the classified DataFrame.

    Checks:
    - Required columns present
    - No null class labels
    - Class labels are in the expected set
    - match_method values are valid

    Parameters
    ----------
    df : pd.DataFrame
        Classified CAD output.
    expected_classes : list of str, optional
        Canonical class names. Uses ``CLASS_LIST`` from cad_dictionary
        if not provided.

    Returns
    -------
    dict
        ``passed`` (bool), ``checks`` (list of str), ``warnings`` (list of str).
    """
    from .cad_dictionary import CLASS_LIST

    if expected_classes is None:
        expected_classes = CLASS_LIST

    result = {
        "passed": True,
        "checks": [],
        "warnings": [],
    }

    # Check 1: Required columns
    required_cols = ["call_class", "match_method"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        result["passed"] = False
        result["checks"].append(f"FAIL: missing required columns: {missing}")
    else:
        result["checks"].append("PASS: all required columns present")

    # Check 2: No null call_class
    if "call_class" in df.columns:
        null_count = int(df["call_class"].isna().sum())
        if null_count > 0:
            result["passed"] = False
            result["checks"].append(f"FAIL: {null_count} null call_class values")
        else:
            result["checks"].append("PASS: no null call_class values")

    # Check 3: Valid class labels
    if "call_class" in df.columns:
        unknown = set(df["call_class"].unique()) - set(expected_classes)
        if unknown:
            result["passed"] = False
            result["checks"].append(f"FAIL: unknown class labels: {unknown}")
        else:
            result["checks"].append("PASS: all class labels are valid")

    # Check 4: Valid match_method values
    if "match_method" in df.columns:
        unknown_methods = set(df["match_method"].unique()) - _VALID_MATCH_METHODS
        if unknown_methods:
            result["warnings"].append(
                f"WARN: unexpected match_method values: {unknown_methods}"
            )
        else:
            result["checks"].append("PASS: all match_method values are valid")

    return result