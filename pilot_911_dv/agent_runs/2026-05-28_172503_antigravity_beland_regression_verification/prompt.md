The implementation is complete. Here is a summary of deliverables and findings:

## Created Files

### 1. `pilot_911_dv/src/build_historical_exposure_bins.py`
- Loads EPA daily PM2.5/AQI for SF (2017-2024) from cached ZIP files
- Defines four exposure bins: Clean/Moderate (AQI <= 100, reference), Moderate USG (101-150), Severe Unhealthy+ (>=151), Extreme (>200)
- Reads six historical smoke events from the existing event registry
- Loads CAD data from cached Socrata segments for 2017-2021 (~1.4M records)
- Drops raw note columns (`call_type_original_notes`, `call_type_final_notes`) before any aggregation
- Maps structured dispatch codes to 14 first-order operational classes
- Computes district-day aggregates: total calls, call-class counts, high-discretion share, onview rate, unclassifiable rate, median/winsorized dispatch/onscene/closure delays

**Output**: `district_day_exposure_panel.csv` - 4,587 district-day observations (11 districts x varying days) across 6 events
- AQI bin distribution: 3,278 clean, 121 moderate, 198 severe, 44 extreme district-days

### 2. `pilot_911_dv/src/run_beland_panel_regression.py`
- Estimates pooled events panel: $Y_{e,i,t} = \sum_k \beta_k \cdot \text{bin}_{k,e,t} + \alpha_i + \lambda_{\text{dow}} + \theta_{\text{event}} + \varepsilon$
- Standard errors clustered at the `date` level
- Tests 25 outcomes (13 primary safety-production, 12 negative controls, 3 DV appendix)
- Generates coefficient plots for primary, control, and appendix layers

Check the results from Cline.
