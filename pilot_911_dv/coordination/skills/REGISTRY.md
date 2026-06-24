# Project Skill Registry

These project-local skills are reusable operating procedures for agents working
inside `pilot_911_dv`. They are not global Codex skills; they are lightweight
project registry entries that future Codex, Antigravity, Cline, or assistant
agents should read when the task matches the trigger.

## Skills

| Skill | Path | Use When |
|---|---|---|
| Codex Final Audit Gate | `pilot_911_dv/coordination/skills/codex-final-audit-gate/SKILL.md` | A workhorse or assistant has produced code, panels, reports, case files, memory changes, or validation claims and Codex must decide ready/revise/blocked. |
| Antigravity Mid-Level Architect | `pilot_911_dv/coordination/skills/antigravity-midlevel-architect/SKILL.md` | Antigravity coordinates a stage between Codex and lower-level agents, decomposes work for Cline, assigns second-reviewer checks, validates outputs, and returns a synthesized handoff for Codex final audit. |
| Second Agent Audit Assistant | `pilot_911_dv/coordination/skills/second-agent-audit-assistant/SKILL.md` | A lower-cost assistant agent is assigned to help Codex by gathering evidence, running independent checks, summarizing risks, or preparing handoff packets without making final research decisions. |
| External Senior Second Auditor | `pilot_911_dv/coordination/skills/external-senior-second-auditor/SKILL.md` | Codex quota/context is constrained and a senior external auditor is assigned to carry deeper audit, coordination, prompt-writing, memory/harness closeout, or Acting Codex Delegate workload under project hard gates. |
| Second Auditor Harness Evolver | `pilot_911_dv/coordination/skills/second-auditor-harness-evolver/SKILL.md` | Extends `external-senior-second-auditor` to require a mandatory harness maintenance section in every audit packet. Evaluates validators, privacy scanners, convention checkers, graph/memory closeout, and prompt gateways for adversarial probe gaps, allowed-field overblocking risk, stale-artifact risk, and overfitting risk. |
| Raw Data Verification Audit | `pilot_911_dv/coordination/skills/raw-data-verification-audit/SKILL.md` | Auditing data pipelines, panel builds, crosswalk mappings, or diagnostic reports. Enforces raw-data verification: never trust agent summaries alone. Always read actual CSV/JSON files, run verification scripts, check cross-tabulations, verify deduplication, and compare totals across independent sources. |
| Project Infrastructure Maintenance | `pilot_911_dv/coordination/skills/project-infrastructure-maintenance/SKILL.md` | Running recurring maintenance passes that audit and improve harness checks, memory management, coordination rules, agent roles, and WebAI escalation when no clear next direction is provided. |
| Layered Agentic Project Workflow | `pilot_911_dv/coordination/skills/layered-agentic-project-workflow/SKILL.md` | Reusing the full multi-layer workflow across projects: senior strategy, mid-level planning, workhorse implementation, reviewer checks, auditor checks, external critique, memory, harness validation, externalized infrastructure, and million-step decomposition mode. |
| Graphiti Shared Agent Memory | `pilot_911_dv/coordination/skills/graphiti-shared-agent-memory/SKILL.md` | Publishing completed agent sessions into the shared Graphiti graph-memory space, querying visible agent-session evidence, and enforcing the OpenRouter API with `DeepSeek` vendor-only closeout sync. |
| OpenCode GO Dynamic Model Router | `pilot_911_dv/coordination/skills/opencode-go-dynamic-model-router/SKILL.md` | Routing OpenCode GO swarm and loop-engineering work across MiniMax M3 implementer, DeepSeek V4 Pro reviewer, Mimo v2.5 Pro second auditor, DeepSeek V4 Flash explorer, Kimi K2.7 Code focused solver, and Codex final auditor. |
| Loop-Engineering Supervisor | `pilot_911_dv/coordination/skills/loop-engineering-supervisor/SKILL.md` | Managing the loop-engineering pilot: starting/stopping the supervisor, checking task state, reviewing reconciliation manifests, accepting/rejecting proposals, and generating morning digests. |
| OpenCode Session Observability | `pilot_911_dv/coordination/skills/opencode-session-observability/SKILL.md` | Capturing OpenCode session and subagent evidence into a private content-addressed archive, reconciling missed hooks, analyzing content-free metrics, and proposing reviewed findings to Markdown memory or Graphiti. |
| OpenCode Swarm Retrieval | `pilot_911_dv/coordination/skills/opencode-swarm-retrieval/SKILL.md` | Delegating broad retrieval, literature/source discovery, and folder search to multiple low-cost OpenCode agents while Codex reviews compact reducer packets and spot-check evidence. |
| Research Project New Chat Bootstrap | `pilot_911_dv/coordination/skills/research-project-new-chat-bootstrap/SKILL.md` | Deterministically activating a new chat or agent session by loading project rules, memory, registry freshness, harness gates, model routing, delegation order, and final closeout/self-reflection requirements before substantive work begins. |

## Registry Rules

- Read only the skill needed for the current task.
- Skills do not override `AGENTS.md`, `pilot_911_dv/COORDINATION.md`, or project privacy rules.
- In the normal hierarchy, Cline and the second assistant report to Antigravity; Antigravity returns a digested package to Codex.
- The second assistant may prepare evidence and draft recommendations, but Antigravity coordinates the stage and Codex remains the final methodological auditor.
- During temporary quota-constrained delegation, the External Senior Second Auditor may perform deeper Codex-like evidence audits. If the user explicitly activates Acting Codex Delegate Mode, the Second Auditor may also make the delegated final operational decision, write next-stage prompts, and coordinate closeout under the hard boundaries in the skill. It cannot approve raw-data exceptions, causal language, unsupported event/shock/model stages, or gate weakening.
- If a skill creates or changes a research direction, apply the deterministic memory hook.
- Infrastructure maintenance runs should use `project-infrastructure-maintenance` and must keep harness rules, coordination docs, and memory updates synchronized.
 - New projects that need the full reusable operating model should start from `layered-agentic-project-workflow`, then add project-specific guardrails.
 - All major tasks must follow the graph-memory status protocol defined in
   `pilot_911_dv/coordination/graph_memory_status_protocol.md` and referenced
   in `COORDINATION.md`. Agents emit structured lifecycle status updates
   (`started`, `checkpoint`, `blocked`, `ready_for_review`, `needs_repair`,
   `accepted`) to the agent-run `actions.md` and optionally to
   `graph_status.jsonl` for Graphiti-compatible ingestion.
