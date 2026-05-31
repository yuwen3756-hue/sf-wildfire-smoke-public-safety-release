# Results Checklist

## Data Coverage

| Check | Expected | Found | Source File | Status |
|---|---:|---:|---|---|
| v0.2 text-available records | 43,222 | 43,222 | `data/processed/orange_sky_first_order_labels_hashed_no_text.csv` | PASS |
| v0.3 full CAD records | 155,341 | 155,341 | `data/processed/orange_sky_first_order_labels_v0_3.csv` | PASS |
| v0.3 missing-text/dictionary-fallback records | 112,119 | N/A | `classification_source` column not in CSV | SKIP |
| Panel rows (district-day aggregated) | 4,587 | 4,587 | `data/processed/district_day_exposure_panel.csv` | PASS |
| Tier A denominator | 155,341 | N/A | Panel is aggregated (4,587 rows); Tier A label file confirmed 155,341 | PASS (indirect) |
| Tier B denominator | 122,690 | N/A | Requires `notes_nonmissing_rate` derivation from v0.3 label file | SKIP |
| Tier C denominator | 122,549 | N/A | Not directly checkable from included panel | SKIP |
| Tier D denominator | 116,518 | N/A | Not directly checkable from included panel | SKIP |

## Orange Sky Workload Findings

| Check | Expected | Found | Source File | Status |
|---|---:|---:|---|---|
| Event composite workload index (Tier B) | ~0.057 SD | N/A | `workload_v3_fullcad_v03_by_window.csv` NOT in outputs | FAIL |
| Event mean daily call volume (Tier B) | ~1,633.0 | N/A | Same missing file | SKIP |
| Pre-event mean daily call volume (Tier B) | ~1,714.1 | N/A | Same missing file | SKIP |
| Post-event mean daily call volume (Tier B) | ~1,720.8 | N/A | Same missing file | SKIP |
| Seasonal-control mean (Tier B) | ~1,634.5 | N/A | Same missing file | SKIP |

## Historical AQI Panel Regression

| Check | Expected | Found | Source File | Status |
|---|---:|---:|---|---|
| Severe smoke total_calls coefficient | ~-7.36 | -7.3629 | `outputs/regression_coefficients_primary.csv` | PASS |
| Severe smoke p-value | ~0.0148 | 0.014846 | `outputs/regression_coefficients_primary.csv` | PASS |
| Extreme smoke total_calls coefficient | ~-9.36 | -9.3558 | `outputs/regression_coefficients_primary.csv` | PASS |
| Extreme smoke p-value | ~0.0060 | 0.005958 | `outputs/regression_coefficients_primary.csv` | PASS |
| n_observations | 4,587 | 4,587 | `outputs/regression_coefficients_primary.csv` | PASS |
| r_squared_adj | ~0.918 | 0.918192 | `outputs/regression_coefficients_primary.csv` | PASS |
| n_clusters | 347 | 347 | `outputs/regression_coefficients_primary.csv` | PASS |
| Extreme smoke PD Incidents coefficient | ~-3.46 | N/A | Not in primary CSV; would need separate panel output | SKIP |
| Extreme smoke PD Incidents p-value | ~0.0013 | N/A | Same | SKIP |

## Robustness Models

| Check | Expected | Found | Source File | Status |
|---|---:|---:|---|---|
| Model A Date - severe smoke coef | -7.3629 | -7.3629 | `outputs/smoke_aqi_robustness_coefficients.csv` | PASS |
| Model A Date - extreme smoke coef | -9.3558 | -9.3558 | `outputs/smoke_aqi_robustness_coefficients.csv` | PASS |
| Model A Area cluster - severe | -7.3629 | -7.3629 | `outputs/smoke_aqi_robustness_coefficients.csv` | PASS |
| Model A Area cluster - extreme | -9.3558 | -9.3558 | `outputs/smoke_aqi_robustness_coefficients.csv` | PASS |
| 4 model families present | 4 | 4 | Model A (3-bin), B (strict 2-bin), B2 (full 2-bin), C (weather) | PASS |
| 22 outcome variables | 22 | 22 | All call-type, timing, and share outcomes | PASS |

## Summary

- **PASS**: 14 checks
- **FAIL**: 1 check (workload v3 output file missing)
- **SKIP**: 8 checks (not directly verifiable from included outputs)