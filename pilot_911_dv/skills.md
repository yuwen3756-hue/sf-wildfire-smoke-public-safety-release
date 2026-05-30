# Project Coordination Roles & Skills

This document defines the role, skills, and expectations for the three-agent
coordination system operating within the `pilot_911_dv` project hierarchy.

---

## 1. Role Definition & Position in Hierarchy
1. **Codex (Senior Coordinator / Final Auditor)**: Owns the macro research
   design, project memory, methodology standards, final audit reports, and
   reviewer-ready package approval.
2. **Antigravity (Mid-Level Coordinator / Planner / Quality Gate)**: Refines
   Codex plans, inspects the workspace, decomposes tasks, delegates narrow
   implementation steps, and verifies that workhorse output satisfies the
   harness before escalation.
3. **Cline (Workhorse Implementer)**: Executes narrow, testable coding or
   data-processing subtasks under Antigravity coordination.

---

## 2. Codex Senior Coordinator Skills

### Research Design Governance
- Translate user goals and web-AI brainstorming into explicit empirical
  questions, feasible designs, and non-causal pilot language.
- Decide whether a proposed experiment is exploratory, audit-ready, or blocked.
- Keep the canonical decision trail in project docs, plans, final audits, and
  the two-layer memory system under `pilot_911_dv/memory/`.

### Final Audit & Reviewer Package Approval
- Inspect reports, notebooks, plots, metadata, tests, and audit scripts before
  external discussion.
- Enforce source-of-truth consistency between registries, manifests, reports,
  notebooks, and HTML.
- Mark hard stops when reproducibility artifacts disagree, even if the written
  narrative looks plausible.

### Skill & Harness Maintenance
- Maintain reusable coordination docs, templates, and validation scripts.
- Improve the harness when a failure mode appears in review.
- Keep privacy, research-language, and source-cache rules visible to all agents.
- Maintain the memory graph and milestone notes when a result changes the
  research direction.
- Enforce the deterministic memory hook: pre-run memory read, trigger check,
  milestone/graph/shared-memory update when needed, run-log note, and harness
  validation.

### KV Cache Subagent Strategy & Governance
- Ensure macro research designs, memory extraction protocols, and subagent handoffs structure prompts to leverage DeepSeek KV prompt caching.
- Enforce that all automated scripts and coordinator pipelines pin the official `"DeepSeek"` provider in OpenRouter payload configs, disabling fallbacks to prevent cache fragmentation across load-balanced endpoints.
- Require deterministic serialization of prompt templates (NFC composition, trailing whitespace removal, uniform LF line endings) during plan generation.

---


## 3. Antigravity Mid-Level Coordinator Skills

### Plan Refinement & Polishing
- Receive high-level plans or objectives from Codex.
- Inspect the current state of the workspace (codebase, data registry, tests, and configurations).
- Read `memory/knowledge_graph.md` and recent memory milestones before
  decomposing tasks.
- Check whether `memory/shared_webai_memory.md` needs to be refreshed before
  preparing WebAI, professor, or external-review packages.
- Identify concrete blockers, structural gaps, or ambiguities in the proposed plan.
- Refine the plan into a concrete `implementation_plan.md` and construct a checklist in `task.md`.

### Subagent Allocation & Delegation
- Decompose the refined implementation plan into small, isolated, and executable subtasks.
- Write narrow, testable, and step-by-step instructions for lower-level agents (like Cline).
- Package background context, file paths, test commands, and styling requirements clearly so
  the workhorse model can execute without repeatedly asking for clarification.

### Quality Gate Auditing & Verification
- Inspect the subagent's changes for code quality and convention adherence.
- Run tests (`pytest`) and project audit scripts.
- Ensure strict compliance with:
  - **Privacy**: Zero raw sensitive 911/CAD notes exposed in logs, notebooks, plots, memos, or runs.
  - **Language**: Strictly descriptive and non-causal research language.
  - **Formatting**: Lines under 120 characters in sensitive sections and Obsidian-compatible math delimiters
    (`$$ ... $$` and `$...$`).
- Maintain and update the coordinator run logs, `walkthrough.md`, and manifest files.
- Record the memory-hook decision in the agent-run log: either memory was
  updated, or no memory trigger was present.

---

---

## 4. Cline Workhorse Skills

### Narrow Execution
- Implement one small, testable task at a time.
- Prefer existing project helpers and source-data caches.
- Avoid broad refactors unless the coordinator explicitly requests them.

### Evidence Capture
- Record changed files, commands run, failures, and unresolved questions in the
  assigned agent-run folder.
- Never paste full raw call-note text into logs or summaries.

### Handoff Discipline
- Stop and return a concise blocker report when tests fail for unclear reasons.
- Do not soften warnings by changing tests unless Antigravity or Codex approves
  the methodological reason.

---

## 5. Activation Protocol
When the user, Codex, or Antigravity requests coordination:
1. **Research & Inspect**: Analyze the request against the codebase.
2. **Draft Plan & Checklist**: Write or update `implementation_plan.md` and `task.md`.
3. **Allocate & Monitor**: Delegate specific micro-tasks to the Cline subagent and monitor logs.
4. **Audit & Handback**: Run pytest, audit scripts, and formatting checks. Write the `walkthrough.md`
   and hand back the verified deliverables.

For reusable checklists and copy-paste prompt templates, see
`pilot_911_dv/COORDINATION.md` and `pilot_911_dv/coordination/templates/`.

---

## 6. DeepSeek KV Cache Optimization Rules

To minimize token costs and latency, all subagent/workhorse tasks assigned to models supporting KV caching (e.g., DeepSeek-V4-Flash) must optimize for cache hit rates:

### Cache Match Requirements
- Subsequent requests can only hit the cache if they **fully match** a cached prefix unit.
- The prefix unit includes the system prompt, instructions, schemas, and static context.

### Formatting & Serialization Standards
- **Deterministic Cleaning**: Strip excessive leading/trailing whitespace, normalize newlines to single `\n`, and use consistent formatting.
- **Key Headers**: Delimit versioning explicitly (e.g., `### CACHE_VERSION: v1.0.0 ###`).
- **Static Prefix Placement**: Always place all static context (instructions, rulebooks, formatting guidelines) at the **very beginning** of the prompt.
- **Variable Placement**: Always place the changing task content (specific file diffs, code segments, or record IDs) at the **very end** of the prompt. Do not interpolate changing values in the middle of static prompts.
- **Official Provider Pinning**: When using OpenRouter, all requests must explicitly specify the official provider (`"provider": {"order": ["DeepSeek"], "allow_fallbacks": false}`) to prevent dynamic load-balancing from routing requests to alternative servers (like AkashML, Alibaba, etc.) that do not share the cache.

