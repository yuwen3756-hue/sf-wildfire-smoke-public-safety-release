# Actions

- Run: `2026-05-26_234715_codex_sf_nlp_marginal_value_trial`
- Status: Completed

1. Created a standalone supplement builder at `pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py`.
2. Created experiment folder `pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial/`.
3. Reused cached SF Socrata CAD files and the v2 smoke-event registry.
4. Ran a zero-call dry run, fixed merge and performance issues, then ran a capped 40-record OpenRouter/DeepSeek classification pass.
5. Wrote aggregate outputs, hashed-label cache, plots, audit JSON, manifest, README, config, and a short memo.
6. Ran privacy scans, project harness, and full test suite.
7. Added controlled operational classes for not-classifiable records and wrote `nlp_not_classifiable_control_classes.csv`.
8. Added Antigravity and Cline handoff prompts for the next hierarchy-guided scale-up.
