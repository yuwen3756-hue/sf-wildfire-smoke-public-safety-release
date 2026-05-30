# Open Questions & Methodological Caveats

During the implementation of the 2020 San Francisco wildfire-smoke extension, several critical open questions and caveats emerged for the Codex audit:

1. **Zero Overlap of Structured and Notes Flags:**
   - Overlap between structured DV calls (those ending in " DV") and notes-based DV calls is exactly zero. 
   - *Reason:* Structured DV calls are flagged as sensitive by the dispatch system, resulting in the complete redaction/suppression of their note fields. Therefore, the notes-based classifier can only run on non-sensitive calls (those with non-redacted notes).
   - *Implication:* The notes classifier does not "verify" structured codes, but acts purely as a tool to expand the sample by finding DV incidents that were misclassified or categorized under other (non-sensitive) structured codes (such as general assaults or disturbances).

2. **Reporting Rate Suppression during Extreme Shock:**
   - During the peak smoke event window (Sept 10–14), both total CAD calls (from 1,675 to 1,613) and combined DV calls (from 15.35 to 14.40) decreased.
   - *Caveat:* This descriptive drop might reflect reporting rate suppression rather than a true drop in dispute incidence. For example, during high-air-pollution events, people might be less likely to call for service, or police dispatch priorities might change.

3. **Confounding Events (COVID-19 and Labor Day):**
   - Labor Day (Sept 7, 2020) occurred right before the event, which tends to spike calls and confound the pre-event window.
   - The event window occurred during COVID-19 restrictions, altering mobility and household stress.

4. **Coarseness of daily county-level AQI:**
   - Spatial variation within San Francisco is large, but daily county AQI assigns a single value to all areas. Future studies should explore station-level PM2.5 or smoke plume overlay data.
