# Codex Plan: DV Measure vs Beland-Style Pollution Design

**Created:** 2026-05-26 20:34 Toronto time  
**Role:** Codex, Senior Coordinator / Final Auditor  
**Source PDF:** `pilot_911_dv/Brainstorms/20260526/RA_2026 - DV Measure vs Beland PPT.pdf`  
**Extraction bundle:** `pilot_911_dv/Brainstorms/20260526/pdf_extract_RA_2026_DV_Measure_vs_Beland/`  
**Current anchor experiment:** `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/`

## Executive Direction

The PDF's main methodological point is that our project should not be framed as "DV measure versus Beland." It should be framed as an extension of the Beland-style pollution-policing design into a more specific and under-measured outcome inside 911 demand: reported domestic-violence-related calls.

The professor's design contributes the shock and identification skeleton: pollution or wildfire-smoke exposure, fixed effects, weather controls, and public-safety outcomes such as police stops, response time, crime, and broad 911 demand. Our contribution is outcome construction: code-only DV, notes-only DV, combined/augmented DV, DV share, and measurement-validity diagnostics showing whether unstructured CAD notes reveal reported domestic-related calls that structured dispatch categories miss.

The immediate next research stage should be a robustness matrix, not another narrative report. The minimum credible package is:

1. text availability and redaction selection checks;
2. negative-control and domestic-specificity tests;
3. matched placebo designs;
4. outcome decomposition;
5. window and exposure sensitivity.

No causal language should be upgraded yet. The current language should remain "reported calls," "event-window comparison," "consistent with reporting disruption or delayed reporting," and "requires stronger design."

## Page-Indexed Summary

**Page 1:** Defines our DV outcome as a dependent-variable construction problem. The intellectual contribution is measurement: identifying reported DV-related 911/CAD calls more accurately than structured dispatch categories alone, using structured fields plus unstructured notes. It connects this to prior DV call-description work and emphasizes cross-city coding inconsistency.

**Page 2:** Distinguishes our project from the Beland-style slides. Our measure targets text-enhanced DV reporting/help-seeking, while the Beland framework studies pollution shocks, police activity, response time, crime, and total 911 calls. The page also warns that 911 calls measure reporting behavior, not true DV incidence.

**Page 3:** Provides a side-by-side table. Our project is narrow, DV-specific, row-level, and measurement-risk-heavy; Beland's is area-day, broad public safety, and identification-risk-heavy. The bridge is: shock to text-identified DV-related 911 calls.

**Page 4:** Gives the proposed empirical skeleton:

$$
Y_{it} = \beta PollutionShock_{it} + X_{it}'\gamma + \alpha_i + \delta_t + \epsilon_{it}
$$

It recommends defining $Y_{it}$ as code-only DV, text-only/hidden DV, combined DV, non-DV calls, and total 911 calls. The contribution is to replace total 911 demand with a DV-specific, text-enhanced outcome.

**Page 5:** Reframes the relationship as collaborative: extending the professor's pollution-policing framework into household safety. The strongest bridge is that total 911 calls are too broad, and DV may be hidden in broad dispatch categories.

**Page 6:** Sharpens the joint paper frame: "Do environmental shocks affect domestic violence reporting, and can unstructured 911/CAD notes reveal effects that standard dispatch categories miss?" It suggests professor-facing wording and possible titles.

**Page 7:** Lists the RA/coauthor contribution: measurement, substantive household-safety outcome, identification application, and validation across code-only, text-only, combined, total, and non-DV outcomes. It introduces the 21.31 percent text-availability barrier.

**Page 8:** Makes missingness central. A classifier only solves classification conditional on text existing; it does not solve selection into text observability. The key question is whether note availability is correlated with the shock, DV status, dispatch code, time, neighborhood, priority, or reporting process.

**Page 9:** Proposes regressions for text availability, including shock, date, day-of-week, hour, district, call type, and priority predictors. If text availability changes during the shock, notes-based DV may capture measurement pipeline changes.

**Page 10:** Warns not to code blank notes as non-DV. Missing text means "no text observed," not "no DV language found." If text availability changes during smoke windows, text-DV should not be the main outcome.

**Page 11:** Recommends four DV measures: code-only DV in the full sample, text-only DV in text-available rows, code-or-text DV in text-available rows, and augmented DV in the full sample. The page's key sentence is that AI classification conditional on observed text does not solve selection into text observability.

**Page 12:** Turns to the web-AI hook and says the project has entered a measurement-and-identification cleanup stage, not a result-claiming stage. The hook should invite critique and preserve reported-call language.

**Page 13:** Interprets current recurrence evidence as suggestive but provisional. The mechanism should be temporary reporting/help-seeking disruption and possible post-event rebound, not "smoke causes DV."

**Page 14:** Identifies the historical event registry as a hard-stop reproducibility issue in the earlier version and says the canonical registry must become the source of truth. V-score should be a descriptive screening statistic, not final inference.

**Page 15:** Flags that negative controls are not clean enough. Some non-DV categories move too, so the agenda should ask whether domestic-related calls move differently from the citywide call environment. It proposes DV share and domestic-specific indices.

**Page 16:** Recommends staying in San Francisco for now. Expansion to Dallas/Austin would multiply unresolved coding, redaction, exposure, policing-system, and seasonal differences. It also calls for an event-summary table with event metadata, AQI metrics, pre/event/post outcomes, V-score, placebo statistics, and missingness diagnostics.

**Page 17:** Proposes an outcome hierarchy: total CAD calls, direct DV, notes-DV, combined DV, RO/legal-protection calls, DV share, negative controls, and text availability. It prioritizes exposure upgrades: station-level PM2.5, visibility/smoke salience, wind, heat, holidays, and COVID-era mobility.

**Page 18:** Calls the next milestone "SF Smoke-DV Measurement Validity Pack v2." The v2 package should establish reproducibility, placebo robustness, domestic specificity, and text-availability validity before deciding whether the project is a measurement paper, smoke/DV-reporting paper, extension of the professor's project, or multi-city pilot appendix.

**Page 19:** After registry repair, the next phase is falsification and stress testing. The central question is whether the smoke-event V-shape survives attacks from measurement, placebo, negative-control, exposure, and confounding angles. The first supplement is text availability/redaction selection.

**Page 20:** Adds outcome decomposition and a stacked category-day regression for domestic-specificity. The idea is to test whether domestic-related outcomes move differently from non-DV categories.

**Page 21:** Adds cumulative catch-up tests and matched day-of-week placebo windows. Cumulative event-plus-post totals distinguish "calls disappeared" from "calls were delayed."

**Page 22:** Adds same-calendar placebo and V-score specification sensitivity: pre-baseline windows, post-rebound windows, smoothing, AQI thresholds, clean-gap rules, and outcome scales.

**Page 23:** Adds exposure-definition and lag-structure trials, including PM2.5, visibility, smoke salience, HRRR/satellite plume indicators, wind, and event-time dynamics.

**Page 24:** Adds weather controls, COVID-era robustness, priority/response-time tests, and hour-of-day tests. These connect the DV measurement project back to the broader police capacity and 911 system framework.

**Page 25:** Summarizes the implementation task list: event-level robustness table, text-availability diagnostics, DV share, matched placebo windows, V-score sensitivity, stacked negative-control regressions, cumulative event-plus-post totals, weather/visibility controls, 2020 separation, and a "minimum credible evidence" table.

## Main Methodological Argument

The PDF argues that our project has two separable layers:

1. **Measurement layer:** Build a better reported-DV outcome from 911/CAD data by combining structured dispatch fields with unstructured public notes where notes exist.
2. **Design layer:** Borrow the Beland-style pollution-shock design to test whether wildfire smoke or air pollution coincides with changes in this better-measured reported-DV outcome.

This changes the paper pitch. We should not say our DV measure competes with the professor's project. We should say:

> Existing pollution-policing work studies broad public-safety demand and police capacity. We go inside 911 demand and ask whether an under-measured, household-safety outcome moves around environmental shocks, and whether text fields reveal reported DV-related calls that dispatch codes miss.

The most important constraint is missingness. If only about 21.31 percent of rows have usable public notes, the text-enhanced DV outcome is selected unless note availability is shown to be stable or modeled carefully. A perfect classifier on observed notes does not identify DV in rows with no public note text.

## Comparison To Current SF Smoke Recurrence Experiment

The current SF recurrence experiment already moves in the right direction:

1. It treats outcomes as reported calls for service.
2. It uses historical wildfire-smoke windows from 2017 to 2024.
3. It computes pre/event/post comparisons and V-scores.
4. It includes rolling and same-calendar placebo outputs.
5. It includes negative-control call categories.
6. It avoids exposing raw CAD notes in processed outputs.

But the PDF implies that the next project direction must change in five ways:

1. **Measurement validity moves to the front.** Text availability, redaction/suppression, and notes-DV conditional on text should be first-class outcomes.
2. **Combined DV should not be the only headline.** The outcome hierarchy should separate direct/code-only DV, notes-only DV, code-or-text DV among text-available rows, augmented full-sample DV, RO/legal-protection calls, and DV share of total CAD.
3. **The V-score should be demoted.** It is useful as a descriptive screen, but not as final inference unless it survives matched placebo and sensitivity designs.
4. **Negative controls need formal tests.** Plots are not enough. Use stacked category-day designs or clear share/index comparisons.
5. **The mechanism should shift.** The best current hypothesis is visible smoke as reporting/help-seeking disruption plus delayed reporting, not a direct claim about true DV incidence.

## Immediate Fixes

1. Add a text-availability and redaction selection module to the SF recurrence pipeline.
2. Ensure processed outputs include aggregate text-availability diagnostics only, with no raw notes.
3. Add formal outcome definitions to the experiment README and memo:
   - code-only/direct DV, full sample;
   - notes-only DV, text-available rows only;
   - code-or-text DV, text-available rows only;
   - augmented DV, full sample;
   - RO/legal-protection calls;
   - DV share of total CAD;
   - negative-control categories;
   - text availability and suppressed-note rates.
4. Add a "do not code missing notes as non-DV" rule to classifier documentation and tests.
5. Add a minimum credible evidence table to the report:
   - baseline event-window result;
   - placebo exceedance;
   - domestic-specificity test;
   - text-missingness check;
   - window/exposure sensitivity.

## Next Experiment Candidates

1. **SF Smoke-DV Measurement Validity Pack v2**
   - Location: `pilot_911_dv/experiments/sf_2017_2024_smoke_dv_validity_v2/`
   - Purpose: robustness matrix for the existing recurrence experiment.
   - No new large download required unless existing source cache is insufficient.

2. **SF Text Availability and Redaction Audit**
   - Could be a standalone experiment or module inside v2.
   - Primary outputs: event-day text availability, suppressed-note rate, notes-DV given text, direct DV in full sample, augmented DV.

3. **SF Matched Placebo and Calendar Robustness**
   - Upgrade rolling placebo with matched day-of-week, same-calendar-date, holiday-aware, and non-smoke matched-weather placebo windows.

4. **SF Domestic-Specificity Stack**
   - Build a category-day panel for DV, RO/legal-protection, traffic, theft, alarm, noise, suspicious person, welfare/public assist, and total CAD.
   - Estimate whether domestic-related categories move differently from the citywide call environment.

5. **SF Visibility vs PM2.5 Mechanism Pilot**
   - Add visibility/smoke-salience measures and compare high PM2.5 visible events with high PM2.5 less-visible days.
   - This may require new source data and should wait until v2 measurement validity is complete.

## Longer-Term Paper Design Improvements

1. Treat SF as the pilot until the measurement pipeline is stable.
2. Use Beland-style pollution shocks as the design architecture, but make the paper's contribution measurement plus hidden 911 outcome discovery.
3. Keep causal language limited unless stronger exposure, placebo, and fixed-effect designs are implemented.
4. Upgrade exposure from county-level AQI to station-level PM2.5, visibility, wind, temperature/heat, and smoke plume/salience measures.
5. Separate 2020 as a COVID-era case study or add credible COVID mobility controls.
6. Consider multi-city expansion only after the SF measurement-validity package is complete.
7. Build a validation appendix comparing code-only, text-only, code-or-text, augmented DV, and RO/legal-protection outcomes.
8. Add event-time dynamics:

$$
Y_t = \sum_{k=-14}^{21} \beta_k 1[RelativeDay = k] + FE + X_t'\gamma + \epsilon_t
$$

9. Add stacked domestic-specificity tests:

$$
Y_{ct} = \beta Smoke_t \times Domestic_c + \alpha_c + \delta_t + \epsilon_{ct}
$$

10. Use cumulative event-plus-post totals to distinguish reporting delay from net change in reported calls.

## Tasks For Antigravity

1. Read this plan and the PDF extraction bundle.
2. Inspect current SF recurrence artifacts and confirm which robustness pieces already exist.
3. Create an implementation plan and task checklist for `SF Smoke-DV Measurement Validity Pack v2`.
4. Decide whether v2 should be a new experiment folder or a revision/extension of the current recurrence experiment.
5. Define exact artifact names, schemas, and quality gates:
   - event-level robustness table;
   - text-availability table;
   - outcome decomposition table;
   - matched placebo table;
   - V-score sensitivity table;
   - negative-control stacked panel/regression output;
   - minimum credible evidence table.
6. Confirm that no processed output exposes raw CAD notes.
7. Run `pilot_911_dv/src/check_project_harness.py` before final handoff.
8. Produce narrow Cline task prompts with expected inputs, outputs, tests, and privacy constraints.

## Narrow Implementation Tasks For Cline

1. Add `text_available`, `suppressed_note`, and `notes_dv_given_text` aggregate diagnostics to the recurrence build pipeline.
2. Produce an event-level robustness table with one row per event and columns for every outcome.
3. Add DV share of total CAD as a formal daily and event-level outcome.
4. Implement matched day-of-week placebo windows.
5. Implement same-calendar-date placebo windows excluding smoke-contaminated years/windows.
6. Add V-score sensitivity over:
   - pre-window length: 7, 14, 21, 30 days;
   - post-window length: 3, 7, 14, 30 days;
   - smoothing: none, 3-day, 7-day;
   - AQI thresholds: 75, 100, 150;
   - outcome scale: levels, normalized levels, share of total.
7. Build stacked negative-control category-day panel and a simple domestic-specificity output.
8. Add cumulative event-plus-post totals.
9. Add tests that blank/missing notes are never interpreted as non-DV text evidence.
10. Update README, memo, and report from canonical processed tables only.

## Antigravity Copy-Paste Prompt

```text
You are Antigravity acting as Mid-Level Coordinator / Planner / Quality Gate for the `pilot_911_dv` project.

Workspace root:
C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic

Read this Codex plan first:
pilot_911_dv/plans/2026-05-26_203439_codex_beland_dv_measure_plan.md

Also inspect the PDF extraction bundle:
pilot_911_dv/Brainstorms/20260526/pdf_extract_RA_2026_DV_Measure_vs_Beland/

Current anchor experiment:
pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/

Your task is to operationalize the next research stage as `SF Smoke-DV Measurement Validity Pack v2`.

Do not run large downloads or new empirical expansions. First check what already exists in the current recurrence experiment and source-data cache. Then create:
1. an implementation_plan.md;
2. a task.md checklist;
3. narrow Cline implementation prompts;
4. a quality-gate checklist.

The v2 plan must prioritize:
- text availability and redaction selection diagnostics;
- outcome decomposition: direct/code-only DV, notes-only DV conditional on text, code-or-text DV conditional on text, augmented full-sample DV, RO/legal-protection calls, total CAD, DV share, and negative controls;
- matched day-of-week placebo windows;
- same-calendar-date placebo windows;
- V-score sensitivity over window lengths, smoothing, AQI thresholds, and outcome scales;
- stacked negative-control/domestic-specificity tests;
- cumulative event-plus-post totals;
- a minimum credible evidence table.

Maintain project rules:
- no raw 911/CAD notes in processed outputs, reports, memos, or agent-run files;
- report calls as reported calls, not true DV incidence;
- avoid causal language;
- keep reusable raw data in source_data/;
- use experiments/ for empirical outputs;
- use agent_runs/ for logs;
- use dollar-sign math delimiters in Markdown only.

Before handoff, run:
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py

Do not implement the full empirical package yourself unless explicitly asked. Your job is planning, decomposition, and quality gate design for Cline.
```

## Validation Notes

Planned lightweight validation after writing this file:

1. scan this Markdown file for forbidden Obsidian math delimiters;
2. run `C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py`.

