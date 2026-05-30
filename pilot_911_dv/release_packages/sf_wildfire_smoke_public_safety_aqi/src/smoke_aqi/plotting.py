"""
plotting.py — Coefficient dot-and-whisker plots, daily call timelines, and heatmaps.

Provides reusable plotting functions for regression coefficient charts,
daily timeline visualizations, and AQI heatmaps.  All plots use the Agg
backend for headless environments.

Causal-language note: all plots show *reported* calls.  Descriptive
patterns only; no causal claims.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional, Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

logger = logging.getLogger("smoke_aqi.plotting")


# ---------------------------------------------------------------------------
# Colour palette for exposure variables
# ---------------------------------------------------------------------------
EXPOSURE_COLORS = {
    "is_moderate_smoke": "#2196F3",
    "is_severe_smoke": "#FF9800",
    "is_extreme_smoke": "#F44336",
    "smoke_aqi_usg": "#2196F3",
    "smoke_aqi_unhealthy_plus": "#FF5722",
    "smoke_day": "#d62728",
    "moderate_plus_day": "#ff7f0e",
}


# ---------------------------------------------------------------------------
# Coefficient dot-and-whisker chart
# ---------------------------------------------------------------------------

def plot_coefficient_chart(
    results: Dict[str, Any],
    output_dir: Path,
    filename: str = "coefficient_chart.png",
    title: str = "Coefficient Estimates",
) -> None:
    """
    Dot-and-whisker plot of key coefficients across specifications.

    Parameters
    ----------
    results : dict
        Mapping of spec_name → result dict with ``params`` sub-dict.
    output_dir : Path
        Directory to save the plot.
    filename : str
        Output filename (PNG).
    title : str
        Suptitle for the figure.
    """
    rows: List[dict] = []
    for spec, info in results.items():
        if "params" not in info:
            continue
        for var, vals in info["params"].items():
            rows.append(
                {
                    "spec": spec,
                    "variable": var,
                    "coef": vals["coef"],
                    "pvalue": vals["pvalue"],
                }
            )

    if not rows:
        logger.warning("No coefficient data to plot.")
        return

    chart_df = pd.DataFrame(rows)
    variables = sorted(chart_df["variable"].unique())
    specs = sorted(chart_df["spec"].unique())
    n_vars = len(variables)

    fig, axes = plt.subplots(
        1, n_vars, figsize=(4.5 * n_vars, 4), squeeze=False
    )

    for i, var in enumerate(variables):
        ax = axes[0, i]
        sub = chart_df[chart_df["variable"] == var].set_index("spec").reindex(specs)
        colors = [
            EXPOSURE_COLORS.get(var, "#d62728")
            if sub.loc[s, "pvalue"] < 0.05
            else "#7f7f7f"
            if pd.notna(sub.loc[s, "pvalue"])
            else "#bcbd22"
            for s in specs
        ]
        ax.barh(
            range(len(specs)),
            [
                sub.loc[s, "coef"] if pd.notna(sub.loc[s, "coef"]) else 0
                for s in specs
            ],
            color=colors,
        )
        ax.set_yticks(range(len(specs)))
        ax.set_yticklabels(specs, fontsize=7)
        ax.set_title(var, fontsize=9)
        ax.axvline(0, color="black", linewidth=0.8)

    fig.suptitle(title, fontsize=12, fontweight="bold")
    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Coefficient chart saved → %s", path)


# ---------------------------------------------------------------------------
# Generic coefficient plot (list-based)
# ---------------------------------------------------------------------------

def generate_coefficient_plot(
    all_results: List[Dict[str, Any]],
    outcome_filter: List[str],
    exposure_vars: List[str],
    exposure_labels: Dict[str, str],
    title: str,
    filename: str,
    output_dir: Path,
) -> None:
    """
    Generate a coefficient dot-and-whisker plot for arbitrary exposure var sets.

    Parameters
    ----------
    all_results : list of dict
        Each dict has ``outcome`` and ``coefficients`` keys.
    outcome_filter : list of str
        Outcome names to include.
    exposure_vars : list of str
        Exposure variable column names.
    exposure_labels : dict
        Mapping var → display label.
    title : str
        Figure suptitle.
    filename : str
        Output PNG filename.
    output_dir : Path
        Directory to save the plot.
    """
    filtered = [
        r for r in all_results
        if r.get("outcome") in outcome_filter and "error" not in r
    ]
    if not filtered:
        logger.warning("No results for %s, skipping", filename)
        return

    n_exposures = len(exposure_vars)
    outcome_labels_list = sorted(
        set(r.get("outcome_label", r["outcome"]) for r in filtered)
    )
    fig_height = max(5, len(outcome_labels_list) * 1.2)
    fig, axes = plt.subplots(
        n_exposures, 1, figsize=(10, fig_height), sharex=False
    )
    if n_exposures == 1:
        axes = [axes]

    for ax_idx, exp_var in enumerate(exposure_vars):
        ax = axes[ax_idx]
        labels, coefs, ses, sig = [], [], [], []
        for r in filtered:
            for c in r.get("coefficients", []):
                if c["variable"] == exp_var:
                    labels.append(r.get("outcome_label", r["outcome"]))
                    coefs.append(c["coefficient"])
                    ses.append(c["std_error"])
                    sig.append(c["significant_05"])

        if not labels:
            ax.text(
                0.5, 0.5, "No estimates",
                transform=ax.transAxes, ha="center", va="center",
            )
            ax.set_title(exposure_labels.get(exp_var, exp_var))
            continue

        y_pos = range(len(labels))
        point_colors = [
            EXPOSURE_COLORS.get(exp_var, "#333") if s else "#aaa"
            for s in sig
        ]
        for i in range(len(coefs)):
            ax.errorbar(
                coefs[i], y_pos[i], xerr=1.96 * ses[i], fmt="o",
                color=point_colors[i], capsize=3, markersize=5,
                ecolor="gray", elinewidth=0.8,
            )
        ax.axvline(0, color="black", linewidth=0.7, linestyle="--", alpha=0.6)
        ax.set_yticks(list(y_pos))
        ax.set_yticklabels(labels, fontsize=7)
        ax.set_title(exposure_labels.get(exp_var, exp_var), fontsize=9)
        ax.grid(True, linestyle=":", alpha=0.3)

    plt.suptitle(title, fontsize=11, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    output_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_dir / filename, dpi=300, bbox_inches="tight")
    plt.close(fig)
    logger.info("Coefficient plot saved → %s", output_dir / filename)


# ---------------------------------------------------------------------------
# Daily call timeline with smoke-day shading
# ---------------------------------------------------------------------------

def plot_daily_timeline(
    panel: pd.DataFrame,
    output_dir: Path,
    filename: str = "daily_timeline.png",
    call_col: str = "call_count",
    smoke_col: str = "smoke_day",
    date_col: str = "date",
) -> None:
    """
    Daily total call volume with smoke-day shading.

    Parameters
    ----------
    panel : pd.DataFrame
        Panel with ``date``, ``call_count``, and ``smoke_day`` columns.
    output_dir : Path
        Directory for the output PNG.
    filename : str
        Output filename.
    call_col / smoke_col / date_col : str
        Column name overrides.
    """
    daily_total = (
        panel.groupby(date_col, as_index=False)
        .agg(
            call_count=(call_col, "sum"),
            smoke_day=(smoke_col, "max"),
        )
    )
    daily_total = daily_total.sort_values(date_col)

    fig, ax = plt.subplots(figsize=(14, 4))
    ax.plot(
        daily_total[date_col],
        daily_total["call_count"],
        color="#1f77b4",
        linewidth=0.6,
        label="Daily reported calls",
    )

    smoke_dates = daily_total[daily_total["smoke_day"] == 1][date_col]
    for sd in smoke_dates:
        ax.axvspan(sd, sd + pd.Timedelta(days=1), color="red", alpha=0.15)

    ax.set_xlabel("Date")
    ax.set_ylabel("Reported call count")
    ax.set_title("Daily Reported Call Volume with Smoke-Day Shading")
    ax.legend()
    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Daily timeline plot saved → %s", path)


# ---------------------------------------------------------------------------
# AQI heatmap by district × month
# ---------------------------------------------------------------------------

def plot_aqi_heatmap(
    panel: pd.DataFrame,
    output_dir: Path,
    filename: str = "aqi_heatmap.png",
    aqi_col: str = "aqi",
    district_col: str = "district_id",
    month_col: str = "month",
) -> None:
    """
    Heatmap of median AQI by district × month.

    Parameters
    ----------
    panel : pd.DataFrame
        Panel with AQI, district, and month columns.
    output_dir : Path
        Directory for the output PNG.
    filename : str
        Output filename.
    aqi_col / district_col / month_col : str
        Column name overrides.
    """
    heat = panel.pivot_table(
        values=aqi_col,
        index=district_col,
        columns=month_col,
        aggfunc="median",
    )

    fig, ax = plt.subplots(figsize=(10, 4))
    try:
        import seaborn as sns
        sns.heatmap(heat, annot=True, fmt=".0f", cmap="YlOrRd", ax=ax)
    except ImportError:
        ax.imshow(heat, aspect="auto", cmap="YlOrRd")

    ax.set_title("Median AQI by District × Month")

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("AQI heatmap saved → %s", path)