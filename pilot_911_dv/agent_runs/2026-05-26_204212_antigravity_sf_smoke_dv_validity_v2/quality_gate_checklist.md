# Quality Gate Checklist: SF Smoke-DV Measurement Validity Pack v2

The coordinator (Antigravity) and senior auditor (Codex) must verify this checklist before the validity pack is marked complete.

## 1. Data Integrity and Sourcing

- [ ] All input files trace back to `pilot_911_dv/source_data/` (e.g., Socrata CAD cache, EPA AQI annual ZIP files).
- [ ] No public raw data is duplicated outside of `source_data/`.
- [ ] A complete `metadata/source_references.json` exists, mapping every dataset to its cache path.
- [ ] The `metadata/run_manifest.json` correctly logs all output file hashes and sizes.

## 2. Privacy Check

- [ ] No processed data files or report outputs contain raw note text values or raw note columns; schema references (e.g. references to the column name `call_type_original_notes` in metadata/documentation) are allowed.
- [ ] No individual addresses or personal identifying information are exposed.

## 3. Markdown Formatting (Obsidian delimiters)

- [ ] Inline math equations use single dollar sign delimiters: `$...$`.
- [ ] Display math equations use double dollar sign delimiters: `$$...$$`.
- [ ] No `\(` or `\[` delimiters exist in any of the experiment `.md` or `.ipynb` files (i.e., files under `experiments/` and `src/`). Instructional references to these forbidden forms in this planning document are explicitly exempted from the scan.

## 4. Research Language Standards

- [ ] The terms `domestic violence`, `DV`, and `RO` are referred to as "reported calls" or "reporting behavior," not true incidence.
- [ ] No causal claims are made.
- [ ] The following forbidden causal phrases are completely absent:
  - `smoke caused`
  - `treatment effect`
  - `causal impact`
  - `effect of smoke on dv`
  - `dv incidence fell`
  - `dv incidence rose`

## 5. Statistical Consistency

- [ ] The V-scores, pre-means, event-means, and post-means are mathematically consistent between the `historical_event_registry.csv`, `memo.md`, and `README.md`.
- [ ] Matched placebo distributions are generated from at least 30 windows, and empirical percentiles are correctly calculated.
- [ ] Text availability and missingness diagnostics match between raw counts and aggregated shares.

## 6. Execution and Verification Harnesses

- [ ] All unit tests pass when running:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
  ```
- [ ] The project harness check passes:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
  ```
- [ ] The v2 audit script passes with zero warnings:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_dv_validity_v2.py
  ```
