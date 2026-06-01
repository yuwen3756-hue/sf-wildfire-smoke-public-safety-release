# SF Wildfire Smoke and Public Safety — Reviewer Landing Page

**Package:** `sf_wildfire_smoke_public_safety_aqi`
**Date:** 2026-05-30
**Version:** v1.4.0

Welcome to the reviewer landing page for the San Francisco wildfire-smoke public-safety AQI release package. This page provides a fast navigation map to the three core reports, the reproduction notebook, and the supporting data and outputs.

---

## Visual Overview

- **[Report Overview Diagram](report_overview_diagram.html)** - A compact visual map of the research question, data streams, v0.3 classification architecture, core workload finding, historical panel results, limitations, and next directions.

## Report Inventory

| #   | Report                                                                                               | Focus                                                                                                                                                                                                                                                                                                                                                                                         | Primary Audience                 |
| --- | ---------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------- |
| 1   | **[Full CAD Classification and Workload Report](01_full_cad_classification_and_workload_report.md)** | Orange Sky micro-dynamics, v0.2-to-v0.3 text-availability correction, hybrid NLP/CAD classification scale-up, composite workload index, and PASSING CALL/administrative sensitivity analysis. Integrates four public-safety datasets (CAD, PD Incidents, RIPA Stops, Use of Force) as **parallel supervisor-district/day panels** to avoid spatial redaction and sample mismatch distortions. | Professor / senior reviewer      |
| 2   | **[Methods and Reproduction Guide](02_methods_and_reproduction_guide.md)**                           | Econometric design, panel structure, fixed-effects specification, rank deficiency, standard-error clustering, robustness-test architecture, and reproducibility pathways. Each dataset stream is estimated as an independent panel regression; streams serve as mutual robustness checks.                                                                                                     | Methods reviewer / replicator    |
| 3   | **[Historical AQI Panel and Robustness Report](03_historical_aqi_panel_and_robustness.md)**          | 2017–2021 six-event supervisor-district panel regression results, main coefficient tables, robustness checks (2-bin vs 3-bin, date vs area clustering, COVID sensitivity, weather controls), visualization references, and substantive interpretation.                                                                                                                                        | General reviewer / policy reader |

## Reproduction Notebook

The guided replication and visual EDA dashboard is located at:

- **[`notebooks/reviewer_reproduce_and_explore.ipynb`](../notebooks/reviewer_reproduce_and_explore.ipynb)** — The consolidated replication and exploration notebook. It reproduces all primary, alternative, and robustness models, contains a full reconstructed Workload Index v3 derivation, and includes an interactive sensitivity analysis appendix.

## Key Output Files

| Output | Path |
|--------|------|
| Processed district-day exposure panel | `data/processed/district_day_exposure_panel.csv` |
| Primary regression coefficients | `outputs/regression_coefficients_primary.csv` |
| Robustness coefficients (8 models) | `outputs/smoke_aqi_robustness_coefficients.csv` |
| COVID sensitivity coefficients | `outputs/covid_sensitivity_coefficients.csv` |
| Regression coefficient plots | `plots/smoke_aqi_regression_primary.png`, `plots/smoke_aqi_regression_overview.png` |
| Robustness comparison plots | `plots/smoke_aqi_robustness_total_calls.png`, `plots/smoke_aqi_robustness_timing_outcomes.png` |
| Release manifest with file hashes | `metadata/release_manifest.json` |
| Report inventory (old-to-new path map) | `metadata/report_inventory.json` |

## Quick Reference: Questions to Report Sections

| Question | Report Section | Notebook Section | Output File |
|---|---|---|---|
| Do severe smoke days reduce reported CAD calls? | Full CAD Report Section 7 | [Notebook Section 8: Historical Panel Regression](../notebooks/reviewer_reproduce_and_explore.ipynb) | `outputs/regression_coefficients_primary.csv` |
| Why are the four public-safety datasets not merged? | Full CAD Report Section 2.5 | [Notebook Section 5: Aggregation and Denominator Tiers](../notebooks/reviewer_reproduce_and_explore.ipynb) | — |
| How does the hybrid NLP/dictionary pipeline work? | Full CAD Report Section 4.1 | [Notebook Section 6: Classification Taxonomy](../notebooks/reviewer_reproduce_and_explore.ipynb) | — |
| How is the Workload Index v3 derived? | Full CAD Report Section 6.1 | [Notebook Section 7: Workload Index Reconstruction](../notebooks/reviewer_reproduce_and_explore.ipynb) | `outputs/workload_v3_fullcad_v03_sensitivity_by_window.csv` |
| Are results robust to weather? | Methods Section 5 | [Notebook Section 9: Robustness Checks](../notebooks/reviewer_reproduce_and_explore.ipynb) | `outputs/smoke_aqi_robustness_coefficients.csv` |
| Is COVID driving the pattern? | Historical Panel Section 12 | [Notebook Section 9: Robustness Checks](../notebooks/reviewer_reproduce_and_explore.ipynb) | `outputs/covid_sensitivity_coefficients.csv` |
| How was text-availability bias corrected? | Full CAD Report Sections 3-4 | [Notebook Section 6: Classification Taxonomy](../notebooks/reviewer_reproduce_and_explore.ipynb) | — |
| What is the panel structure and identification strategy? | Methods Sections 2-3 | [Notebook Section 5: Aggregation and Denominator Tiers](../notebooks/reviewer_reproduce_and_explore.ipynb) | — |
| Are DV outcomes interpretable at the district level? | Full CAD Report Section 7.6 | [Notebook Section 4: Redactions & Privacy](../notebooks/reviewer_reproduce_and_explore.ipynb) | — |
| What are the main limitations? | Full CAD Report Section 9 | [Notebook Section 4: Redactions & Privacy](../notebooks/reviewer_reproduce_and_explore.ipynb) | — |
| How do results compare to prior pollution-policing literature? | Historical Panel Section 10 | [Notebook Section 9: Robustness Checks](../notebooks/reviewer_reproduce_and_explore.ipynb) | — |
| How were robustness models estimated? | Methods Section 5 | [Notebook Section 9: Robustness Checks](../notebooks/reviewer_reproduce_and_explore.ipynb) | `outputs/smoke_aqi_robustness_spec_manifest.json` |

## Verification

To verify the release package integrity, run:

From the **release package root directory** (`sf_wildfire_smoke_public_safety_aqi/`), run:

```bash
python src/check_release_outputs.py
```

> Replace `python` with your local Python executable if needed (for example, `<path-to-python>`).

Full project-level validation (harness, tests, and release outputs) is described in the package `README.md`.

---

*This landing page and all linked reports use public, redacted/suppressed 911/CAD call data. All language is descriptive and non-causal. No raw CAD notes, API keys, or spatial identifiers for sensitive calls are exposed.*
