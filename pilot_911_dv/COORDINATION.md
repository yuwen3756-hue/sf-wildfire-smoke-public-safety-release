# Coordination Operating System

This file defines the durable workflow for Codex, Antigravity, and Cline in
the `pilot_911_dv` project.

## Purpose

The project now has three distinct jobs:

- protect the research design from overclaiming;
- keep all data and outputs traceable;
- let lower-cost agents implement narrow tasks without losing context.

Codex is the senior coordinator and final auditor. Antigravity is the
mid-level coordinator and quality gate. Cline is the workhorse implementer.

## Default Workflow

1. Codex turns the user objective into a research design, acceptance criteria,
   and a concise handoff.
2. Antigravity reads the handoff, inspects the workspace, checks
   `memory/knowledge_graph.md` and recent milestone notes, creates or updates
   `implementation_plan.md`, writes `task.md`, and divides work into small
   implementation prompts that adhere to the DeepSeek Caching Rules (Section 6 of `skills.md`).

3. Cline implements the narrow subtasks, logs actions, and returns outputs to
   Antigravity.
4. Antigravity runs tests, audit scripts, privacy scans, and source checks.
5. Codex performs the final macro audit and decides whether the package is
   ready for web-AI discussion, professor review, or another revision round.

## Memory Workflow

The project uses a two-layer memory system plus a shared WebAI context file:

```text
pilot_911_dv/memory/knowledge_graph.md
pilot_911_dv/memory/milestones/
pilot_911_dv/memory/shared_webai_memory.md
```

Use it this way:

1. Read the knowledge graph before major planning, implementation, or audit.
2. Read the latest milestone notes before interpreting new results.
3. Add a milestone when a run changes the research direction, identifies a new anchor, or changes how an experiment should be interpreted.
4. Keep memory notes concise, aggregate, and privacy-safe.
5. Never write raw CAD notes into memory files.

### Deterministic Memory Hook

Every major Codex or Antigravity run must make an explicit memory decision:

1. **Pre-run read**: read `MEMORY.md`, `memory/knowledge_graph.md`,
   `memory/shared_webai_memory.md`, and the newest milestone notes.
2. **Trigger check**: update memory if the run creates a new experiment, changes
   interpretation, changes a taxonomy/schema, finds a validity issue, creates a
   WebAI/professor package, or changes the next research direction.
3. **Required edits when triggered**:
   - add or update one milestone note;
   - update `memory/knowledge_graph.md` links and hypotheses;
   - update `memory/shared_webai_memory.md` when the work should be shared with
     WebAI or outside reviewers;
   - update `memory/milestones/INDEX.md`.
4. **Run-log record**: write either "memory updated" or "memory update not
   triggered" in the agent-run `actions.md` or `validation.md`.
5. **Validation**: run the project harness and scan touched Markdown for
   forbidden Obsidian math delimiters before handoff.

## Hard Stops

Stop the handoff and escalate to Codex when any of these happen:

- a canonical registry has missing statistics that appear in the written report;
- processed outputs expose full raw note columns or exact address details;
- an experiment duplicates reusable raw data instead of referencing
  `source_data/`;
- reports or notebooks use unsupported causal language;
- plots, reports, notebooks, and manifests disagree about key numbers;
- the audit script passes only because a warning was silently weakened.

## Required Validation Before Handoff

Run these commands from the repository root:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```

For experiment-specific work, also run the relevant audit script, for example:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_recurrence.py
```

## Agent-Run Creation

Use the scaffold script for every major session:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/scaffold_agent_run.py --agent codex --label final-audit
```

Allowed agent labels are `codex`, `antigravity`, and `cline`.

## Template Library

Reusable prompts and checklists live in:

```text
pilot_911_dv/coordination/templates/
```

Use them as starting points, then tailor file paths, experiment IDs, audit
scripts, and acceptance criteria to the current task.
