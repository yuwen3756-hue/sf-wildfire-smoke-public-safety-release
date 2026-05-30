"""
smoke_aqi — Reusable AQI, Panel, and Regression library for wildfire-smoke CAD analysis.

Provides importable modules for:
- ``socrata_client``   – Socrata API client with cache-first checks
- ``source_registry``   – Manage Socrata IDs, URLs, query parameters, folder paths
- ``exposure_bins``     – Define AQI thresholds and assign exposure categories
- ``panel_building``    – Core aggregation logic for district-day panels
- ``regression``        – Generic fixed-effects regressions using statsmodels
- ``plotting``          – Coefficient dot-and-whisker plots, timelines, heatmaps
- ``privacy``           – Privacy scans and column-note checks

Causal-language note: all outcomes are *reported* calls. Associations are
descriptive patterns, not identified causal effects.
"""

__version__ = "0.1.0"
__all__ = [
    "socrata_client",
    "source_registry",
    "exposure_bins",
    "panel_building",
    "regression",
    "plotting",
    "privacy",
]