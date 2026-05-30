from __future__ import annotations

import json

import pandas as pd
import pytest

from conftest import project_path, read_csv_or_skip


EXPERIMENT_ID = "sf_2020-08-01_2020-10-15_wildfire_smoke"
PANEL_PATH = ("experiments", EXPERIMENT_ID, "data", "processed", "sf_2020_smoke_daily_panel.csv")
CLASSIFIED_PATH = ("experiments", EXPERIMENT_ID, "data", "processed", "sf_2020_smoke_calls_classified.csv")


def test_2020_smoke_daily_panel_required_columns():
    df = read_csv_or_skip(*PANEL_PATH)
    required = {
        "date",
        "total_calls",
        "structured_dv_calls",
        "notes_dv_calls",
        "combined_dv_calls",
        "non_missing_notes_count",
        "redacted_notes_count",
        "share_non_missing_notes",
        "share_redacted_notes",
        "aqi",
        "aqi_category",
        "defining_parameter",
        "pm25_aqi",
        "orange_sky_day",
        "smoke_moderate_plus_day",
        "smoke_unhealthy_day",
        "event_window",
        "relative_day",
        "day_of_week",
    }
    assert required.issubset(df.columns), f"Missing columns: {sorted(required - set(df.columns))}"


def test_2020_smoke_daily_panel_date_window_and_continuity():
    df = read_csv_or_skip(*PANEL_PATH)
    dates = pd.to_datetime(df["date"], errors="raise").sort_values()
    expected = pd.date_range("2020-08-01", "2020-10-15", freq="D")
    assert list(dates) == list(expected)
    assert not dates.duplicated().any()


def test_2020_smoke_event_definition_and_aqi_strength():
    df = read_csv_or_skip(*PANEL_PATH)
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    event_dates = pd.date_range("2020-09-10", "2020-09-14", freq="D")

    assert df.loc[df["date"].eq(pd.Timestamp("2020-09-09")), "orange_sky_day"].sum() == 1
    assert set(df.loc[df["event_window"].astype(bool), "date"]) == set(event_dates)
    assert (df.loc[df["event_window"].astype(bool), "aqi"] > 100).all()
    assert (df.loc[df["event_window"].astype(bool), "defining_parameter"] == "PM2.5").all()
    assert df["smoke_unhealthy_day"].sum() >= 5
    assert df["aqi"].max() >= 200


def test_2020_smoke_daily_counts_are_internally_consistent():
    df = read_csv_or_skip(*PANEL_PATH)
    assert (df["total_calls"] >= df["structured_dv_calls"]).all()
    assert (df["total_calls"] >= df["notes_dv_calls"]).all()
    assert (df["total_calls"] >= df["combined_dv_calls"]).all()
    assert (df["combined_dv_calls"] >= df["structured_dv_calls"]).all()
    assert (df["combined_dv_calls"] >= df["notes_dv_calls"]).all()
    assert df["total_calls"].sum() > 0
    assert df["combined_dv_calls"].sum() > 0


def test_2020_smoke_aqi_merge_rate_is_high():
    df = read_csv_or_skip(*PANEL_PATH)
    assert df["date"].nunique() == len(df)
    assert df["aqi"].notna().mean() >= 0.95


def test_2020_classified_output_has_flags_and_no_raw_notes():
    df = read_csv_or_skip(*CLASSIFIED_PATH)
    required_flags = {
        "dv_structured_flag",
        "dv_notes_flag",
        "dv_combined_flag",
        "dv_negation_flag",
        "dv_keyword_hit",
        "text_available_flag",
        "text_redacted_flag",
    }
    assert required_flags.issubset(df.columns), f"Missing flags: {sorted(required_flags - set(df.columns))}"
    forbidden = {"call_type_original_notes", "call_type_final_notes"}
    assert forbidden.isdisjoint(df.columns), f"Raw note columns must not be exposed: {forbidden & set(df.columns)}"


def test_2020_manifest_reports_required_diagnostics():
    manifest_path = project_path("experiments", EXPERIMENT_ID, "metadata", "run_manifest.json")
    if not manifest_path.exists():
        pytest.skip(f"Missing expected manifest: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    diagnostics = manifest.get("summary", manifest.get("diagnostics", {}))
    required = {
        "n_rows_sf_2020_window",
        "date_min_sf_2020_window",
        "date_max_sf_2020_window",
        "notes_nonmissing_rate",
        "notes_redacted_rate",
        "structured_dv_count",
        "notes_dv_count",
        "combined_dv_count",
        "notes_only_dv_count",
        "structured_only_dv_count",
        "n_days_daily_panel",
        "aqi_merge_rate",
        "max_aqi_window",
        "n_pm25_moderate_plus_days",
        "n_pm25_unhealthy_days",
        "mean_combined_dv_pre_event",
        "mean_combined_dv_event_window",
        "mean_combined_dv_post_event",
        "mean_total_calls_pre_event",
        "mean_total_calls_event_window",
        "mean_total_calls_post_event",
    }
    assert required.issubset(diagnostics), f"Missing diagnostics: {sorted(required - set(diagnostics))}"
    assert diagnostics["n_days_daily_panel"] == 76
    assert diagnostics["aqi_merge_rate"] >= 0.95
    assert diagnostics["max_aqi_window"] >= 200
    assert diagnostics["n_pm25_unhealthy_days"] >= 5
