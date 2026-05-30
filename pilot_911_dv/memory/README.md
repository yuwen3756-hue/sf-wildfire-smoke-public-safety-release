# Project Memory System

This directory is the durable memory layer for the `pilot_911_dv` project. It is meant to be readable in Obsidian and usable by Codex, Antigravity, Cline, and external brainstorming tools.

## Two Layers

1. **Knowledge graph layer**: `knowledge_graph.md` links the main research anchors, experiments, hypotheses, measurement issues, and next-stage design choices.
2. **Milestone layer**: `milestones/` stores short markdown memories for important decisions, completed experiment stages, and interpretation updates.
3. **Shared external layer**: `shared_webai_memory.md` is the compact memory note that can be uploaded to WebAI projects so outside experts and local agents share the same privacy-safe context.

## How Agents Should Use This

- Start each major planning or audit session by reading `knowledge_graph.md` and the most recent files in `milestones/`.
- When a run changes the research direction, add a milestone note instead of burying the decision only in an agent-run log.
- Use wiki links such as `[[Beland Police Workload Anchor]]` and `[[2026-05-27 NLP Orange Sky Measurement Milestone]]` so Obsidian can show the graph.
- Keep memory notes concise, aggregate, and privacy-safe.

## Privacy

Do not store raw 911/CAD notes in memory files. Use aggregate counts, hashed IDs, and controlled labels only.

## Current Anchor

The main external anchor is:

- [[anchors/beland_police_workload_anchor|Beland Police Workload Anchor]]

The current project direction is:

- [[knowledge_graph|Knowledge Graph]]
- [[shared_webai_memory|Shared WebAI Memory Layer]]
- [[milestones/2026-05-28_common_memory_layer_update_milestone|2026-05-28 Common Memory Layer Update Milestone]]

LLM-assisted memory extractions are stored separately:

- [[llm_extractions/2026-05-27_beland_workload_openrouter_deepseek_v4_pro|2026-05-27 Beland Workload OpenRouter DeepSeek V4 Pro Extraction]]
