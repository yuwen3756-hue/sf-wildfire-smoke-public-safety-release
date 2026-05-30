"""
hybrid_classifier.py — Primary hybrid classification flow for CAD records.

Provides ``classify_cad_records()``, the main entry point that:

1. Applies deterministic dictionary classification to ALL records.
2. Optionally sends unclassified records with notes to an LLM (DeepSeek-V4).
3. Reports text-availability correction statistics.

Extracted from ``build_sf_orange_sky_first_order_nlp_v3.py`` so that
downstream scripts and notebooks can reuse the hybrid classification
pipeline via a single import.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from .cad_dictionary import (
    CLASS_DICTIONARY,
    CLASS_LIST,
    classify_with_dictionary,
)
from .validation import validate_classified_output, compute_classification_audit

logger = logging.getLogger("classification.hybrid_classifier")


# ---------------------------------------------------------------------------
# Text-availability detection
# ---------------------------------------------------------------------------

def _has_notes(row: pd.Series) -> bool:
    """Check if a CAD record has actionable text for LLM classification."""
    note_fields = ["call_type_original_notes", "call_type_final_notes"]
    for field in note_fields:
        val = row.get(field, None)
        if val is not None and str(val).strip() not in ("", "nan", "None", "null"):
            return True
    return False


# ---------------------------------------------------------------------------
# Text-coverage reporting
# ---------------------------------------------------------------------------

def compute_text_coverage(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute text-availability statistics for each call_type.

    Returns a dict with per-call-type coverage and global stats.
    """
    if "call_type" not in df.columns:
        return {"error": "no call_type column"}

    df = df.copy()
    df["_has_notes"] = df.apply(_has_notes, axis=1)

    total = len(df)
    total_with_notes = int(df["_has_notes"].sum())
    total_classified_by_dict = int((df.get("deterministic_only", False) == True).sum())
    total_unclassified = total - total_classified_by_dict

    call_type_stats = []
    for ct, grp in df.groupby("call_type"):
        n = len(grp)
        n_notes = int(grp["_has_notes"].sum())
        n_dict = int((grp.get("deterministic_only", False) == True).sum())
        call_type_stats.append({
            "call_type": ct,
            "n_records": n,
            "n_with_notes": n_notes,
            "notes_coverage_pct": round(n_notes / max(n, 1) * 100, 1),
            "n_classified_dictionary": n_dict,
        })

    call_type_stats.sort(key=lambda x: x["n_records"], reverse=True)

    return {
        "total_records": total,
        "total_with_notes": total_with_notes,
        "notes_coverage_pct": round(total_with_notes / max(total, 1) * 100, 1),
        "total_classified_by_dict": total_classified_by_dict,
        "dict_coverage_pct": round(total_classified_by_dict / max(total, 1) * 100, 1),
        "total_unclassified_before_llm": total_unclassified,
        "call_type_details": call_type_stats,
    }


# ---------------------------------------------------------------------------
# Primary hybrid classification flow
# ---------------------------------------------------------------------------

def classify_cad_records(
    df: pd.DataFrame,
    class_dict: Optional[Dict[str, List[str]]] = None,
    class_list: Optional[List[str]] = None,
    use_llm: bool = False,
    llm_cache_path: Optional[Path] = None,
    api_key: str = "",
    llm_model: str = "",
) -> pd.DataFrame:
    """
    Primary hybrid classification pipeline.

    Steps:
    1. Apply deterministic dictionary to ALL records.
    2. If ``use_llm=True``, send unclassified records WITH notes to DeepSeek-V4.
    3. Report text-availability correction statistics.

    Parameters
    ----------
    df : pd.DataFrame
        CAD records with at least ``call_type`` and ``call_type_group``.
        Optional note columns: ``call_type_original_notes``,
        ``call_type_final_notes``.
    class_dict : dict, optional
        Token dictionary for deterministic matching.
    class_list : list, optional
        Ordered class names list.
    use_llm : bool
        If True, run DeepSeek-V4 classification on unclassified records
        with notes.
    llm_cache_path : Path, optional
        JSONL cache file path for LLM results.
    api_key : str
        DeepSeek API key (defaults to ``DEEPSEEK_API_KEY`` env var).
    llm_model : str
        DeepSeek model name (defaults to ``DEEPSEEK_MODEL`` env var or
        ``"deepseek-chat"``).

    Returns
    -------
    pd.DataFrame
        Same as input with ``call_class``, ``match_method``, and
        ``deterministic_only`` columns added.
    """
    if class_dict is None:
        class_dict = CLASS_DICTIONARY
    if class_list is None:
        class_list = CLASS_LIST

    # Step 1: Deterministic classification
    result_df = classify_with_dictionary(df, class_dict, class_list)

    # Step 2: LLM classification for remaining unclassified records
    if use_llm:
        from .nlp_cache import (
            _load_cache_index,
            _call_deepseek,
            _CLASSIFIER_SYSTEM_PROMPT,
            _build_user_prompt,
        )
        import os

        unclassified_mask = result_df["call_class"] == "Other"
        has_notes_mask = result_df.apply(_has_notes, axis=1)
        llm_eligible_mask = unclassified_mask & has_notes_mask
        n_llm_eligible = int(llm_eligible_mask.sum())

        logger.info(
            "LLM classification: %d eligible records "
            "(%d unclassified, %d without notes)",
            n_llm_eligible,
            int(result_df["call_class"].value_counts().get("Other", 0)),
            int((unclassified_mask & ~has_notes_mask).sum()),
        )

        if n_llm_eligible > 0:
            if llm_cache_path is None:
                from .nlp_cache import DEFAULT_CACHE_DIR
                llm_cache_path = DEFAULT_CACHE_DIR / "deepseek_classification_cache.jsonl"

            cache = _load_cache_index(llm_cache_path)
            llm_classifications = {}
            eligible_indices = result_df.index[llm_eligible_mask]

            for idx in eligible_indices:
                row = result_df.loc[idx]
                text_parts = []
                for field in ["call_type_original_notes", "call_type_final_notes"]:
                    val = row.get(field, None)
                    if val is not None and str(val).strip() not in ("", "nan", "None", "null"):
                        text_parts.append(str(val).strip())
                record_text = " | ".join(text_parts)

                try:
                    llm_class = _call_deepseek(
                        _CLASSIFIER_SYSTEM_PROMPT,
                        _build_user_prompt(record_text),
                        cache,
                        llm_cache_path,
                        api_key=api_key or os.environ.get("DEEPSEEK_API_KEY", ""),
                        model=llm_model or os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
                    )
                    llm_class = llm_class.strip()
                    if llm_class not in class_list:
                        for valid_class in class_list:
                            if valid_class.lower() in llm_class.lower():
                                llm_class = valid_class
                                break
                        else:
                            llm_class = "Other"
                    llm_classifications[idx] = llm_class
                except Exception as exc:
                    logger.warning("LLM error for record %s: %s", idx, exc)
                    llm_classifications[idx] = "Other"

            for idx, cls in llm_classifications.items():
                result_df.loc[idx, "call_class"] = cls
                result_df.loc[idx, "match_method"] = "llm"

            logger.info("LLM classified %d records", len(llm_classifications))

    return result_df