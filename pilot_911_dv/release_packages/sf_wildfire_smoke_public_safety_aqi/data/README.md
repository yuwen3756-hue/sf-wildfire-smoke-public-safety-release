# Data Directory

This directory contains the processed panel dataset and metadata for the San Francisco wildfire-smoke AQI public-safety analysis.

## Contents

- `processed/district_day_exposure_panel.csv` — The primary supervisor-district/day exposure-bin panel (4,587 observations) pooled across six historical wildfire-smoke events (2017–2021).
- `processed/orange_sky_first_order_labels_hashed_no_text.csv` — Row-level NLP classifications (43,222 records) for the text-available subset from the v0.2 model, with all sensitive text and spatial identifiers hashed/redacted.
- `processed/orange_sky_first_order_labels_v0_3.csv` — Full row-level panel classifications (155,341 records) from the v0.3 hybrid classifier combining NLP and dictionary fallbacks.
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

To rebuild the panel from raw source caches, you can download and configure them automatically by running:

```bash
python src/download_raw_data.py
```

This script automatically downloads:
1. **Socrata CAD JSON segments** for 2017–2024 from DataSF (saved under `source_data/socrata/sf_2zdj-bwza/`).
2. **EPA AQI daily ZIP archives** for 2017–2024 (saved under `source_data/epa_aqi/daily_aqi_by_county/`).
3. Optional NOAA SFO Airport weather daily summaries (saved under `source_data/noaa_weather/USW00023234/`).

Once the raw cache download is complete, compile the processed panel from scratch:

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