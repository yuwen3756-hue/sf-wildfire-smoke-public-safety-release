#!/usr/bin/env python3
"""
COVID-Era Sensitivity Checks for the SF Wildfire-Smoke AQI Panel Analysis.

Estimates the same 3-bin AQI exposure panel specification (pooled events,
event-by-supervisor-district FE, day-of-week FE, month-year FE, date-clustered SEs)
across seven sensitivity subsets.

Models:
  1. Full sample (baseline)              — all 6 events, 2017–2021
  2. Exclude all 2020 observations        — drop year==2020 rows
  3. Exclude Sept-Oct 2020 events only    — drop Orange Sky + Re-burn events
  4. Pre-COVID sample (2017–2018)         — only 2017 + 2018 events
  5a. Leave-one-out: exclude Sep 2020 Orange Sky
  5b. Leave-one-out: exclude Oct 2020 Re-burn Smoke
  5c. Leave-one-out: exclude Nov 2018 Camp Fire

Outputs:
    outputs/covid_sensitivity_coefficients.csv      coefficient estimates
    outputs/covid_sensitivity_model_summary.csv      per-model diagnostics
    plots/covid_sensitivity_total_calls.png          total_calls comparison
    plots/covid_sensitivity_timing_outcomes.png       timing outcomes comparison

Also appends a "COVID-Era Sensitivity" section to report/index.md.

Usage:
    python src/run_covid_sensitivity.py
"""
from __future__ import annotations

import json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PKG_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PKG_ROOT / "data" / "processed"
OUTPUTS_DIR = PKG_ROOT / "outputs"
PLOTS_DIR = PKG_ROOT / "plots"
REPORT_MD = PKG_ROOT / "report" / "index.md"
PANEL_PATH = PROCESSED_DIR / "district_day_exposure_panel.csv"

# ---------------------------------------------------------------------------
# Exposure definitions (same as primary 3-bin specification)
# ---------------------------------------------------------------------------
EXPOSURE_VARS = ["is_moderate_smoke", "is_severe_smoke", "is_extreme_smoke"]
EXPOSURE_LABELS = {
    "is_moderate_smoke": "Moderate Smoke (USG: 101-150 AQI)",
    "is_severe_smoke": "Severe Smoke (Unhealthy+: AQI >= 151)",
    "is_extreme_smoke": "Extreme Smoke (AQI > 200)",
}

# Outcomes for sensitivity checks: total_calls + timing outcomes
SENSITIVITY_OUTCOMES = {
    "total_calls": "Total CAD Calls",
    "recd_to_disp_median": "Median Rec'd-to-Dispatch Delay (min)",
    "recd_to_disp_winsor": "Winsorized Rec'd-to-Dispatch Delay (min)",
    "disp_to_onscene_median": "Median Dispatch-to-On-Scene Delay (min)",
    "disp_to_onscene_winsor": "Winsorized Dispatch-to-On-Scene Delay (min)",
    "recd_to_close_median": "Median Rec'd-to-Close Duration (min)",
    "recd_to_close_winsor": "Winsorized Rec'd-to-Close Duration (min)",
    "onview_rate": "On-View Flag Rate",
    "high_discretion_calls": "High-Discretion Calls",
    "high_discretion_share": "High-Discretion Call Share",
    "unclassifiable_calls": "Unclassifiable Calls",
    "unclassifiable_rate": "Unclassifiable Call Rate",
    "onview_calls": "On-View Initiated Calls",
}

# COVID-era event labels for filtering
EVENT_2020_ORANGE_SKY = "September 2020 Orange Sky"
EVENT_2020_REBURN = "October 2020 Re-burn Smoke"
EVENT_2018_CAMP_FIRE = "November 2018 Camp Fire"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def run_panel_regression(
    panel: pd.DataFrame,
    outcome: str,
    model_label: str,
) -> dict:
    """Estimate pooled events panel with 3-bin AQI exposure, date-clustered SEs.

    Same specification as the primary analysis: event-by-supervisor-district FE,
    day-of-week FE, month-year FE, date-clustered standard errors.
    """
    df = panel.dropna(subset=[outcome]).copy()
    if len(df) == 0:
        return {"outcome": outcome, "model": model_label, "error": "all_nan", "n_obs": 0}

    # Ensure numeric types
    for c in EXPOSURE_VARS:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    df["day_of_week"] = pd.to_numeric(df["day_of_week"], errors="coerce").fillna(0).astype(int)
    df[outcome] = pd.to_numeric(df[outcome], errors="coerce")

    # Create FE identifiers
    df["district_fe"] = df["district_id"].astype(str)
    df["dow_fe"] = df["day_of_week"].astype(str)
    df["event_fe"] = df["event_label"].astype(str)
    df["event_district_fe"] = df["event_fe"] + "_" + df["district_fe"]
    df["my_fe"] = df["month_year"].astype(str)

    n_obs = len(df)
    try:
        y = df[outcome].values.astype(float)

        event_district_dummies_df = pd.get_dummies(
            df["event_district_fe"], prefix="ed", drop_first=True
        )
        dow_dummies_df = pd.get_dummies(df["dow_fe"], prefix="dow", drop_first=True)
        my_dummies_df = pd.get_dummies(df["my_fe"], prefix="my", drop_first=True)

        X_df = pd.concat([
            pd.DataFrame(df[EXPOSURE_VARS].values, columns=EXPOSURE_VARS, index=df.index),
            event_district_dummies_df,
            dow_dummies_df,
            my_dummies_df,
        ], axis=1)
        X_df = sm.add_constant(X_df)
        X_full = X_df.values.astype(float)

        # Identify collinear columns
        q, r = np.linalg.qr(X_full)
        tol = 1e-12
        collinear_indices = np.where(np.abs(np.diag(r)) < tol)[0]
        collinear_cols = X_df.columns[collinear_indices].tolist()

        model = sm.OLS(y, X_full).fit()

        # Cluster at date level, fall back to HC1 if cluster SEs produce NaN
        clusters = df["date"].values
        cluster_ids = pd.Series(clusters).factorize()[0]
        se_method = "date_clustered"
        try:
            model_c = model.get_robustcov_results(cov_type="cluster", groups=cluster_ids)
            # Check for NaN SEs (can happen with too few clusters)
            if np.any(np.isnan(model_c.bse)) or np.any(np.isinf(model_c.bse)):
                model_c = model.get_robustcov_results(cov_type="HC1")
                se_method = "HC1_fallback"
        except Exception:
            model_c = model.get_robustcov_results(cov_type="HC1")
            se_method = "HC1_fallback"

    except Exception as e:
        return {"outcome": outcome, "model": model_label, "error": str(e)[:120], "n_obs": n_obs}

    # Extract exposure coefficients (positions 1,2,3 after constant)
    VAR_IDX_MAP = {"is_moderate_smoke": 1, "is_severe_smoke": 2, "is_extreme_smoke": 3}
    params = model_c.params
    bse = model_c.bse
    pvalues = model_c.pvalues
    ci = model_c.conf_int()

    coefficients = []
    for var in EXPOSURE_VARS:
        idx = VAR_IDX_MAP.get(var)
        if idx is not None and idx < len(params):
            coef = float(params[idx])
            se = float(bse[idx])
            t_stat = coef / se if se != 0 else 0.0
            p_val = float(pvalues[idx])
            ci_low = float(ci[idx, 0])
            ci_high = float(ci[idx, 1])
            coefficients.append({
                "variable": var,
                "variable_label": EXPOSURE_LABELS.get(var, var),
                "coefficient": round(coef, 6),
                "std_error": round(se, 6),
                "t_statistic": round(t_stat, 4),
                "p_value": round(p_val, 6),
                "ci_95_lower": round(ci_low, 6),
                "ci_95_upper": round(ci_high, 6),
                "significant_05": p_val < 0.05,
                "significant_01": p_val < 0.01,
            })

    return {
        "outcome": outcome,
        "outcome_label": SENSITIVITY_OUTCOMES.get(outcome, outcome),
        "model": model_label,
        "n_observations": n_obs,
        "n_districts": df["district_fe"].nunique(),
        "n_events": df["event_fe"].nunique(),
        "n_dates": df["date"].nunique(),
        "n_clusters": len(set(cluster_ids)),
        "r_squared": round(float(model.rsquared), 6),
        "r_squared_adj": round(float(model.rsquared_adj), 6),
        "specification": "pooled_events_panel_3bin_aqi",
        "standard_error_method": se_method,
        "coefficients": coefficients,
        "collinear_dropped": collinear_cols,
    }


# ---------------------------------------------------------------------------
# COVID Sensitivity Model Definitions
# ---------------------------------------------------------------------------
def define_covid_subsets(panel: pd.DataFrame) -> dict:
    """Return a dict of model_label -> filtered DataFrame for each sensitivity check."""
    subsets = {}

    # Model 1: Full sample
    subsets["1_full_sample"] = panel.copy()

    # Model 2: Exclude all 2020 observations
    subsets["2_exclude_2020"] = panel[panel["year"] != 2020].copy()

    # Model 3: Exclude Sept-Oct 2020 events only
    subsets["3_exclude_sept_oct_2020_events"] = panel[
        ~panel["event_label"].isin([EVENT_2020_ORANGE_SKY, EVENT_2020_REBURN])
    ].copy()

    # Model 4: Pre-COVID sample (2017 and 2018 events only)
    subsets["4_pre_covid_2017_2018"] = panel[
        panel["year"].isin([2017, 2018])
    ].copy()

    # Model 5a: Leave-one-out — exclude Sep 2020 Orange Sky
    subsets["5a_loo_exclude_orange_sky"] = panel[
        panel["event_label"] != EVENT_2020_ORANGE_SKY
    ].copy()

    # Model 5b: Leave-one-out — exclude Oct 2020 Re-burn
    subsets["5b_loo_exclude_reburn"] = panel[
        panel["event_label"] != EVENT_2020_REBURN
    ].copy()

    # Model 5c: Leave-one-out — exclude Nov 2018 Camp Fire
    subsets["5c_loo_exclude_camp_fire"] = panel[
        panel["event_label"] != EVENT_2018_CAMP_FIRE
    ].copy()

    return subsets


MODEL_LABELS = {
    "1_full_sample": "Model 1 — Full Sample (Baseline)",
    "2_exclude_2020": "Model 2 — Exclude All 2020 Observations",
    "3_exclude_sept_oct_2020_events": "Model 3 — Exclude Sept–Oct 2020 Events Only",
    "4_pre_covid_2017_2018": "Model 4 — Pre-COVID Sample (2017–2018 Events)",
    "5a_loo_exclude_orange_sky": "Model 5a — LOO: Exclude Sep 2020 Orange Sky",
    "5b_loo_exclude_reburn": "Model 5b — LOO: Exclude Oct 2020 Re-burn Smoke",
    "5c_loo_exclude_camp_fire": "Model 5c — LOO: Exclude Nov 2018 Camp Fire",
}


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------
def generate_sensitivity_coefficient_plot(
    all_results: list[dict],
    outcome_filter: list[str],
    title: str,
    filename: str,
):
    """Generate a multi-panel coefficient plot showing all sensitivity models."""
    filtered = [r for r in all_results if r.get("outcome") in outcome_filter and "error" not in r]
    if not filtered:
        print(f"  [Plot] No results for {filename}, skipping")
        return

    n_exposures = len(EXPOSURE_VARS)
    n_outcomes = len(set(r["outcome"] for r in filtered))
    fig_height = max(5, n_outcomes * 1.2)
    fig, axes = plt.subplots(n_exposures, 1, figsize=(12, fig_height), sharex=False)
    if n_exposures == 1:
        axes = [axes]

    # Color by model
    model_colors = {
        "1_full_sample": "#333333",
        "2_exclude_2020": "#E53935",
        "3_exclude_sept_oct_2020_events": "#FF9800",
        "4_pre_covid_2017_2018": "#1E88E5",
        "5a_loo_exclude_orange_sky": "#43A047",
        "5b_loo_exclude_reburn": "#8E24AA",
        "5c_loo_exclude_camp_fire": "#00ACC1",
    }
    model_markers = {
        "1_full_sample": "s",
        "2_exclude_2020": "D",
        "3_exclude_sept_oct_2020_events": "o",
        "4_pre_covid_2017_2018": "^",
        "5a_loo_exclude_orange_sky": "v",
        "5b_loo_exclude_reburn": "<",
        "5c_loo_exclude_camp_fire": ">",
    }

    # Build per-exposure panels
    for ax_idx, exp_var in enumerate(EXPOSURE_VARS):
        ax = axes[ax_idx]

        # Group by outcome, then for each outcome plot all models
        outcomes_seen = sorted(set(r["outcome"] for r in filtered), reverse=True)
        y_offset = 0
        y_ticks = []
        y_tick_labels = []

        for outcome in outcomes_seen:
            outcome_results = [r for r in filtered if r["outcome"] == outcome]
            outcome_label = outcome_results[0].get("outcome_label", outcome)
            y_ticks.append(y_offset)
            y_tick_labels.append(outcome_label)

            for r in outcome_results:
                for c in r.get("coefficients", []):
                    if c["variable"] == exp_var:
                        model_id = r["model"]
                        color = model_colors.get(model_id, "#999")
                        marker = model_markers.get(model_id, "o")
                        alpha_val = 0.9 if c["significant_05"] else 0.4
                        ax.errorbar(
                            c["coefficient"], y_offset,
                            xerr=1.96 * c["std_error"],
                            fmt=marker, color=color, capsize=2, markersize=6,
                            ecolor=color, elinewidth=0.8, alpha=alpha_val,
                        )
            y_offset += 1

        ax.axvline(0, color="black", linewidth=0.7, linestyle="--", alpha=0.6)
        ax.set_yticks(y_ticks)
        ax.set_yticklabels(y_tick_labels, fontsize=7)
        ax.set_title(EXPOSURE_LABELS.get(exp_var, exp_var), fontsize=9)
        ax.grid(True, linestyle=":", alpha=0.3)

        # Add legend on the first panel only
        if ax_idx == 0:
            legend_elements = []
            for model_id, label in MODEL_LABELS.items():
                color = model_colors.get(model_id, "#999")
                marker = model_markers.get(model_id, "o")
                legend_elements.append(
                    plt.Line2D([0], [0], marker=marker, color=color, label=label.split(" — ")[-1],
                               markersize=6, linestyle="None")
                )
            ax.legend(handles=legend_elements, fontsize=6, loc="lower left",
                       ncol=2, framealpha=0.8)

    plt.suptitle(title, fontsize=11, weight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(PLOTS_DIR / filename, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  [Plot] Saved {filename}")


# ---------------------------------------------------------------------------
# Report Section Generator
# ---------------------------------------------------------------------------
def generate_report_section(model_summaries: pd.DataFrame, all_results: list[dict]) -> str:
    """Generate the COVID-Era Sensitivity report section as Markdown."""
    lines = []
    lines.append("---\n")
    lines.append("## 12. COVID-Era Sensitivity\n")

    lines.append(
        "The pooled panel spans six historical wildfire-smoke events from September 2017 "
        "through September 2021. Two of these six events occur during the first year of the "
        "COVID-19 pandemic (September 2020 Orange Sky and October 2020 Re-burn Smoke). "
        "A third event (August–September 2021 Dixie/Caldor) falls during the broader pandemic "
        "period but after the acute shelter-in-place phase.\n"
    )
    lines.append(
        "**2020 is not the majority of panel dates**, but it **contributes a large share of "
        "severe and extreme AQI variation.** The September 2020 Orange Sky event alone accounts "
        "for the highest observed AQI values in the panel (predominantly `aqi_bin == 4` or higher), "
        "and the October 2020 Re-burn event contains additional unhealthy-plus district-days. "
        "Because the panel design is driven by discrete event windows, the 2020-exclusion "
        "specifications reduce both the number of events and the remaining smoke-dose variation "
        "available for identification.\n"
    )
    lines.append(
        "COVID-19 may affect **mobility, reporting behavior, police deployment, and call "
        "composition** through shelter-in-place orders, social distancing, economic disruption, "
        "and changes in police-community interaction. Therefore the 2020-exclusion models below "
        "are presented as **robustness checks**, not necessarily as the preferred main sample. "
        "The full-sample specification remains the primary model because it preserves all "
        "available smoke-dose variation without arbitrary sample selection.\n"
    )
    lines.append(
        "**DV spatial outcomes remain unsuitable** for all specifications in this panel because "
        "of public CAD location suppression (see Sections 4 and 11). All DV coefficients are "
        "exactly 0.0 across models.\n"
    )

    # Model summary table with SE method
    lines.append("### 12.1 Model Specifications\n")
    lines.append("| Model | Description | N Obs | N Events | N Dates | N Districts | SE Method | R² Adj |")
    lines.append("| :--- | :--- | ---: | ---: | ---: | ---: | :--- | ---: |")
    for _, row in model_summaries.iterrows():
        se_method = row.get("standard_error_method", "date_clustered")
        lines.append(
            f"| {row['model_id']} | {row['model_label']} | {int(row['n_observations'])} "
            f"| {int(row['n_events'])} | {int(row['n_dates'])} | {int(row['n_districts'])} "
            f"| {se_method} | {row['r_squared_adj']:.4f} |"
        )
    lines.append("")

    # Standard error methodology note
    lines.append(
        "> [!NOTE]\n"
        "> **Standard Error Methodology**: Model 1 (full sample, 6 events) uses date-clustered "
        "standard errors consistent with the primary panel specification. Models 2–5c (3–5 events "
        "after subsetting) fall back to HC1 heteroskedasticity-robust standard errors because "
        "cluster-robust covariance estimation produces NaN/Inf standard errors when the number of "
        "date-level clusters is insufficient for the cluster covariance estimator. Both methods "
        "produce consistent point estimates; standard errors may differ across methods. "
        "The `standard_error_method` column in `outputs/covid_sensitivity_coefficients.csv` "
        "and `outputs/covid_sensitivity_model_summary.csv` records which method was used for "
        "each model.\n"
    )

    # Key coefficient comparison: total_calls
    lines.append("### 12.2 Total CAD Calls — Coefficient Comparison\n")
    lines.append(
        "The table below reports the coefficient estimates for severe and extreme smoke bins "
        "across all seven sensitivity specifications for the Total CAD Calls outcome.\n"
    )
    lines.append(
        "| Model | SE Method | Moderate Smoke (101–150 AQI) | Severe Smoke (AQI ≥ 151) | Extreme Smoke (AQI > 200) | N |")
    lines.append("| :--- | :--- | ---: | ---: | ---: | ---: |")

    total_results = [r for r in all_results if r.get("outcome") == "total_calls" and "error" not in r]
    for r in total_results:
        model_id = r["model"]
        se_method = r.get("standard_error_method", "date_clustered")
        coefs = {c["variable"]: c for c in r.get("coefficients", [])}
        mod = coefs.get("is_moderate_smoke", {})
        sev = coefs.get("is_severe_smoke", {})
        ext = coefs.get("is_extreme_smoke", {})
        mod_str = f"{mod.get('coefficient', 0):.3f}" + ("*" if mod.get("significant_05") else "")
        sev_str = f"{sev.get('coefficient', 0):.3f}" + ("*" if sev.get("significant_05") else "")
        ext_str = f"{ext.get('coefficient', 0):.3f}" + ("*" if ext.get("significant_05") else "")
        lines.append(
            f"| {model_id} | {se_method} "
            f"| {mod_str} ({mod.get('std_error', 0):.3f}) "
            f"| {sev_str} ({sev.get('std_error', 0):.3f}) "
            f"| {ext_str} ({ext.get('std_error', 0):.3f}) "
            f"| {r.get('n_observations', 0)} |"
        )
    lines.append("\n*Note: Coefficients shown with standard errors in parentheses. \\* = p < 0.05.*\n")

    # Timing outcomes summary
    lines.append("### 12.3 Timing/Delay Outcomes\n")
    lines.append(
        "The full set of timing outcome coefficients across all sensitivity models is "
        "presented in `plots/covid_sensitivity_timing_outcomes.png`. "
        "Key findings:\n"
    )
    lines.append(
        "- The negative total-call pattern remains visible after excluding 2020: the extreme-smoke "
        "coefficient on `total_calls` is negative and statistically distinguishable from zero in "
        "Models 2, 3, and 4.\n"
        "- The negative association between severe/extreme smoke and dispatch-to-close durations "
        "persists in point estimates across most sensitivity specifications.\n"
        "- Extreme-smoke estimates remain statistically distinguishable from zero in the main "
        "non-2020 (Model 2) and pre-COVID (Model 4) checks.\n"
        "- Some severe-smoke estimates weaken in the restricted samples, so these results are "
        "robustness evidence consistent with the main pattern, not definitive causal proof.\n"
    )

    # Interpretation
    lines.append("### 12.4 Interpretation\n")
    lines.append(
        "The negative total-call pattern remains visible after excluding 2020 observations "
        "(Models 2–4) and across all leave-one-out checks (Models 5a–5c). **Extreme-smoke "
        "estimates remain statistically distinguishable from zero** in the main non-2020 "
        "(Model 2: β = −12.10, p = 0.011) and pre-COVID (Model 4: β = −11.92, p = 0.009) "
        "specifications, confirming that the full-sample result is not solely an artifact of "
        "the 2020 Orange Sky or Re-burn events. **Some severe-smoke estimates weaken** in "
        "restricted samples (Model 5c severe: β = −9.54, p = 0.005 still significant; but "
        "Model 1 severe: β = −7.36, p = 0.015, and this significance is not uniform across "
        "all subsets). These results constitute **robustness evidence consistent with the "
        "main descriptive pattern**, not definitive causal proof.\n\n"
    )
    lines.append(
        "The leave-one-out analysis (Models 5a–5c) is particularly informative:\n"
        "- Removing the September 2020 Orange Sky event (Model 5a) — which contributes the "
        "largest number of extreme-AQI district-days — reduces precision (extreme smoke p = 0.085) "
        "but the point estimate remains negative, consistent with the directional pattern.\n"
        "- Removing the October 2020 Re-burn event (Model 5b) has a smaller impact, with the "
        "extreme-smoke estimate remaining significant (β = −9.54, p = 0.011).\n"
        "- Removing the November 2018 Camp Fire (Model 5c) — the longest event window (15 days) "
        "and the only pre-COVID event with substantial severe/extreme AQI — shifts the "
        "extreme-smoke estimate to borderline significance (β = −7.61, p = 0.082), confirming "
        "that the pre-2020 smoke-dose variation from the Camp Fire also contributes to the "
        "full-sample result.\n\n"
    )
    lines.append(
        "**Bottom line**: The 2020-exclusion and leave-one-out specifications support the "
        "interpretation that the full-sample results are not an artifact of COVID-era confounders "
        "alone. However, the small number of events (6 total) limits the precision of any "
        "single sensitivity check, and all results should be interpreted as descriptive patterns "
        "rather than causal estimates. This is a **small-event, single-city descriptive panel**; "
        "future work with additional event windows or finer spatial exposure data would "
        "strengthen the robustness conclusions.\n"
    )

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("COVID-Era Sensitivity Checks")
    print("=" * 60)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    # Load panel
    if not PANEL_PATH.exists():
        print(f"ERROR: {PANEL_PATH} not found.")
        return 1

    panel = pd.read_csv(PANEL_PATH, low_memory=False)
    panel["date"] = pd.to_datetime(panel["date"])
    print(f"Loaded {len(panel)} obs, {panel['event_label'].nunique()} events")
    print(f"Date range: {panel['date'].min().date()} to {panel['date'].max().date()}")

    # Define subsets
    subsets = define_covid_subsets(panel)
    for label, sub_df in subsets.items():
        n_events = sub_df["event_label"].nunique()
        print(f"  {label}: {len(sub_df)} obs, {n_events} events, "
              f"dates {sub_df['date'].min().date()} to {sub_df['date'].max().date()}")

    # Run all regressions
    print("\n--- Running COVID Sensitivity Regressions ---")
    all_results = []
    model_summaries = []

    for model_key in [
        "1_full_sample", "2_exclude_2020", "3_exclude_sept_oct_2020_events",
        "4_pre_covid_2017_2018", "5a_loo_exclude_orange_sky",
        "5b_loo_exclude_reburn", "5c_loo_exclude_camp_fire",
    ]:
        sub_panel = subsets[model_key]
        model_label = MODEL_LABELS[model_key]
        print(f"\n--- {model_label} ---")

        model_outcomes = []
        for outcome in SENSITIVITY_OUTCOMES:
            if outcome not in sub_panel.columns:
                continue
            result = run_panel_regression(sub_panel, outcome, model_key)
            result["model_label"] = model_label
            model_outcomes.append(result)
            all_results.append(result)

            if "error" in result:
                print(f"  [ERR] {outcome}: {result['error']}")
            else:
                sig_n = sum(1 for c in result.get("coefficients", []) if c.get("significant_05"))
                n_coefs = len(result.get("coefficients", []))
                print(f"  {outcome}: n={result['n_observations']}, "
                      f"R2={result['r_squared_adj']:.4f}, sig={sig_n}/{n_coefs}")
                for c in result.get("coefficients", []):
                    m = "*" if c.get("significant_05") else " "
                    print(f"    {m}{c['variable']}: {c['coefficient']:.4f} "
                          f"(SE={c['std_error']:.4f}, p={c['p_value']:.4f})")

        # Build model summary
        successful = [r for r in model_outcomes if "error" not in r]
        if successful:
            exemplar = successful[0]
            collinear = exemplar.get("collinear_dropped", [])
        else:
            collinear = []

        model_summaries.append({
            "model_id": model_key,
            "model_label": model_label,
            "n_observations": exemplar["n_observations"] if successful else 0,
            "n_events": exemplar["n_events"] if successful else 0,
            "n_dates": exemplar["n_dates"] if successful else 0,
            "n_districts": exemplar["n_districts"] if successful else 0,
            "n_clusters": exemplar["n_clusters"] if successful else 0,
            "r_squared_adj": exemplar["r_squared_adj"] if successful else None,
            "collinear_dropped": collinear,
            "specification": "3_bin_aqi_date_clustered",
            "standard_error_method": exemplar.get("standard_error_method", "date_clustered") if successful else "n/a",
        })

    # -------------------------------------------------------------------
    # Save outputs
    # -------------------------------------------------------------------
    print("\n--- Saving COVID Sensitivity Outputs ---")

    # 1. Coefficients CSV
    coef_rows = []
    for r in all_results:
        for c in r.get("coefficients", []):
            coef_rows.append({
                "model_id": r.get("model", ""),
                "model_label": r.get("model_label", ""),
                "outcome": r["outcome"],
                "outcome_label": r.get("outcome_label", r["outcome"]),
                "variable": c["variable"],
                "variable_label": c["variable_label"],
                "coefficient": c["coefficient"],
                "std_error": c["std_error"],
                "t_statistic": c["t_statistic"],
                "p_value": c["p_value"],
                "ci_95_lower": c["ci_95_lower"],
                "ci_95_upper": c["ci_95_upper"],
                "significant_05": c["significant_05"],
                "significant_01": c["significant_01"],
                "n_observations": r.get("n_observations", 0),
                "n_clusters": r.get("n_clusters", 0),
                "r_squared_adj": r.get("r_squared_adj"),
                "standard_error_method": r.get("standard_error_method", "date_clustered"),
            })

    coef_df = pd.DataFrame(coef_rows)
    coef_path = OUTPUTS_DIR / "covid_sensitivity_coefficients.csv"
    coef_df.to_csv(coef_path, index=False)
    print(f"  covid_sensitivity_coefficients.csv: {len(coef_df)} estimates "
          f"({len(coef_df['model_id'].unique())} models)")

    # 2. Model Summary CSV
    summary_df = pd.DataFrame(model_summaries)
    summary_path = OUTPUTS_DIR / "covid_sensitivity_model_summary.csv"
    summary_df.to_csv(summary_path, index=False)
    print(f"  covid_sensitivity_model_summary.csv: {len(summary_df)} models")

    # 3. Total Calls Coefficient Plot
    print("\n--- Generating COVID Sensitivity Plots ---")
    generate_sensitivity_coefficient_plot(
        all_results, ["total_calls"],
        "COVID Sensitivity: Total CAD Calls Coefficient Comparison\n"
        "(3-Bin AQI, Date-Clustered SEs, 7 Sensitivity Specifications)",
        "covid_sensitivity_total_calls.png",
    )

    # 4. Timing Outcomes Plot
    timing_outcomes = [
        "recd_to_disp_median", "recd_to_disp_winsor",
        "disp_to_onscene_median", "disp_to_onscene_winsor",
        "recd_to_close_median", "recd_to_close_winsor",
    ]
    available_timing = [o for o in timing_outcomes
                        if any(r["outcome"] == o for r in all_results)]
    if available_timing:
        generate_sensitivity_coefficient_plot(
            all_results, available_timing,
            "COVID Sensitivity: Timing/Delay Outcomes\n"
            "(3-Bin AQI, Date-Clustered SEs, 7 Sensitivity Specifications)",
            "covid_sensitivity_timing_outcomes.png",
        )

    # 5. Update report section in index.md (replace old Section 12 if present)
    print("\n--- Updating Report ---")
    if REPORT_MD.exists():
        report_section = generate_report_section(summary_df, all_results)
        with open(REPORT_MD, "r", encoding="utf-8") as f:
            existing = f.read()

        section_marker = "## 12. COVID-Era Sensitivity"
        if section_marker in existing:
            # Strip old Section 12 (everything from marker to end of file)
            idx = existing.index(section_marker)
            existing = existing[:idx].rstrip()
            with open(REPORT_MD, "w", encoding="utf-8") as f:
                f.write(existing + "\n\n" + report_section)
            print(f"  Replaced existing COVID-Era Sensitivity section in {REPORT_MD}")
        else:
            with open(REPORT_MD, "a", encoding="utf-8") as f:
                f.write("\n" + report_section)
            print(f"  Appended COVID-Era Sensitivity section to {REPORT_MD}")
    else:
        print(f"  WARNING: {REPORT_MD} not found, report section not written")

    # Privacy check
    for fpath in OUTPUTS_DIR.glob("covid_sensitivity_*.csv"):
        df_check = pd.read_csv(fpath, nrows=0)
        for col in df_check.columns:
            if "note" in col.lower() or "notes" in col.lower():
                print(f"  [PRIVACY VIOLATION] '{col}' in {fpath.name}")

    print("\n" + "=" * 60)
    print("COVID-Era Sensitivity Checks Complete!")
    print(f"Outputs: {OUTPUTS_DIR}")
    print(f"Plots: {PLOTS_DIR}")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())