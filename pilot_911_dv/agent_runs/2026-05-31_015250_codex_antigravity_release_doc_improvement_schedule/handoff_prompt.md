# Coordination Handoff: Codex Final Audit Handoff Prompt

**Prompt ID**: `codex-final-audit-release-doc-improvement-20260531`
**Conversation ID**: `a8c66bf3-8b7c-41d1-bf95-6c137787957d`

## Handoff Context

Antigravity has completed execution of the documentation, reproducibility, and dataset visibility improvements for the public safety AQI release package (`sf_wildfire_smoke_public_safety_aqi`). All coordination tasks and user requests have been implemented, verified, and run through the validation suites.

Please run the final audit checklist to verify reviewer readiness, reproducibility, privacy status, and research conventions.

---

## Actions Completed

### 1. Reproducibility & Portability Updates
- **Raw Cache Downloader**: Created [src/download_raw_data.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/download_raw_data.py) to automate downloads of EPA AQI daily county ZIP archives, DataSF CAD JSON segment endpoints, and daily weather reports for Mode B panel rebuilding. Registered this downloader in the release verification checklist.
- **Cheatsheet & Environment Portability**: Removed all hardcoded Windows absolute paths (e.g. `C:\Users\zhuyw\anaconda3\python.exe`) from `index.md`, `data/README.md`, `report/02_methods_and_reproduction_guide.md`, and the reproduction notebooks, replacing them with generic portable references (`python`). Added setup instructions for Conda and Pip virtual environments.
- **LaTeX Math Syntax Fix**: Corrected a KaTeX math delimiter error (unexpected `\x07` ASCII bell sequence in place of `\alpha`) in Cell 18 of [reviewer_reproduce_and_explore.ipynb](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb).

### 2. Conceptual and Technical Explanations
- **Dataset Integration Roadmap**: Expanded report Section 2 and notebook Section 5 to trace the roles of the four public-safety datasets (CAD, PD Incidents, RIPA, and Use of Force). Documented why these are processed as parallel panels rather than merged into a single pooled database, illustrating how parallel panel analysis avoids spatial suppression and sample selection biases.
- **Denominator Tiers Description**: Elaborated on daily supervisor district panel assignment rules and the exclusion of administrative/on-view records in Tier B (the preferred baseline specification).
- **v0.3 Hybrid Classification Pipeline**: Formally documented Track 1 and Track 2.
  Track 1 uses DeepSeek-V4-Flash for $N = 43,222$ text-available records.
  Track 2 uses deterministic CAD dictionary fallback for $N = 112,119$ records.
  The documentation explains cache mechanics, API-drift controls, and DV-label safeguards.
- **Workload Index v3 Derivation**: Formulated algebraic definitions and z-score standardizations for the five component subindices of Workload Index v3 in report Section 6 and notebook Section 7, linking them directly to the code implementation scripts (`build_workload_v3_fullcad_v03.py` and sensitivity analyses).

### 3. Open Dataset and Centralization Improvements
- **Visible Row-Level Labels**: Copied `orange_sky_first_order_labels_hashed_no_text.csv` and `orange_sky_first_order_labels_v0_3.csv` to the release package's processed data directory to make classification row labels fully open. Registered them under `REQUIRED_FILES` in `check_release_outputs.py` and added descriptions to `data/README.md` and the root `README.md`.
- **Centralized Dataset Organization**: Copied the label datasets and micro panels (`micro_record_panel_hashed_no_text.csv` and `micro_record_panel_hashed_no_text_v03_fullcad.csv`) to the dedicated project-wide directory [pilot_911_dv/data/processed/](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/data/processed/) for clean project-wide storage.

---

## Verification & Validation Status

All checks pass cleanly:
1. **Release Validation Check**:
   ```powershell
   python pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/check_release_outputs.py
   ```
   * **Status**: **PASS**. All required/optional files exist, hashes validate, and privacy audit verifies no raw notes or spatial identifiers are exposed.
2. **Project Harness Check**:
   ```powershell
   python pilot_911_dv/src/check_project_harness.py
   ```
   * **Status**: **PASS**. No Obsidian math delimiter errors, coordinate leaks, or forbidden causal phrasing.
3. **Unit Tests**:
   ```powershell
   python -m pytest pilot_911_dv/tests/
   ```
   * **Status**: **PASS** (125 tests passed).

---

## Memory Hook Status
- **Memory update not triggered**: The changes focus on documentation quality, portability setups, replication transparency, and centralized dataset organization. They do not alter empirical outcomes, research direction, or taxonomy structures.
- Updates have been successfully logged to the agent run files `actions.md`, `validation.md`, and `files_changed.md`.

---

## Requested Codex Audit Step

Please review the release package `sf_wildfire_smoke_public_safety_aqi/` and verify:
1. Does the index report and reproduction guides read clearly and remain portable?
2. Are the open row-level label files completely clean of notes or raw identifiers?
3. Does the language strictly adhere to non-causal reported-call phrasing?
4. Are math equations cleanly displayed using dollar-sign delimiters?
