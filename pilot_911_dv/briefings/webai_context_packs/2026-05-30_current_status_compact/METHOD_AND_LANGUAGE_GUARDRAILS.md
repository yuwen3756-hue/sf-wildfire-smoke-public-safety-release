# Method and Language Guardrails

## Data Interpretation
Treat all public CAD and Fire/EMS streams as administrative reporting measures. They are not direct measures of underlying incident occurrence, private harm, medical need, or 911 demand.

## Allowed Language
- reported calls
- administrative dispatch records
- event-window comparison
- descriptive pattern
- denominator sensitivity
- measurement friction
- operational stress
- public CAD text sparsity
- consistent with / not consistent with
- requires stronger design

## Avoid
- true incidence
- smoke caused DV
- treatment effect
- causal impact
- proof of victim silence
- proof of police exhaustion
- proof of EMS surge
- proof of switchboard saturation
- proven solar shield effect

## SFFD/EMS Specific Guardrails
- Fire/EMS `nuek-vuh3` rows are response-level unit records.
- De-duplicated DEM `call_number` counts are call-level outcomes.
- Unit-response rows are burden diagnostics, not calls.
- Medical/respiratory proxy counts are broad and dominated by common SFFD categories, not a validated clinical respiratory outcome.

## Weather Specific Guardrails
Use "ground-cooling context" as the main phrase. "Solar shield" can be used only as informal shorthand for a plausible mechanism in which dense aloft smoke may reduce surface solar radiation. The current pack does not directly validate vertical smoke profile or radiation.

## Privacy Guardrails
This pack must not be used to request, reconstruct, or infer raw CAD notes, exact addresses, private identities, or sensitive incident examples. Use aggregate tables, hashed/provenance-safe references, and report-level summaries only.

