# Coordination Prompt Sent to Antigravity

```markdown
# Coordination Update: Delegate Professor Report Construction to Cline

Antigravity, please do not implement the final professor-facing synthesis directly.

Your role in this task is **mid-level coordinator and reviewer only**:
1. Refine the task plan.
2. Prepare a clear Cline workhorse prompt.
3. Let Cline implement the professor-facing synthesis/report package in VSCode.
4. Review Cline’s outputs.
5. Give feedback in a loop until the package is clean.
6. Run final validation checks and report status back.

## Cline Should Do the Implementation

Please delegate the actual writing/package construction to Cline in VSCode.

Cline should create or update:

```text
pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/professor_synthesis_report.md
```

And, if useful, update the release package README or report index to link to it.

## Antigravity Should Check

After Cline finishes, Antigravity should verify:

1. The report explains the full evidence chain:
   - v0.3 hybrid classification
   - v0.2 vs v0.3 full-CAD correction
   - PASSING CALL / denominator sensitivity
   - historical wildfire-smoke AQI panel
   - COVID and weather robustness
   - additional public-safety datasets
   - source adequacy audit

2. The report does **not** overclaim causality.
   Use:
   - reported calls
   - event-window comparison
   - descriptive pattern
   - consistent with

   Avoid:
   - smoke caused
   - treatment effect
   - causal impact
   - DV incidence rose/fell

3. The public-facing terminology avoids making “Beland” the headline.
   Use:
   - “historical wildfire-smoke AQI panel”
   - “prior air-pollution and policing evidence”

4. The preferred Orange Sky workload result is Tier B:
   - excludes `call_type_final_desc == "PASSING CALL"`
   - denominator: 122,690
   - Tier D is strict robustness

5. The report clearly states the main thesis:

   > Across the Orange Sky full-CAD analysis and the historical wildfire-smoke AQI panel, the public-data evidence does not show a robust surge in composite police workload during the focal smoke event. Instead, severe smoke days are associated with lower reported CAD call volume, while administrative/on-view records and text-availability selection explain several earlier apparent workload shifts. The preferred interpretation is a reporting, mobility, and dispatch-measurement story rather than a direct incidence story.

6. The memory hook is triggered if a professor-facing synthesis artifact is created. Add/update memory only after reviewing the final Cline output.

## Required Final Checks

After Cline completes and Antigravity reviews:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

Also scan newly written Markdown for forbidden Obsidian math delimiters:
- no `\(`
- no `\)`
- no `\[`
- no `\]`

## Output Required From Antigravity

Return:

- Cline prompt used
- Files Cline created/modified
- Feedback loop summary
- Validation results
- Final status:
  - `Ready for professor report`
  - `Revise before report`
  - `Stop`
```
