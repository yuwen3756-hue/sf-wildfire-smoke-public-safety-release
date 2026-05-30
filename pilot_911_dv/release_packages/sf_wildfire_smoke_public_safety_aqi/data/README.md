# Data Directory

This directory contains the processed panel dataset and metadata for the San Francisco wildfire-smoke AQI public-safety analysis.

## Contents

- `processed/district_day_exposure_panel.csv` — The primary supervisor-district/day exposure-bin panel (4,587 observations) pooled across six historical wildfire-smoke events (2017–2021).
- `metadata/source_references.json` — Source-data provenance, privacy status, and usage notes.

## Reproducibility Modes

### Mode A: Processed-Panel Reproduction (Recommended)

The included panel CSV is ready for immediate regression reproduction:

```bash
python src/run_smoke_aqi_panel_regression.py
jupyter notebook notebooks/reviewer_reproduce_and_explore.ipynb
```

No raw-data downloads are required. All regression outputs (coefficients, model summaries, diagnostic plots) are regenerated from the packaged CSV.

### Mode B: Raw-Cache Rebuild

To rebuild the panel from raw source caches, you need:

1. **Socrata CAD JSON cache** (`pilot_911_dv/source_data/socrata/sf_2zdj-bwza/`) — San Francisco Police Department incident reports for 2017–2021.
2. **EPA AQI daily ZIP archives** (`pilot_911_dv/source_data/epa_aqi/daily_aqi_by_county/`) — County-level PM2.5 AQI for San Francisco County (code 075), 2017–2021.

With raw caches in place, run:

```bash
python src/build_historical_exposure_bins.py
```

This rebuilds `data/processed/district_day_exposure_panel.csv`. Then run `src/run_smoke_aqi_panel_regression.py` to regenerate all tables and plots.

## Panel Description

The `district_day_exposure_panel.csv` contains:

- **Unit of observation**: Supervisor district × date, pooled across 6 historical smoke events
- **11 Supervisor Districts** (1–11) per day
- **Temporal windows**: 30 days pre-event, event duration, 30 days post-event per event
- **AQI exposure bins**: clean/moderate (AQI ≤ 100), moderate smoke USG (101–150), severe smoke unhealthy (151–200), extreme smoke (>200)
- **Safety-production outcomes**: total calls, call-type class counts, on-view initiated calls, dispatch/closure timing metrics, high-discretion/unclassifiable shares
- **Fixed effect identifiers**: event label, supervisor district, day-of-week, month-year

### Privacy

- No raw CAD call notes or narrative text are included
- No spatial coordinates or exact addresses are included
- Structured DV call counts are zero at the supervisor-district level because public Socrata CAD suppresses spatial identifiers for sensitive calls
- See `metadata/source_references.json` for full privacy documentation