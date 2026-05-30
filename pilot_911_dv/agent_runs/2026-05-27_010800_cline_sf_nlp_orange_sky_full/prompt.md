# Cline NLP Marginal-Value Trial Prompt

## Task
Add concurrent API support (ThreadPoolExecutor) and --event-filter CLI argument to `build_sf_nlp_marginal_value_trial.py` for the Orange Sky full run.

## Context
- Previous runs were sequential, causing 250-record NLP runs to take 5-10 minutes
- Concurrent workers will speed up API calls by ~10x
- Event filtering needed to run specific smoke events only

## Specific Instructions
1. Add imports: `ThreadPoolExecutor`, `as_completed`, `Lock`
2. Add thread-safe cache lock for concurrent writes
3. Refactor `run_nlp()` to use `ThreadPoolExecutor` with configurable workers
4. Add `--event-filter` argument to filter events by label substring
5. Add `--n-workers` argument (default 10)
6. Pass `n_workers` through to `run_nlp()`
7. Execute full event window run with 40-record sample
8. Run audit and project harness checks
