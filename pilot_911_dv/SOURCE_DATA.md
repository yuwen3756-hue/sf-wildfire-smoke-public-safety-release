# Source Data Cache

## Purpose
Avoid re-downloading the same raw public datasets for every experiment. Experiments should reference or derive from a shared source-data cache whenever possible.

The project now has three separate layers:

```text
source_data/   canonical raw downloads shared across experiments
experiments/   experiment-specific slices, panels, plots, notebooks, memos
agent_runs/    agent/subagent work logs and audit trails
```

## Recommended layout

```text
pilot_911_dv/source_data/
  README.md
  INDEX.md
  socrata/
    sf_2zdj-bwza/
      2020/
        manifest.json
        calls_2020-08-01_2020-10-15.json
      2024/
        manifest.json
        calls_2024-01-01_2024-03-04.json
  epa_aqi/
    daily_aqi_by_county/
      2020/
        manifest.json
        daily_aqi_by_county_2020.zip
      2024/
        manifest.json
        daily_aqi_by_county_2024.zip
```

## Policy

- Do not automatically re-download data if a matching source-data file exists with the same query signature.
- Raw source downloads live in `source_data/`.
- Experiments may write derived, filtered, or cleaned files under their own `data/interim/` and `data/processed/`.
- Experiment `data/raw/` should contain either small experiment-specific extracts, `SOURCE_POINTERS.json`, or nothing if metadata clearly references `source_data/`.
- Every source-data file needs a manifest with source URL, query parameters, download timestamp, row count, file size, hash, downloader script, and API-limit notes.

## Query signature

For Socrata downloads, define a cache hit by:

```text
dataset_id + where clause + order clause + selected columns + row limit policy
```

For EPA downloads, define a cache hit by:

```text
source URL + year + file hash
```

## Experiment references

Each experiment should include `metadata/source_references.json`, for example:

```json
{
  "sf_cad_source": {
    "source_cache_path": "../../source_data/socrata/sf_2zdj-bwza/2020/calls_2020-08-01_2020-10-15.json",
    "query_signature": "2zdj-bwza|2020-08-01..2020-10-15|received_datetime ASC|all-columns|all-rows",
    "source_manifest": "../../source_data/socrata/sf_2zdj-bwza/2020/manifest.json"
  },
  "epa_aqi_source": {
    "source_cache_path": "../../source_data/epa_aqi/daily_aqi_by_county/2020/daily_aqi_by_county_2020.zip",
    "source_manifest": "../../source_data/epa_aqi/daily_aqi_by_county/2020/manifest.json"
  }
}
```

## Current issue

The 2020 smoke extension currently downloaded raw SF CAD and EPA AQI files into:

```text
experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/data/raw/
```

That works for this single run, but future sensitivity analyses should reuse a shared cache instead of re-downloading the same source files.
