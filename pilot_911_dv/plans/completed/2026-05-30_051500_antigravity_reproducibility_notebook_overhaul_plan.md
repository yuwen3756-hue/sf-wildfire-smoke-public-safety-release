# Implementation Plan: Reviewer Reproduction Notebook and Reusable Pipeline Refactor

Rework the public-safety wildfire-smoke exposure release package (`pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/`) from a static report bundle into a reviewer-facing reproducibility and data-exploration package.

This plan details the overall 3-pass strategy and focuses explicitly on implementing **Pass 1: Data Samples and Source Catalog**.

## User Review Required

> [!IMPORTANT]
> **Data Privacy Policy (Rule 911):** 
> To protect individual privacy and prevent credentials leakage, the release package must never contain raw CAD notes (e.g. `call_type_original_notes`, `call_type_final_notes`), API tokens, exact addresses, or precise coordinates for sensitive cases.
> We will extract **privacy-safe event-window samples** from the official Socrata datasets for the September 2020 Orange Sky event window.
>
> **Files to be Added in Pass 1:**
> - `data/metadata/source_catalog.json` (dataset IDs, URLs, query params, schemas, and privacy rules).
> - `data/metadata/source_queries.json` (exact event-window SoQL parameters).
> - `report/source_data_guide.md` (reviewer documentation for DataSF sources).
> - `src/build_reviewer_sample_data.py` (script to generate safe raw extracts from cached files).
> - `metadata/safe_sample_privacy_audit.json` (JSON confirmation listing dropped/retained columns).

---

## Proposed Schedule & Phased Approach

We will execute this overhaul in three distinct passes to ensure validation checks pass at every stage:

1. **Pass 1 (Current Focus):** Data Samples and Source Catalog (Phase 1, 3, and 4).
2. **Pass 2:** Reusable Mini-Library Refactoring (Phase 2).
3. **Pass 3:** Reviewer Notebook and Report Integration (Phase 5 and 6).

---

## Pass 1 Detailed Changes (Data Samples & Source Catalog)

### 1. Metadata and Catalogs

#### [NEW] `data/metadata/source_catalog.json`
This JSON catalog describes the four Socrata datasets used:
- CAD Closed Calls (`2zdj-bwza`)
- SFPD Incident Reports (`wg3w-h783`)
- RIPA Stop Data (`ubqf-aqzw`)
- Use of Force (`hrt5-562g`)

For each dataset, it logs:
- Dataset name, official Socrata ID, and DataSF landing page URL.
- Key analysis columns.
- Fields dropped for privacy (e.g., narrative notes, coordinates, address details).
- Temporal coverage range.

#### [NEW] `data/metadata/source_queries.json`
Logs exact SoQL query parameters used to pull the September 2020 Orange Sky event window (2020-09-10 to 2020-09-15) plus the 30-day pre/post buffers (2020-08-11 to 2020-10-15).

#### [NEW] `report/source_data_guide.md`
A human-readable markdown guide for reviewers explaining:
- The distinction between dispatch-level CAD data, officer-filed Incident Reports, police stops (RIPA), and Use of Force (UOF) layers.
- The administrative boundaries (e.g. why CAD data is the most complete representation of dispatch workload, while Incident Reports capture only documented crimes).
- Clarification of the privacy-redaction logic applied to raw notes.

### 2. Processing Scripts

#### [NEW] `src/build_reviewer_sample_data.py`
A script designed to load raw cached datasets for the September 2020 Orange Sky window, redact unsafe columns, and generate:
- **Sample Extracts:** Small 100-row samples of what raw Socrata data looks like, saved under `data/official_samples/`.
- **Event-Window Extracts:** Complete event-window datasets (2020-08-11 to 2020-10-15) for all four sources, saved under `data/event_window_extracts/` with privacy-redactions applied.

**Privacy-Redaction Rules implemented in code:**
- **Caching:** Prefer existing cached files under `pilot_911_dv/source_data/socrata/`. Do not re-download if a matching cache exists.
- **Identifiers:** For all sample and event-window extracts, create or preserve only privacy-safe row identifiers. Direct identifiers such as `cad_number`, `incident_number`, stop IDs, officer IDs, subject IDs, and exact incident IDs must be dropped or replaced with stable hashed IDs.
- **Salt for Hashing:** For hashed identifiers, use a release-specific salt stored as a hardcoded public constant in the script, not a secret. The hash is for traceability within the release, not for security. Do not use raw IDs in the output.
- **CAD (`2zdj-bwza`):** Drop `call_type_original_notes`, `call_type_final_notes`, `address`, `intersection_name`, `cad_number`, `latitude`, `longitude`. CAD structured code/description fields (like `call_type_original_desc` and `call_type_final_desc`) may be retained; raw narrative note fields must be dropped.
- **Incidents (`wg3w-h783`):** Drop `incident_description`, `intersection`, `latitude`, `longitude`, `row_id`, and `incident_number` (or replace it with a stable hashed ID).
- **RIPA (`ubqf-aqzw`):** Drop direct stop/person identifiers and any free-text fields. Keep only structured, aggregate-safe fields.
- **Use of Force (`hrt5-562g`):** Drop officer names, officer IDs, subject identifiers, incident identifiers, exact locations, and free-text fields. Keep only date, district, broad force category, and aggregate-safe structured fields.

#### [NEW] `metadata/safe_sample_privacy_audit.json`
A JSON report written by the extraction script confirming which fields were dropped. It will list:
- Source file and output file path.
- Columns kept and columns dropped.
- Row count, SHA-256 hash, and privacy status.

*Note: The script must print a final summary mini-table to stdout containing: `output_file | rows | columns | size_mb | required_or_optional | privacy_status` to aid review.*

### 3. Registry and Manifest Updates

#### [MODIFY] `metadata/release_manifest.json`
Registers all newly added files, their sizes, and SHA-256 hashes.
*Note: Before registering event-window extracts as `REQUIRED_FILES`, report row counts and file sizes. If any file is too large for a lightweight reviewer package, register it as optional and document it in `release_manifest.json`.*

#### [MODIFY] `src/check_release_outputs.py`
Adds the new files to `REQUIRED_FILES` so they are strictly verified during tests.

#### [MODIFY] `README.md`
Documents the updated directory layout and explains the new reproduction data assets.

---

## Verification Plan

### Automated Verification
Run the following checks from the project root:
1. Validate project conventions (Obsidian math, language):
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
   ```
2. Verify all package tests still pass:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
   ```
3. Run release package check (including manifest updates and privacy checks):
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/src/check_release_outputs.py
   ```

### Manual Verification
- Confirm that the generated CSV extracts inside `data/official_samples/` and `data/event_window_extracts/` do not contain notes, addresses, coordinates, or credentials.
