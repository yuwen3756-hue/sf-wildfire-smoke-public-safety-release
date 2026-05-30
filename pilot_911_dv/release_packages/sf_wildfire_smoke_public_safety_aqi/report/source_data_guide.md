# Source Data Guide: San Francisco Public-Safety Wildfire-Smoke Analysis

**Package:** `sf_wildfire_smoke_public_safety_aqi`
**Version:** v1.4.0
**Date:** 2026-05-30

This guide explains the four public-safety data layers from DataSF used in the wildfire-smoke exposure analysis, how they differ, and what privacy-redaction rules govern the released extracts. For the canonical metadata catalogs and query logs, see:

- `data/metadata/source_catalog.json` — dataset IDs, landing pages, column maps, and privacy filters
- `data/metadata/source_queries.json` — exact SoQL query parameters used to extract the September 2020 Orange Sky event window

---

## 1. The Four Data Layers

San Francisco publishes police data through its Socrata open data portal across four distinct operational layers. Each layer captures a different stage of the public-safety production function, and reviewers should be aware of the conceptual differences between them.

### 1.1 CAD Closed Calls (Socrata ID: `2zdj-bwza`)

**What it is:** The Computer-Aided Dispatch (CAD) database records every call for service dispatched to or handled by SFPD. Each row represents a dispatch event: a citizen calls 911, the call-taker classifies it and assigns a priority, and units are dispatched (or the call is resolved without dispatch). CAD is the most complete operational representation of the *daily dispatch workload* the department manages.

**Key characteristics:**
- Covers the full dispatch pipeline: received → dispatched → arrived on-scene → closed.
- Includes call-type classifications assigned by the call-taker (original) and potentially updated after investigation (final).
- On-View Flag: `true` means the officer initiated the call proactively (e.g., observed a violation and self-dispatched); `false` means a civilian called in.
- Priority and disposition codes indicate urgency and final resolution.

**What it is NOT:** CAD does not document whether a crime actually occurred—it documents that a dispatch event was created and how it was resolved. A CAD noise-complaint call and a CAD assault call are both dispatch events; whether the assault is substantiated as a crime requires an incident report (see below).

**Privacy in the public version:** The City of San Francisco suppresses all spatial identifiers—supervisor district, police district, neighborhood label, and street coordinates—for calls classified under domestic violence, sexual assault, and child abuse. Structured DV call counts are zero at the district level in the released panel because all DV calls are routed to an `"UNKNOWN"` spatial category. DV analysis requires city-wide aggregates or access to unredacted administrative data.

**Released extracts:**
- `data/official_samples/cad_100row_sample.csv` — 100-row preview illustrating raw CAD schema
- `data/event_window_extracts/cad_orange_sky_2020.csv` — Complete September 2020 event window (2020-08-11 to 2020-10-15, ~128,000 rows). Columns dropped: `call_type_original_notes`, `call_type_final_notes`, `address`, `intersection_name`, `latitude`, `longitude`. Direct identifier `cad_number` replaced with stable hashed ID using release-specific public salt.

### 1.2 SFPD Incident Reports (Socrata ID: `wg3w-h783`)

**What it is:** Officer-filed incident reports documenting substantiated crimes, arrests, and investigations. If a CAD assault call is investigated and determined to be an actual aggravated assault, an incident report is generated. Not every CAD call produces an incident report, and a single incident report may amalgamate multiple related CAD events.

**Key characteristics:**
- Incident category hierarchy: broad categories (e.g., Assault, Theft, Vandalism) and subcategories.
- Report type distinguishes initial reports from supplemental or follow-up filings.
- Incident reports are filed after investigation, so there is a lag between the dispatch event and the report date.

**What it is NOT:** Incident reports capture a subset (40-60%) of CAD events—situations resolved on-scene without formal documentation, unfounded complaints, and administrative calls typically do not generate incident numbers. Incident counts should not be treated as a prorated subset of CAD counts.

**Privacy:** Incident descriptions, intersections, coordinates, and direct identifiers (`incident_number`, `cad_number`, `incident_id`) are dropped or replaced with stable hashed IDs in released extracts.

**Released extracts:**
- `data/official_samples/incidents_100row_sample.csv`
- `data/event_window_extracts/incidents_orange_sky_2020.csv` — ~19,600 rows

### 1.3 RIPA Stop Data (Socrata ID: `ubqf-aqzw`)

**What it is:** Officer-initiated stops documented under California's Racial and Identity Profiling Act (AB 953). RIPA mandates standardized reporting of all police stops including perceived demographics, reason for stop, and outcome (warning, citation, arrest).

**Key characteristics:**
- `is_stop_response_to_call = false` for officer-initiated proactive stops (the norm); `true` if the stop was in response to a dispatcher call.
- Includes perceived race/ethnicity, gender, age, and LGBTQ status fields, which are structured, not free-text.
- Stop outcomes range from warning to custodial arrest.

**What it is NOT:** RIPA stops are a subset of police-civilian contacts. Consensual encounters, purely visual surveillance, and incidents where an officer does not detain a subject are not counted as RIPA stops.

**Privacy:** DOJ record IDs, person numbers, unique identifiers, and location fields are dropped. Only structured aggregate-safe fields are retained.

**Released extracts:**
- `data/official_samples/ripa_100row_sample.csv`
- `data/event_window_extracts/ripa_orange_sky_2020.csv` — ~5,100 rows

### 1.4 Use of Force (Socrata ID: `hrt5-562g`)

**What it is:** SFPD use-of-force incidents documented per departmental policy. Categories include firearm, impact weapon, chemical agent, K-9, takedown, and other physical force types. Subject and officer demographics are recorded.

**Key characteristics:**
- Very sparse: only ~160 records in the 65-day Orange Sky event window.
- Includes `force_effective` flag indicating whether force achieved the intended compliance.
- Subject and officer race/gender are categorical fields.

**What it is NOT:** Too sparse for district-level panel regression analysis. Included for transparency and full-data reproducibility.

**Privacy:** Officer names, officer IDs, subject names, subject IDs, incident identifiers, locations, and free-text descriptions are dropped. Only date, district, force category, and aggregate-safe demographic fields are retained.

**Released extracts:**
- `data/official_samples/uof_100row_sample.csv`
- `data/event_window_extracts/uof_orange_sky_2020.csv` — ~160 rows

---

## 2. Administrative Boundaries and Spatial Aggregation

San Francisco's public safety datasets use two spatial hierarchies:

| Level | Unit | Count | Use in Analysis |
|:------|:-----|:------|:----------------|
| Supervisor District | Numeric 1-11 | 11 | Primary spatial unit for historical panel regression (2017-2021) |
| Police District | Named (Mission, Tenderloin, Central, etc.) | 10 | Used in Orange Sky micro-dynamics hourly panel; coverage is inconsistent in pre-2020 CAD extracts |

The regression analysis uses supervisor districts because they are consistently populated across all historical smoke events from 2017 to 2021 in the public CAD feed. Police-district identifiers exhibit inconsistent coverage in pre-2020 data and are reserved for the single-event Orange Sky micro-dynamics analysis where coverage is complete.

**Spatial redaction boundary:** For calls classified under domestic violence, sexual assault, and child abuse, the City of San Francisco suppresses all spatial identifiers including both supervisor district and police district. These calls are aggregated at the city-wide level but excluded from district-level analyses. This is a structural constraint of public CAD data, not an analysis design choice.

---

## 3. Event-Window Design: September 2020 Orange Sky

The September 2020 Orange Sky event is the richest single smoke episode in the study period, with the highest density of extreme-AQI days (AQI > 200). The event-window extracts cover:

- **Core event dates:** 2020-09-10 to 2020-09-15 (6 days of heavy wildfire smoke from the August Complex, SCU Lightning Complex, and other Northern California fires)
- **Pre-event buffer:** 2020-08-11 to 2020-09-09 (30 days before core event)
- **Post-event buffer:** 2020-09-16 to 2020-10-15 (30 days after core event)
- **Total extraction window:** 65 days

This design ensures that each event window contains its own clean-air reference period (pre- and post-event days) within the same season, minimizing seasonal confounding.

---

## 4. Privacy and Reproducibility

### 4.1 What is NOT in the Released Extracts

The following field categories are excluded from all released extracts:

- **Raw narrative notes** (e.g., `call_type_original_notes`, `call_type_final_notes`, `incident_description`)
- **Exact spatial coordinates** (latitude, longitude, address, intersection)
- **Direct personal identifiers** (officer names, officer IDs, subject names, subject IDs)
- **API credentials or access tokens**

### 4.2 Hashed Identifiers

Where a stable row identifier is needed for traceability, a release-specific SHA-256 hashing approach is used. Direct identifiers (`cad_number`, `incident_number`, `incident_id`) are replaced with hashed values computed using a public, hardcoded salt constant. The hash allows a reviewer to verify that a specific record appears consistently across extracts (e.g., that a cad_number appears in both the sample and the event-window extract) without exposing the raw identifier.

The salt is a public constant stored in `src/build_reviewer_sample_data.py` and intended for data-linkage traceability within the release, not for security.

### 4.3 Verification

Run the release package integrity check:

```bash
python src/check_release_outputs.py
```

This verifies that all required files are present, that their SHA-256 hashes match the manifest, and that no privacy-violating fields are present in released CSVs.

---

## 5. How to Reproduce from Raw Socrata Sources

If you have access to the raw cached source JSON files under `pilot_911_dv/source_data/socrata/`, you can regenerate all extracts:

```bash
python src/build_reviewer_sample_data.py
```

This script:
1. Loads cached JSON files for the Orange Sky event window.
2. Applies column-level redactions (drops notes, coordinates, direct identifiers).
3. Generates 100-row samples and full event-window CSVs.
4. Produces `metadata/safe_sample_privacy_audit.json`.

To download fresh data from DataSF (requires internet access and may be rate-limited):

1. Visit the dataset landing pages listed in `data/metadata/source_catalog.json`.
2. Use the SoQL query parameters recorded in `data/metadata/source_queries.json`.
3. Export as CSV or JSON; save under `source_data/socrata/`.

---

*This guide describes public, redacted/suppressed 911/CAD call data. It contains no raw CAD call notes, no API keys, and no credentials. All language is descriptive and non-causal.*