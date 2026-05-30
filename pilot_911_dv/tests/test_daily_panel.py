from __future__ import annotations

import pandas as pd

from conftest import read_csv_or_skip


def test_daily_panel_internal_consistency():
    df = read_csv_or_skip("data", "processed", "sf_daily_dv_aqi_panel.csv")
    assert "date" in df.columns
    dates = pd.to_datetime(df["date"], errors="coerce")
    assert dates.notna().all()
    assert not dates.duplicated().any()

    required = [
        "total_calls",
        "structured_dv_calls",
        "notes_dv_calls",
        "combined_dv_calls",
    ]
    missing = [column for column in required if column not in df.columns]
    assert not missing, f"Missing daily panel columns: {missing}"

    assert (df["total_calls"] >= df["structured_dv_calls"]).all()
    assert (df["total_calls"] >= df["notes_dv_calls"]).all()
    assert (df["total_calls"] >= df["combined_dv_calls"]).all()
    assert (df["combined_dv_calls"] >= df["structured_dv_calls"]).all()
    assert (df["combined_dv_calls"] >= df["notes_dv_calls"]).all()


def test_daily_panel_dates_are_continuous_or_zero_filled():
    df = read_csv_or_skip("data", "processed", "sf_daily_dv_aqi_panel.csv")
    dates = pd.to_datetime(df["date"], errors="raise").sort_values()
    expected = pd.date_range(dates.min(), dates.max(), freq="D")
    assert list(dates) == list(expected)


def test_aqi_merge_does_not_duplicate_dates():
    df = read_csv_or_skip("data", "processed", "sf_daily_dv_aqi_panel.csv")
    assert not df["date"].duplicated().any()
    aqi_columns = [column for column in df.columns if "aqi" in column.lower()]
    if aqi_columns:
        merge_rate = df[aqi_columns].notna().any(axis=1).mean()
        assert merge_rate > 0
