# 2026-05-29 Source Adequacy Audit Milestone

- **Date:** 2026-05-29
- **Stage:** Data Adequacy and Research Expansion Audit Planning
- **Key Outputs:** Initiated a systematic data-adequacy audit comparing CAD calls (`2zdj-bwza`) against Incident Reports (`wg3w-h783`), RIPA Stop Data (`ubqf-aqzw`), and Use of Force Data (`hrt5-562g`).
- **Interpretation:**
  - Public Socrata CAD data completely redacts spatial coordinates and district IDs for sensitive call types (DV, sexual assault, child/elder abuse, suicide, psychiatric holds), causing zero-variance in supervisor district panels.
  - SFPD Incident Reports (`wg3w-h783`) represent a major breakthrough: DV-related incident reports are mapped to nearby intersections and retain `supervisor_district` and `police_district` identifiers, bypassing the CAD spatial redaction wall from 2018 onward.
  - RIPA Stop Data (`ubqf-aqzw`) and Use of Force Data (`hrt5-562g`) provide complementary operational metrics: proactive policing and encounter severity, respectively, rather than emergency call demand.
- **Remaining Risks:**
  - Uneven temporal coverage: Incident Reports and Stop Data start in 2018, meaning they cannot cover the 2017 wildfire events (September and October 2017). Use of Force covers 2016-2022.
  - Future regression models must use dataset-specific sample windows rather than assuming uniform coverage of all six events.
  - Incident Reports must detect DV through discovered `incident_description` vocabulary, not a hard-coded `incident_category == "Domestic Violence"` filter.
- **Next Action:** Execute the Python diagnostic script `pilot_911_dv/src/run_source_data_adequacy_audit.py` (delegated to Cline) to query DataSF API, build daily feasibility tables, and generate `source_adequacy_report.md`.
