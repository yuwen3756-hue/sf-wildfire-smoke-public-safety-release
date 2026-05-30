# Pilot Feasibility Memo: Unstructured CAD Notes, Domestic Violence, and Environmental Shocks

**Prepared for:** Principal Investigator  
**Date:** May 20, 2026  
**Status:** Completed Pilot Proof-of-Concept  

---

## 1. Executive Summary
This pilot project evaluates the feasibility of using unstructured public 911 Computer-Aided
Dispatch (CAD) call notes to improve the measurement of domestic violence (DV) incidents, and
merging these measures with daily air quality index (AQI) data as a pilot exogenous shock.

Using a 100,000-row sample from San Francisco closed dispatch calls (covering January 1 to
March 4, 2024), we constructed a daily panel (64 continuous days) and merged it with EPA
county-level AQI data.

**Key Findings:**
1. **Measurement Expansion:** Structured dispatch codes alone miss a significant number of
   domestic violence-related incidents. By scanning unstructured notes for Restraining Order (`RO`)
   violations, we identified **106 additional DV-related calls** that were originally classified under
   general categories (such as general fights or welfare checks).
2. **Omission Bias & Notes Suppression:** For calls initially flagged by dispatchers as sensitive
   (which includes all structured DV call types), San Francisco **completely suppresses (redacts) the
   notes field** by setting it to null. This means notes-based classification cannot validate or
   refine structured DV calls on the same record; it acts exclusively as an *orthogonal expander* to
   find DV incidents hidden under non-DV codes.
3. **Austin and Dallas Suitability:** Live schema inspection confirms that **Austin CAD data has no
   unstructured note fields**, only categorical problem descriptions. **Dallas data contains narratives
   but represents archived police offense reports**, not a real-time, high-frequency dispatch CAD panel.

---

## 2. Dataset Feasibility & Schemas

### San Francisco closed calls (`2zdj-bwza`)
- **Usability:** High. Contains structured dispatch codes, a boolean `sensitive_call` flag, and
  `call_type_original_notes`.
- **Limitation:** Redaction occurs at the record level. If `sensitive_call` is `True`, the note
  field is null.
- **Identified DV Categories:** Structured DV calls are easily identified by the suffix ` DV` in
  `call_type_original_desc` (e.g., `FIGHT NO WEAPON DV`, `ASSAULT / BATTERY DV`).

### Dallas Police Narratives (`inke-qqax`)
- **Usability:** Limited for high-frequency CAD panels. Contains `offensenarrative` but represents
  post-incident archived offense narratives rather than live dispatcher notes. Suitable as a corpus
  for training NLP keyword matching but not for high-frequency CAD panel analysis.

### Austin CAD incidents (`22de-7rzg`)
- **Usability:** Poor for text classification. Live schema evidence shows **zero unstructured text
  fields**. It includes only categorical fields (`initial_problem_description`,
  `final_problem_description`, `call_disposition_description`).

---

## 3. Text Classification & Diagnostics

To respect privacy and comply with the data contract, **no raw sensitive call notes are exposed
in this memo, logs, notebooks, or public CSVs**. All note fields were dropped from the final
processed classified CSV.

We ran our keyword classifier (which includes relationship terms, negation rules, and restraining
order `ro` keywords) on the 100,000 SF calls sample:

### Diagnostic Summary Table
| Metric | Value | Interpretation |
| :--- | :--- | :--- |
| **Analyzed Rows (`n_rows_sf`)** | 100,000 | Total CAD calls processed (Jan 1, 2024 鈥?Mar 4, 2024) |
| **Text Available Rate** | 17.45% | Percentage of rows with non-null dispatcher notes |
| **Text Redacted Rate** | 2.61% | Percentage of rows flagged as sensitive (notes suppressed) |
| **Structured DV Calls** | 865 | Calls coded by dispatch with the " DV" suffix |
| **Notes-based DV Calls** | 106 | Non-sensitive calls flagged as DV via notes keywords (`ro`) |
| **Combined DV Calls** | 971 | Total DV count (Structured + Notes-based) |
| **Overlap Count** | 0 | Calls where both flags are True (0 due to notes suppression) |

### Note-based DV Call Origin
The 106 notes-identified DV calls were originally classified by dispatchers under the following
non-sensitive structured codes:
- `TRESPASSER`
- `WELL BEING CHECK`
- `FIGHT NO WEAPON`
- `ASSAULT / BATTERY`
- `THREATS / HARASSMENT`

This confirms that dispatcher notes capture Restraining Order violations that are omitted from
structured DV codes.

---

## 4. Daily Panel & Environmental Shock Merge

We aggregated the SF calls into a continuous daily panel of **64 days** (from January 1, 2024, to
March 4, 2024) and merged it with EPA Daily AQI data for San Francisco county.

- **AQI Merge Rate:** **100%** (all 64 days successfully merged).
- **Smoke Days (PM2.5 AQI > 50):** 7 days in this short winter sample.
- **Extreme Pollution Days (AQI > 100):** 0 days in this short winter sample.

### Empirical Limitations of the Shock Design
1. **Spatial Aggregation:** County-level daily AQI is spatially coarse. It averages out micro-climate
   variations and local pollution pockets (e.g., freeway proximity), which reduces its power for
   causal designs.
2. **Omission Bias:** Because notes on structured DV calls are entirely redacted, we cannot measure
   notes-based DV intensity for the most severe, pre-flagged incidents.
3. **Confounding Factors:** Daily time-series correlation is heavily confounded by seasonality,
   day-of-week reporting effects, extreme heat (which correlates with both pollution and violence),
   and local events.

---

## 5. Conclusion & Recommendations
This pilot demonstrates that unstructured dispatcher notes (specifically tracking terms like `ro` and
`ro violation`) can expand domestic violence measurement by identifying incidents that structured
dispatch codes miss.

However, because notes on structured DV calls are completely suppressed, notes-based classification
cannot serve as a validation check on structured labels, but rather as an expander.

For future causal designs, we recommend:
- Seeking **disaggregated station-level PM2.5 or wildfire smoke plume data** to introduce spatial
  variation.
- Utilizing **non-public, de-identified dispatch data** under strict IRB/MOU protocols to access
  unredacted notes, which would resolve the suppression bias identified in this public dataset.
- Incorporating **fixed effects for days of the week, months, and local temperature controls** to
  address temporal confounding.

