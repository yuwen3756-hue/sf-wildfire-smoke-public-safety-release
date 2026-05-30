# 2026-05-28 Common Memory Layer Update Milestone

## Stage

Updated the project memory system after the Orange Sky first-order NLP v0.2
scale-up, authenticity repair, and WebAI unclassifiable upload pack.

## Key Outputs Incorporated

- Full Orange Sky first-order NLP dataset:
  `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/`
- WebAI unclassifiable upload pack:
  `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/webai_uploads/2026-05-28_unclassifiable_analysis_pack/`
- Shared WebAI memory note:
  `pilot_911_dv/memory/shared_webai_memory.md`

## Current Verified Dataset State

- Processed records: $43,222$
- Classification cache records: $43,222$
- Successful classifications: $43,213$
- Explicit fallback/default records: $9$
- Positive reported-DV labels: $198$
- Uncertain reported-DV labels: $2,371$
- Not-classifiable reported-DV labels: $19,098$
- Negative reported-DV labels: $21,555$

## Interpretation Update

The major update is that the project now has a common memory layer usable by
Codex, Antigravity, Cline, Obsidian, and WebAI. The Orange Sky NLP dataset should
be treated as both:

- a reported-DV measurement supplement; and
- a public-safety documentation and measurement-friction dataset.

The large not-classifiable share is not automatically a failure. It is evidence
that sparse public CAD text, administrative status language, internal-code
context, and public-safety ambiguity are central to the measurement problem.

## Next Action

Use the WebAI unclassifiable pack to refine a secondary taxonomy. Then decide
which records can be safely reallocated into operational classes and which
should remain explicitly not classifiable.
