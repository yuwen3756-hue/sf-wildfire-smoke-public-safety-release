# Actions

1. Audited the release package after Antigravity's weather-control Model C handoff.
2. Verified that the actual Markdown files use valid UTF-8; apparent mojibake was a PowerShell display issue.
3. Found and repaired release inconsistencies:
   - canonical `smoke_aqi_robustness_*` outputs were stale and missing Model C;
   - coefficient output incorrectly marked Model C rows as `weather_controls_included = False`;
   - public reports, notebook, and checker still referenced legacy `beland_*` paths;
   - stale legacy files contained local Windows paths.
4. Patched `src/run_smoke_aqi_panel_regression.py` so reruns generate canonical `smoke_aqi_*` outputs and correct Model C metadata.
5. Regenerated the smoke-AQI regression and robustness outputs.
6. Removed legacy `beland_*` output/plot files from the release package surface.
7. Updated `report/index.md`, `report/reproduction_methodology_guide.md`, `report/index.html`, notebook references, `check_release_outputs.py`, and `release_manifest.json`.
8. Ran release, project, privacy/path, delimiter, and pytest validation checks.
