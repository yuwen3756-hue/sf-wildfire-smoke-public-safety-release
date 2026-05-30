# 2026-05-27 OpenRouter Memory Extraction Milestone

## Stage

LLM-assisted memory extraction for the Beland police-workload anchor and current NLP measurement direction.

## Model And Routing

- Provider interface: OpenRouter
- Model id: `deepseek/deepseek-v4-pro`
- Routing: cheapest-price provider sorting with `provider.sort = price`
- Input style: stable system prompt prefix, dynamic project-memory notes in the user message

## Cache And Cost

The successful extraction reported:

- prompt tokens: `2,649`
- cached prompt tokens: `2,560`
- completion tokens: `2,482`
- total tokens: `5,131`
- reported cost: about `$0.0022`

This confirms that the memory-extraction prompt structure can achieve high cache reuse when the stable prefix is preserved.

## Output

- JSON: `memory/llm_extractions/2026-05-27_beland_workload_openrouter_deepseek_v4_pro.json`
- Markdown: `memory/llm_extractions/2026-05-27_beland_workload_openrouter_deepseek_v4_pro.md`

## Use Rule

Treat LLM-assisted memory as a synthesis aid, not the source of record. Keep the human-reviewed anchor and project outputs as primary evidence.
