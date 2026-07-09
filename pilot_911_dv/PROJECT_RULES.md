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
- Agent work logs belong in the external archive by default:
  `C:\AI Project\agent-run-logs\RA_Topic\pilot_911_dv\agent_runs\<timestamp>_<agent>_<task>\`.
  `pilot_911_dv/agent_runs/` is a repo-local pointer/stub only.
- Shared reusable code belongs in `pilot_911_dv/src/`.
- Tests belong in `pilot_911_dv/tests/`.
- Each agent run must include `prompt.md`, `actions.md`, `files_changed.md`, `validation.md`, and `open_questions.md`.
- Reusable swarm-agent workflow code lives outside the research repo at
  `C:\AI Project\loop-swarming-agents\`. Future workflow substrates must be
  sparse/task-local and must not copy `source_data/`, `experiments/`, notebooks,
  release packages, memory assets, PDFs, images, or raw caches.
- Keep the RA_Topic root lean. Do not write ad hoc logs, session exports,
  helper scripts, scratch notebooks, generated plots, downloaded PDFs/images,
  temporary CSVs, archives, or model outputs to the root. Use the narrowest
  existing home instead: `src/` for reusable code, `tests/` for tests,
  `source_data/` for canonical raw downloads, `experiments/` for empirical
  outputs, `scratch/` for short-lived local work, `release_packages/` for
  curated packages, and the external agent-run archive for prompts, telemetry,
  validation, and run logs.
- Cleanup and restore work must be manifest-first: inventory candidate paths,
  verify they resolve inside the intended workspace, confirm a recoverable
  backup or source when needed, then delete or move only the listed paths and
  record the action in the matching agent-run folder.
- Temporary or high-churn agent I/O that may need crash recovery but should not
  sync through OneDrive or appear in Git belongs under
  `C:\AI Project\RA_Topic_tmp\`. Durable agent session records still belong in
  `C:\AI Project\agent-run-logs\RA_Topic\pilot_911_dv\agent_runs\` so failed
  or interrupted multi-agent chains can be recovered later.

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

## External RAG Ground-Truth Rule

NotebookLM, WebAI, and other external RAG systems are discovery and synthesis aids, not authority layers.

- Use external RAG to surface candidate shock families, literature themes, source leads, design concerns, and search targets.
- Treat RAG answers as untrusted external synthesis until verified against first-hand evidence.
- Trust only primary or first-hand evidence for project decisions: official data portals, agency documentation, source schemas, source metadata, reproducible code outputs, validation logs, or directly inspected project files.
- Do not approve a city, shock, panel, exposure source, model, milestone, or interpretation from RAG output alone.
- If a RAG answer cites a secondary synthesis, use it only as a pointer and chase the original paper, agency page, dataset page, official documentation, or directly reproducible artifact before formalizing.
- Label RAG-derived material as candidate leads or external synthesis until first-hand verification is complete.

## Tool-Call Performance Logging

For new external tools, long-running MCP calls, local graph-memory pilots, and
failed or retried tool calls, keep a privacy-safe tool-call ledger. Use
`coordination/tool_call_logging.md` as the schema and `src/tool_call_log.py` as
the append/validate/summary utility.

The ledger may record tool name, timing, status, retry count, artifact
references, and evidence class. It must not record raw prompts, raw 911/CAD
notes, row-level records, exact addresses, personal identifiers, full
NotebookLM/WebAI answers, or unsuppressed small-cell content.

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

This project enforces a token-economics-first hierarchy. The gold rule is:
**use the cheapest capable agent first, and reserve high-cost/frontier models
for ceiling-case decisions, hard contradictions, or explicit human requests.**

- **Codex and Antigravity (Peer Senior Managers / Coordinators)**: Govern
  research direction, task contracts, routing, acceptance criteria, compact
  synthesis, and final gate decisions. They should act as managers, not bulk
  implementers or broad file-search workers.
- **OpenCode GO Swarm (Primary Execution Layer)**: Performs broad inventory,
  implementation, review, audit, exploration, repair, reducer synthesis, and
  repeated verification using the approved low-cost GO models.
- **Cline (Optional Workhorse Implementer)**: Used only when explicitly routed
  for narrow implementation work. Cline prompts must follow the DeepSeek KV
  Cache Optimization Rules (deterministic serialization using
  DeterministicSerializer, stable static prefix at the beginning, variable
  inputs at the end) and must pin the official "DeepSeek" provider to maximize
  cache hit rates.


For details on coordinator roles, task delegation, and execution protocols, see [skills.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/skills.md).

Reusable handoff templates and checklists live in `COORDINATION.md` and
`coordination/templates/`. Use `src/scaffold_agent_run.py` to initialize
agent-run folders, and use `src/check_project_harness.py` as the lightweight
project-level check before escalation.
