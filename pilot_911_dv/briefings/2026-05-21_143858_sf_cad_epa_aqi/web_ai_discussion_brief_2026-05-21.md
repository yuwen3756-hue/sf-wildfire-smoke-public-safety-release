# Web AI Discussion Brief: SF CAD, DV Measurement, and 2020 Wildfire Smoke

Generated: 2026-05-21  
Project: public 911/CAD domestic violence measurement pilot  
Location: San Francisco, California  
Primary event window: 2020-09-10 to 2020-09-14  
Gate status: `pass_real_pattern`

## One-Sentence Summary

The September 2020 San Francisco wildfire-smoke episode appears to be a real
observed-call pattern rather than a data-construction artifact, but it should
be interpreted as a reporting and observability result, not as evidence about
true domestic violence incidence.

## Data Sources

- San Francisco Law Enforcement Dispatched Calls for Service - Closed
  - Socrata ID: `2zdj-bwza`
  - Source cache: `source_data/socrata/sf_2zdj-bwza/`
- EPA AirData daily AQI by county
  - 2020 county AQI merge used for San Francisco County.
- NOAA SFO Airport daily weather summaries
  - Station: `USW00023234`
  - Used as secondary exposure validation through temperature, wind, and haze.

## Key Audit Facts

| Diagnostic | Value |
| --- | ---: |
| SF CAD rows in 2020 event window | 128,437 |
| Daily panel days | 76 |
| Date range | 2020-08-01 to 2020-10-15 |
| AQI merge rate | 100% |
| Max AQI | 223 |
| PM2.5 unhealthy days | 8 |
| Notes nonmissing rate | 21.3% |
| Notes redacted rate | 2.8% |
| Structured DV calls | 1,040 |
| Notes DV calls | 168 |
| Combined DV calls | 1,208 |
| Direct DV calls | 1,041 |
| RO-related calls | 167 |

## Main Event-Window Pattern

| Period | Mean combined DV calls | Mean total CAD calls |
| --- | ---: | ---: |
| Pre-event | 15.35 | 1,675.38 |
| Smoke event | 14.40 | 1,613.00 |
| Post-event | 16.84 | 1,721.19 |

The smoke window shows a modest drop in reported combined DV calls and total
CAD calls, followed by a post-event rebound. This is more naturally discussed
as an observed emergency-reporting pattern than as a direct violence pattern.

## Why The Result Is Not Just A Pipeline Artifact

The data-integrity gate passed 19 checks with zero warnings:

- source references and source manifests exist;
- CAD row counts, hashes, and source-cache paths are recorded;
- daily dates are continuous;
- critical timestamp fields are complete;
- duplicate CAD identifiers do not explain the pattern;
- timezone/date parsing checks are clean;
- subcategory counts are bounded by total calls;
- DV shares are mathematically valid;
- RO-related outcomes are separated from direct DV outcomes;
- NOAA weather exposure fields are merged;
- exposure pattern is independently verified;
- negative controls do not indicate a general reporting blackout;
- Labor Day placebo years are present and clean;
- event-time lag/rebound panel is valid;
- memo narrative claims are verified against the saved CSVs.

## Interpretation Boundary

Use this language:

- reported calls;
- observed calls;
- emergency reporting;
- observability;
- measurement;
- descriptive event-window pattern;
- consistent with reporting or service-use changes.

Avoid this language:

- smoke caused domestic violence to rise or fall;
- true domestic violence incidence changed;
- causal effect;
- clean treatment effect.

## Current Best Research Framing

The strongest current framing is:

> Wildfire smoke and visible environmental disaster conditions may change the
> observability of domestic violence in public 911/CAD data.

This is more credible than a simple pollution-aggression story because the
observed pattern is not a DV spike. Both total CAD calls and reported DV calls
fall slightly during the smoke window, then rebound afterward.

## Things To Ask Web AIs To Brainstorm

1. What mechanisms could explain a smoke-period reduction in observed 911/CAD
   calls without implying a reduction in true underlying harm?
2. How should a paper distinguish reporting suppression, mobility reduction,
   emergency-service triage, and delayed help-seeking?
3. What negative-control outcomes should be added beyond traffic, theft,
   alarms, noise, suspicious person, welfare, and officer-initiated calls?
4. How should RO-related calls be modeled separately from direct DV calls?
5. What exposure upgrades are most valuable: hourly monitor PM2.5, smoke
   plume polygons, visibility, wind, neighborhood exposure, or indoor air
   conditioning proxies?
6. What design would best compare visible wildfire smoke to less visible high
   pollution days?
7. How should COVID-era confounding be handled for September 2020?
8. What alternative cities or datasets could replicate this observability
   mechanism?

## Suggested Next Empirical Step

Build a multi-year and potentially multi-city panel that separates:

- visible wildfire-smoke days;
- high-PM2.5 but less visually salient days;
- normal post-Labor-Day comparison windows;
- total reporting volume;
- DV share;
- direct DV;
- RO/legal-protection calls;
- severe-call markers;
- negative-control categories.

The next paper should be framed around measurement and reporting behavior
unless later designs support stronger causal claims.
