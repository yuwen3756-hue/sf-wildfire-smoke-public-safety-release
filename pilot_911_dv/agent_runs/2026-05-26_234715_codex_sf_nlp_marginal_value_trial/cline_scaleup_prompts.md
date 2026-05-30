# Cline Scale-Up Prompts

## Prompt 1: Add Stratified Sampling Controls

Modify `pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py` to support a better bounded sample for the next run.

Requirements:

- Add CLI options:
  - `--sample-size`, aliasing or replacing `--max-llm-records`;
  - `--negative-control-share`;
  - `--event-window-share`;
  - `--random-seed`.
- Preserve the current default behavior for a 40-record small run.
- Prioritize non-structured-DV, text-available records from:
  - Leslie-Wilson keyword hits;
  - expanded-dictionary hits;
  - welfare/assist;
  - assault/threat/fight;
  - civil standby;
  - suspicious/trespass;
  - disturbance/noise;
  - event-window and matched non-event windows.
- Downweight traffic/vehicle except as clean negative controls.
- Keep `control_call_class` as a structured operational bucket, separate from `dv_nlp_label`.
- Do not export raw notes.

Validation:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py --sample-size 40
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
```

## Prompt 2: Add Supplement Audit Script

Create `pilot_911_dv/src/audit_sf_nlp_marginal_value_trial.py`.

Checks:

- Required outputs exist.
- No raw note columns or raw note text markers in outputs.
- `nlp_trial_audit.json` has:
  - `raw_notes_exported = false`;
  - `missing_notes_treated_as_non_dv = false`;
  - `all_outputs_aggregate_only = true`.
- NLP labels use only:
  - `positive`;
  - `negative`;
  - `uncertain`;
  - `not_classifiable`.
- Not-classifiable records are not counted as negatives.
- `control_call_class` exists and is from a controlled vocabulary.
- Markdown uses dollar-sign math delimiters only.

Validation:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_nlp_marginal_value_trial.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
```

## Prompt 3: Run a 150-250 Record Scale-Up Only After Approval

After Antigravity approval, run:

```powershell
$env:OpenrouterAPI='<provided at runtime only>'
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py --sample-size 200
Remove-Item Env:OpenrouterAPI -ErrorAction SilentlyContinue
```

Do not write the API key anywhere. Report only aggregate counts and whether the scale-up looks like Case A, B, C, or D.
