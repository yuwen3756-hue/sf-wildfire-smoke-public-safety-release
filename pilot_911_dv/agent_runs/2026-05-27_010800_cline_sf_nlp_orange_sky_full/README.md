# Agent Run: SF NLP September 2020 Orange Sky Full-Scale Trial

**Agent:** Cline (Workhorse Implementer)
**Started:** 2026-05-27 01:08:00 (America/Toronto)
**Purpose:** Full-scale NLP classification for the September 2020 Orange Sky event window

## Objectives

1. Add `--event-filter` CLI argument to filter event list
2. Implement ThreadPoolExecutor concurrency for OpenRouter API calls (10-20 workers)
3. Execute full event window classification (up to 20,000 records)
4. Run audit and project harness validation
5. Report results and adjudicate Case A/B/C/D

## Changes

- `pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py`:
  - Added `--event-filter` argument
  - Modified `run_nlp()` to use concurrent API calls
  - Added graceful error handling with `api_error` reason code
