# Implementation Plan: Orange Sky Micro-Dynamics and Workload Pack

## Senior Architecture Decision

The `20280528` WebAI brainstorm moves the project from a narrow reported-DV event-window question toward a longer horizontal strategy:

- build privacy-safe datasets that show the public emergency-response system;
- treat NLP and `not_classifiable` records as measurement-friction diagnostics;
- connect the work to the Beland police-workload anchor through micro-dynamics;
- produce a professor-facing reproducible repo package with code, notebooks, plots, and an HTML report.

## Implemented First Slice

Create a new experiment:

`pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/`

Inputs:

- verified Orange Sky v0.2 first-order NLP labels;
- cached SF Socrata CAD data under `source_data/`;
- `20280528` WebAI brainstorm materials.

Outputs:

- hourly call composition panel;
- hourly classification coverage panel;
- DV denominator sensitivity panel;
- district-by-window panel;
- workload delay summary;
- six professor-facing plots;
- Markdown and HTML professor report;
- lightweight notebook;
- source references and run manifest.

## Subagent Strategy

Codex owns architecture and final audit. Antigravity should convert this implementation into a staged multi-agent production pipeline.

Recommended model allocation:

| Layer | Agent/model | Best tasks |
| --- | --- | --- |
| Architecture and final audit | Codex | methodology, privacy, professor report approval |
| Mid-level coordination | Antigravity | task decomposition, quality gates, Cline prompts |
| Cheap implementation | `deepseek/deepseek-v4-flash` | deterministic tables, plot scripts, schema checks |
| Higher-level synthesis | `deepseek/deepseek-v4-pro` | privacy-safe memo synthesis, professor narrative drafts |
| Exploratory critique | `openrouter/owl-alpha` | alternative figure/storyboard ideas after outputs exist |

All OpenRouter prompts should use stable prefixes, official-provider pinning where applicable, no fallbacks for cache-sensitive DeepSeek calls, and variable context at the end.

## Next Antigravity Decomposition

1. Verify the micro-dynamics pack and improve figure captions.
2. Implement the v0.3 not-classifiable secondary taxonomy and deterministic reallocation crosswalk.
3. Add a reviewer/professor dashboard polish layer, keeping Markdown and HTML aligned.
4. Create small subagent tasks for each output table and each plot.
5. Build a final professor package checklist: code, notebook, report, dashboard, privacy audit, and memory updates.

## Stop Conditions

- Any raw CAD note text in outputs, reports, logs, notebooks, prompts, or memory.
- Any row-count mismatch against the verified 43,222-record universe.
- Any narrative that treats reported-call counts as population-level harm.
- Any reallocation that turns broad disturbance language into DV without domestic/family/protective-order evidence.
