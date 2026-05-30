# 2026-05-28 WebAI Unclassifiable Pack Milestone

## Stage

Created a privacy-safe WebAI upload pack for secondary analysis of the
`not_classifiable` share in the September 2020 Orange Sky first-order NLP
dataset.

## Output

Pack folder:

`pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/webai_uploads/2026-05-28_unclassifiable_analysis_pack/`

Reusable builder:

`pilot_911_dv/src/build_webai_unclassifiable_pack.py`

## Key Counts

- Total processed records: $43,222$
- `not_classifiable` records: $19,098$
- `not_classifiable` rate: $0.4419$
- Positive reported-DV NLP labels: $198$
- Uncertain reported-DV NLP labels: $2,371$

The `not_classifiable` rate is similar across pre-event, event, post-event, and
seasonal comparison windows, which points toward broad measurement friction and
sparse public text rather than an event-only anomaly.

## Privacy Rule

The WebAI pack excludes raw CAD notes, model request payloads, and classification
caches. It includes only hashed IDs, structured descriptions already present in
the processed no-text dataset, aggregate summaries, and controlled labels.

## Interpretation

The unclassifiable slice should now be treated as a measurement object in its
own right. It may reveal administrative coding, brief generic public text,
internal-code context, and public-safety ambiguity that mediate how reported
calls become analyzable public data.

## Next Action

Use WebAI to critique the secondary taxonomy and propose a repair pass that can
separate records that can be safely reallocated into operational classes from
records that should remain unclassifiable.
