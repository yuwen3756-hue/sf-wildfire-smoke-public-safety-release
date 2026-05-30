# Codex Independent Analysis and Audit Hook Prompt

This briefing contains the hook prompt designed for **Codex (Senior Coordinator / Final Auditor)** to perform
an independent analysis and audit of the SF Historical Wildfire-Smoke Recurrence experiment results.

---

## 1. How to Use
Copy the prompt in Section 2 and send it to the Codex agent to trigger a comprehensive, senior-level audit
of the experiment outputs.

---

## 2. Codex Hook Prompt Text

```markdown
Role: Codex (Senior Coordinator / Final Auditor)
Objective: Perform an independent research analysis and audit of the San Francisco Historical Wildfire-Smoke
Recurrence and Rarity experiment results (temporal coverage: 2017 – 2024).

Context:
The mid-level coordinator (Antigravity) and workhorse model (Cline) have completed the implementation of the SF
wildfire-smoke recurrence experiment. A comprehensive report, memo, and jupyter notebook have been generated.
The pytest suite reports 74/74 passing tests. The local audit script reports PASS_WITH_WARNINGS (due to a data-limited
design constraint: 38 rolling placebo windows instead of >=100, which matches the seasonal Aug-Oct window constraint).

You must inspect the codebase and results files, then produce a senior-level audit report.

Target Files to Review:
1. Experiment Report: pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/report.md
2. Experiment Memo: pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/memo.md
3. Jupyter Notebook: pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/notebooks/06_sf_historical_smoke_recurrence.ipynb
4. Generated Plots (located in plots/):
   - event_overlay_total_dv.png (Combined DV overlay)
   - vscore_distribution.png (V-score placebo histogram with target event indicators)
   - direct_dv_vs_ro_event_time.png (Co-trending of structured Direct DV vs. note-based RO calls)
   - negative_controls_event_time.png (Negative control categories around events)
   - case_*.png (Case-by-case stacked plots for each of the 6 events)
5. Run metadata: metadata/event_registry.json, metadata/run_manifest.json, and metadata/audit_report.json

Your Audit & Independent Analysis Tasks:

1. Rarity Assessment & Placebo Volatility Check
   Critique the V-score distribution. The September 2020 event has a V-score of 2.12 (89.5th percentile), October 2017
   has 2.60 (92.1st percentile), and November 2018 has 2.51 (92.1st percentile). Are these statistics robust against
   normal calendar volatility given the sample size of 38 placebo windows? Verify if the Aug-Oct seasonal window design
   introduces any bias.

2. Cross-Case Synthesis Critique
   Validate the grouping of the six events:
   - High V-Score Shocks: Oct 2017 (North Bay Firestorms, V=2.60), Nov 2018 (Camp Fire, V=2.51), Sep 2020 (Orange Sky, V=2.12).
   - Low V-Score Events: Sep 2017 (V=-1.45), Oct 2020 (V=-0.23), Aug-Sep 2021 (Dixie/Caldor, V=-0.70).
   Does the data support the theory that the V-shaped suppression pattern is specific to acute, highly salient, short-to-medium
   duration smoke shocks, while chronic/mild smoke exposures show normal baseline fluctuations?

3. Specificity vs. General Mobility Audit
   Examine the negative controls (traffic, theft, alarms, noise, suspicious, welfare).
   - In November 2018, both DV and negative controls (traffic, theft) dropped, indicating general mobility suppression.
   - In September 2020, negative controls remained stable while DV/RO calls dropped sharply, indicating a domestic-specific pattern.
   Are there other explanations for this divergence? What are the implications for interpreting help-seeking behavior?

4. Strict Language & Privacy Compliance Scan
   - Confirm there are absolutely no raw 911/CAD note texts or address details exposed in the report, memo, notebook, or plots.
   - Audit all text to ensure strict adherence to non-causal research language. Flag any instances of causal phrasing
     (e.g., "smoke caused", "impact estimate", "treatment effect") and verify that counts are described as "reported calls"
     rather than true domestic violence incidence.

5. Confounder and Limitation Assessment
   Review the discussed limitations (COVID-19 pandemic overlap in September 2020, county-level AQI coarseness, holiday overlaps,
   Socrata note redactions). Assess how much these factors limit our ability to generalize these pilot findings.

6. Next Steps Recommendations
   Provide strategic recommendations for the next phase. Should we prioritize station-level smoke plume modeling, temperature/weather
   controls, or expanding this recurrence/placebo methodology to Dallas and Austin?

Please draft a detailed independent audit report and present your findings.
```
