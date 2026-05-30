# Experiment Organization

## Goal
Keep every pilot run retraceable, comparable, and easy to audit. Each empirical trial should live in a separate experiment folder named by its dataset, geography, time window, and purpose.

Shared reusable code belongs in `src/`. Canonical raw downloads that can be reused across experiments belong in `source_data/`. Experiment-specific interim/processed outputs, metadata, plots, notebooks, and memos belong under `experiments/<experiment_id>/`.

## Folder naming convention

Use this pattern:

```text
experiments/<city>_<start-date>_<end-date>_<short-purpose>/
```

Examples:

```text
experiments/sf_2024-01-01_2024-03-04_aqi_pilot/
experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/
experiments/sf_2020-09-01_2020-09-30_orange_sky_sensitivity/
```

Rules:
- Dates use ISO format: `YYYY-MM-DD`.
- Use lowercase letters, numbers, hyphens, and underscores only.
- The folder name should encode the exact time window.
- Do not overwrite old experiment folders. Create a new folder for a revised window or design.

## Required experiment layout

Each experiment folder should use:

```text
experiments/<experiment_id>/
  README.md
  config.json
  data/
    raw/
    interim/
    processed/
  metadata/
    download_log.json
    schema_report.json
    run_manifest.json
    audit_report.json
  plots/
  notebooks/
  memo.md
```

`data/raw/` should not become a duplicate source archive. Prefer storing canonical reusable downloads in `source_data/` and writing `metadata/source_references.json` inside the experiment.

## Required `config.json` fields

```json
{
  "experiment_id": "sf_2020-08-01_2020-10-15_wildfire_smoke",
  "city": "san_francisco",
  "cad_dataset_id": "2zdj-bwza",
  "start_date": "2020-08-01",
  "end_date": "2020-10-15",
  "shock_type": "wildfire_smoke",
  "aqi_year": 2020,
  "event_dates": {
    "orange_sky_day": "2020-09-09",
    "event_window_start": "2020-09-10",
    "event_window_end": "2020-09-14"
  },
  "description": "San Francisco CAD/DV descriptive event-window pilot around the September 2020 wildfire-smoke episode."
}
```

## Experiment index

Maintain `experiments/INDEX.md` as the human-readable registry. Each entry should include:
- experiment id;
- objective;
- date window;
- input datasets;
- key outputs;
- run status;
- audit status;
- main caveat.

## Reproducibility expectations

Every experiment must be runnable from its config or clearly document why it is not.

Each experiment must record:
- source URLs and query parameters;
- source-data cache paths or a reason why the raw file was experiment-specific;
- download timestamps;
- row counts;
- file hashes for major inputs and outputs;
- package/runtime versions;
- acceptance-test status;
- privacy status;
- causal-language status.

Before an experiment is sent to Codex for final audit or to web AIs for
brainstorming, run `src/check_project_harness.py` and the experiment-specific
audit script.

## Privacy rule

Raw public 911/CAD notes may exist only in an experiment's `data/raw/` or `data/interim/` folders when necessary for processing. Processed outputs, plots, notebooks, memos, and HTML summaries must not expose full raw notes.

## Current recommended experiments

```text
experiments/sf_2024-01-01_2024-03-04_aqi_pilot/
experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/
```

The existing root-level `data/`, `notebooks/`, and memo files are the first pilot output. Future work should prefer the experiment folder layout.
