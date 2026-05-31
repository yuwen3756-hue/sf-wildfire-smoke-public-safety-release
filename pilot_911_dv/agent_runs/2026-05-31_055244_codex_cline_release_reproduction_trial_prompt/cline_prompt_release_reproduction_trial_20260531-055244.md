# External Cline Prompt: Release Reproduction Trial

**Prompt ID:** `cline-release-reproduction-trial-20260531-055244`
**Coordinator:** Codex
**Intended agent:** External Cline workhorse agent
**Workspace root:** `c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic`
**Release package:** `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi`
**Committed baseline:** `aa22bc3` (`Update release package and reviewer reproducibility materials`)

## Stable Static Instructions

You are Cline, acting as an external human-like reviewer and reproduction tester.

Your role is not to improve the package and not to run new research. Your role is to behave like a careful outside reviewer who has just received the release package and wants to see whether the package can reproduce its published, non-NLP results from the included scripts, processed data, notebook, reports, and validation tools.

Work independently and skeptically:

- Start from the release package instructions, as a person would.
- Do not assume the package is correct.
- Record what you tried, what worked, what failed, and what confused you.
- Prefer running documented commands before inventing your own.
- If you need to inspect code, inspect only enough to understand the documented workflow.
- Keep all trial notes and generated outputs inside your own agent-run folder.
- Do not modify release-package source files, reports, notebooks, metadata, or data.
- If a command would overwrite package outputs, stop and instead describe the risk.

## Hard Prohibitions

Do not run NLP classification.

Do not call DeepSeek, OpenRouter, OpenAI, or any external LLM API.

Do not set or request API keys.

Do not run scripts in any mode that regenerates first-order NLP labels, DV labels, or LLM caches.

Do not expose raw CAD notes. Do not print examples of raw notes. Do not export raw note columns.

Do not use causal/incidence language such as "smoke caused", "treatment effect", "true incidence", "proof of victim silence", or "police exhaustion".

Do not edit the package to make the reproduction pass. This is a trial, not a repair pass.

## Trial Objective

Assess whether a first-time reviewer can reproduce the release package's main non-NLP results without rerunning NLP classification.

The trial should answer:

1. Can the reviewer find the correct entry points?
2. Do the documented validation commands run?
3. Can the reviewer execute the consolidated reviewer notebook or enough of it to reproduce/check the main non-NLP outputs?
4. Do reproduced or loaded results match the report's key published values?
5. Are any files unnecessary, stale, confusing, nonportable, or privacy-risky?
6. What instructions should be improved before sending the package to a professor or outside reviewer?

## Setup

Create your own run folder:

`pilot_911_dv/agent_runs/YYYY-MM-DD_HHMMSS_cline_release_reproduction_trial/`

Inside it create:

- `README.md`
- `actions.md`
- `commands.md`
- `results_checklist.md`
- `confusions_and_blockers.md`
- `privacy_and_hygiene_audit.md`
- `final_reproduction_report.md`
- `outputs/`

Do not write generated files into the release package unless the package documentation explicitly requires it and the command is read-only or validation-only.

Use this Python if available:

`C:\Users\zhuyw\anaconda3\python.exe`

If unavailable, use `python` from the active environment and record the exact executable path and version.

## Human-Like Reviewer Protocol

### Step 1: Orientation

Read only these entry points first:

- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/README.md`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/index.md`
- `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/data/README.md`

In `confusions_and_blockers.md`, write:

- What appears to be the main report?
- What appears to be the main reproduction notebook?
- What command appears to verify the release?
- Are there any stale links or references to missing files?

### Step 2: Release Verification

From the release package root, run:

```powershell
cd "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi"
C:\Users\zhuyw\anaconda3\python.exe src/check_release_outputs.py
```

Record:

- exit code
- whether all required files exist
- whether the privacy check passes
- any warnings or missing optional outputs

### Step 3: Project-Level Validation

From the workspace root, run:

```powershell
cd "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic"
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```

Then run:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

Record the pass/fail status and the number of tests collected/passed.

### Step 4: Notebook Trial Without NLP

Try to execute the consolidated reviewer notebook without changing package files.

Notebook path:

`pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb`

Preferred command:

```powershell
cd "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi"
C:\Users\zhuyw\anaconda3\python.exe -m jupyter nbconvert --to notebook --execute notebooks/reviewer_reproduce_and_explore.ipynb --output-dir "..\..\..\agent_runs\YYYY-MM-DD_HHMMSS_cline_release_reproduction_trial\outputs" --output "reviewer_reproduce_and_explore.executed.ipynb" --ExecutePreprocessor.timeout=900
```

Replace `YYYY-MM-DD_HHMMSS_cline_release_reproduction_trial` with your actual run-folder name.

If Jupyter is unavailable, do not install packages unless the release README explicitly instructs it. Instead:

- record the missing dependency;
- run the non-notebook validation and CSV checks in Steps 5-6;
- note that notebook execution was blocked by environment setup.

### Step 5: Non-NLP Result Checks From Included Outputs

Using only included CSV outputs and reports, verify these expected values. You may write a small one-off script inside your agent-run folder if useful. Do not modify the release package.

Expected classification/data coverage:

- v0.2 text-available records: `43,222`
- v0.3 full CAD records: `155,341`
- v0.3 missing-text/dictionary-fallback records: `112,119`
- Tier A denominator: `155,341`
- Tier B denominator: `122,690`
- Tier C denominator: `122,549`
- Tier D denominator: `116,518`

Expected Orange Sky workload findings:

- Preferred Tier B event composite workload index: approximately `0.057` SD.
- Event mean daily call volume under Tier B: approximately `1,633.0`.
- Pre-event mean daily call volume under Tier B: approximately `1,714.1`.
- Post-event mean daily call volume under Tier B: approximately `1,720.8`.
- Seasonal-control mean daily call volume under Tier B: approximately `1,634.5`.
- The event composite should remain inside the +/- 0.5 SD noise band.

Expected historical AQI panel findings:

- Severe smoke reported CAD call-volume coefficient: approximately `-7.36`, with p-value around `0.0148`.
- Extreme smoke reported CAD call-volume coefficient: approximately `-9.36`, with p-value around `0.0060`.
- Extreme-smoke PD Incident Reports total coefficient: approximately `-3.46`, with p-value around `0.0013`.

For each value, record:

- source file used;
- exact value found;
- whether it matches within rounding tolerance;
- if not found, where you looked and what was missing.

### Step 6: Privacy and Hygiene Audit

Inspect release package contents as a reviewer would.

Check for:

- `__pycache__`, `.pyc`, `.tmp`, `.bak`, `.log`, `.ipynb_checkpoints`
- local absolute maintainer paths such as `C:\Users\zhuyw`
- stale references to deleted legacy files:
  - `notebooks/reproduce_smoke_aqi_panel.ipynb`
  - `report/professor_synthesis_report.md`
  - `report/reproduction_methodology_guide.md`
- raw note columns in released CSVs:
  - `call_type_original_notes`
  - `call_type_final_notes`
  - `notes`
- raw exact spatial or identifier columns in row-level label files:
  - address
  - latitude/longitude
  - coordinates
  - raw CAD number
  - raw incident number

Do not print row-level sensitive values. Report only column names and pass/fail.

### Step 7: Human-Reviewer Usability Notes

In `confusions_and_blockers.md`, answer:

- Did you know where to start within 5 minutes?
- Was it clear which notebook replaced older notebooks?
- Was it clear which scripts are validation-only versus rebuild scripts?
- Was it clear that NLP classification is not part of the reproduction trial?
- Was it clear where the four public-safety datasets enter the analysis?
- Was it clear why CAD, PD Incidents, RIPA Stops, and Use of Force are parallel panels rather than one merged database?
- Was the Workload Index v3 derivation understandable?
- Were any links stale?
- Were any commands nonportable?

### Step 8: Final Report

Write `final_reproduction_report.md` with this exact structure:

```md
# Cline Release Reproduction Trial Report

## Trial Metadata

- Prompt ID:
- Release package path:
- Git commit at start:
- Python executable:
- Python version:
- Start/end time:

## Verdict

Choose one:

- PASS: A reviewer can reproduce/check the main non-NLP results from the release package.
- PASS WITH NOTES: Reproduction works, but instructions or environment setup need improvement.
- FAIL: Reproduction cannot be completed from the package as delivered.

## Commands Run

Summarize commands and exit codes.

## Result Match Table

| Check | Expected | Found | Source File | Status |
|---|---:|---:|---|---|

## Notebook Execution

State whether the notebook executed and where the executed copy is saved.

## Privacy and Hygiene

State whether raw notes, raw identifiers, local paths, generated caches, or stale legacy references were found.

## Human-Reviewer Notes

List confusions, friction points, and missing instructions.

## Recommended Repairs

List only concrete, narrow repairs. Do not implement them.
```

## Final Constraint

Do not repair the package. Do not rerun NLP. Do not call external LLM APIs. Your deliverable is an audit/reproduction-trial report only.
