# Antigravity Prompt: Coordinate NLP Marginal-Value Scale-Up

You are Antigravity acting as Mid-Level Coordinator / Planner / Quality Gate for the `pilot_911_dv` project.

## Context

Codex completed a small SF NLP marginal-value supplement:

- Experiment folder: `pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial/`
- Builder: `pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py`
- First run: 40 OpenRouter/DeepSeek V4 Flash classified records.
- Source envelope: 673,415 cached calls.
- Text available: 183,230.
- NLP labels: 4 positive, 8 negative, 1 uncertain, 27 not_classifiable.
- NLP positives added over structured code: 4.
- Privacy scans and project harness passed.

The first run suggests NLP may recover some reported DV-related legal-protection/custody/context calls, but the not-classifiable rate is high.

## New Finding

Codex added `outputs/nlp_not_classifiable_control_classes.csv`, which maps the 27 not-classifiable records into controlled operational call-type buckets using structured call descriptions only. The largest not-classifiable buckets are traffic/vehicle, welfare/mental-health, assault/threat/fight, civil standby, suspicious/trespass, noise, and property/theft.

## Your Task

Create a scale-up implementation plan for Cline that keeps the work narrow and privacy-safe.

Required plan elements:

1. Review the current experiment outputs and builder.
2. Design a better stratified sample of 150-250 records, prioritizing:
   - non-structured-DV records;
   - text-available records;
   - expanded-dictionary hits;
   - Leslie-Wilson keyword hits;
   - welfare/assist, assault/threat/fight, civil standby, suspicious/trespass, disturbance/noise;
   - smoke-event and matched non-event windows.
3. Downweight traffic/vehicle records unless used as clean negative controls.
4. Preserve the controlled `control_call_class` layer, but do not treat it as a DV/NLP label.
5. Require aggregate outputs only. No raw notes in CSV, JSON, Markdown, plots, or logs.
6. Add or update audit checks for:
   - no raw note columns;
   - no raw text export;
   - all hashes are salted;
   - missing notes are not coded as NLP negative;
   - not-classifiable records remain distinct from negative controls.
7. Decompose work into isolated Cline prompts.

Run only lightweight validation unless Cline is explicitly asked to scale classification:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
```

Do not expose the OpenRouter API key in files, logs, or prompts.
