# Open Questions

1. **Workload Index v3 output file** — `outputs/workload_v3_fullcad_v03_by_window.csv` is referenced in `report/index.md` Quick Reference table but is not listed in the Key Output Files table. Was this file removed from the release, or is it missing?

2. **NLP-adjacent notebook sections** — The consolidated notebook contains Sections 6 (Classification Taxonomy) and 7 (Workload Index Reconstruction) that reference NLP outputs. A non-NLP reviewer may need guidance on which sections to skip.

3. **Environment portability** — The `environment.yml` file exists but a reviewer on Windows may need `venv\Scripts\activate` instead of `source venv/bin/activate`. The README correctly notes this, but the conda path may be clearer for reproducibility.

4. **src/ inventory discrepancy** — The README lists 3 src files but 8+ exist (including check_release_outputs.py, download_raw_data.py, generate_report_html.py, etc.). The full inventory is not documented.

5. **`__pycache__` and checkpoint hygiene** — Need to verify none exist inside the release package (pending Step 6).