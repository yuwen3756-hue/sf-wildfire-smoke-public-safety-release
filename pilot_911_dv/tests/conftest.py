from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS_ROOT = PROJECT_ROOT / "experiments"
AGENT_RUNS_ROOT = PROJECT_ROOT / "agent_runs"
SOURCE_DATA_ROOT = PROJECT_ROOT / "source_data"


def project_path(*parts: str) -> Path:
    return PROJECT_ROOT.joinpath(*parts)


def experiment_path(experiment_id: str, *parts: str) -> Path:
    return EXPERIMENTS_ROOT.joinpath(experiment_id, *parts)


def read_csv_or_skip(*parts: str) -> pd.DataFrame:
    path = project_path(*parts)
    if not path.exists():
        pytest.skip(f"Missing expected file: {path}")
    return pd.read_csv(path, low_memory=False)


def truthy(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series
    return series.fillna(False).astype(bool)
