# 2026-05-28 Deterministic Memory Hook Milestone

## Stage

Added deterministic memory-hook behavior to the project coordination rules,
templates, role skills, and project harness.

## What Changed

Major Codex and Antigravity runs now have an explicit memory decision:

- read `MEMORY.md`, `memory/knowledge_graph.md`, `memory/shared_webai_memory.md`,
  and recent milestones before major planning or audit work;
- update memory when a run changes interpretation, creates a new experiment,
  changes taxonomy/schema, finds a validity problem, creates a WebAI/professor
  package, or changes next-stage direction;
- log either "memory updated" or "memory update not triggered" in the agent-run
  files;
- run the project harness after memory edits.

## Why This Matters

The memory system is now a deterministic workflow component rather than an
optional habit. This should reduce drift between local agents, WebAI projects,
and reviewer-facing packages.

## Validation Target

The project harness now requires `memory/shared_webai_memory.md` in addition to
the knowledge graph, memory README, Beland anchor, and milestone index.
