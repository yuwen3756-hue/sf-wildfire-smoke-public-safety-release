"""Validation: Structural verification of classification outputs.

Provides :func:`validate_classification_output` which checks a classified
DataFrame for required columns, expected class labels, appropriate dtypes,
and privacy guardrails.
"""

from __future__ import annotations

from typing import Dict, Any, List, Optional

import pandas as pd

from .cad_dictionary import FIRST_ORDER_CLASS_MAP


def validate_classification_output(
    df: pd.DataFrame,
    *,
    expected_columns: Optional[List[str]] = None,
    class_col: str = "first_order_class",
    desc_col: str = "call_type_original_desc",
) -> Dict[str, Any]:
    """Run structural validation checks on a classified CAD DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Classified CAD records.
    expected_columns : list of str, optional
        Required columns; defaults to a core set from the CAD schema.
    class_col : str
        Column containing the predicted first-order class.
    desc_col : str
        Column containing the call-type description.

    Returns
    -------
    dict
        ``pass`` (bool), ``checks`` (list of dicts with check_name, passed, detail).
    """
    if expected_columns is None:
        expected_columns = [
            "cad_number", "received_datetime", "supervisor_district",
            "call_type_original_desc", "call_type_final_desc",
            "dispatch_datetime", "onscene_datetime", "close_datetime",
        ]

    valid_classes = set(FIRST_ORDER_CLASS_MAP.values()) | {"unclassifiable"}
    checks: list[dict] = []

    # Check 1: Required columns present
    missing_cols = [c for c in expected_columns if c not in df.columns]
    checks.append({
        "check_name": "required_columns",
        "passed": len(missing_cols) == 0,
        "detail": f"Missing columns: {missing_cols}" if missing_cols else "All required columns present",
    })

    # Check 2: Classification column exists and is non-empty
    if class_col in df.columns:
        classified_count = df[class_col].notna().sum()
        checks.append({
            "check_name": "classification_column",
            "passed": classified_count > 0,
            "detail": f"{classified_count}/{len(df)} rows classified",
        })
    else:
        checks.append({
            "check_name": "classification_column",
            "passed": False,
            "detail": f"Column '{class_col}' not found",
        })

    # Check 3: Valid class labels
    if class_col in df.columns:
        actual_classes = set(df[class_col].dropna().unique())
        invalid = actual_classes - valid_classes
        checks.append({
            "check_name": "valid_class_labels",
            "passed": len(invalid) == 0,
            "detail": f"Invalid classes: {sorted(invalid)}" if invalid else (
                f"{len(actual_classes)} unique class labels, all valid"
            ),
        })

    # Check 4: Privacy: no raw note columns in output
    note_cols = [c for c in df.columns if "note" in c.lower() or "notes" in c.lower()]
    note_cols += [c for c in df.columns if "narrative" in c.lower()]
    checks.append({
        "check_name": "no_raw_notes",
        "passed": len(note_cols) == 0,
        "detail": f"Raw note columns present: {note_cols}" if note_cols else (
            "No raw note/narrative columns present"
        ),
    })

    # Check 5: Unclassified rate
    if class_col in df.columns and len(df) > 0:
        unclass_rate = (df[class_col] == "unclassifiable").mean()
        checks.append({
            "check_name": "unclassified_rate",
            "passed": unclass_rate < 0.50,
            "detail": f"Unclassified rate: {unclass_rate:.1%}",
        })
    else:
        checks.append({
            "check_name": "unclassified_rate",
            "passed": False,
            "detail": "Cannot compute unclassified rate (no data or no class column)",
        })

    overall = all(c["passed"] for c in checks)
    return {"pass": overall, "checks": checks}