# Prompt

Full task prompt received from Antigravity/Codex for this Orange Sky workload-index v3 trial.

## Core Instruction

Build a new, methodologically valid workload-index construction trial for the Orange Sky event. This is not a DV-first analysis. It is a police operational workload / cognitive-strain measurement trial inspired by the Beland police workload framework.

## Strategic Instruction

Use OpenRouter external API workhorses for thinking-heavy work:
- `deepseek/deepseek-v4-pro` for methodology design, formula critique, index specification, and interpretation guardrails
- Pin the official DeepSeek provider if the OpenRouter wrapper supports provider routing
- Disable model/provider fallback if the wrapper supports it
- Normalize reusable prompt prefixes for cache efficiency

API key read from environment variable `OpenrouterAPI`.

## Research Problem

The previous workload index was biased by extreme spike days. A raw daily normalized workload line overstates the event-window signal because one or two edge cases dominate the mean. We need a cleaner algebraic workload-index framework that separates:

1. demand volume;
2. task complexity;
3. processing delay / resource burden;
4. documentation or observability friction;
5. geographic dispersion;
6. reported DV-related calls only as a secondary appendix layer.

## Core Question

"Did the Orange Sky period show measurable changes in the public-safety production environment, including workload, processing delay, documentation quality, and call composition?"

## Required DeepSeek Methodology Blueprint

The prompt sent to DeepSeek V4 Pro asked for:
- exact algebraic formulas
- required unit of observation
- baseline construction
- robust aggregation rules
- event/control comparison design
- spike and leave-one-out diagnostics
- dashboard structure
- interpretation guardrails

See `deepseek_methodology_prompt.md` for the full prompt sent.
See `deepseek_methodology_response.md` for the full response received.