# OpenCode Implementation Prompt: Loop-Engineering Maintenance Pilot

You are the OpenCode implementation agent for a project-infrastructure
maintenance run. Use inexpensive configured models where helpful, but treat
deterministic code, schemas, tests, and source-of-record files as authority.

## Read First

1. `AGENTS.md`
2. `pilot_911_dv/coordination/20260620_loop_engineering_maintenance_task_contract.md`
3. `pilot_911_dv/coordination/graph_memory_status_protocol.md`
4. `pilot_911_dv/coordination/tool_call_logging.md`
5. `pilot_911_dv/coordination/harness_maintenance_delegation.md`
6. `pilot_911_dv/coordination/skills/graphiti-shared-agent-memory/SKILL.md`
7. `pilot_911_dv/MEMORY.md`
8. `pilot_911_dv/memory/knowledge_graph.md`
9. `pilot_911_dv/memory/shared_webai_memory.md`
10. the newest milestone notes

## Mission

Implement the loop-engineering pilot exactly as specified in the task contract.
The main purpose is to streamline coordination between canonical Markdown
memory and Graphiti while creating a safe basis for unattended data and
literature collection.

## Execution Order

1. Create a timestamped OpenCode agent-run folder and log `started`.
2. Audit the existing Graphiti scripts and memory hooks. Reuse them rather than
   replacing working compare-first behavior.
3. Write an implementation plan and task checklist inside the project, not in
   an external application-only directory.
4. Implement the ledger, state machine, supervisor, reconciliation manifest,
   proposal inbox, workers, controls, Windows wrappers, digest, and skill.
5. Add tests before enabling any external or daemon behavior.
6. Run Gate A only. Demonstrate deterministic one-shot replay, restart safety,
   lease expiry, retry limits, dead-letter behavior, and the STOP switch.
7. Run the existing pilot tests and project harness.
8. Emit `ready_for_review`. Do not install or start a 24/7 scheduled task.

## Required Design Decisions

- Markdown is canonical; Graphiti is derived retrieval memory.
- Graph-to-Markdown changes become proposals, never silent writes.
- Use SQLite transactions for task leasing and state transitions.
- Keep one canonical-memory writer.
- Keep task payloads separate from static prompt prefixes.
- Make model aliases and budgets configurable.
- Use command and network allowlists. Never execute model-generated arbitrary
  shell commands.
- Collectors stage results with provenance; they do not alter conclusions or
  begin analysis.

## Model Use

You may route bounded microtasks to configured cheap models such as DeepSeek V4
Flash, MiMo v2.5, or MiniMax 3.0. Do not hardcode provider secrets or assume a
particular model is always available. Use deterministic validators after every
model result. Use a second model family only for genuinely ambiguous outputs.

## Return Package

Return:

- concise architecture summary;
- files added or modified;
- exact one-shot commands;
- test and harness results;
- demonstrated failure/recovery cases;
- remaining risks before supervised overnight mode;
- status: `ready_for_review`, `needs_repair`, or `blocked`.

Stop immediately if the implementation would weaken an existing hard gate,
expose secrets or sensitive records, or require methodology authority.
