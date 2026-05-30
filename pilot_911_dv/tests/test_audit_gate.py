from __future__ import annotations

from pathlib import Path
import json
import pandas as pd
import numpy as np
import pytest

from conftest import project_path, read_csv_or_skip
from pilot_911_dv.src.audit_data_integrity_gate import compute_stats, audit

EXPERIMENT_ID = "sf_2020-08-01_2020-10-15_smoke_data_integrity_gate"

def test_audit_gate_status_and_no_warnings():
    """
    Ensure the auditor gate status matches compute_stats and is 'pass_real_pattern' with no warnings.
    """
    report = audit()
    stats = compute_stats()
    assert report["final_gate_status"] == stats["final_gate_status"]
    assert report["final_gate_status"] == "pass_real_pattern", f"Status was {report['final_gate_status']}"
    assert len(report["warnings"]) == 0, f"Expected 0 warnings, found: {report['warnings']}"

def test_memo_headline_statistics_match_csv_computations():
    """
    Load the CSVs independently and verify that every metric computed
    matches what compute_stats() reports, which in turn is checked against
    the content of memo.md.
    """
    # Load config to get event dates
    config_path = project_path("experiments", EXPERIMENT_ID, "config.json")
    assert config_path.exists()
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    event_window_start = config["event_dates"]["event_window_start"]
    event_window_end = config["event_dates"]["event_window_end"]
    orange_sky_day = config["event_dates"]["orange_sky_day"]

    # Import datetime/timedelta locally
    from datetime import datetime, timedelta

    orange_sky_dt = datetime.strptime(orange_sky_day, "%Y-%m-%d")
    day_before_orange_sky_str = (orange_sky_dt - timedelta(days=1)).strftime("%Y-%m-%d")

    # Load panels using helper
    panel = read_csv_or_skip("experiments", EXPERIMENT_ID, "data", "processed", "daily_integrity_panel.csv")
    forensics = read_csv_or_skip("experiments", EXPERIMENT_ID, "data", "processed", "cad_daily_forensics.csv")
    neg_control = read_csv_or_skip("experiments", EXPERIMENT_ID, "data", "processed", "negative_control_daily_panel.csv")
    placebo = read_csv_or_skip("experiments", EXPERIMENT_ID, "data", "processed", "calendar_placebo_panel.csv")

    stats = compute_stats()

    # Section 1: Forensics
    assert stats["n_days"] == len(panel)
    assert np.isclose(stats["mean_duplicates"], forensics["duplicate_cad_numbers"].mean())
    assert np.isclose(stats["socrata_match_pct"], (forensics["total_cad_rows"] == forensics["online_socrata_count"]).mean() * 100)
    assert stats["max_timezone_shift"] == forensics["timezone_shift_diff_count"].max()
    assert stats["missing_received_count_word"] == ("Zero" if forensics["missing_received_datetime"].sum() == 0 else str(forensics["missing_received_datetime"].sum()))

    # Section 2: Outcomes
    panel_copy = panel.copy()
    panel_copy["date"] = pd.to_datetime(panel_copy["date"])
    pre_df = panel_copy[panel_copy["date"] < event_window_start]
    event_df = panel_copy[(panel_copy["date"] >= event_window_start) & (panel_copy["date"] <= event_window_end)]
    post_df = panel_copy[panel_copy["date"] > event_window_end]

    assert np.isclose(stats["pre_dv_mean"], pre_df["combined_dv_calls"].mean())
    assert np.isclose(stats["pre_tot_mean"], pre_df["total_calls"].mean())
    assert np.isclose(stats["event_dv_mean"], event_df["combined_dv_calls"].mean())
    assert np.isclose(stats["event_tot_mean"], event_df["total_calls"].mean())
    assert np.isclose(stats["post_dv_mean"], post_df["combined_dv_calls"].mean())
    assert np.isclose(stats["post_tot_mean"], post_df["total_calls"].mean())

    dv_pct = abs((event_df["combined_dv_calls"].mean() - pre_df["combined_dv_calls"].mean()) / pre_df["combined_dv_calls"].mean() * 100)
    tot_pct = abs((event_df["total_calls"].mean() - pre_df["total_calls"].mean()) / pre_df["total_calls"].mean() * 100)
    assert np.isclose(stats["dv_pct_change"], dv_pct)
    assert np.isclose(stats["tot_pct_change"], tot_pct)

    # Section 3: Weather
    assert np.isclose(stats["tmax_sept8"], panel_copy.loc[panel_copy["date"] == day_before_orange_sky_str, "sfo_tmax"].values[0])
    assert np.isclose(stats["tmax_sept9"], panel_copy.loc[panel_copy["date"] == orange_sky_day, "sfo_tmax"].values[0])
    assert np.isclose(stats["tmax_event_min"], event_df["sfo_tmax"].min())
    assert np.isclose(stats["tmax_event_max"], event_df["sfo_tmax"].max())
    assert np.isclose(stats["awnd_sept9"], panel_copy.loc[panel_copy["date"] == orange_sky_day, "sfo_awnd"].values[0])
    assert stats["peak_aqi"] == int(event_df["pm25_aqi"].max())
    haze_days = panel_copy.loc[panel_copy["date"].between(orange_sky_day, event_window_end), "sfo_haze"].sum()
    haze_expected = (datetime.strptime(event_window_end, "%Y-%m-%d") - datetime.strptime(orange_sky_day, "%Y-%m-%d")).days + 1
    expected_haze_display = "all" if haze_days == haze_expected else f"{haze_days} out of {haze_expected}"
    assert stats["haze_all_present"] == expected_haze_display

    # Define get_labor_day function
    def get_labor_day(year: int) -> datetime:
        dt = datetime(year, 9, 1)
        days_to_monday = (0 - dt.weekday() + 7) % 7
        return dt + timedelta(days=days_to_monday)

    labor_day_2020 = get_labor_day(2020)
    rel_start = (datetime.strptime(event_window_start, "%Y-%m-%d") - labor_day_2020).days
    rel_end = (datetime.strptime(event_window_end, "%Y-%m-%d") - labor_day_2020).days

    # Section 4: Placebos
    placebo_years = sorted([int(y) for y in placebo["year"].unique() if y != 2020])
    placebo_changes = []
    for y in placebo_years:
        y_df = placebo[placebo["year"] == y]
        pre_placebo = y_df[y_df["relative_day_labor_day"] < rel_start]["combined_dv_calls"].mean()
        event_placebo = y_df[(y_df["relative_day_labor_day"] >= rel_start) & (y_df["relative_day_labor_day"] <= rel_end)]["combined_dv_calls"].mean()
        placebo_changes.append((event_placebo - pre_placebo) / pre_placebo)
    avg_p_change = (sum(placebo_changes) / len(placebo_changes)) * 100
    max_p_drop = abs(min(placebo_changes) * 100)
    assert np.isclose(stats["avg_placebo_change"], avg_p_change)
    assert np.isclose(stats["max_placebo_drop"], max_p_drop)

    # Section 5: Negative Controls
    neg_control_copy = neg_control.copy()
    neg_control_copy["date"] = pd.to_datetime(neg_control_copy["date"])
    neg_pre = neg_control_copy[neg_control_copy["date"] < event_window_start]
    neg_event = neg_control_copy[(neg_control_copy["date"] >= event_window_start) & (neg_control_copy["date"] <= event_window_end)]

    assert np.isclose(stats["noise_pre_mean"], neg_pre["noise_calls"].mean())
    assert np.isclose(stats["noise_event_mean"], neg_event["noise_calls"].mean())
    traffic_pre = neg_pre["traffic_calls"].mean()
    traffic_evt = neg_event["traffic_calls"].mean()
    assert np.isclose(stats["traffic_pct_change"], (traffic_evt - traffic_pre) / traffic_pre * 100)

    neg_cols = ["traffic_calls", "theft_calls", "alarm_calls", "noise_calls", "suspicious_calls", "welfare_calls"]
    max_neg_drop = 0.0
    max_neg_drop_col = ""
    for col in neg_cols:
        c_pre = neg_pre[col].mean()
        c_evt = neg_event[col].mean()
        if c_pre > 0:
            c_chg = (c_evt - c_pre) / c_pre
            if c_chg < 0:
                pct_drop = -c_chg * 100
                if pct_drop > max_neg_drop:
                    max_neg_drop = pct_drop
                    max_neg_drop_col = col.replace("_calls", "")
    assert np.isclose(stats["max_neg_control_drop"], max_neg_drop)
    assert stats["max_neg_control_drop_col"] == max_neg_drop_col

    # Read and verify memo.md text matches computed stats exactly
    memo_path = project_path("experiments", EXPERIMENT_ID, "memo.md")
    assert memo_path.exists()
    memo_text = memo_path.read_text(encoding="utf-8")
    norm_text = " ".join(memo_text.split())

    # Format expected strings using the variables computed directly from the CSV panels and verified in stats
    avg_p_change_str = f"+{stats['avg_placebo_change']:.1f}" if stats['avg_placebo_change'] >= 0 else f"{stats['avg_placebo_change']:.1f}"
    traffic_pct_change_str = f"+{stats['traffic_pct_change']:.1f}" if stats['traffic_pct_change'] >= 0 else f"{stats['traffic_pct_change']:.1f}"

    expected_strings = [
        f"mean: ${stats['mean_duplicates']:.4f}$",
        f"average combined DV calls stood at ${stats['pre_dv_mean']:.2f}$",
        f"total daily calls averaged ${stats['pre_tot_mean']:.2f}$",
        f"dropped to a daily average of ${stats['event_dv_mean']:.2f}$ (a ${stats['dv_pct_change']:.1f}\\%$ descriptive decrease)",
        f"fell to ${stats['event_tot_mean']:.2f}$ (a ${stats['tot_pct_change']:.1f}\\%$ descriptive decrease)",
        f"peak AQI PM2.5 of ${stats['peak_aqi']}$",
        f"fell sharply from ${stats['tmax_sept8']:.1f}^\\circ\\text{{C}}$",
        f"to ${stats['tmax_sept9']:.1f}^\\circ\\text{{C}}$",
        f"remaining cool (${stats['tmax_event_min']:.1f}^\\circ\\text{{C}}$ – ${stats['tmax_event_max']:.1f}^\\circ\\text{{C}}$)",
        f"low of ${stats['awnd_sept9']:.1f}\\text{{ m/s}}$",
        f"was ${avg_p_change_str}\\%$",
        f"greater than ${stats['max_placebo_drop']:.1f}\\%$",
        f"noise calls was ${stats['noise_pre_mean']:.2f}$ (pre-event) and ${stats['noise_event_mean']:.2f}$ (event)",
        f"maximum drop was ${stats['max_neg_control_drop']:.1f}\\%$ for {stats['max_neg_control_drop_col']} calls",
        f"notes availability was high (${stats['notes_availability_pct']:.1f}\\%$)",
        # Final gate status must appear in all four mandatory memo locations
        f"**Final Gate Status:** `{stats['final_gate_status']}`",
        f"assign the final status of **`{stats['final_gate_status']}`**.",
        f"While the data-integrity gate status is **`{stats['final_gate_status']}`**, readers must interpret",
        f"status is **`{stats['final_gate_status']}`**.",
    ]

    for expected in expected_strings:
        norm_expected = " ".join(expected.split())
        assert norm_expected in norm_text, f"Expected claim '{norm_expected}' not found in memo.md text."
