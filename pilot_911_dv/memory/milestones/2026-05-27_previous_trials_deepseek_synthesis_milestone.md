# 2026-05-27 Previous Trials DeepSeek Synthesis Milestone

## Stage

LLM-assisted synthesis across previous privacy-safe trials and planning artifacts.

## Inputs

The extraction used already privacy-safe memory notes, reports, memos, audit JSON, and aggregate CSV summaries from:

- Beland police-workload anchor;
- SF 2017-2024 smoke-DV validity pack v2;
- SF NLP marginal-value supplement;
- Codex Beland/DV measurement plan.

No raw Socrata cache files, raw CAD notes, or classification cache JSONL files were sent.

## Model And Cost

- OpenRouter model: `deepseek/deepseek-v4-pro`
- Routing: `provider.sort = price`
- Total tokens: `28,202`
- Reported cost: about `$0.0130`
- Cached prompt tokens: `0` for this large run, because most of the input was new source material.

## Outputs

- JSON: `memory/llm_extractions/2026-05-27_previous_trials_synthesis_deepseek_v4_pro.json`
- Markdown: `memory/llm_extractions/2026-05-27_previous_trials_synthesis_deepseek_v4_pro.md`

## Codex Audit

Codex lightly edited the Markdown output to fix encoding artifacts and soften one over-broad claim about all SF smoke windows. Treat this synthesis as secondary memory, not source-of-record evidence.
