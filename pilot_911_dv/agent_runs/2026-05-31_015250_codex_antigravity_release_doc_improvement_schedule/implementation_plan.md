# Goal Description

The release package `sf_wildfire_smoke_public_safety_aqi` requires documentation improvements and portability repairs to streamline external academic and peer review. This plan translates the user's 2026-05-31 brainstorm into concrete, reviewer-oriented documentation edits that resolve local path dependencies, clarify dataset integration and panel design, detail the v0.2 to v0.3 hybrid classification pipeline, mathematically define the Workload Index v3, and provide a clear reviewer roadmap.

---

## User Review Required

> [!IMPORTANT]
> **Portability vs. Absolute Paths**: We will replace all hardcoded absolute paths `C:\Users\zhuyw\anaconda3\python.exe` in `report/index.md` and `notebooks/reviewer_reproduce_and_explore.ipynb` with generic portable commands. A clear, visible notice will be added instructing reviewers to run these commands in their local active environment or replace `python` with their local executable path if necessary.

> [!NOTE]
> **Dataset Merging vs. Separation**: The brainstorm concerns how the four public-safety datasets are used. The implementation plan details how they are *intentionally kept separate* in parallel daily panels rather than merged into a single pooled database (which would introduce severe selection and spatial suppression biases). We will add a graphical/textual roadmap to clarify this parallel architecture.

---

## Open Questions

> [!NOTE]
> **Notebook Implementation**: Should the documentation edits to `notebooks/reviewer_reproduce_and_explore.ipynb` be implemented directly by Antigravity in the next execution turn, or should we delegate them to an external workhorse agent (e.g., Cline) via detailed instructions?
> *Recommendation*: Antigravity should write the detailed text edits first, and can perform the edits directly since they are narrow markdown cell changes in the notebook. If Cline is used, treat Cline as an external workhorse agent and return only a copy-pasteable text prompt for the user to send externally.

---

## Proposed Changes

### Reviewer Orientation and Navigation (Roadmap)

#### [MODIFY] [index.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/index.md)
- Replace `C:\Users\zhuyw\anaconda3\python.exe` in the verification instructions with a portable `python` or active environment instruction.
- Expand the Report Inventory and Quick Reference mapping to act as a more comprehensive "reviewer quick map" that visually explains the roles of the four data sources and how they connect to the reports and notebooks.

---

### Dataset Integration and Denominator Tiers

#### [MODIFY] [01_full_cad_classification_and_workload_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/01_full_cad_classification_and_workload_report.md)
- **Section 2 (Data Sources)**: Add a dedicated subsection detailing the **Four Public-Safety Datasets Integration Roadmap**. Explain why CAD, PD Incidents, RIPA Stops, and Use of Force are kept separate in parallel panels (to avoid spatial redaction and sample mismatch distortions) rather than combined into a single registry, and describe how they act as robustness checks.
- **Section 5 (Denominator Tiers)**: Elaborate on how the daily district-day panel is built, detailing how supervisor districts are assigned and why Tier B is the preferred specification (excluding on-view admin records).

#### [MODIFY] [reviewer_reproduce_and_explore.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb)
- **Section 5 (Denominator Tiers)**: Insert a detailed Markdown explanation and markdown table/flow diagram showing the four public-safety datasets' roles, how they are processed in parallel, and how the v0.2 to v0.3 scale-up expands the active denominator.

---

### v0.2 to v0.3 Hybrid Classification Pipeline and NLP Reproducibility

#### [MODIFY] [01_full_cad_classification_and_workload_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/01_full_cad_classification_and_workload_report.md)
- **Section 4 (v0.3 Hybrid Pipeline)**: Add a comprehensive description of the hybrid architecture.
  - Track 1 (NLP Classification via DeepSeek-V4-Flash) for text-available records ($N = 43,222$), and Track 2 (Deterministic CAD Dictionary Fallback) for missing/redacted records ($N = 112,119$).
  - Explain how the dictionary resolves first-order operational classes deterministically while keeping domestic
    violence labels protected: dictionary fallback does not create DV-positive labels and does not recover suppressed narratives.
  - Clarify the NLP reproducibility and uncertainty controls: prompt versioning, cached label reuse to prevent API drift, uncertainty flags (`unclassifiable_code_context`, `possibly_sensitive_suppressed`, `insufficient_text` reasons), and how external reviewers can run the pipeline with their own API keys while relying on the checked-in cache for historical record-of-truth comparisons.

#### [MODIFY] [reviewer_reproduce_and_explore.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb)
- **Section 6 (Classification)**: Insert an intuitive explanation of the Track 1 / Track 2 hybrid strategy and the reproducibility protocol (versioned prompts, caching, API portability).

---

### Workload Index v3 Derivation and Code Paths

#### [MODIFY] [01_full_cad_classification_and_workload_report.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/01_full_cad_classification_and_workload_report.md)
- **Section 6 (Main Workload Finding)**: Add the mathematical algebraic derivation of the Workload Index v3, showing how the five subindices are calculated:
  - **Volume**: Call count.
  - **Complexity**: Discretionary calls ratio.
  - **Delay**: Median received-to-dispatch time.
  - **Documentation**: Text availability rate.
  - **Geographic**: Shannon entropy of call distribution.
  - Show how each subindex is standardized to z-scores against seasonal controls, and how the composite is computed as the equally-weighted mean.
  - Link these subindices directly to the code implementation scripts: `pilot_911_dv/src/build_workload_v3_fullcad_v03.py` and `build_workload_v3_fullcad_v03_sensitivity.py`.

#### [MODIFY] [reviewer_reproduce_and_explore.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb)
- **Section 7 (Workload Index Reconstruction)**: Add detailed algebraic definitions and code references mapping the subindices to the actual loading of `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/outputs/workload_v3_fullcad_v03_by_window.csv` and the district-hour panel dataframe produced by `build_workload_v3_fullcad_v03.py`.

---

### Reviewer Verification Portability

#### [MODIFY] [reviewer_reproduce_and_explore.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb)
- **Section 10 (Reviewer Verification Checklist)**: Replace `C:\\Users\\zhuyw\\anaconda3\\python.exe` with `python` or `/path/to/python` and add an environment setup note for the reviewer.

---

## Verification Plan

### Automated Tests
- Run release package output checking:
  ```powershell
  cd pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi
  python src/check_release_outputs.py
  ```
- Run project-level harness checks:
  ```powershell
  cd <RA_Topic workspace root>
  python pilot_911_dv/src/check_project_harness.py
  ```
- Run full test suite:
  ```powershell
  cd <RA_Topic workspace root>
  python -m pytest pilot_911_dv/tests/
  ```

### Manual Verification
- Scan touched markdown files for forbidden backslash-parenthesis or backslash-bracket LaTeX math delimiters. Make sure only dollar-sign delimiters are used.
- Verify no raw CAD notes or confidential keys are included in any modified documents or notebooks.
