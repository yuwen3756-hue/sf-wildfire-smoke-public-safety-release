#!/usr/bin/env python3
"""
Generate Visual Report Assets for sf_wildfire_smoke_public_safety_aqi.
This script compiles six visual assets:
1. plots/pipeline_diagram.png
2. plots/panel_aqi_bin_distribution.png
3. plots/event_aqi_timeline_heatmap.png
4. plots/key_total_calls_coefficient.png
5. plots/robustness_matrix_total_calls.png
6. plots/dv_redaction_diagram.png
"""
from __future__ import annotations
import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

# Resolve package root
SRC_DIR = Path(__file__).resolve().parent
PKG_ROOT = SRC_DIR.parent
DATA_DIR = PKG_ROOT / "data" / "processed"
OUTPUTS_DIR = PKG_ROOT / "outputs"
PLOTS_DIR = PKG_ROOT / "plots"

def create_pipeline_diagram():
    print("Generating pipeline diagram...")
    fig, ax = plt.subplots(figsize=(12, 5), dpi=300)
    ax.axis('off')
    
    # Define columns and positions
    # Col 1: Raw Sources
    # Col 2: Processing / Integration
    # Col 3: Panel Dataset
    # Col 4: Analysis / Regression
    # Col 5: Outputs
    
    box_props = dict(boxstyle="round,pad=0.5", facecolor="#e6f2ff", edgecolor="#0066cc", lw=1.5)
    source_props = dict(boxstyle="round,pad=0.5", facecolor="#f2f2f2", edgecolor="#666666", lw=1.5)
    output_props = dict(boxstyle="round,pad=0.5", facecolor="#e6ffe6", edgecolor="#009933", lw=1.5)
    
    # Draw Source boxes
    ax.text(1, 4.2, "Socrata CAD\n(Raw 911 Calls)", ha="center", va="center", bbox=source_props, fontsize=9)
    ax.text(1, 2.5, "EPA Air Quality\n(Daily AQI)", ha="center", va="center", bbox=source_props, fontsize=9)
    ax.text(1, 0.8, "NOAA Weather\n(Temp & Wind)", ha="center", va="center", bbox=source_props, fontsize=9)
    
    # Draw Integration box
    ax.text(4, 2.5, "Spatial & Temporal\nAggregation\n(Date & District ID)", ha="center", va="center", bbox=box_props, fontsize=9)
    
    # Draw Panel Dataset box
    ax.text(7, 2.5, "District-Day Panel\n(4,587 Obs,\n11 Districts)", ha="center", va="center", bbox=box_props, fontsize=9)
    
    # Draw Analysis box
    ax.text(10, 2.5, "Panel Regressions\n(FE + Cluster SEs)\n& Privacy Audits", ha="center", va="center", bbox=box_props, fontsize=9)
    
    # Draw Output box
    ax.text(13, 2.5, "Visual Report\n& Reusable CSVs\n(Omitted Notes)", ha="center", va="center", bbox=output_props, fontsize=9)
    
    # Draw Arrows
    # Sources to Integration
    ax.annotate("", xy=(2.5, 2.5), xytext=(1.8, 4.2), arrowprops=dict(arrowstyle="->", color="#555555", lw=1.5, connectionstyle="arc3,rad=-0.1"))
    ax.annotate("", xy=(2.5, 2.5), xytext=(1.8, 2.5), arrowprops=dict(arrowstyle="->", color="#555555", lw=1.5))
    ax.annotate("", xy=(2.5, 2.5), xytext=(1.8, 0.8), arrowprops=dict(arrowstyle="->", color="#555555", lw=1.5, connectionstyle="arc3,rad=0.1"))
    
    # Integration to Panel
    ax.annotate("", xy=(5.5, 2.5), xytext=(4.5, 2.5), arrowprops=dict(arrowstyle="->", color="#0066cc", lw=2))
    # Panel to Analysis
    ax.annotate("", xy=(8.5, 2.5), xytext=(7.5, 2.5), arrowprops=dict(arrowstyle="->", color="#0066cc", lw=2))
    # Analysis to Output
    ax.annotate("", xy=(11.5, 2.5), xytext=(10.5, 2.5), arrowprops=dict(arrowstyle="->", color="#0066cc", lw=2))
    
    # Titles
    ax.text(1, 5.2, "1. Source Feeds", ha="center", va="center", fontsize=11, fontweight="bold", color="#333333")
    ax.text(4, 5.2, "2. Integration", ha="center", va="center", fontsize=11, fontweight="bold", color="#333333")
    ax.text(7, 5.2, "3. Reusable Panel", ha="center", va="center", fontsize=11, fontweight="bold", color="#333333")
    ax.text(10, 5.2, "4. Methodology", ha="center", va="center", fontsize=11, fontweight="bold", color="#333333")
    ax.text(13, 5.2, "5. Outputs", ha="center", va="center", fontsize=11, fontweight="bold", color="#333333")
    
    plt.xlim(0, 14.5)
    plt.ylim(-0.2, 5.5)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "pipeline_diagram.png", bbox_inches="tight", dpi=300)
    plt.close()

def create_panel_aqi_bin_distribution():
    print("Generating panel AQI bin distribution...")
    # Read panel or use exact counts
    counts = {
        "Clean / Moderate\n(AQI <= 100)": 3278,
        "Moderate Smoke / USG\n(101-150 AQI)": 121,
        "Severe Smoke / Unhealthy\n(151-200 AQI)": 198,
        "Extreme Smoke\n(AQI > 200)": 44,
        "Missing AQI": 946
    }
    
    categories = list(counts.keys())
    values = list(counts.values())
    total = sum(values)
    percentages = [v / total * 100 for v in values]
    
    colors = ["#a1d99b", "#fecc5c", "#f03b20", "#bd0026", "#d9d9d9"]
    
    fig, ax = plt.subplots(figsize=(9, 5), dpi=300)
    bars = ax.barh(categories, values, color=colors, edgecolor="#555555", height=0.6)
    
    # Add values and percentages at the end of bars
    for bar, val, pct in zip(bars, values, percentages):
        width = bar.get_width()
        ax.text(width + 50, bar.get_y() + bar.get_height()/2, f"{val:,} ({pct:.1f}%)", 
                va="center", ha="left", fontsize=9, fontweight="semibold")
        
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#cccccc')
    ax.spines['bottom'].set_color('#cccccc')
    ax.set_title(f"AQI Exposure Bin Distribution Across Supervisor District-Days\n(Total District-Days: {total:,})", 
                 fontsize=12, fontweight="bold", pad=15)
    ax.set_xlabel("Number of District-Days", fontsize=10)
    ax.invert_yaxis()  # Put Clean at the top
    
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "panel_aqi_bin_distribution.png", bbox_inches="tight", dpi=300)
    plt.close()

def create_event_aqi_timeline_heatmap():
    print("Generating event AQI timeline heatmap...")
    # Load panel
    panel = pd.read_csv(DATA_DIR / "district_day_exposure_panel.csv")
    panel["date"] = pd.to_datetime(panel["date"])
    
    # Drop duplicates to get daily AQI per event
    daily_aqi = panel[["event_label", "rel_day", "aqi_bin"]].drop_duplicates()
    
    # Map aqi_bin to numbers for heatmap
    # 0: clean_moderate, 1: moderate_smoke_usg, 2: severe_smoke_unhealthy, 3: extreme_smoke, 4: aqi_missing
    bin_map = {
        "clean_moderate": 0,
        "moderate_smoke_usg": 1,
        "severe_smoke_unhealthy": 2,
        "extreme_smoke": 3,
        "aqi_missing": 4
    }
    daily_aqi["bin_val"] = daily_aqi["aqi_bin"].map(bin_map)
    
    # Limit rel_day to -30 to 30 for visual clarity
    daily_aqi = daily_aqi[(daily_aqi["rel_day"] >= -30) & (daily_aqi["rel_day"] <= 30)]
    
    # Define event order chronologically
    event_order = [
        "September 2017 Local Fires",
        "October 2017 North Bay Fires",
        "November 2018 Camp Fire",
        "September 2020 Orange Sky",
        "October 2020 Re-burn Smoke",
        "August-September 2021 Dixie/Caldor"
    ]
    
    # Create grid
    grid = np.full((len(event_order), 61), 4.0)  # default to missing (4.0)
    
    for i, event in enumerate(event_order):
        sub = daily_aqi[daily_aqi["event_label"] == event]
        for _, row in sub.iterrows():
            rel_day = int(row["rel_day"])
            col_idx = rel_day + 30
            if 0 <= col_idx < 61:
                grid[i, col_idx] = row["bin_val"]
                
    # Plot heatmap
    fig, ax = plt.subplots(figsize=(12, 5), dpi=300)
    
    from matplotlib.colors import ListedColormap
    # Colors: clean, USG, unhealthy, extreme, missing
    cmap = ListedColormap(["#a1d99b", "#fecc5c", "#f03b20", "#bd0026", "#e0e0e0"])
    
    im = ax.imshow(grid, aspect="auto", cmap=cmap, interpolation="nearest", vmin=0, vmax=4)
    
    # Grid lines between cells
    ax.set_xticks(np.arange(-0.5, 61.5, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(event_order) - 0.5, 1), minor=True)
    ax.grid(which="minor", color="#ffffff", linestyle="-", linewidth=1.5)
    ax.tick_params(which="minor", size=0)
    
    # Labels
    ax.set_yticks(np.arange(len(event_order)))
    ax.set_yticklabels(event_order, fontsize=9, fontweight="semibold")
    
    # X-ticks every 5 days
    x_ticks = np.arange(0, 61, 5)
    ax.set_xticks(x_ticks)
    ax.set_xticklabels(x_ticks - 30, fontsize=9)
    ax.set_xlabel("Days Relative to Smoke Event Start", fontsize=10, labelpad=10)
    
    # Add vertical line at event start (rel_day = 0 -> idx = 30)
    ax.axvline(30, color="#333333", linestyle="--", linewidth=1.5, alpha=0.8)
    ax.text(30.3, -0.7, "Event Start", fontsize=8, color="#333333", fontweight="semibold")
    
    # Add custom discrete legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="#a1d99b", edgecolor="#555555", label="Clean / Moderate (AQI <= 100)"),
        Patch(facecolor="#fecc5c", edgecolor="#555555", label="Moderate Smoke / USG (101-150 AQI)"),
        Patch(facecolor="#f03b20", edgecolor="#555555", label="Severe Smoke / Unhealthy (151-200 AQI)"),
        Patch(facecolor="#bd0026", edgecolor="#555555", label="Extreme Smoke (AQI > 200)"),
        Patch(facecolor="#e0e0e0", edgecolor="#555555", label="Missing AQI")
    ]
    ax.legend(handles=legend_elements, loc="upper center", bbox_to_anchor=(0.5, -0.2),
              ncol=3, frameon=True, fontsize=8)
    
    ax.set_title("Wildfire Smoke Exposure Timeline and AQI Severity Bins", fontsize=12, fontweight="bold", pad=15)
    
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "event_aqi_timeline_heatmap.png", bbox_inches="tight", dpi=300)
    plt.close()

def create_key_total_calls_coefficient():
    print("Generating key total calls coefficient plot...")
    # Map the estimates from outputs/regression_coefficients.csv
    # Variable: Moderate, Severe, Extreme
    # Estimates and 95% CIs
    categories = [
        "Moderate Smoke (USG: 101-150 AQI)",
        "Severe Smoke (Unhealthy: 151-200 AQI)",
        "Extreme Smoke (Extreme: AQI > 200)"
    ]
    coefs = [1.734208, -7.362886, -9.355795]
    ci_lower = [-3.521678, -13.277679, -16.00567]
    ci_upper = [6.990094, -1.448093, -2.705919]
    
    fig, ax = plt.subplots(figsize=(8, 4), dpi=300)
    
    # Vertical line at 0
    ax.axvline(0, color="#666666", linestyle="--", linewidth=1)
    
    # Errors (distance from coefficient)
    xerr = [[coefs[i] - ci_lower[i] for i in range(3)], [ci_upper[i] - coefs[i] for i in range(3)]]
    
    # Plot coefficients
    ax.errorbar(coefs, np.arange(3), xerr=xerr, fmt="o", color="#bd0026", 
                ecolor="#333333", capsize=6, elinewidth=1.5, markeredgecolor="#333333",
                markersize=8)
    
    # Text labels with values
    for i in range(3):
        sig_str = "*" if coefs[i] < 0 and ci_upper[i] < 0 else ""
        ax.text(coefs[i], i + 0.15, f"{coefs[i]:.2f} (95% CI: {ci_lower[i]:.2f} to {ci_upper[i]:.2f}){sig_str}", 
                va="bottom", ha="center", fontsize=8.5, fontweight="semibold", color="#333333")
        
    ax.set_yticks(np.arange(3))
    ax.set_yticklabels(categories, fontsize=9.5, fontweight="semibold")
    ax.set_xlabel("Estimated Impact on Daily Calls per Supervisor District", fontsize=10, labelpad=10)
    ax.set_title("Headline Impact of Wildfire Smoke Severity on Daily CAD Calls\n(Three-Bin Pooled Panel Specification with 95% CIs)", 
                 fontsize=11.5, fontweight="bold", pad=15)
    
    ax.set_ylim(-0.5, 2.5)
    ax.set_xlim(-20, 10)
    ax.invert_yaxis()
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#cccccc')
    ax.spines['bottom'].set_color('#cccccc')
    ax.grid(True, axis="x", linestyle=":", alpha=0.6)
    
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "key_total_calls_coefficient.png", bbox_inches="tight", dpi=300)
    plt.close()

def create_robustness_matrix_total_calls():
    print("Generating robustness matrix for total calls...")
    # We will build a visual table/grid showing the sign and significance across different models
    # Models:
    # 1. Three-Bin Baseline (Model A)
    # 2. Two-Bin Full Sample (Model B2)
    # 3. Two-Bin + Weather (Model C)
    # 4. Exclude 2020 (Model 2)
    # 5. Pre-COVID (Model 4)
    # 6. LOO: Exclude Sep 2020 Orange Sky (Model 5a)
    # 7. LOO: Exclude Oct 2020 Re-burn Smoke (Model 5b)
    # 8. LOO: Exclude Nov 2018 Camp Fire (Model 5c)
    
    models = [
        "Model A: Three-Bin Baseline",
        "Model B2: Two-Bin Baseline",
        "Model C: Two-Bin + Weather",
        "Model 2: Exclude All 2020",
        "Model 4: Pre-COVID (2017-18)",
        "Model 5a: LOO Exclude Orange Sky",
        "Model 5b: LOO Exclude Re-burn",
        "Model 5c: LOO Exclude Camp Fire"
    ]
    
    # Columns: Moderate/USG, Severe/Unhealthy+, Extreme/Unhealthy+
    # Cell values: (coef, p_value, is_combined)
    # For Two-bin models, Severe and Extreme are both Unhealthy+
    matrix_data = [
        # (Moderate, Severe, Extreme)
        [(1.73, 0.517, False), (-7.36, 0.015, False), (-9.36, 0.006, False)], # Model A
        [(1.75, 0.514, False), (-7.73, 0.006, True), (-7.73, 0.006, True)],   # Model B2 (Unhealthy+)
        [(-2.85, 0.331, False), (-5.94, 0.024, True), (-5.94, 0.024, True)],  # Model C (Unhealthy+)
        [(-3.80, 0.267, False), (-5.86, 0.107, False), (-12.10, 0.010, False)],# Exclude 2020
        [(-3.56, 0.298, False), (-4.81, 0.176, False), (-11.92, 0.009, False)],# Pre-COVID
        [(-0.38, 0.896, False), (-7.69, 0.013, False), (-9.37, 0.012, False)], # LOO Orange Sky
        [(0.20, 0.942, False), (-6.85, 0.017, False), (-9.54, 0.011, False)],  # LOO Reburn
        [(1.61, 0.517, False), (-9.54, 0.005, False), (-7.61, 0.082, False)]   # LOO Camp Fire
    ]
    
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    ax.axis('off')
    
    # Draw custom grid table
    nrows = len(models)
    ncols = 3
    
    # Header cells
    col_headers = ["Moderate / USG\n(101-150 AQI)", "Severe / Unhealthy\n(151-200 AQI)", "Extreme Smoke\n(AQI > 200)"]
    
    # Column widths
    row_height = 0.8
    y_start = 8.0
    
    # Colors
    # Significant negative (p < 0.05): deep teal/blue
    # Marginally significant negative (p < 0.1): light teal/blue
    # Non-significant negative (p >= 0.1): very light blue
    # Non-significant positive (p >= 0.1): very light red/gray
    
    def get_cell_color(coef, p, is_comb):
        if coef < 0:
            if p < 0.05:
                return "#2c7fb8" # Sig neg
            elif p < 0.1:
                return "#7fcdbb" # Marginally sig neg
            else:
                return "#edf8b1" # Non-sig neg
        else:
            return "#f7fcb9" # Non-sig pos (all pos are non-sig)
            
    # Draw headers
    ax.text(0.5, y_start + 0.5, "Specification / Model Variant", ha="left", va="center", fontsize=9.5, fontweight="bold")
    for j in range(ncols):
        ax.text(5.5 + j*2.0, y_start + 0.5, col_headers[j], ha="center", va="center", fontsize=9.5, fontweight="bold")
        
    # Draw horizontal line under headers
    ax.plot([0.5, 10.0], [y_start + 0.1, y_start + 0.1], color="#333333", lw=1.5)
    
    for i in range(nrows):
        y_pos = y_start - (i + 1) * row_height
        # Model label
        ax.text(0.5, y_pos + row_height/2, models[i], ha="left", va="center", fontsize=9, fontweight="semibold")
        
        for j in range(ncols):
            coef, p, is_comb = matrix_data[i][j]
            cell_color = get_cell_color(coef, p, is_comb)
            
            # Draw rect for cell
            rect = patches.Rectangle((4.5 + j*2.0, y_pos + 0.05), 1.9, row_height - 0.1, 
                                     facecolor=cell_color, edgecolor="#cccccc", lw=0.5)
            ax.add_patch(rect)
            
            # Print values inside cell
            sig_stars = ""
            if p < 0.01:
                sig_stars = "***"
            elif p < 0.05:
                sig_stars = "**"
            elif p < 0.1:
                sig_stars = "*"
                
            display_text = f"{coef:.2f}{sig_stars}"
            if is_comb:
                display_text += "\n[Unhealthy+]"
                
            ax.text(5.45 + j*2.0, y_pos + row_height/2, display_text, ha="center", va="center", 
                    fontsize=8.5, fontweight="semibold", color="#333333")
            
        # Draw thin separator line
        ax.plot([0.5, 10.0], [y_pos, y_pos], color="#e0e0e0", lw=0.5)
        
    # Add title and color legend
    ax.text(5.25, 9.2, "Robustness Matrix: Estimated Wildfire Smoke Coefficients for Total Daily Calls", 
            ha="center", va="center", fontsize=12, fontweight="bold")
    
    # Legend at the bottom
    legend_y = y_start - (nrows + 1) * row_height - 0.4
    ax.text(0.5, legend_y, "* p < 0.1, ** p < 0.05, *** p < 0.01", fontsize=8, color="#555555")
    
    # Legend color boxes
    ax.add_patch(patches.Rectangle((4.5, legend_y - 0.1), 0.4, 0.25, facecolor="#2c7fb8", edgecolor="#cccccc", lw=0.5))
    ax.text(5.0, legend_y, "Significant Neg. (p < 0.05)", va="center", fontsize=8)
    
    ax.add_patch(patches.Rectangle((7.0, legend_y - 0.1), 0.4, 0.25, facecolor="#7fcdbb", edgecolor="#cccccc", lw=0.5))
    ax.text(7.5, legend_y, "Marginal Neg. (p < 0.1)", va="center", fontsize=8)
    
    ax.add_patch(patches.Rectangle((9.5, legend_y - 0.1), 0.4, 0.25, facecolor="#edf8b1", edgecolor="#cccccc", lw=0.5))
    ax.text(10.0, legend_y, "Non-Sig. Neg.", va="center", fontsize=8)
    
    ax.add_patch(patches.Rectangle((11.5, legend_y - 0.1), 0.4, 0.25, facecolor="#f7fcb9", edgecolor="#cccccc", lw=0.5))
    ax.text(12.0, legend_y, "Non-Sig. Pos.", va="center", fontsize=8)
    
    plt.xlim(0, 13.5)
    plt.ylim(legend_y - 0.5, 9.5)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "robustness_matrix_total_calls.png", bbox_inches="tight", dpi=300)
    plt.close()

def create_dv_redaction_diagram():
    print("Generating DV redaction diagram...")
    fig, ax = plt.subplots(figsize=(10, 4), dpi=300)
    ax.axis('off')
    
    # Flow diagram tracking domestic violence redaction pipeline
    box_props = dict(boxstyle="round,pad=0.5", facecolor="#fff2e6", edgecolor="#ff9933", lw=1.5)
    warn_props = dict(boxstyle="round,pad=0.5", facecolor="#ffe6e6", edgecolor="#ff3333", lw=1.5)
    
    ax.text(1.5, 2.0, "1. Sensitive CAD Call\n(Domestic Violence)", ha="center", va="center", bbox=box_props, fontsize=9.5)
    ax.text(4.5, 2.0, "2. Coordinate Redaction\n(Socrata CAD Privacy Policy)", ha="center", va="center", bbox=box_props, fontsize=9.5)
    ax.text(7.5, 2.0, "3. Supervisor District\nmapped to 'UNKNOWN'", ha="center", va="center", bbox=warn_props, fontsize=9.5)
    ax.text(10.5, 2.0, "4. Dropped from Panel\n(Only Districts 1-11 Kept)", ha="center", va="center", bbox=warn_props, fontsize=9.5)
    ax.text(13.5, 2.0, "5. Zero Variance in Panel\n(Omitted Coefficients)", ha="center", va="center", bbox=warn_props, fontsize=9.5)
    
    # Connect them with arrows
    for i in range(4):
        ax.annotate("", xy=(3.0 + i*3.0, 2.0), xytext=(2.0 + i*3.0, 2.0), 
                    arrowprops=dict(arrowstyle="->", color="#ff9933", lw=2))
        
    ax.text(7.5, 2.8, "Logical Diagram of Domestic Violence Call Redaction Flow", 
            ha="center", va="center", fontsize=11, fontweight="bold", color="#333333")
    
    plt.xlim(0, 15.0)
    plt.ylim(0.5, 3.2)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "dv_redaction_diagram.png", bbox_inches="tight", dpi=300)
    plt.close()

def main():
    os.makedirs(PLOTS_DIR, exist_ok=True)
    create_pipeline_diagram()
    create_panel_aqi_bin_distribution()
    create_event_aqi_timeline_heatmap()
    create_key_total_calls_coefficient()
    create_robustness_matrix_total_calls()
    create_dv_redaction_diagram()
    print("All visual assets successfully generated!")

if __name__ == "__main__":
    main()
