"""
source_registry.py — Manage Socrata IDs, URLs, query parameters, and folder paths.

Provides a central registry of Socrata data-source configurations so that
client scripts and notebooks can reference canonical endpoint/query info
without hard-coding URLs.

Causal-language note: all call counts are *reported* calls. Associations
are descriptive patterns, not identified causal effects.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Socrata endpoints (public, no API key required)
# ---------------------------------------------------------------------------
SOCRATA_CAD_URL = "https://data.sfgov.org/resource/gnap-fj3u.json"
SOCRATA_AQI_URL = "https://data.sfgov.org/resource/7j5t-ff6g.json"
SOCRATA_CALL_TYPE_URL = "https://data.sfgov.org/resource/nuek-vuh3.json"
SOCRATA_ANALYSIS_BOUNDARY_URL = "https://data.sfgov.org/resource/acdm-wktn.json"

# ---------------------------------------------------------------------------
# AQI breakpoints (US EPA 2024 standard)
# ---------------------------------------------------------------------------
AQI_GOOD = 50
AQI_MODERATE = 100
AQI_USG = 150          # Unhealthy for Sensitive Groups
AQI_UNHEALTHY = 200
AQI_VERY_UNHEALTHY = 300

# ---------------------------------------------------------------------------
# FIPS code for San Francisco County
# ---------------------------------------------------------------------------
SF_FIPS = "06075"

# ---------------------------------------------------------------------------
# Supervisor districts (SF has 11)
# ---------------------------------------------------------------------------
SF_DISTRICTS: List[int] = list(range(1, 12))

# ---------------------------------------------------------------------------
# Event windows (historical wildfire-smoke events)
# ---------------------------------------------------------------------------
EVENT_WINDOWS: Dict[str, Tuple[str, str]] = {
    "2017_WineCountry_fires":             ("2017-10-08", "2017-10-31"),
    "2018_Camp_fire":                     ("2018-11-08", "2018-11-25"),
    "2020_LightningComplex_fires":        ("2020-08-16", "2020-09-30"),
    "2021_Dixie_McFarland_fires":         ("2021-07-13", "2021-10-01"),
    "Full_period_control_days":           ("2017-01-01", "2024-12-31"),
}

# ---------------------------------------------------------------------------
# Standard SoQL query builders
# ---------------------------------------------------------------------------

def build_cad_query(
    start_date: str,
    end_date: str,
) -> str:
    """
    Build a standard SoQL query for SF Fire CAD calls (``gnap-fj3u``).

    Parameters
    ----------
    start_date / end_date : str
        ISO-format dates (inclusive).

    Returns
    -------
    str
        SoQL query string (no leading ``?``).
    """
    where = (
        f'received_datetime between "{start_date}T00:00:00" and "{end_date}T23:59:59"'
    )
    return (
        f"$select=call_type,received_datetime,on_scene_datetime,"
        f"supervisor_district,neighborhooods_analysis_boundaries,"
        f"call_type_group,number_of_alarms,unit_type,"
        f"call_final_disposition,city,zipcode,"
        f"data_as_of,data_loaded_at,fire_prevention_district,"
        f"action_taken_primary,action_taken_secondary,"
        f"action_taken_other,station_area,box"
        f"&$where={where}"
        f"&$order=received_datetime"
    )


def build_aqi_query(
    start_date: str,
    end_date: str,
) -> str:
    """
    Build a standard SoQL query for EPA AQI data (``7j5t-ff6g``).

    Parameters
    ----------
    start_date / end_date : str
        ISO-format dates (inclusive).

    Returns
    -------
    str
        SoQL query string (no leading ``?``).
    """
    where = f'date between "{start_date}T00:00:00" and "{end_date}T23:59:59"'
    return (
        f"$select=date,aqi_value,defining_parameter,defining_site,"
        f"number_of_sites_reporting,category,cbsa_code,county_fips"
        f"&$where={where}"
        f"&$order=date"
    )