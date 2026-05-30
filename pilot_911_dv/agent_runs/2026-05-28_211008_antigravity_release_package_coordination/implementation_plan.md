# Implementation Plan: Visual Report Upgrade for sf_wildfire_smoke_public_safety_aqi

This plan coordinates upgrading the release package report from a text-heavy format into a visually guided research presentation containing flowcharts, heatmaps, coefficient summaries, and matrix layouts.

## User Review Required

> [!IMPORTANT]
> - Upgrade files: `report/index.md`, `report/index.html`, `report/reproduction_methodology_guide.md`.
> - Avoid "Beland" branding in any public filenames, titles, or plot labels.
> - Ensure all LaTeX math delimiters strictly use Obsidian-safe format (`$...$` and `$$...$$`).
> - Cline will be delegated to generate visual assets and integrate them.
> - Multimodal review (or layout inspect) is required before final handoff.

## Proposed Changes

### 1. Visual Assets to be Generated

We will delegate to Cline the creation of a python script `src/generate_visual_report_assets.py` to compile:
* **`plots/pipeline_diagram.png`**: Flowchart of raw Socrata CAD + EPA AQI + NOAA Weather → regressing → outputs.
* **`plots/panel_aqi_bin_distribution.png`**: Breakdown of 4,587 district-days across Moderate, Severe, Extreme, and missing AQI.
* **`plots/event_aqi_timeline_heatmap.png`**: Heatmap with 6 historical smoke events on the y-axis, calendar dates on the x-axis, and exposure bins as colors.
* **`plots/key_total_calls_coefficient.png`**: Simplified headline chart displaying Moderate/Severe/Extreme coefficients and 95% CIs for CAD call counts.
* **`plots/robustness_matrix_total_calls.png`**: Visual comparison matrix across the 3-bin, 2-bin (B2), weather control (C), COVID checks, and leave-one-out models.
* **`plots/dv_redaction_diagram.png`**: Logical flowchart detailing the spatial redaction to "UNKNOWN" district mapping, explaining the exact zero variance.

### 2. Report Layout Enhancements

* **`report/index.md`**: Place the panel snapshot and AQI heatmap early in Section 2. Place the headline CAD coefficient plot and mechanism panel near the results and interpretation sections.
* **`report/reproduction_methodology_guide.md`**: Insert the pipeline diagram, DV redaction diagram, and robustness matrix in their respective methodology/limitations/robustness sections to explain identification and econometric decisions.
* **`report/index.html`**: Ensure generated HTML embeds these PNGs with clean visual hierarchy.

## Verification Plan

### Automated Tests
Run:
1. `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/generate_visual_report_assets.py`
2. `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/check_release_outputs.py`
3. `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py`
4. `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/`

Verify that no path leakage (e.g., `OneDrive`, `RA_Topic`), no "Beland" naming, and no raw notes are exposed.
Confirm Obsidian math delimiters are strictly correct.
