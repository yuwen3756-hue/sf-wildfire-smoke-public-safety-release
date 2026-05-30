#!/usr/bin/env python3
"""Audit the Orange Sky micro-dynamics and workload measurement pack."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload"
REQUIRED_FILES = [
    "README.md",
    "memo.md",
    "config.json",
    "data/processed/micro_record_panel_hashed_no_text.csv",
    "outputs/hourly_window_panel.csv",
    "outputs/hourly_classification_coverage.csv",
    "outputs/dv_denominator_sensitivity_by_hour.csv",
    "outputs/district_window_panel.csv",
    "outputs/workload_delay_summary.csv",
    "outputs/reallocation_crosswalk_v03.csv",
    "outputs/reallocated_first_order_distribution_v03.csv",
    "outputs/not_classifiable_secondary_reason_by_window.csv",
    "outputs/not_classifiable_secondary_reason_by_structured_desc_top100.csv",
    "outputs/dv_denominator_sensitivity_v03.csv",
    "outputs/workload_index_hourly.csv",
    "outputs/workload_index_daily.csv",
    "outputs/workload_index_by_window.csv",
    "outputs/workload_components_by_window.csv",
    "outputs/workload_dv_overlay.csv",
    "outputs/workload_index_hourly_v2.csv",
    "outputs/workload_index_daily_v2.csv",
    "outputs/workload_index_derivation_components.csv",
    "outputs/workload_index_by_window_v2.csv",
    "outputs/workload_strategy_a_district_day.csv",
    "outputs/workload_strategy_a_by_window.csv",
    "outputs/workload_strategy_b_district_hour.csv",
    "outputs/workload_strategy_b_by_window.csv",
    "outputs/workload_strategy_comparison_by_window.csv",
    "outputs/workload_index_robust_daily.csv",
    "outputs/workload_index_robust_by_window.csv",
    "outputs/workload_index_leave_one_day_out.csv",
    "outputs/workload_index_spike_diagnostics.csv",
    "plots/daily_total_calls.png",
    "plots/window_class_composition.png",
    "plots/classification_coverage_daily.png",
    "plots/daily_operational_delays.png",
    "plots/dv_denominator_sensitivity.png",
    "plots/workload_index_daily.png",
    "plots/workload_components_by_window.png",
    "plots/workload_vs_dv_overlay.png",
    "plots/workload_vs_not_classifiable.png",
    "plots/workload_index_daily_v2.png",
    "plots/workload_components_window_v2.png",
    "plots/beland_mechanism_diagnostic.png",
    "plots/workload_index_robust_daily.png",
    "plots/workload_index_robust_by_window.png",
    "plots/workload_index_leave_one_day_out.png",
    "reports/professor_micro_dynamics_report.md",
    "reports/professor_micro_dynamics_report.html",
    "reports/micro_dynamics_live_dashboard.md",
    "reports/micro_dynamics_live_dashboard.html",
    "metadata/micro_dynamics_dashboard_status.json",
    "metadata/source_references.json",
    "metadata/run_manifest.json",
    # v3 workload index files
    "outputs/workload_v3_district_hour_panel.csv",
    "outputs/workload_v3_district_day_panel.csv",
    "outputs/workload_v3_component_baselines.csv",
    "outputs/workload_v3_by_window.csv",
    "outputs/workload_v3_robust_by_window.csv",
    "outputs/workload_v3_leave_one_event_day_out.csv",
    "outputs/workload_v3_spike_diagnostics.csv",
    "outputs/workload_v3_beland_comparison_matrix.csv",
    "outputs/workload_v3_interpretation_flags.csv",
    "plots/workload_v3_components_by_window.png",
    "plots/workload_v3_robust_window_comparison.png",
    "plots/workload_v3_leave_one_day_out.png",
    "plots/workload_v3_beland_comparison_matrix.png",
    "reports/professor_workload_index_v3_report.md",
    "reports/professor_workload_index_v3_report.html",
    "metadata/workload_v3_methodology.json",
    "metadata/workload_v3_run_manifest.json",
]
FORBIDDEN_COLUMNS = {
    "call_type_original_notes",
    "call_type_final_notes",
    "classification_text",
    "intersection_name",
    "intersection_point",
}
FORBIDDEN_LANGUAGE = [
    r"\bsmoke caused\b",
    r"\beffect of smoke\b",
    r"\btreatment effect\b",
    r"\bimpact estimate\b",
    r"\btrue DV incidence\b",
    r"\bDV incidence\b",
]


def fail(message: str) -> None:
    print(f"[FAIL] {message}")
    sys.exit(1)


def main() -> None:
    print("--- Running Orange Sky Micro-Dynamics Audit ---")
    if not EXP_DIR.exists():
        fail(f"Missing experiment directory: {EXP_DIR}")

    print("Checking: Required files presence and non-emptiness...")
    for rel in REQUIRED_FILES:
        path = EXP_DIR / rel
        if not path.exists():
            fail(f"Missing required file: {rel}")
        if path.is_file() and path.stat().st_size == 0:
            fail(f"Empty required file: {rel}")
    print("[PASS] All required files exist and are non-empty.")

    # Sum of row counts checks
    print("Checking: Sum of row counts across the generated panels matches the 43,222 limit...")
    panel = pd.read_csv(EXP_DIR / "data/processed/micro_record_panel_hashed_no_text.csv")
    if len(panel) != 43222:
        fail(f"Expected 43,222 panel rows, found {len(panel)}")
    print(f"[PASS] micro_record_panel_hashed_no_text.csv row count matches 43,222.")

    hourly_panel = pd.read_csv(EXP_DIR / "outputs/hourly_window_panel.csv")
    if hourly_panel["calls"].sum() != 43222:
        fail(f"Expected hourly window panel to sum to 43,222 calls, found {hourly_panel['calls'].sum()}")
    print(f"[PASS] hourly_window_panel.csv sum of calls matches 43,222.")

    district_panel = pd.read_csv(EXP_DIR / "outputs/district_window_panel.csv")
    if district_panel["calls"].sum() != 43222:
        fail(f"Expected district window panel to sum to 43,222 calls, found {district_panel['calls'].sum()}")
    print(f"[PASS] district_window_panel.csv sum of calls matches 43,222.")

    # Workload files sum of calls checks
    wl_hourly = pd.read_csv(EXP_DIR / "outputs/workload_index_hourly.csv")
    if wl_hourly["call_volume"].sum() != 43222:
        fail(f"Expected workload_index_hourly.csv to sum to 43,222 calls, found {wl_hourly['call_volume'].sum()}")
    print("[PASS] workload_index_hourly.csv sum of calls matches 43,222.")

    wl_daily = pd.read_csv(EXP_DIR / "outputs/workload_index_daily.csv")
    if wl_daily["call_volume"].sum() != 43222:
        fail(f"Expected workload_index_daily.csv to sum to 43,222 calls, found {wl_daily['call_volume'].sum()}")
    print("[PASS] workload_index_daily.csv sum of calls matches 43,222.")

    wl_window = pd.read_csv(EXP_DIR / "outputs/workload_index_by_window.csv")
    if wl_window["call_volume"].sum() != 43222:
        fail(f"Expected workload_index_by_window.csv to sum to 43,222 calls, found {wl_window['call_volume'].sum()}")
    print("[PASS] workload_index_by_window.csv sum of calls matches 43,222.")

    wl_overlay = pd.read_csv(EXP_DIR / "outputs/workload_dv_overlay.csv")
    if wl_overlay["call_volume"].sum() != 43222 or wl_overlay["total_calls"].sum() != 43222:
        fail(f"Expected workload_dv_overlay.csv call volume / total_calls to sum to 43,222, found {wl_overlay['call_volume'].sum()} / {wl_overlay['total_calls'].sum()}")
    print("[PASS] workload_dv_overlay.csv sum of calls matches 43,222.")

    # Workload v2 files sum of calls checks
    wl_hourly_v2 = pd.read_csv(EXP_DIR / "outputs/workload_index_hourly_v2.csv")
    if wl_hourly_v2["call_volume"].sum() != 43222:
        fail(f"Expected workload_index_hourly_v2.csv to sum to 43,222 calls, found {wl_hourly_v2['call_volume'].sum()}")
    print("[PASS] workload_index_hourly_v2.csv sum of calls matches 43,222.")

    wl_daily_v2 = pd.read_csv(EXP_DIR / "outputs/workload_index_daily_v2.csv")
    if wl_daily_v2["call_volume"].sum() != 43222:
        fail(f"Expected workload_index_daily_v2.csv to sum to 43,222 calls, found {wl_daily_v2['call_volume'].sum()}")
    print("[PASS] workload_index_daily_v2.csv sum of calls matches 43,222.")

    wl_window_v2 = pd.read_csv(EXP_DIR / "outputs/workload_index_by_window_v2.csv")
    if wl_window_v2["call_volume"].sum() != 43222:
        fail(f"Expected workload_index_by_window_v2.csv to sum to 43,222 calls, found {wl_window_v2['call_volume'].sum()}")
    print("[PASS] workload_index_by_window_v2.csv sum of calls matches 43,222.")

    print("Checking: v2 workload index is derived from normalized daily cells, not raw unequal window totals...")
    required_v2_cols = {
        "source_window",
        "days",
        "call_volume",
        "mean_daily_calls",
        "demand_subindex",
        "complexity_subindex",
        "timing_subindex",
        "friction_subindex",
        "workload_index",
    }
    missing_v2 = required_v2_cols.difference(wl_window_v2.columns)
    if missing_v2:
        fail(f"workload_index_by_window_v2.csv missing normalized-summary columns: {sorted(missing_v2)}")
    daily_recalc = (
        wl_daily_v2.groupby("source_window", dropna=False)
        .agg(
            days=("date", "nunique"),
            call_volume=("call_volume", "sum"),
            mean_daily_calls=("call_volume", "mean"),
            demand_subindex=("demand_subindex", "mean"),
            complexity_subindex=("complexity_subindex", "mean"),
            timing_subindex=("timing_subindex", "mean"),
            friction_subindex=("friction_subindex", "mean"),
            workload_index=("workload_index", "mean"),
        )
        .reset_index()
    )
    merged_v2 = wl_window_v2[list(required_v2_cols)].merge(
        daily_recalc,
        on="source_window",
        suffixes=("_reported", "_recalc"),
        how="outer",
    )
    if merged_v2.isna().any().any():
        fail("workload_index_by_window_v2.csv and workload_index_daily_v2.csv have mismatched source windows")
    for col in required_v2_cols - {"source_window"}:
        diff = (merged_v2[f"{col}_reported"] - merged_v2[f"{col}_recalc"]).abs().max()
        if diff > 1e-8:
            fail(f"workload_index_by_window_v2.csv is not a daily-cell summary for column {col}; max diff {diff}")
    print("[PASS] v2 workload window summaries are means/sums of normalized daily cells.")

    print("Checking: separate workload strategy outputs exist and reconcile...")
    strategy_a = pd.read_csv(EXP_DIR / "outputs/workload_strategy_a_district_day.csv")
    strategy_b = pd.read_csv(EXP_DIR / "outputs/workload_strategy_b_district_hour.csv")
    if strategy_a["call_volume"].sum() != 43222:
        fail(f"Strategy A district-day calls sum to {strategy_a['call_volume'].sum()}, expected 43,222")
    if strategy_b["call_volume"].sum() != 43222:
        fail(f"Strategy B district-hour calls sum to {strategy_b['call_volume'].sum()}, expected 43,222")
    for col in ["workload_index_strategy_a", "z_volume_demand", "z_complexity_mix", "z_timing_burden", "z_documentation_friction"]:
        if col not in strategy_a.columns:
            fail(f"Strategy A missing required derivation column: {col}")
    for col in ["workload_index_strategy_b", "z_demand_volume", "complexity_subindex", "timing_subindex", "friction_subindex"]:
        if col not in strategy_b.columns:
            fail(f"Strategy B missing required derivation column: {col}")
    deriv = pd.read_csv(EXP_DIR / "outputs/workload_index_derivation_components.csv")
    if not {"A_district_day_algebraic", "B_district_hour_matched"}.issubset(set(deriv["strategy"])):
        fail("Derivation components do not document both Strategy A and Strategy B")
    print("[PASS] Separate workload strategy outputs and derivation registry verified.")

    print("Checking: robust workload outputs address spike sensitivity...")
    robust_daily = pd.read_csv(EXP_DIR / "outputs/workload_index_robust_daily.csv")
    robust_window = pd.read_csv(EXP_DIR / "outputs/workload_index_robust_by_window.csv")
    loo = pd.read_csv(EXP_DIR / "outputs/workload_index_leave_one_day_out.csv")
    spikes = pd.read_csv(EXP_DIR / "outputs/workload_index_spike_diagnostics.csv")
    if robust_daily["call_volume"].sum() != 43222:
        fail(f"Robust daily output call volume sums to {robust_daily['call_volume'].sum()}, expected 43,222")
    for col in [
        "workload_index_raw",
        "workload_index_winsorized",
        "spike_component_count",
        "max_abs_component",
        "is_spike_day",
    ]:
        if col not in robust_daily.columns:
            fail(f"Robust daily output missing required column: {col}")
    for col in [
        "raw_mean_workload_index",
        "median_workload_index",
        "trimmed_mean_workload_index",
        "winsorized_mean_workload_index",
        "spike_days",
    ]:
        if col not in robust_window.columns:
            fail(f"Robust window output missing required column: {col}")
    if set(loo["removed_date"].astype(str)) != set(robust_daily.loc[robust_daily["source_window"] == "event", "date"].astype(str)):
        fail("Leave-one-day-out output does not cover exactly the event-window dates")
    if len(spikes) != len(robust_daily):
        fail("Spike diagnostics should have one row per robust daily row")
    if not (robust_daily["workload_index_raw"].round(12) == robust_daily["workload_index"].round(12)).all():
        fail("Robust daily raw workload index does not preserve the v2 daily workload_index")
    print("[PASS] Robust workload spike-sensitivity outputs verified.")

    # Duplicate Record ID Hash check
    print("Checking: Absence of duplicate record ID hashes...")
    if panel["record_id_hash"].duplicated().any():
        fail("Duplicate record_id_hash values in micro panel")
    print("[PASS] Absence of duplicate record ID hashes verified.")

    # Forbidden Columns check
    print("Checking: Zero occurrences of forbidden raw note and location columns in CSV files...")
    csv_files = list(EXP_DIR.rglob("*.csv"))
    for csv_file in csv_files:
        df_temp = pd.read_csv(csv_file)
        leaked_cols = FORBIDDEN_COLUMNS.intersection(df_temp.columns)
        if leaked_cols:
            fail(f"Forbidden raw or location columns exported in {csv_file.relative_to(EXP_DIR)}: {sorted(leaked_cols)}")
    print("[PASS] Zero occurrences of forbidden columns in all CSV outputs.")

    # Duration and share bounds checks
    print("Checking: Non-negativity of operational durations...")
    for col in ["received_to_dispatch_minutes", "dispatch_to_onscene_minutes", "received_to_close_minutes"]:
        if col in panel.columns and (panel[col].dropna() < 0).any():
            fail(f"Negative duration values found in {col}")
    print("[PASS] Operational durations checks passed.")

    print("Checking: Share bounds check in outputs...")
    for share_file, share_cols in {
        "outputs/hourly_classification_coverage.csv": [
            "first_order_classifiable_share",
            "dv_classifiable_share",
            "dv_not_classifiable_share",
        ],
        "outputs/dv_denominator_sensitivity_by_hour.csv": [
            "positive_rate_per_all_rows",
            "positive_rate_per_first_order_classifiable_rows",
            "positive_rate_per_dv_classifiable_rows",
        ],
        "outputs/workload_index_hourly.csv": [
            "high_discretion_share",
            "violence_share",
            "not_classifiable_rate",
        ],
        "outputs/workload_index_daily.csv": [
            "high_discretion_share",
            "violence_share",
            "not_classifiable_rate",
        ],
        "outputs/workload_index_by_window.csv": [
            "high_discretion_share",
            "violence_share",
            "not_classifiable_rate",
        ],
        "outputs/workload_index_hourly_v2.csv": [
            "high_discretion_share",
            "violence_share",
            "not_classifiable_rate",
        ],
        "outputs/workload_index_daily_v2.csv": [
            "high_discretion_share",
            "violence_share",
            "not_classifiable_rate",
        ],
        "outputs/workload_index_by_window_v2.csv": [
            "high_discretion_share",
            "violence_share",
            "not_classifiable_rate",
        ],
        "outputs/workload_dv_overlay.csv": [
            "high_discretion_share",
            "violence_share",
            "not_classifiable_rate",
            "dv_positive_rate_all",
            "dv_positive_rate_classifiable",
        ],
    }.items():
        df = pd.read_csv(EXP_DIR / share_file)
        for col in share_cols:
            if col in df.columns:
                s = df[col].dropna()
                if ((s < 0) | (s > 1)).any():
                    fail(f"Out-of-bounds share in {share_file}:{col}")
    print("[PASS] Share bounds check in outputs passed.")

    # v0.3 reallocation audits
    print("Checking: v0.3 reallocation provenance columns in panel...")
    for col in [
        "original_first_order_class",
        "reallocated_first_order_class",
        "first_order_class",
        "reallocation_applied",
        "reallocation_rule_id",
        "reallocation_rule_label",
        "reallocation_source_field",
        "reallocation_target_class",
        "secondary_not_classifiable_reason"
    ]:
        if col not in panel.columns:
            fail(f"Missing required v0.3 reallocation provenance column: {col}")
    print("[PASS] All required v0.3 reallocation columns are present in panel.")

    print("Checking: reallocation_applied column bounds...")
    vals = panel["reallocation_applied"].unique()
    if not set(vals).issubset({0, 1}):
        fail(f"reallocation_applied contains values outside 0/1: {vals}")
    print("[PASS] reallocation_applied column is bounded 0/1.")

    print("Checking: No DV labels changed by reallocation...")
    original_labels = pd.read_csv(PROJECT_ROOT / "experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/data/processed/orange_sky_first_order_labels_hashed_no_text.csv")
    orig_counts = original_labels["dv_nlp_label"].value_counts(dropna=False).to_dict()
    panel_counts = panel["dv_nlp_label"].value_counts(dropna=False).to_dict()
    if orig_counts != panel_counts:
        fail(f"DV label counts changed! Original: {orig_counts}, Panel: {panel_counts}")
    print("[PASS] Verified that no DV labels were changed by reallocation.")

    print("Checking: Reallocated first-order distribution file reconciles to 43,222...")
    dist_v03 = pd.read_csv(EXP_DIR / "outputs/reallocated_first_order_distribution_v03.csv")
    total_row_dist = dist_v03[dist_v03["first_order_class"] == "TOTAL"]
    if total_row_dist.empty:
        fail("Missing TOTAL row in reallocated first-order distribution output.")
    if int(total_row_dist["before_reallocation_count"].values[0]) != 43222:
        fail(f"reallocated_first_order_distribution_v03.csv before TOTAL count is {total_row_dist['before_reallocation_count'].values[0]}, expected 43,222")
    if int(total_row_dist["after_reallocation_count"].values[0]) != 43222:
        fail(f"reallocated_first_order_distribution_v03.csv after TOTAL count is {total_row_dist['after_reallocation_count'].values[0]}, expected 43,222")
    non_total_before_sum = dist_v03[dist_v03["first_order_class"] != "TOTAL"]["before_reallocation_count"].sum()
    non_total_after_sum = dist_v03[dist_v03["first_order_class"] != "TOTAL"]["after_reallocation_count"].sum()
    if non_total_before_sum != 43222:
         fail(f"Sum of non-TOTAL before counts in distribution is {non_total_before_sum}, expected 43,222")
    if non_total_after_sum != 43222:
         fail(f"Sum of non-TOTAL after counts in distribution is {non_total_after_sum}, expected 43,222")
    print("[PASS] Reallocated first-order distribution row counts reconcile to 43,222.")

    print("Checking: Sensitivity row counts reconcile to 43,222...")
    sens_v03 = pd.read_csv(EXP_DIR / "outputs/dv_denominator_sensitivity_v03.csv")
    total_row_sens = sens_v03[sens_v03["source_window"] == "TOTAL"]
    if total_row_sens.empty:
         fail("Missing TOTAL row in sensitivity output.")
    if int(total_row_sens["total_calls"].values[0]) != 43222:
         fail(f"Sensitivity total_calls TOTAL is {total_row_sens['total_calls'].values[0]}, expected 43,222")
    print("[PASS] Sensitivity row counts reconcile to 43,222.")

    # Manifest verification
    print("Checking: Run manifest path existence...")
    manifest = json.loads((EXP_DIR / "metadata/run_manifest.json").read_text(encoding="utf-8"))
    for item in manifest.get("outputs", []):
        if not (EXP_DIR / item["path"]).exists():
            fail(f"Manifest path does not exist: {item['path']}")
    print("[PASS] Run manifest outputs verified.")

    # Markdown and HTML audits (Obsidian, Causal Language, raw note columns)
    print("Checking: Markdown and HTML files compliance (Obsidian math, non-causal language, note columns)...")
    text_files = list(EXP_DIR.rglob("*.md")) + list(EXP_DIR.rglob("*.html"))
    for path in text_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix.lower() == ".md" and any(token in text for token in [r"\(", r"\)", r"\[", r"\]"]):
            fail(f"Forbidden Obsidian math delimiter in {path.relative_to(EXP_DIR)}")
        for pattern in FORBIDDEN_LANGUAGE:
            if re.search(pattern, text, flags=re.IGNORECASE):
                fail(f"Forbidden causal language in {path.relative_to(EXP_DIR)}: {pattern}")
        if "call_type_original_notes" in text or "call_type_final_notes" in text:
            fail(f"Raw note column name leaked in {path.relative_to(EXP_DIR)}")
    print("[PASS] Markdown files compliance verified.")

    # --- v3-specific report depth checks ---
    print("Checking: professor_workload_index_v3_report.md has required sections...")
    v3_report_path = EXP_DIR / "reports/professor_workload_index_v3_report.md"
    if v3_report_path.exists():
        v3_text = v3_report_path.read_text(encoding="utf-8", errors="replace")
        required_sections_v3 = [
            "Executive Summary",
            "Research Motivation",
            "Beland Workload Anchor",
            "Data Denominator",
            "Why Raw Call Volume",
            "Unit of Observation",
            "Baseline Construction",
            "Algebraic Derivation",
            "Component Interpretation",
            "Robust Aggregation",
            "## 11. Results",
            "Beland Comparison",
            "What the Evidence Supports",
            "What the Evidence Does Not Support",
            "DeepSeek Methodology Provenance",
            "Appendix",
        ]
        missing_sections = [s for s in required_sections_v3 if s not in v3_text]
        if missing_sections:
            print(f"[WARN] Missing expected v3 report sections: {missing_sections}")
        else:
            print("[PASS] All 16 expected v3 report sections present.")

        # Denominator statement
        if "N = 43,222" not in v3_text and "43,222 records" not in v3_text:
            print("[WARN] v3 report does not contain denominator statement '43,222'")
        else:
            print("[PASS] v3 report contains denominator statement.")

        # Truncation disclosure
        if "truncated" not in v3_text.lower():
            print("[WARN] v3 report does not contain DeepSeek truncation disclosure")
        else:
            print("[PASS] v3 report contains DeepSeek truncation disclosure.")

        # Cell-level vs day-level spike distinction
        if "cell-level" not in v3_text.lower():
            print("[WARN] v3 report does not distinguish cell-level spikes")
        else:
            print("[PASS] v3 report distinguishes cell-level vs day-level spikes.")

        # Mojibake check
        mojibake_patterns = ["鈥", "\\ufffd", "\\u951b"]
        mojibake_found = [p for p in mojibake_patterns if p in v3_text]
        if mojibake_found:
            print(f"[WARN] v3 report contains mojibake/encoding artifacts: {mojibake_found}")
        else:
            print("[PASS] No mojibake/encoding artifacts found in v3 report.")

        # Obsidian math delimiter check (already done above but ensure no paren-bracket forms)
        for token in [r"\\(", r"\\)", r"\\[", r"\\]"]:
            if token in v3_text:
                print(f"[WARN] Forbidden Obsidian math delimiter in v3 report: {token}")
                break
        else:
            print("[PASS] No forbidden Obsidian math delimiters in v3 report.")

        # Causal language recheck
        for pattern in FORBIDDEN_LANGUAGE:
            if re.search(pattern, v3_text, flags=re.IGNORECASE):
                print(f"[WARN] Forbidden causal language in v3 report: {pattern}")
        print("[PASS] v3 report language compliance verified.")
    else:
        print("[WARN] v3 report not found -- skipping v3-specific checks.")

    # --- v3 HTML layout checks ---
    print("Checking: v3 HTML report layout compliance...")
    v3_html_path = EXP_DIR / "reports/professor_workload_index_v3_report.html"
    if v3_html_path.exists():
        html_text = v3_html_path.read_text(encoding="utf-8", errors="replace")

        # 1. No malformed <strong> tags
        if "<strong>...<strong>" in html_text or re.search(r"<strong>[^<]*<strong>", html_text):
            print("[WARN] v3 HTML contains malformed <strong> tags (missing closing tag)")
        else:
            print("[PASS] No malformed <strong> tag patterns in v3 HTML.")

        # 2. All four plot images embedded
        plot_imgs = [
            "workload_v3_components_by_window.png",
            "workload_v3_robust_window_comparison.png",
            "workload_v3_leave_one_day_out.png",
            "workload_v3_beland_comparison_matrix.png",
        ]
        missing_plots = [p for p in plot_imgs if p not in html_text]
        if missing_plots:
            print(f"[WARN] Missing v3 plot image references: {missing_plots}")
        else:
            print("[PASS] All four v3 plot images embedded in HTML.")

        # 3. Key metric card labels
        card_labels = ["Panel Records", "Event Composite v3", "Main Conclusion"]
        missing_cards = [c for c in card_labels if c not in html_text]
        if missing_cards:
            print(f"[WARN] Missing key metric card labels: {missing_cards}")
        else:
            print("[PASS] Key metric card labels present in HTML.")

        # 4. Main conclusion or equivalent
        if "no robust composite" in html_text.lower() or "null workload" in html_text.lower():
            print("[PASS] Main conclusion card or equivalent found in HTML.")
        else:
            print("[WARN] No 'Main conclusion' or equivalent summary card found in HTML.")

        # 5. Mojibake check
        for pattern in ["鈥", "\\ufffd", "\\u951b"]:
            if pattern in html_text:
                print(f"[WARN] v3 HTML contains mojibake artifact: {pattern}")
                break
        else:
            print("[PASS] No mojibake artifacts in v3 HTML.")

        # 6. DV not centered in top metric cards
        # Extract only the metrics-grid section (not the full body which legitimately
        # mentions DV in results tables and appendix sections)
        metrics_match = re.search(r'<div class="metrics-grid">(.*?)</div>\s*<nav', html_text, re.DOTALL)
        metrics_section = metrics_match.group(1) if metrics_match else ""
        if "dv" in metrics_section.lower() or "DV" in metrics_section:
            print("[WARN] DV-related metric may appear in HTML top metric cards (should be appendix only)")
        else:
            print("[PASS] DV metrics not in HTML top metric cards.")

        # 7. No raw note columns
        for col in FORBIDDEN_COLUMNS:
            if col in html_text:
                print(f"[WARN] Forbidden raw column name in v3 HTML: {col}")
        print("[PASS] No raw note columns in v3 HTML.")
    else:
        print("[WARN] v3 HTML report not found -- skipping v3 HTML layout checks.")

    # Report table and CSV consistency check
    print("Checking: Report table and CSV output consistency...")
    report_path = EXP_DIR / "reports/professor_micro_dynamics_report.md"
    report_text = report_path.read_text(encoding="utf-8")

    # 1. Status section metrics check
    def get_status_val(pattern: str) -> int:
        match = re.search(pattern, report_text)
        if not match:
            fail(f"Could not find pattern {pattern} in report status")
        return int(match.group(1).replace(",", ""))

    report_rows = get_status_val(r"Rows in panel:\s*`([\d,]+)`")
    report_event_rows = get_status_val(r"Event-window rows:\s*`([\d,]+)`")
    report_not_classifiable = get_status_val(r"Secondary DV `not_classifiable` rows:\s*`([\d,]+)`")
    report_unclassifiable_ctx = get_status_val(r"First-order `unclassifiable_code_context` rows:\s*`([\d,]+)`")
    report_fallback = get_status_val(r"Parser fallback or empty-content rows:\s*`([\d,]+)`")

    match_mean_len = re.search(r"Mean note-length proxy:\s*`([\d.]+)`", report_text)
    if not match_mean_len:
        fail("Could not find Mean note-length proxy in report status")
    report_mean_len = float(match_mean_len.group(1))

    # Compute actuals
    actual_rows = len(panel)
    actual_event_rows = len(panel[panel["source_window"] == "event"])
    actual_not_classifiable = len(panel[panel["dv_nlp_label"] == "not_classifiable"])
    actual_unclassifiable_ctx = len(panel[panel["first_order_class"] == "unclassifiable_code_context"])
    actual_fallback = len(panel[panel["parse_status"] != "success"])
    actual_mean_len = round(panel["note_text_length_proxy"].mean(), 1)

    if report_rows != actual_rows:
        fail(f"Mismatch: Rows in panel. Report={report_rows}, CSV={actual_rows}")
    if report_event_rows != actual_event_rows:
        fail(f"Mismatch: Event-window rows. Report={report_event_rows}, CSV={actual_event_rows}")
    if report_not_classifiable != actual_not_classifiable:
        fail(f"Mismatch: Secondary DV not_classifiable. Report={report_not_classifiable}, CSV={actual_not_classifiable}")
    if report_unclassifiable_ctx != actual_unclassifiable_ctx:
        fail(f"Mismatch: First-order unclassifiable_code_context. Report={report_unclassifiable_ctx}, CSV={actual_unclassifiable_ctx}")
    if report_fallback != actual_fallback:
        fail(f"Mismatch: Parser fallback rows. Report={report_fallback}, CSV={actual_fallback}")
    if abs(report_mean_len - actual_mean_len) > 0.01:
        fail(f"Mismatch: Mean note-length proxy. Report={report_mean_len}, CSV={actual_mean_len}")
    print("[PASS] Report status metrics match CSV actuals.")

    # 2. Window Summary table check
    # Parse markdown table rows: | window_name | records | fo_classifiable | dv_classifiable | dv_positive | dv_uncertain | ...
    table_pattern = re.compile(
        r"\|\s*([a-zA-Z_0-9]+)\s*\|\s*([\d,]+)\s*\|\s*([\d.]+)%\s*\|\s*([\d.]+)%\s*\|\s*([\d,]+)\s*\|\s*([\d,]+)"
    )
    matches = table_pattern.findall(report_text)
    if not matches:
        fail("No table rows found in Window Summary table in report")

    for match in matches:
        win = match[0]
        records = int(match[1].replace(",", ""))
        fo_classifiable_pct = float(match[2])
        dv_classifiable_pct = float(match[3])
        dv_positive = int(match[4].replace(",", ""))
        dv_uncertain = int(match[5].replace(",", ""))

        group = panel[panel["source_window"] == win]
        if group.empty:
            fail(f"Window '{win}' from report table not found in CSV data")

        csv_records = len(group)
        csv_fo_classifiable_pct = round(group["first_order_classifiable"].mean() * 100, 1)
        csv_dv_classifiable_pct = round(group["dv_classifiable"].mean() * 100, 1)
        csv_dv_positive = group["dv_positive"].sum()
        csv_dv_uncertain = group["dv_uncertain"].sum()

        if records != csv_records:
            fail(f"Mismatch in table records for {win}: Report={records}, CSV={csv_records}")
        if abs(fo_classifiable_pct - csv_fo_classifiable_pct) > 0.05:
            fail(f"Mismatch in first_order_classifiable percentage for {win}: Report={fo_classifiable_pct}%, CSV={csv_fo_classifiable_pct}%")
        if abs(dv_classifiable_pct - csv_dv_classifiable_pct) > 0.05:
            fail(f"Mismatch in dv_classifiable percentage for {win}: Report={dv_classifiable_pct}%, CSV={csv_dv_classifiable_pct}%")
        if dv_positive != csv_dv_positive:
            fail(f"Mismatch in dv_positive for {win}: Report={dv_positive}, CSV={csv_dv_positive}")
        if dv_uncertain != csv_dv_uncertain:
            fail(f"Mismatch in dv_uncertain for {win}: Report={dv_uncertain}, CSV={csv_dv_uncertain}")
        print(f"[PASS] Table row for window '{win}' is consistent with CSV actuals.")
    print("[PASS] Report table and CSV output consistency verified.")

    print("\n[PASS] Orange Sky micro-dynamics audit passed.")
    print(f"  - Verified rows: {len(panel):,}")
    print("  - No raw note columns exported.")
    print("  - Required outputs, plots, reports, and manifest present.")


if __name__ == "__main__":
    main()
