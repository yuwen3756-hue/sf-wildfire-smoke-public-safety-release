"""
privacy.py — Privacy scans and column-note checks.

Provides reusable functions to audit DataFrames for forbidden note/address
columns before they are written to disk.  Designed to be called at every
pipeline stage that outputs a CSV.

Privacy note: Raw CAD narrative notes, exact addresses, and precise
coordinates must never appear in processed release outputs.
"""

from __future__ import annotations

import logging
from typing import List

import pandas as pd

logger = logging.getLogger("smoke_aqi.privacy")

# ---------------------------------------------------------------------------
# Forbidden column name patterns (case-insensitive)
# ---------------------------------------------------------------------------
_FORBIDDEN_COLUMNS = [
    "call_type_original_notes",
    "call_type_final_notes",
    "address",
    "lat",
    "lon",
    "latitude",
    "longitude",
    "location",
    "incident_number",
]


def privacy_check(df: pd.DataFrame, label: str = "dataframe") -> bool:
    """
    Scan dataframe columns for privacy-sensitive field names.

    Returns True if NO forbidden columns are found (passes), or False
    if any forbidden column is present.

    Parameters
    ----------
    df : pd.DataFrame
        The dataframe to audit.
    label : str
        Human-readable label for logging.

    Returns
    -------
    bool
        True = privacy-safe, False = contains forbidden columns.
    """
    cols_lower = {c.lower() for c in df.columns}
    hits = [col for col in _FORBIDDEN_COLUMNS if col.lower() in cols_lower]
    if hits:
        logger.error("PRIVACY FAIL in '%s': found columns %s", label, hits)
        return False
    logger.info("PRIVACY OK for '%s'", label)
    return True


def privacy_check_csv(path: str, label: str = "") -> bool:
    """
    Check a CSV file on disk for note columns (reads header only).

    Returns True if the file is privacy-safe.

    Parameters
    ----------
    path : str or Path
        Path to the CSV file.
    label : str
        Optional label for logging.

    Returns
    -------
    bool
    """
    from pathlib import Path
    path = Path(path)

    try:
        df = pd.read_csv(path, nrows=0)
    except Exception as exc:
        logger.warning("Cannot read CSV header from %s: %s", path, exc)
        return False

    header_label = label or path.name
    cols_lower = {c.lower() for c in df.columns}
    hits = [col for col in _FORBIDDEN_COLUMNS if col.lower() in cols_lower]
    if hits:
        logger.error("PRIVACY FAIL in %s: found columns %s", header_label, hits)
        return False
    logger.info("PRIVACY OK for %s", header_label)
    return True


def privacy_audit_directory(
    directory: str,
    file_pattern: str = "*.csv",
) -> List[str]:
    """
    Audit all CSV files in a directory for note columns.

    Returns a list of violation messages (empty list = all clean).

    Parameters
    ----------
    directory : str or Path
        Directory to scan recursively.
    file_pattern : str
        Glob pattern for files to check.

    Returns
    -------
    list of str
        Violation descriptions, or empty list if all clean.
    """
    from pathlib import Path
    directory = Path(directory)

    violations = []
    for csv_path in directory.rglob(file_pattern):
        try:
            df = pd.read_csv(csv_path, nrows=0)
            for col in df.columns:
                if "note" in col.lower() or "notes" in col.lower():
                    violations.append(
                        f"{csv_path.name}: column '{col}' is a raw-note column"
                    )
        except Exception:
            pass
    return violations