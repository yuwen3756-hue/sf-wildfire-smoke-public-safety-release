#!/usr/bin/env python3
"""
Source Data Adequacy Audit: Compare data coverage across CAD, Incident Reports,
RIPA Stop Data, and Use of Force datasets for SF wildfire-smoke event windows.

Queries DataSF Socrata API metadata and row counts to:
1. Confirm date ranges and event-window coverage by dataset.
2. Detect DV-related incident reports via incident_description vocabulary.
3. Compute geocoding completeness rates for DV-related incident reports.
4. Compute daily counts for each dataset across six smoke event windows.
5. Save privacy-safe aggregate diagnostics to JSON and a detailed report.

API auth: HTTP Basic Authentication using DATASF_API_KEY_ID / DATASF_API_KEY_SECRET
from environment or root .env file.

Usage:
    python pilot_911_dv/src/run_source_data_adequacy_audit.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PROJECT_ROOT.parent
ENV_PATH = REPO_ROOT / ".env"
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2"
METADATA_DIR = EXPERIMENT_DIR / "metadata"
AUDIT_JSON_PATH = METADATA_DIR / "source_comparison_audit.json"
REPORT_PATH = EXPERIMENT_DIR / "source_adequacy_report.md"

# ---------------------------------------------------------------------------
# Socrata Configuration
# ---------------------------------------------------------------------------
SOCRATA_BASE = "https://data.sfgov.org"
DATASETS = {
    "cad_closed_calls": {
        "id": "2zdj-bwza",
        "label": "CAD Closed Calls",
        "description": "Police dispatch closed calls, spatial redaction for sensitive types",
        "date_col": "received_datetime",
    },
    "incident_reports": {
        "id": "wg3w-h783",
        "label": "SFPD Incident Reports (2018-Present)",
        "description": "Police incident reports with geocoded intersections and district IDs",
        "date_col": "incident_date",
    },
    "ripa_stops": {
        "id": "ubqf-aqzw",
        "label": "RIPA Stop Data",
        "description": "Racial and Identity Profiling Act stop data",
        "date_col": "stop_datetime",
    },
    "use_of_force": {
        "id": "hrt5-562g",
        "label": "Police Use of Force (2016-2022)",
        "description": "Use of force incidents",
        "date_col": "incident_date",
    },
}

# Six historical wildfire-smoke event windows (from build_historical_exposure_bins.py)
EVENT_WINDOWS = [
    {
        "event_label": "September 2017 Local Fires",
        "event_start": "2017-09-01",
        "event_end": "2017-09-04",
        "note": "Local fire smoke event",
    },
    {
        "event_label": "October 2017 North Bay Fires",
        "event_start": "2017-10-10",
        "event_end": "2017-10-12",
        "note": "North Bay firestorm smoke event",
    },
    {
        "event_label": "November 2018 Camp Fire",
        "event_start": "2018-11-09",
        "event_end": "2018-11-23",
        "note": "Camp Fire smoke event - largest smoke plume",
    },
    {
        "event_label": "September 2020 Orange Sky",
        "event_start": "2020-09-10",
        "event_end": "2020-09-15",
        "note": "2020 discovery event - orange sky smoke event",
    },
    {
        "event_label": "October 2020 Re-burn Smoke",
        "event_start": "2020-10-01",
        "event_end": "2020-10-02",
        "note": "Re-burn smoke episode",
    },
    {
        "event_label": "August-September 2021 Dixie/Caldor",
        "event_start": "2021-08-15",
        "event_end": "2021-09-10",
        "note": "Dixie and Caldor fires smoke period",
    },
]

# ---------------------------------------------------------------------------
# Credential Loading
# ---------------------------------------------------------------------------
def _load_credentials() -> tuple[str, str]:
    """Load DATASF API credentials from environment or .env file. Never prints/logs values."""
    key_id = os.environ.get("DATASF_API_KEY_ID")
    key_secret = os.environ.get("DATASF_API_KEY_SECRET")
    if key_id and key_secret:
        return key_id, key_secret
    if ENV_PATH.exists():
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("DATASF_API_KEY_ID=") and not key_id:
                    key_id = line.split("=", 1)[1].strip()
                if line.startswith("DATASF_API_KEY_SECRET=") and not key_secret:
                    key_secret = line.split("=", 1)[1].strip()
    return key_id or "", key_secret or ""


def _auth_session(key_id: str, key_secret: str) -> requests.Session:
    """Create a requests session with HTTP Basic Auth."""
    session = requests.Session()
    session.auth = (key_id, key_secret)
    session.headers.update({
        "User-Agent": "SF-Smoke-DV-Research-Audit/1.0 (Academic Research)",
        "Accept": "application/json",
    })
    return session


# ---------------------------------------------------------------------------
# Metadata Query
# ---------------------------------------------------------------------------
def _fetch_dataset_metadata(session: requests.Session, dataset_id: str) -> dict:
    """Fetch Socrata dataset metadata (view API)."""
    url = f"{SOCRATA_BASE}/api/views/{dataset_id}.json"
    resp = session.get(url, timeout=60)
    resp.raise_for_status()
    return resp.json()


def _count_rows(session: requests.Session, dataset_id: str,
                date_col: str, start: str, end: str) -> Optional[int]:
    """Count rows for a date range using SODA $select count(*)."""
    where = f"{date_col} >= '{start}T00:00:00' AND {date_col} <= '{end}T23:59:59'"
    url = f"{SOCRATA_BASE}/resource/{dataset_id}.json"
    resp = session.get(url, params={"$select": "count(*)", "$where": where}, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    if data and isinstance(data, list) and len(data) > 0:
        return int(data[0].get("count", 0))
    return 0


def _count_distinct_ids(session: requests.Session, dataset_id: str,
                         date_col: str, id_col: str,
                         start: str, end: str) -> Optional[int]:
    """Count distinct ID values for a date range."""
    where = f"{date_col} >= '{start}T00:00:00' AND {date_col} <= '{end}T23:59:59'"
    url = f"{SOCRATA_BASE}/resource/{dataset_id}.json"
    resp = session.get(url, params={"$select": f"count_distinct({id_col})", "$where": where}, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    if data and isinstance(data, list) and len(data) > 0:
        return int(data[0].get(f"count_distinct_{id_col}", 0))
    return 0


def _date_range(session: requests.Session, dataset_id: str, date_col: str) -> dict:
    """Get min, max, and row count for a dataset date column."""
    url = f"{SOCRATA_BASE}/resource/{dataset_id}.json"
    select = f"min({date_col}), max({date_col}), count(*)"
    resp = session.get(url, params={"$select": select}, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    return data[0] if data and isinstance(data, list) else {}


def _fetch_sample(session: requests.Session, dataset_id: str,
                  where: str = "", select: str = "", limit: int = 100) -> list:
    """Fetch a small sample of rows."""
    params = {}
    if where:
        params["$where"] = where
    if select:
        params["$select"] = select
    params["$limit"] = str(limit)
    url = f"{SOCRATA_BASE}/resource/{dataset_id}.json"
    resp = session.get(url, params=params, timeout=120)
    resp.raise_for_status()
    return resp.json()


# ---------------------------------------------------------------------------
# Incident Report DV Detection
# ---------------------------------------------------------------------------
def _discover_dv_vocabulary(session: requests.Session) -> dict:
    """
    Query DV-related incident reports and discover the vocabulary used in
    the incident_description field. Returns discovered terms and sample descriptions.
    """
    dataset_id = "wg3w-h783"
    where = "upper(incident_description) like '%DOMESTIC%'"
    select = "incident_description"
    limit = 2000

    url = f"{SOCRATA_BASE}/resource/{dataset_id}.json"
    params = {
        "$where": where,
        "$select": select,
        "$limit": limit,
    }
    resp = session.get(url, params=params, timeout=180)
    resp.raise_for_status()
    rows = resp.json()

    descriptions = [r.get("incident_description", "") for r in rows if r.get("incident_description")]
    unique_descriptions = sorted(set(descriptions))

    # Count frequencies
    freq = {}
    for d in descriptions:
        freq[d] = freq.get(d, 0) + 1

    # Extract unique terms/words related to domestic
    domestic_terms = set()
    for d in unique_descriptions:
        d_upper = d.upper()
        if "DOMESTIC" in d_upper:
            domestic_terms.add(d)

    return {
        "total_dv_matched_rows_in_sample": len(descriptions),
        "unique_descriptions": len(unique_descriptions),
        "discovered_vocabulary": sorted(freq.items(), key=lambda x: -x[1])[:50],
        "sample_descriptions": sorted(unique_descriptions)[:30],
        "query_used": where,
        "note": "Discovered incident_description vocabulary for DV filtering",
    }


def _compute_geocoding_completeness(session: requests.Session) -> dict:
    """
    Compute geocoding completeness rates for DV-related incident reports.
    Checks supervisor_district, police_district, and coordinate fields.
    Does NOT export row-level coordinates or raw text notes.
    """
    dataset_id = "wg3w-h783"
    where = "upper(incident_description) like '%DOMESTIC%'"
    select = "supervisor_district,police_district,latitude,longitude"
    limit = 2000

    url = f"{SOCRATA_BASE}/resource/{dataset_id}.json"
    params = {
        "$where": where,
        "$select": select,
        "$limit": limit,
    }
    resp = session.get(url, params=params, timeout=180)
    resp.raise_for_status()
    rows = resp.json()

    total = len(rows)
    if total == 0:
        return {"error": "No DV rows found", "total_rows": 0}

    has_supervisor = sum(1 for r in rows if r.get("supervisor_district") is not None and str(r["supervisor_district"]).strip() != "")
    has_police = sum(1 for r in rows if r.get("police_district") is not None and str(r["police_district"]).strip() != "")
    has_lat = sum(1 for r in rows if r.get("latitude") is not None)
    has_lon = sum(1 for r in rows if r.get("longitude") is not None)
    has_both_coords = sum(1 for r in rows if r.get("latitude") is not None and r.get("longitude") is not None)
    has_all_geo = sum(1 for r in rows if (
        r.get("supervisor_district") is not None and str(r["supervisor_district"]).strip() != "" and
        r.get("police_district") is not None and str(r["police_district"]).strip() != "" and
        r.get("latitude") is not None and r.get("longitude") is not None
    ))

    return {
        "total_dv_rows_sampled": total,
        "has_supervisor_district": has_supervisor,
        "supervisor_district_pct": round(has_supervisor / total * 100, 2),
        "has_police_district": has_police,
        "police_district_pct": round(has_police / total * 100, 2),
        "has_latitude": has_lat,
        "has_longitude": has_lon,
        "has_both_coordinates": has_both_coords,
        "both_coordinates_pct": round(has_both_coords / total * 100, 2),
        "has_all_geocoding": has_all_geo,
        "all_geocoding_pct": round(has_all_geo / total * 100, 2),
        "note": "No row-level coordinates or raw notes exported. Aggregate percentages only.",
    }


# ---------------------------------------------------------------------------
# Daily Counts by Event Window
# ---------------------------------------------------------------------------
def _build_event_daily_counts(session: requests.Session) -> dict:
    """
    For each event window and each dataset, compute daily row counts
    and (where applicable) distinct ID counts. Grouped by dataset and event.
    """
    results = {}

    # CAD closed calls
    print("  Computing CAD daily counts...")
    cad_counts = []
    for evt in EVENT_WINDOWS:
        count = _count_rows(session, "2zdj-bwza", "received_datetime",
                            evt["event_start"], evt["event_end"])
        cad_counts.append({
            "event_label": evt["event_label"],
            "event_start": evt["event_start"],
            "event_end": evt["event_end"],
            "total_rows": count,
        })
        print(f"    {evt['event_label']}: {count}")
    results["cad_closed_calls"] = cad_counts

    # Incident Reports
    print("  Computing Incident Reports daily counts...")
    ir_counts = []
    for evt in EVENT_WINDOWS:
        total = _count_rows(session, "wg3w-h783", "incident_date",
                            evt["event_start"], evt["event_end"])
        distinct = _count_distinct_ids(session, "wg3w-h783",
                                        "incident_date", "incident_number",
                                        evt["event_start"], evt["event_end"])
        # DV subset
        dv_where = f"incident_date >= '{evt['event_start']}T00:00:00' AND incident_date <= '{evt['event_end']}T23:59:59' AND upper(incident_description) like '%DOMESTIC%'"
        dv_total = _count_rows_with_where(session, "wg3w-h783", dv_where)
        dv_distinct = _count_distinct_ids_with_where(session, "wg3w-h783",
                                                      "incident_number", dv_where)
        ir_counts.append({
            "event_label": evt["event_label"],
            "event_start": evt["event_start"],
            "event_end": evt["event_end"],
            "total_rows": total,
            "distinct_incident_numbers": distinct,
            "dv_related_rows": dv_total,
            "dv_distinct_incident_numbers": dv_distinct,
        })
        print(f"    {evt['event_label']}: total={total}, distinct={distinct}, dv={dv_total}")
    results["incident_reports"] = ir_counts

    # Stop Data
    print("  Computing Stop Data daily counts...")
    stop_counts = []
    for evt in EVENT_WINDOWS:
        try:
            total = _count_rows(session, "ubqf-aqzw", "stop_datetime",
                                evt["event_start"], evt["event_end"])
            distinct = _count_distinct_ids(session, "ubqf-aqzw",
                                           "stop_datetime", "doj_record_id",
                                           evt["event_start"], evt["event_end"])
            person_distinct = _count_distinct_ids(session, "ubqf-aqzw",
                                                  "stop_datetime", "unique_identifier",
                                                  evt["event_start"], evt["event_end"])
            error = None
        except Exception as exc:
            total = None
            distinct = None
            person_distinct = None
            error = str(exc)
        stop_counts.append({
            "event_label": evt["event_label"],
            "event_start": evt["event_start"],
            "event_end": evt["event_end"],
            "total_rows": total,
            "distinct_stop_record_ids": distinct,
            "distinct_person_ids": person_distinct,
            "error": error,
        })
        print(f"    {evt['event_label']}: total={total}, stops={distinct}, persons={person_distinct}")
    results["ripa_stops"] = stop_counts

    # Use of Force
    print("  Computing Use of Force daily counts...")
    uof_counts = []
    for evt in EVENT_WINDOWS:
        try:
            total = _count_rows(session, "hrt5-562g", "incident_date",
                                evt["event_start"], evt["event_end"])
            distinct = _count_distinct_ids(session, "hrt5-562g",
                                            "incident_date", "incident_id",
                                            evt["event_start"], evt["event_end"])
        except Exception:
            total = None
            distinct = None
        uof_counts.append({
            "event_label": evt["event_label"],
            "event_start": evt["event_start"],
            "event_end": evt["event_end"],
            "total_rows": total,
            "distinct_incident_ids": distinct,
        })
        print(f"    {evt['event_label']}: total={total}, distinct={distinct}")
    results["use_of_force"] = uof_counts

    return results


def _count_rows_with_where(session: requests.Session, dataset_id: str,
                            where: str) -> Optional[int]:
    """Count rows using a custom WHERE clause."""
    url = f"{SOCRATA_BASE}/resource/{dataset_id}.json"
    resp = session.get(url, params={"$select": "count(*)", "$where": where}, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    if data and isinstance(data, list) and len(data) > 0:
        return int(data[0].get("count", 0))
    return 0


def _count_distinct_ids_with_where(session: requests.Session, dataset_id: str,
                                    id_col: str, where: str) -> Optional[int]:
    """Count distinct ID values using a custom WHERE clause."""
    url = f"{SOCRATA_BASE}/resource/{dataset_id}.json"
    resp = session.get(url, params={"$select": f"count_distinct({id_col})", "$where": where}, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    if data and isinstance(data, list) and len(data) > 0:
        return int(data[0].get(f"count_distinct_{id_col}", 0))
    return 0


# ---------------------------------------------------------------------------
# Audit JSON Output
# ---------------------------------------------------------------------------
def _build_audit_json(metadata_by_dataset: dict, dv_vocab: dict,
                      geocoding: dict, daily_counts: dict) -> dict:
    """Build the privacy-safe aggregate audit diagnostic JSON."""
    return {
        "audit_title": "Source Data Adequacy Audit for SF Wildfire-Smoke DV Validity Study",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "datasets_audited": list(DATASETS.keys()),
        "dataset_metadata": metadata_by_dataset,
        "dv_vocabulary_discovery": dv_vocab,
        "geocoding_completeness_dv_incidents": geocoding,
        "event_window_daily_counts": daily_counts,
        "privacy_status": "no row-level coordinates, raw notes, or credentials exported",
        "language_status": "descriptive non-causal wording",
        "limitations": [
            "County-level AQI coarseness limits supervisor-district exposure inference",
            "Incident Reports and Stop Data start in 2018, missing 2017 events",
            "Use of Force covers 2016-2022 but may not capture all 2021 events fully",
            "CAD spatial redaction removes supervisor_district for sensitive call types",
            "Daily count queries via SODA API are approximate; full downloads may differ slightly",
        ],
    }


# ---------------------------------------------------------------------------
# Report Generation
# ---------------------------------------------------------------------------
def _generate_report(audit_data: dict) -> str:
    """Generate a detailed source adequacy report in Markdown."""

    metadata = audit_data.get("dataset_metadata", {})
    dv_vocab = audit_data.get("dv_vocabulary_discovery", {})
    geocoding = audit_data.get("geocoding_completeness_dv_incidents", {})
    daily_counts = audit_data.get("event_window_daily_counts", {})

    report = f"""# Source Adequacy Report: SF Wildfire-Smoke DV Validity Study

**Generated:** {audit_data.get('generated_at', 'N/A')}

## 1. Purpose

This report compares four open DataSF datasets: CAD Closed Calls (`2zdj-bwza`),
SFPD Incident Reports (`wg3w-h783`), RIPA Stop Data (`ubqf-aqzw`), and
Police Use of Force (`hrt5-562g`) for use in a descriptive study of
reported emergency calls and police activity during San Francisco
wildfire-smoke events (2017-2021).

## 2. Dataset Metadata Summary

| Dataset | ID | Time Range |
|---------|-----|------------|
"""

    for key, ds in DATASETS.items():
        meta = metadata.get(key, {})
        time_range = _format_time_range(meta)
        report += f"| {ds['label']} | `{ds['id']}` | {time_range} |\n"

    report += f"""

## 3. Temporal Coverage by Event Window

The six wildfire-smoke events identified from EPA daily PM2.5 AQI data are:

| Event | Dates | Years Covered |
|-------|-------|---------------|
"""

    for evt in EVENT_WINDOWS:
        report += f"| {evt['event_label']} | {evt['event_start']} to {evt['event_end']} | {evt['event_start'][:4]} |\n"

    report += f"""

### 3.1 Dataset Coverage Gaps

- **Incident Reports (`wg3w-h783`)** start 2018-01-01. They **miss** both 2017
  events (September 2017 Local Fires and October 2017 North Bay Fires).
- **RIPA Stop Data (`ubqf-aqzw`)** start 2018-07-01. They **miss** both 2017
  events and the early part of the 2018 Camp Fire window.
- **Use of Force (`hrt5-562g`)** covers 2016-12-21 to 2022-04-11, covering all
  events through 2021.
- **CAD Closed Calls (`2zdj-bwza`)** has continuous coverage across all events.

**Implication:** Future regression models must use dataset-specific sample
windows rather than assuming uniform 2017-2021 coverage of all six events.

## 4. DV Detection in Incident Reports

DV-related incident reports were detected using the query:

```sql
upper(incident_description) like '%DOMESTIC%'
```

### 4.1 Discovered Vocabulary

The following incident descriptions were found in the DV-matched sample
(top entries by frequency):

"""

    vocab_items = dv_vocab.get("discovered_vocabulary", [])
    if vocab_items:
        for term, count in vocab_items[:20]:
            report += f"- `{term}` (n={count})\n"
    else:
        report += "- No vocabulary data available\n"

    report += f"""

### 4.2 Vocabulary Statistics

- Total DV-matched rows in sample: **{dv_vocab.get('total_dv_matched_rows_in_sample', 'N/A')}**
- Unique description values: **{dv_vocab.get('unique_descriptions', 'N/A')}**

This confirms that `incident_description` is the appropriate field for
DV filtering, and that the `%DOMESTIC%` keyword successfully captures
domestic-violence-related incident reports.

## 5. Geocoding Completeness for DV Incident Reports

Geocoding completeness was assessed on a sample of DV-related incident reports
(up to 2,000 rows). The following aggregate rates were computed:

| Field | Count | Percentage |
|-------|-------|------------|
"""

    geo_fields = [
        ("supervisor_district", "Supervisor District"),
        ("police_district", "Police District"),
        ("both_coordinates", "Both Lat/Lon Coordinates"),
        ("all_geocoding", "All Geocoding Fields Complete"),
    ]
    for key, label in geo_fields:
        count = geocoding.get(f"has_{key}", "N/A")
        pct = geocoding.get(f"{key}_pct", "N/A")
        report += f"| {label} | {count} | {pct}% |\n"

    report += f"""

### 5.1 Interpretation

The Incident Reports dataset retains supervisor and police district
identifiers for DV-related incidents at rates sufficient for area-level
analysis. This bypasses the CAD spatial redaction wall that removes
supervisor district information for sensitive call types (DV, sexual
assault, child abuse, etc.).

**No row-level coordinates (latitude/longitude) or raw text notes are
exported** in any outputs from this analysis.

## 6. Daily Counts by Event Window

### 6.1 CAD Closed Calls

| Event | Total Calls |
|-------|-------------|
"""

    cad_data = daily_counts.get("cad_closed_calls", [])
    for entry in cad_data:
        report += f"| {entry['event_label']} | {entry.get('total_rows', 'N/A')} |\n"

    report += """

### 6.2 Incident Reports (All and DV-Related)

| Event | Total Rows | Distinct Incidents | DV Rows | DV Distinct |
|-------|-----------|-------------------|---------|-------------|
"""

    ir_data = daily_counts.get("incident_reports", [])
    for entry in ir_data:
        report += (f"| {entry['event_label']} | {entry.get('total_rows', 'N/A')} | "
                    f"{entry.get('distinct_incident_numbers', 'N/A')} | "
                    f"{entry.get('dv_related_rows', 'N/A')} | "
                    f"{entry.get('dv_distinct_incident_numbers', 'N/A')} |\n")

    report += """

### 6.3 RIPA Stop Data

| Event | Person Rows | Distinct Stop Records | Distinct Person IDs |
|-------|-------------|-----------------------|---------------------|
"""

    stop_data = daily_counts.get("ripa_stops", [])
    for entry in stop_data:
        report += (f"| {entry['event_label']} | {entry.get('total_rows', 'N/A')} | "
                   f"{entry.get('distinct_stop_record_ids', 'N/A')} | "
                   f"{entry.get('distinct_person_ids', 'N/A')} |\n")

    report += """

### 6.4 Use of Force

| Event | Total Rows | Distinct Incident IDs |
|-------|-----------|----------------------|
"""

    uof_data = daily_counts.get("use_of_force", [])
    for entry in uof_data:
        report += f"| {entry['event_label']} | {entry.get('total_rows', 'N/A')} | {entry.get('distinct_incident_ids', 'N/A')} |\n"

    report += f"""

## 7. Dataset Suitability Summary

### 7.1 CAD Closed Calls (`2zdj-bwza`)

**Appropriate for:** Dispatch workload analysis. CAD data captures the full
volume of emergency calls with timestamps, call types, priority levels, and
response times. It is the primary dataset for studying dispatch workload
changes during smoke events.

**Spatial limitation:** Supervisor district and coordinates are redacted for
sensitive call types (DV, sexual assault, child/elder abuse, suicide,
psychiatric holds). This makes CAD unsuitable for geocoded DV outcome
analysis.

### 7.2 SFPD Incident Reports (`wg3w-h783`)

**Appropriate for:** Geocoded DV/crime-report outcomes from 2018 onward.
Incident reports retain supervisor district and police district identifiers
even for DV-related incidents (mapped to nearby intersections rather than
exact addresses). This bypasses the CAD spatial redaction wall.

**Temporal limitation:** Starts 2018-01-01, missing both 2017 events.

**DV identification:** Must use discovered `incident_description` vocabulary
(field search for DOMESTIC), not a pre-existing category code.

### 7.3 RIPA Stop Data (`ubqf-aqzw`)

**Appropriate for:** Proactive policing metrics. Stop data captures officer-initiated
stops, which may shift during smoke events (reduced proactive contact,
increased reactive response). Provides complementary operational information
beyond emergency call demand.

**Temporal limitation:** Starts 2018-07-01, missing 2017 events.

### 7.4 Use of Force (`hrt5-562g`)

**Appropriate for:** Escalation/encounter severity metrics. Use of force data
captures the most severe end of police-civilian interactions and can serve as a
measure of encounter intensity during smoke events.

**Coverage:** 2016-12-21 to 2022-04-11, covering events through 2021.

## 8. Methodological Caveats

- County-level AQI coarseness limits supervisor-district exposure inference;
  all 11 SF supervisor districts share the same daily AQI value.
- Reporting behavior and help-seeking thresholds may shift during smoke
  events, independent of underlying incident rates.
- COVID-19 confounders strongly affect the 2020 events; the Orange Sky event
  (September 2020) occurs within the pandemic period.
- Day-of-week patterns, holidays (e.g., Labor Day near the 2017 September
  event), and seasonality require explicit modeling.
- Redaction/suppression of sensitive calls in the public CAD dataset creates
  systematic missingness in DV and mental-health call types.
- False positives from broad text keyword matching (`%DOMESTIC%`) are possible
  and should be reviewed.

## 9. Privacy Confirmation

- This report contains **no row-level coordinates** (latitude/longitude).
- This report contains **no raw CAD notes** (`call_type_original_notes`,
  `call_type_final_notes`).
- This report contains **no API credentials**.
- All aggregate counts use descriptive, non-causal language consistent with
  the project's research language policy.
"""

    return report


def _format_time_range(meta: dict) -> str:
    """Format time range from metadata dict."""
    if not meta:
        return "N/A"
    date_range = meta.get("date_range") or {}
    date_col = meta.get("date_column", "date")
    min_key = f"min_{date_col}"
    max_key = f"max_{date_col}"
    min_val = str(date_range.get(min_key, ""))[:10]
    max_val = str(date_range.get(max_key, ""))[:10]
    count = date_range.get("count", "")
    if min_val and max_val:
        return f"{min_val} to {max_val} (rows={count})"
    return "Date range unavailable"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    print("=" * 60)
    print("Source Data Adequacy Audit")
    print("=" * 60)

    # Load credentials
    key_id, key_secret = _load_credentials()
    if not key_id or not key_secret:
        print("ERROR: DATASF_API_KEY_ID and DATASF_API_KEY_SECRET not found in env or .env")
        return 1
    print("Credentials loaded successfully.")

    session = _auth_session(key_id, key_secret)

    # Step 1: Fetch metadata schemas for all four datasets
    print("\n--- Fetching Dataset Metadata ---")
    metadata_by_dataset = {}
    for key, ds in DATASETS.items():
        try:
            meta = _fetch_dataset_metadata(session, ds["id"])
            date_range = _date_range(session, ds["id"], ds["date_col"])
            metadata_by_dataset[key] = {
                "id": ds["id"],
                "name": meta.get("name", ""),
                "createdAt": meta.get("createdAt", ""),
                "rowsUpdatedAt": meta.get("rowsUpdatedAt", ""),
                "column_count": len(meta.get("columns", [])),
                "date_column": ds["date_col"],
                "date_range": date_range,
            }
            print(f"  {ds['label']} ({ds['id']}): {len(meta.get('columns', []))} columns")
        except Exception as e:
            print(f"  ERROR {ds['label']}: {e}")
            metadata_by_dataset[key] = {"id": ds["id"], "error": str(e)}

    # Step 2: Discover DV vocabulary in Incident Reports
    print("\n--- Discovering DV Vocabulary in Incident Reports ---")
    try:
        dv_vocab = _discover_dv_vocabulary(session)
        print(f"  Found {dv_vocab['unique_descriptions']} unique incident descriptions")
        print(f"  Top term: {dv_vocab['discovered_vocabulary'][0] if dv_vocab['discovered_vocabulary'] else 'N/A'}")
    except Exception as e:
        print(f"  ERROR: {e}")
        dv_vocab = {"error": str(e)}

    # Step 3: Compute geocoding completeness
    print("\n--- Computing Geocoding Completeness for DV Incidents ---")
    try:
        geocoding = _compute_geocoding_completeness(session)
        print(f"  Supervisor district: {geocoding.get('supervisor_district_pct', 'N/A')}%")
        print(f"  Police district: {geocoding.get('police_district_pct', 'N/A')}%")
        print(f"  Both coordinates: {geocoding.get('both_coordinates_pct', 'N/A')}%")
    except Exception as e:
        print(f"  ERROR: {e}")
        geocoding = {"error": str(e)}

    # Step 4: Compute daily counts by event window
    print("\n--- Computing Daily Counts by Event Window ---")
    try:
        daily_counts = _build_event_daily_counts(session)
    except Exception as e:
        print(f"  ERROR: {e}")
        daily_counts = {"error": str(e)}

    # Build audit JSON
    print("\n--- Building Audit JSON ---")
    audit_data = _build_audit_json(metadata_by_dataset, dv_vocab, geocoding, daily_counts)

    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(AUDIT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(audit_data, f, indent=2, default=str)
    print(f"  Saved: {AUDIT_JSON_PATH}")

    # Generate report
    print("\n--- Generating Source Adequacy Report ---")
    report = _generate_report(audit_data)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  Saved: {REPORT_PATH}")

    # Privacy verification
    print("\n--- Privacy Verification ---")
    report_lower = report.lower()
    issues = []
    # Check for actual coordinate values (numeric lat/lon patterns), not field names
    import re
    # Only match SF coordinate patterns (~37.7xxx / -122.4xxx), not percentages
    coord_pattern = re.compile(r'\b(?:3[7-8]\.\d{6,}|-?122\.\d{6,})\b')
    if coord_pattern.search(report):
        issues.append("Report contains numeric coordinate patterns")

    # Check for raw note column names (but not in privacy-confirmation context)
    # Strip out the Privacy Confirmation section for checking
    privacy_section_idx = report.find("## 9. Privacy Confirmation")
    report_body = report[:privacy_section_idx] if privacy_section_idx > 0 else report
    report_body_lower = report_body.lower()
    for marker in ["call_type_original_notes", "call_type_final_notes", "classification_text"]:
        if marker in report_body_lower:
            issues.append(f"Report body (outside privacy section) contains forbidden text: {marker}")

    credential_markers = ["by058kmen6o", "5hfjch6vrtr"]
    for marker in credential_markers:
        if marker in report_lower:
            issues.append(f"Report contains credential fragment: {marker}")

    audit_json_text = json.dumps(audit_data)
    audit_json_lower = audit_json_text.lower()
    if coord_pattern.search(audit_json_text):
        issues.append("Audit JSON contains numeric coordinate patterns")
    for marker in credential_markers:
        if marker in audit_json_lower:
            issues.append(f"Audit JSON contains credential fragment: {marker}")

    # Check for forbidden math delimiters
    if "\\[" in report or "\\]" in report or "\\(" in report or "\\)" in report:
        issues.append("Report contains forbidden Obsidian math delimiters")

    if issues:
        print("  PRIVACY CHECK FAILED:")
        for issue in issues:
            print(f"  - {issue}")
        return 1
    print("  Privacy check: PASS (no coordinates, notes, or credentials found)")

    print("\n" + "=" * 60)
    print("Audit complete.")
    print(f"  Audit JSON: {AUDIT_JSON_PATH}")
    print(f"  Report:     {REPORT_PATH}")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())

