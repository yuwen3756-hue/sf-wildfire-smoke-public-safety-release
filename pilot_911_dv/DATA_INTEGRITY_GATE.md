# Data-Integrity Gate Checklist

This checklist defines the gate that must pass before the September 2020 smoke finding is used for theory or paper framing.

## Gate Question

Did the smoke event really change observed emergency-call behavior, or did our data construction create that pattern?

## Pass Conditions

| Check | Pass condition |
| --- | --- |
| Source cache | Matching source data are reused from `source_data/`, or a new cached source is created with manifest and hash |
| CAD extraction | Local daily row counts are complete and, where feasible, match Socrata aggregate counts |
| Date handling | Results are stable under documented date parsing choices |
| Duplicates | Duplicate CAD identifiers are counted and do not drive the event-window dip |
| Redaction | Sensitive/redacted rates are measured and do not explain the event-window pattern |
| Notes availability | Notes nonmissing rates are measured and do not create a classifier artifact |
| Classification | Structured DV, notes-only DV, combined DV, and RO-related outcomes are separated transparently |
| Exposure | AQI/PM2.5 spike is documented; independent verification is added or explicitly left open |
| Negative controls | Other call categories show interpretable smoke-period changes |
| Calendar placebo | Same post-Labor-Day window in control years does not fully reproduce the 2020 pattern |
| Lag/rebound | Event-time outputs show whether reported calls are suppressed, displaced, or rebound |
| Privacy | No raw call notes appear in processed outputs or documentation |

## Final Status Labels

Use exactly one:

- `pass_real_pattern`
- `fail_artifact_likely`
- `inconclusive_needs_more_data`

## Required Memo Language

Use:

- "reported calls"
- "observed calls"
- "event-window comparison"
- "consistent with reporting suppression"
- "measurement/observability"

Avoid:

- "smoke reduced DV"
- "smoke increased DV"
- "true incidence"
- causal claims unless a later design supports them
