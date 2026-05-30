from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from conftest import PROJECT_ROOT


OUTPUT_PATTERNS = [
    "research_memo.md",
    "README.md",
    "notebooks/*.ipynb",
    "data/processed/*.csv",
    "data/processed/*.md",
    "data/processed/*.txt",
    "experiments/*/README.md",
    "experiments/*/memo.md",
    "experiments/*/notebooks/*.ipynb",
    "experiments/*/data/processed/*.csv",
    "experiments/*/data/processed/*.md",
    "experiments/*/data/processed/*.txt",
    "agent_runs/*/*.md",
]

SENSITIVE_COLUMN_HINTS = ("note", "narrative", "description", "text")


def _candidate_outputs() -> list[Path]:
    paths: list[Path] = []
    for pattern in OUTPUT_PATTERNS:
        paths.extend(PROJECT_ROOT.glob(pattern))
    return [path for path in paths if path.is_file()]


def test_outputs_do_not_contain_obvious_full_raw_note_columns():
    outputs = _candidate_outputs()
    if not outputs:
        pytest.skip("No generated outputs to scan yet")

    offenders: list[str] = []
    for path in outputs:
        if path.suffix.lower() != ".csv":
            continue
        df = pd.read_csv(path, nrows=25)
        for column in df.columns:
            if any(hint in column.lower() for hint in SENSITIVE_COLUMN_HINTS):
                long_values = df[column].dropna().astype(str).str.len() > 120
                if long_values.any():
                    offenders.append(f"{path.relative_to(PROJECT_ROOT)}::{column}")
    assert not offenders, "Long raw-text-like columns found in public outputs: " + ", ".join(offenders)


def test_processed_outputs_do_not_expose_raw_note_columns():
    outputs = _candidate_outputs()
    csv_outputs = [path for path in outputs if path.suffix.lower() == ".csv"]
    if not csv_outputs:
        pytest.skip("No CSV outputs to scan yet")

    forbidden = {"call_type_original_notes", "call_type_final_notes", "offensenarrative"}
    offenders: list[str] = []
    for path in csv_outputs:
        columns = pd.read_csv(path, nrows=0).columns
        exposed = forbidden.intersection(columns)
        if exposed:
            offenders.append(f"{path.relative_to(PROJECT_ROOT)} exposes {sorted(exposed)}")
    assert not offenders, "Raw sensitive text columns exposed in processed outputs: " + "; ".join(offenders)


def test_markdown_outputs_do_not_show_long_call_note_examples():
    outputs = [path for path in _candidate_outputs() if path.suffix.lower() in {".md", ".txt"}]
    if not outputs:
        pytest.skip("No markdown/text outputs to scan yet")

    risky_lines: list[str] = []
    trigger_terms = ("husband", "wife", "boyfriend", "girlfriend", "domestic", "restraining order")
    for path in outputs:
        for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            lower = line.lower()
            if len(line) > 180 and any(term in lower for term in trigger_terms):
                risky_lines.append(f"{path.relative_to(PROJECT_ROOT)}:{lineno}")
    assert not risky_lines, "Possible long sensitive note examples found: " + ", ".join(risky_lines)
