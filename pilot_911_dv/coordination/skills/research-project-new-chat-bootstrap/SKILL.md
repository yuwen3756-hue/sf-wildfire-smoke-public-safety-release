---
name: research-project-new-chat-bootstrap
description: >-
  Deterministically bootstrap a new chat for an ongoing research or data
  project by loading project rules, memory, model-routing, registry freshness,
  harness gates, delegation hierarchy, and closeout/self-reflection protocols
  before any substantive research or coding begins.
---

# Research Project New Chat Bootstrap

## Overview

Use this skill at the start of a new chat or agent session for an ongoing
research, data, or software project with durable memory, multi-agent delegation,
and harness validation.

The goal is deterministic activation: the agent must load the project operating
system before doing substantive work. This prevents new chats from forgetting
memory state, stale registry checks, role boundaries, model routing, validation
gates, and closeout requirements.

This skill is instruction-only. It does not create new scripts. It uses the
project's existing harness, registry, memory, and agent-coordination tools.

## Dependencies

Use these skills when available:

- `layered-agentic-project-workflow`: full senior-coordinator,
  implementer-reviewer-auditor, memory, and harness workflow.
- `opencode-swarm-retrieval`: low-cost OpenCode GO delegation,
  heartbeat, reward-loop, and sparse-polling discipline.
- `codex-final-audit-gate`: final acceptance, privacy, validation, memory, and
  closeout checks.
- `project-infrastructure-maintenance`: workflow/harness/memory maintenance
  runs.
- `project-memory-graph`: durable Markdown memory and milestone updates.

If these project-local skills are absent, follow the same protocol using the
closest available project docs and validation scripts.

## Quick Start

At the beginning of a new chat, the user or coordinator can write:

```text
Deterministically activate the research-project-new-chat-bootstrap workflow
for this project before doing any substantive work.
```

Then provide the project root and research goal.

For `RA_Topic/pilot_911_dv`, use:

```text
Project root: C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic
Research goal: <paste next research-stage task here>
```

## Workflow

### 1. Identify The Project Root

Confirm the workspace root before reading files. For `RA_Topic`, the root is:

```text
C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic
```

If the project root is unknown, ask for it before continuing. Do not begin
broad research or coding until the root is known.

### 2. Load Operating Rules

Read the project's top-level agent instructions first.

For `RA_Topic`, read:

```text
AGENTS.md
```

Then read the project coordination docs that define roles, privacy, memory,
and validation.

For `RA_Topic/pilot_911_dv`, prioritize:

```text
pilot_911_dv/coordination/opencode_go_model_router.md
pilot_911_dv/coordination/skills/opencode-swarm-retrieval/SKILL.md
pilot_911_dv/coordination/skills/codex-final-audit-gate/SKILL.md
pilot_911_dv/coordination/templates/coordinator_self_reflection_template.md
```

If these files do not exist, find the equivalent project rules, model router,
workflow skill, final audit protocol, and self-reflection template.

### 3. Load Durable Memory

Read the memory index and newest relevant milestone notes before planning.

For `RA_Topic/pilot_911_dv`, read:

```text
pilot_911_dv/MEMORY.md
pilot_911_dv/memory/knowledge_graph.md
pilot_911_dv/memory/shared_webai_memory.md
pilot_911_dv/memory/milestones/INDEX.md
```

Then inspect the newest milestone notes relevant to the current task. For
workflow/tool-maintenance starts after D3C, prioritize:

```text
2026-06-24_data_registry_gate_d3c_freshness_hook_milestone.md
2026-06-24_data_registry_gate_d3c_c_closeout_reflection_milestone.md
2026-06-24_data_registry_gate_d3c_d_harness_freshness_milestone.md
```

Only load what is needed. Avoid broad recursive searches unless a file is
missing or contradictory.

### 4. Check Registry Freshness

If the project has a metadata registry, check whether it is fresh before using
dashboard summaries.

For `RA_Topic/pilot_911_dv`, run or inspect:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pilot_911_dv.data_registry freshness-report
```

If stale and a current run folder exists, refresh with:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pilot_911_dv.data_registry closeout-refresh --run-dir <current-run-folder> --refresh --no-event
```

Do not treat a stale registry as a research result. It is an infrastructure
state requiring refresh or explicit warning.

### 5. Confirm Harness Gate

Identify the decisive validation command before work begins.

For `RA_Topic/pilot_911_dv`, the project harness is:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```

Also identify task-specific tests before delegating implementation.

### 6. Apply Role And Model Routing

For OpenCode GO workflows, use this role map:

```text
MiniMax M3: implementer and ordinary repair-loop owner
DeepSeek V4 Pro: reviewer
Mimo v2.5 Pro: second auditor
DeepSeek V4 Flash: explorer and anomaly scout
Kimi K2.7 Code: focused code solver
Codex: final coordinator and final auditor only
```

Hard rules:

- Use only `opencode-go/...` model IDs for GO-plan work.
- Do not use `openrouter/...` for OpenCode GO swarm work.
- Do not use `opencode-go/glm-5.2`.
- A model must not approve its own implementation.
- Codex must not become the fallback implementer for ordinary defects.

If implementation fails:

- route ordinary package or validation repairs to MiniMax M3;
- route isolated code/SQL/schema bugs to Kimi K2.7 Code for a solution
  proposal, then back to MiniMax for application;
- route ambiguous anomalies to DeepSeek V4 Flash for a compact diagnostic
  report;
- escalate to Codex only for final decisions, methodology, authorization,
  privacy/security containment, or repeated non-convergence.

### 7. Create A Run Folder And Task Contract

Before substantive work, create a timestamped run folder:

```text
pilot_911_dv/agent_runs/YYYY-MM-DD_HHMMSS_<agent>_<short-label>/
```

Include:

```text
README.md
prompt.md
actions.md
files_changed.md
validation.md
open_questions.md
```

Write a deterministic task contract with:

- objective;
- source-of-record files;
- allowed actions;
- blocked actions;
- expected outputs;
- validation commands;
- review and audit order;
- final closeout requirements.

### 8. Use Sparse Monitoring

Do not poll long-running agents every one or two minutes. Use heartbeats,
graph status, and terminal packets.

For `RA_Topic/pilot_911_dv`, long-running agents should write:

```text
agent_heartbeat.jsonl
graph_status.jsonl
```

Wake the human or Codex only for terminal states such as:

```text
ready_for_codex
needs_repair
blocked
budget_exhausted
validation_failed
human_decision_required
```

Routine `still_running`, `partial_progress`, and `waiting` updates belong in
logs, not chat.

### 9. Review, Audit, And Repair

Use fresh wrappers for each stage:

1. Implementer packet.
2. Reviewer packet.
3. Second auditor packet.
4. Repair prompt if any finding is material.
5. Repair review/audit if a repair occurs.
6. Final Codex acceptance or rejection.

Every repair prompt must cite the prior finding ID and require a
finding-resolution table.

### 10. Final Closeout

For major accepted gates, closeout requires:

- final acceptance note;
- `coordinator_self_reflection.md`;
- memory milestone if direction, schema, workflow, or accepted infrastructure
  changed;
- memory index and knowledge graph update when triggered;
- registry closeout refresh;
- project harness PASS;
- forbidden Obsidian math delimiter scan for touched Markdown.

For `RA_Topic/pilot_911_dv`, closeout with:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pilot_911_dv.data_registry closeout-refresh --run-dir <run-folder> --refresh --event accepted --status accepted
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```

## Transfer Pattern For Other Agents

Paste this wrapper into Gemini Antigravity, OpenCode, Cline, or another agent:

```text
Before doing substantive work, activate the
research-project-new-chat-bootstrap workflow.

Load project rules, memory, model routing, registry freshness, harness gates,
and closeout/self-reflection requirements first. Create a run folder and
deterministic task contract. Use the project's low-cost implementer/reviewer/
auditor chain. Do not let the coordinator become the implementer. Use compact
packets, heartbeats, and final harness validation. End with final acceptance,
self-reflection, registry freshness, and harness PASS if the task is accepted.

Project root: <project-root>
Task: <task>
```

## Error Handling

- Missing project root: ask for the root and stop.
- Missing workflow docs: locate equivalent project docs; if none exist, create
  a minimal task contract before work begins.
- Stale registry: refresh if safe and scoped; otherwise record the stale state
  and do not rely on registry dashboards.
- Harness failure: do not approve; route repair to the appropriate low-cost
  agent unless it is an emergency privacy/security issue.
- Review/audit contradiction: route to second auditor for reconciliation.
- Unclear research direction: create a safe external-review/WebAI package or
  explorer prompt, but treat external synthesis as leads until verified from
  first-hand sources.

## Common Mistakes

- Starting research before loading rules and memory.
- Trusting stale dashboard summaries without checking registry freshness.
- Letting Codex or Antigravity do ordinary implementation repairs.
- Reusing first-pass review prompts after a repair.
- Skipping the coordinator self-reflection on a major accepted gate.
- Treating external RAG, WebAI, NotebookLM, or Graphiti output as authority
  rather than discovery leads.
