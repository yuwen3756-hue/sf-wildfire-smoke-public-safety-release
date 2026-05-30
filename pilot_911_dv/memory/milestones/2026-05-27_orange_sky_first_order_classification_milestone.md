# 2026-05-27 Orange Sky First-Order Classification Milestone

## Stage

The next NLP stage should shift from a DV-first classifier into a dataset-building task for the September 2020 Orange Sky event and matched comparison windows.

## Decision

The first-order label should be an operational call class inferred from structured fields and public text when available. DV-related classification remains a secondary label layered on top of the first-order class.

## Rationale

This matches the Beland police-workload anchor more closely. The immediate research value is to describe the event-window operating environment: call composition, broad service demands, documentation friction, and where DV-related context is hidden inside broad police categories.

## Dataset Rule

Preserve model outputs and provenance for manual review using hashed record IDs, structured fields, controlled class labels, confidence scores, and reason codes. Do not export raw CAD notes into processed outputs, reports, memory files, or agent-run logs.

## Classification Rule

If a row has no official interpretable call code or only an internal/non-semantic code, mark the first-order class as `unclassifiable_code_context` unless public text gives enough non-sensitive context for a conservative controlled class. Missing text is not a negative DV label and not a usable semantic class by itself.

## Prompt-Caching Rule

Use a stable system prompt, stable schema, stable controlled taxonomy, and batch format to improve OpenRouter prompt-cache reuse. Do not repeat the same record text solely to increase cache hits; repeated text increases token cost and can distort classification. The cache-friendly prefix should be the invariant rubric, not duplicated inputs.

## Next Action

Antigravity should plan the scale-up as a two-stage Cline task:

1. Build or repair the first-order event dataset and audit it.
2. Run DeepSeek V4 Flash classification over remaining eligible event-related records using privacy-safe outputs.
