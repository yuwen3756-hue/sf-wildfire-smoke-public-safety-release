# Phase 0L Disaster-Shock Infrastructure Design Gate

## Active Stage

`2026-06-20 Phase 0L Disaster-Shock Infrastructure Design Gate`

## Direction Decision

The professor approved the transition from ordinary environmental exposures to
infrastructure-level shocks. Severe disasters, including hurricanes, are the
anchor example. The design must not require one identical hurricane to affect
all four cities. Instead, it must define a common disaster taxonomy and common
severity fields that can represent locally relevant events in San Francisco,
Cincinnati, New Orleans, and New York City.

## Research Frame

The primary question is descriptive and measurement-oriented:

> How do system-disruptive disasters alter reported-call workload, call
> composition, source continuity, and observable dispatch operations in public
> city-day CAD data?

The project does not treat reported calls as true incidence. Disaster periods
may change help-seeking, call routing, dispatch capacity, documentation,
classification, data publication, or source continuity.

## Candidate Taxonomy

The shared taxonomy should initially cover:

1. tropical cyclones and hurricanes;
2. flooding and extreme precipitation;
3. severe convective storms, high winds, and tornadoes;
4. winter storms and extreme cold;
5. wildfire or other city-relevant natural disasters;
6. disaster-linked power outages as an infrastructure-severity measure.

The taxonomy may distinguish hazard type from infrastructure consequences. A
power outage is not automatically interchangeable with the disaster that
caused it.

## First-Hand Sources

Formal evidence must come from official or reproducible first-hand sources:

- NOAA Storm Events Database;
- FEMA Disaster Declarations Summaries;
- NHC HURDAT2 and official tropical-cyclone reports where relevant;
- NWS event products or official local storm reports where needed;
- EAGLE-I or another documented public outage source for county-level outage
  intensity;
- directly inspected city panel files and source-presence diagnostics.

NotebookLM, WebAI, and literature syntheses may identify leads but cannot
approve events, dates, exposure values, or source claims.

## Phase 0L Required Outputs

1. A source-of-record disaster exposure inventory for all four cities.
2. A harmonized event taxonomy and severity-field specification.
3. A metadata-only city-event candidate inventory based on official sources.
4. A panel-overlap matrix showing whether candidate event windows intersect
   source-present outcome dates.
5. A source-continuity and missingness risk assessment for each city-event pair.
6. A design memo comparing pooled, stacked-event, and city-specific descriptive
   strategies.
7. A formal recommendation for the first buildable disaster-exposure branch.

## Acceptance Gates

- Every candidate event is traceable to an official source and stable event ID
  where available.
- Hazard start/end dates, declaration dates, and outage windows are stored as
  distinct fields rather than silently conflated.
- City exposure is justified through county/FIPS, official impact area, storm
  track, or another documented spatial rule.
- Candidate discovery is independent of CAD outcome movements.
- Panel overlap and source-presence coverage are computed before any analysis.
- The design supports heterogeneous local disasters under one harmonized
  schema; it does not claim that every event affects every city.
- Reports use reported-call and descriptive measurement language.

## Hard Stops

- No outcome-driven event selection.
- No exposure-to-outcome joins in Phase 0L.
- No event-window estimates, regressions, causal claims, or incidence claims.
- No substitution of FEMA declaration dates for physical impact dates without
  an explicit field and caveat.
- No unsupported assumption that all four cities share PSAP or CAD architecture.
- No raw CAD notes, identifiers, exact addresses, or API keys.

## Formal Agent Order

1. **Antigravity**: heavy pre-calculation, source/design synthesis, and narrow
   Cline task specification.
2. **Cline**: workhorse implementation of the approved metadata and exposure
   infrastructure only.
3. **OpenCode Reviewer**: reproducibility, package clarity, and contract review.
4. **Second Senior Auditor**: source-of-record, spatial assignment, stale
   artifact, memory, and harness audit.
5. **Antigravity**: synthesis of implementation and both independent reviews.
6. **Codex**: final methodology decision and approval of any exposure-panel join.
