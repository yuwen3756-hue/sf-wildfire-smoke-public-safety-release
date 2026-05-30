# Project Rules

These rules apply to Codex, Antigravity, and any subagent working on this project.

## Data Integrity First

- Treat the September 2020 smoke result as unresolved until the data-integrity gate is complete.
- Distinguish a real exposure event from a real outcome pattern.
- Do not interpret a fall in reported calls as a fall in true domestic violence incidence.
- Check extraction, date parsing, duplicate rows, missing timestamps, sensitivity/redaction, category shifts, and total-call denominators before theorizing.

## Source Data Cache

- Canonical raw public downloads belong in `pilot_911_dv/source_data/`.
- Experiments should read from the shared source cache when a matching query signature already exists.
- Do not re-download source data into an experiment folder unless no matching cached source exists.
- Every cached source must have a manifest with source URL, query parameters, download timestamp, row count, file size, hash, downloader script, and API-limit notes.
- Every experiment must include `metadata/source_references.json` linking derived outputs back to source cache files and manifests.

## Experiment Organization

- Empirical trials belong in `pilot_911_dv/experiments/<experiment_id>/`.
- Agent work logs belong in `pilot_911_dv/agent_runs/<timestamp>_<agent>_<task>/`.
- Shared reusable code belongs in `pilot_911_dv/src/`.
- Tests belong in `pilot_911_dv/tests/`.
- Each agent run must include `prompt.md`, `actions.md`, `files_changed.md`, `validation.md`, and `open_questions.md`.

## Project Memory

- Durable project memory belongs in `pilot_911_dv/memory/`.
- The active two-layer memory system is:
  - `memory/knowledge_graph.md` for Obsidian-readable links among experiments, hypotheses, anchors, and measures;
  - `memory/milestones/` for short dated memories of important decisions and empirical stages.
- The shared external memory file is `memory/shared_webai_memory.md`; it is the compact privacy-safe
  context that should travel with WebAI upload packs and external-review prompts.
- Before major planning, implementation, or audit work, agents should read `memory/knowledge_graph.md` and the newest milestone notes.
- When a run changes the research direction or interpretation, add or update a milestone note.
- Apply the deterministic memory hook: read memory before major work, update memory when a run creates
  a new experiment, changes interpretation, changes a taxonomy/schema, creates a WebAI/professor
  package, or changes next-stage direction, and log either "memory updated" or "memory update not
  triggered" in the agent-run files.
- Memory files must be aggregate, privacy-safe, and free of raw 911/CAD notes.
- LLM-assisted memory extraction may use OpenRouter only on already privacy-safe notes. Store generated syntheses under `memory/llm_extractions/` and treat them as secondary to human-reviewed anchors and experiment outputs.

## Privacy

- Never expose raw 911/CAD notes in public outputs, memos, notebooks, HTML, logs, plots, or prompts.
- Drop raw note columns from processed classified files.
- Use aggregate counts, redacted snippets, short controlled examples, or hashed row IDs only.
- Treat suppressed sensitive-call notes as a substantive data limitation, not a nuisance.

## Research Language

- Use descriptive language: "reported calls", "observed calls", "event-window comparison", "consistent with".
- Do not claim that smoke caused true domestic violence to rise or fall.
- Keep the main interpretation focused on reporting, observability, measurement, and service-use behavior until stronger identification exists.

## Markdown

- For Obsidian-compatible Markdown, use `$...$` and `$$...$$` math delimiters only.
- Do not use backslash-parenthesis or backslash-bracket LaTeX delimiters in Markdown notes unless explicitly requested.

## Agent Roles & Coordination Hierarchy

This project enforces a clear coordination hierarchy to optimize execution costs and design quality:

- **Codex (Senior Coordinator / Final Auditor)**: Governs macro research design, methodology, and final quality audits.
- **Antigravity (Mid-Level Coordinator / Planner)**: Refines plans from Codex, checks current workspace state,
  constructs `implementation_plan.md` and `task.md` checklists, decomposes work into isolated subtasks, delegates to
  workhorse subagents (e.g., Cline), and runs audit verification.
- **Cline (Workhorse Implementer)**: Calls cheap, fast models (e.g., DeepSeek-V4-Flash) to implement specific, narrow
  coding or data-processing tasks under close coordination. **All prompts sent to Cline must adhere to the DeepSeek KV Cache Optimization Rules (deterministic serialization using DeterministicSerializer, stable static prefix at the beginning, variable inputs at the end) and must pin the official "DeepSeek" provider to maximize cache hit rates.**


For details on coordinator roles, task delegation, and execution protocols, see [skills.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/skills.md).

Reusable handoff templates and checklists live in `COORDINATION.md` and
`coordination/templates/`. Use `src/scaffold_agent_run.py` to initialize
agent-run folders, and use `src/check_project_harness.py` as the lightweight
project-level check before escalation.
