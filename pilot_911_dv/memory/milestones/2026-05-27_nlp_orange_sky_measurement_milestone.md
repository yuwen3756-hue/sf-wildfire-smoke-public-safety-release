# 2026-05-27 NLP Orange Sky Measurement Milestone

## Stage

Large NLP supplement for the September 2020 Orange Sky event, using the current SF NLP marginal-value pipeline.

## Key Outputs

Experiment folder:

`pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial/`

Important files:

- `data/processed/nlp_labels_hashed_no_text.csv`
- `outputs/nlp_measurement_comparison_event_windows.csv`
- `outputs/nlp_added_cases_by_call_type.csv`
- `outputs/event_study_code_vs_keyword_vs_nlp.csv`
- `outputs/nlp_trial_audit.json`
- `outputs/nlp_trial_external_audit.json`

## Current Counts

- NLP-classified hashed records: `14,239`
- NLP labels:
  - positive: `166`
  - negative: `4,164`
  - uncertain: `2,003`
  - not classifiable: `7,906`
- Orange Sky text-available records in processed event envelope: `31,045`
- Orange Sky NLP classified records: `14,239`

## Descriptive Orange Sky Window

For September 10-15, 2020:

- total calls per day dipped during the event window and returned post-window;
- structured DV reported calls per day dipped modestly and rose post-window;
- NLP-added reported DV-related calls were present in pre, event, and post windows;
- combined code-or-NLP reported DV-related calls followed a similar dip/rebound descriptive pattern;
- NLP positive yield varies by window and must be read conditional on classified records.

## Measurement Finding

NLP identifies additional reported DV-related records not captured by structured-code DV. Most NLP-added positives are concentrated in `FIGHT NO WEAPON`, making that call type a promising target for cost-effective measurement expansion.

## Interpretation Guardrail

This milestone does **not** prove:

- true DV incidence rose or fell;
- victims were silent;
- police were exhausted;
- measurement error is fully ruled out.

It supports a more cautious claim:

> Structured-code under-detection exists, but NLP augmentation does not by itself resolve the mixed SF smoke-event pattern. The better next frame is operational stress and measurement friction in the emergency-response system.

## Next Action

Build an Orange Sky workload-and-measurement pack that combines:

- call volume;
- agency and priority mix;
- response-time and closure-time proxies;
- text availability and note-length proxies;
- structured, keyword, expanded-dictionary, and NLP-added reported DV-related measures;
- call-type substitution diagnostics.
