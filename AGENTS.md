# Project Rules

These rules apply to the `RA_Topic` workspace and especially the `pilot_911_dv/` project.

## Markdown Math For Obsidian

When writing or editing Markdown that may be read in Obsidian, use dollar-sign LaTeX delimiters only:

- Inline math: `$...$`
- Display math:

```md
$$
...
$$
```

Do not use backslash-parenthesis or backslash-bracket LaTeX delimiters in Markdown notes unless explicitly requested. Before finishing Markdown math edits, scan touched Markdown files for those forbidden delimiter forms.

## Project Architecture

Keep three separate layers:

```text
pilot_911_dv/source_data/   canonical reusable raw downloads
pilot_911_dv/experiments/   empirical trial outputs and memos
pilot_911_dv/agent_runs/    pointer only; historical run logs moved to C:\AI Project
```

Shared reusable code belongs in `pilot_911_dv/src/`.

Reusable swarm-agent workflow code and historical run logs are separated from
the research repository:

```text
C:\AI Project\loop-swarming-agents\                         reusable workflow seed
C:\AI Project\agent-run-logs\RA_Topic\pilot_911_dv\agent_runs\ historical logs
```

Future agents must not create full C-root copies of the research repo. Use
sparse/task-local substrates and keep research data out of workflow substrates.

## Repository-Lean I/O Discipline

Keep the RA_Topic root lean. The root is for project-level instructions,
lightweight configuration, and a few human-facing reference folders only. Do not
write ad hoc logs, session exports, helper scripts, scratch notebooks, generated
plots, downloaded PDFs/images, temporary CSVs, archives, or model outputs to the
root.

Use these destinations instead:

```text
pilot_911_dv/src/                  reusable project code
pilot_911_dv/tests/                tests
pilot_911_dv/source_data/          canonical reusable raw downloads
pilot_911_dv/experiments/          empirical trial outputs and memos
pilot_911_dv/scratch/              short-lived project-local scratch work
pilot_911_dv/release_packages/     curated external or reproduction packages
C:\AI Project\agent-run-logs\...   agent logs, prompts, validation, telemetry
C:\AI Project\RA_Topic_tmp\        high-churn temporary agent I/O
C:\AI Project\loop-swarming-agents reusable swarm workflow code
```

Before creating any new file, choose the narrowest existing home. If a task
needs a new output category, create one named subfolder under the appropriate
project layer rather than adding files to the root. Generated or intermediate
files must be either ignored, placed in `scratch/`, or recorded in the external
agent-run archive. Do not store duplicate source archives, raw 911/CAD notes,
large media, PDFs, or experiment payloads in root-level folders.

Use `C:\AI Project\RA_Topic_tmp\` for temporary or high-churn agent I/O that
may need crash recovery but should not sync through OneDrive or appear in Git.
Use `C:\AI Project\agent-run-logs\RA_Topic\pilot_911_dv\agent_runs\` for
durable agent session records that must survive failed agents, interrupted
chains, and later status recovery. Do not mix these: temporary work can be
deleted or regenerated; agent-run records are recoverability evidence.

Cleanup and restore work must use a manifest-first pattern: inventory candidate
paths, verify they resolve inside the intended workspace, back up or confirm a
recoverable source when needed, then delete or move only the listed paths.
Record the action in the matching agent-run folder.

### Metadata Index Layer (Gate D1+)

`pilot_911_dv/data_registry/` is a **metadata-index package**, not a
memory or data store. It hosts a second-tier queryable SQLite registry
(`.runtime/data_registry/project_data.sqlite`, Gate D2 implementation)
that indexes project artifacts (experiments, trials, source_data,
release_packages, graph_status events, tool-call log). The existing
first-tier registry at `.runtime/history_registry/project_history.sqlite`
(`pilot_911_dv/history_registry/`) is not replaced.

Rules for the data_registry layer:

- SQLite registries are **queryable indexes and coordination aids**.
- Canonical Markdown memory (`pilot_911_dv/memory/`) remains
  authoritative for human reading, Obsidian graph queries, and milestone
  bookkeeping. The registry must never replace or migrate it.
- Registries must **not** contain raw 911/CAD notes, row-level sensitive
  records, exact addresses, prompt payloads, or private transcripts.
- The package is **append-only** with respect to its own SQLite file;
  rows may be deleted only by a documented Gate D2+ migration.
- Gate D1 ships only the package skeleton (`__init__.py`, `README.md`,
  `BASELINE.md`). The D1 v1 schema spec lives at
  `pilot_911_dv/agent_runs/2026-06-23_233714_opencode_data_management_overhaul_swarm_loop/DM-WORKER-004_sqlite_schema_proposal.md`
  section 2; Gate D2 is the implementation gate.

## Source Data

- Do not re-download the same public raw data for each experiment if a matching source-data cache file exists.
- Canonical reusable raw downloads belong in `pilot_911_dv/source_data/`.
- Experiments should include `metadata/source_references.json` or otherwise document the source cache paths used.
- Experiment folders may keep small raw extracts when needed, but should not become duplicate source archives.

## Experiments

Use this naming pattern:

```text
pilot_911_dv/experiments/<city>_<start-date>_<end-date>_<short-purpose>/
```

Each experiment should contain:

```text
README.md
config.json
data/raw/
data/interim/
data/processed/
metadata/
plots/
notebooks/
memo.md
```

Each experiment must record source URLs/query parameters, source cache paths or raw-data rationale, row counts, file hashes, package/runtime versions, test status, privacy status, and causal-language status.

## Agent Runs

Each major Codex, Antigravity, or subagent work session must create a timestamped folder in the external log archive by default:

```text
C:\AI Project\agent-run-logs\RA_Topic\pilot_911_dv\agent_runs\YYYY-MM-DD_HHMMSS_<agent>_<short-label>\
```

`pilot_911_dv/agent_runs/` is now a repo-local pointer/stub only. Use it only
when a task explicitly requires a tiny repo-local run folder.

Each agent-run folder should include:

```text
README.md
prompt.md
actions.md
files_changed.md
validation.md
open_questions.md
```

Do not store full raw 911/CAD notes in agent-run folders.

## Project Memory

The durable research memory lives in:

```text
pilot_911_dv/memory/
```

Use the two-layer memory system:

```text
pilot_911_dv/memory/knowledge_graph.md   Obsidian-readable graph of anchors, hypotheses, experiments, and measures
pilot_911_dv/memory/milestones/          short dated memories for key decisions and empirical stages
```

Before major planning, implementation, or audit work, read the knowledge graph and the newest milestone notes. If a run changes the research direction, add a milestone note. Do not store raw 911/CAD notes in memory files.

The metadata index layer at `pilot_911_dv/data_registry/` (Gate D1+) is
**not** memory. It is a queryable SQLite index for coordination aids
only. Canonical Markdown memory in `pilot_911_dv/memory/` is
authoritative and is never migrated into the registry.

### Deterministic Memory Hook

For every major Codex or Antigravity run, apply this memory hook:

1. **Read before work**: inspect `pilot_911_dv/MEMORY.md`,
   `pilot_911_dv/memory/knowledge_graph.md`, `pilot_911_dv/memory/shared_webai_memory.md`,
   and the newest milestone notes before planning or auditing.
2. **Update when triggered**: update the knowledge graph and add a dated milestone if the run
   creates a new experiment, changes an interpretation, discovers a validity problem, creates a
   WebAI/professor package, changes taxonomy/schema, or changes the next research direction.
3. **Sync WebAI context**: if a WebAI upload pack, external-review package, or reusable prompt is
   created, refresh `memory/shared_webai_memory.md` so external tools and local agents share the
   same privacy-safe context.
4. **Log the decision**: record either "memory updated" or "memory update not triggered" in the
   run's `actions.md` or `validation.md`.
5. **Validate**: run `pilot_911_dv/src/check_project_harness.py` after memory edits and scan
   touched Markdown for forbidden Obsidian math delimiters.

LLM-assisted memory extraction may be used on already privacy-safe notes. Store generated syntheses under `pilot_911_dv/memory/llm_extractions/`, keep API keys out of files and logs, and treat generated memory as secondary to human-reviewed anchors and empirical outputs.

### Automatic Task Closeout Hook (All Agents)

**This hook runs automatically at the end of every major task - no explicit human
prompting needed.** Every agent (Codex, Antigravity, Cline, OpenCode Reviewer,
Second Auditor) must execute these steps on task completion before handing off:

1. **Graph-Memory Status**: append a `ready_for_review` (or `accepted`/`needs_repair`)
   event to the agent-run `graph_status.jsonl` using `pilot_911_dv/src/graph_status_log.py`.
   Protocol: `pilot_911_dv/coordination/graph_memory_status_protocol.md`.

## Loop-Hierarchy Rules (Project-Wide, Non-Negotiable)

These rules apply to **every** loop-agentic workflow in this project,
not only the current token-gate run. They are enforced in code by
`pilot_911_dv/src/loop_hierarchy.py` and by a warning-only check in
`pilot_911_dv/src/check_project_harness.py::check_stale_loop_runs`.
The full text is in the project-local skills:
`pilot_911_dv/coordination/skills/codex-token-economic-orchestrator/SKILL.md`
and `pilot_911_dv/coordination/skills/antigravity-midlevel-architect/SKILL.md`.

1. **`ready_for_review` is nonterminal.** A loop run is terminal only
   when its chain reaches `accepted`, `needs_repair`, or `blocked`. A
   run that returns `ready_for_review` is *handoff to the next stage*,
   not a completion signal. Implementer and reviewer runs must NOT
   self-append `accepted`. The same rule applies to
   `ready_for_second_auditor`, `ready_for_codex`,
   `needs_independent_review`, and `needs_independent_audit`: these are
   transition states, not terminal states. If a Loop Owner cannot launch
   the required reviewer or auditor, it must return `blocked` with
   `blocker: blocked_runtime_missing` and exact recovery commands.
2. **Hierarchy rule (model-vendor-agnostic).** The highest-level /
   most expensive frontier models (Codex, Antigravity) are a strategic
   planning and decision layer only. They must not perform broad
   retrieval, broad folder scans, bulk implementation, or ordinary
   repair loops when OpenCode+Ollama can do the work. Use OpenCode GO only as fallback. They consume
   only compact packets from subordinate agents unless a ceiling-case
   contradiction, privacy/security containment, or explicit human
   request requires more.
3. **Gain / diminishing-return rule.** Every loop cycle must report a
   computable gain signal (resolved finding count, new evidence count,
   tests fixed, blocker count reduced, source count verified,
   validation delta). If marginal gain stays at or near zero across
   the configured repair cap, the loop **must** stop and return
   `blocked` or `human_decision_required` rather than spin. Use
   `pilot_911_dv/src/swarm_coordination/reward_loop.py::decide_reward_loop`
   with a configured `min_gain` and `low_gain_patience`.
   If harness PASS is already achieved and the only missing item is
   terminal-packet/scaffold hygiene, the loop has zero marginal gain after
   one bounded cleanup attempt. It must stop with a terminal packet or a
   compact blocker packet and release any owned lease.
4. **Output-size caps.** Reviewer packets default to max 120 lines;
   second-auditor packets default to max 40 lines (heavy audits may
   pass `heavy_audit=True` to
   `pilot_911_dv/src/loop_hierarchy.py::enforce_output_size_cap`).
   Implementer packets are verbose by design; no cap is enforced.
5. **Stale `ready_for_review` detection.** The harness emits a WARNING
   (not an error) when a recent run folder's latest event is
   `ready_for_review` and the folder has produced no review / audit /
   validation packet within the staleness window (default 7 days).
   Historical runs are tolerated to avoid retroactive false positives.

6. **Mandatory post-run self-reflection layer.** After every accepted
   loop-agentic run -- not only major accepted gates -- the
   coordinator (Codex or Antigravity) records a self-reflection
   artifact in the matching agent-run folder using
   `pilot_911_dv/coordination/templates/coordinator_self_reflection_template.md`.
   A run is "accepted" when its chain reaches one of the terminal loop
   statuses `accepted`, `needs_repair`, or `blocked` as defined by
   `pilot_911_dv/src/loop_hierarchy.py::TERMINAL_LOOP_STATUSES`. The
   reflection uses seven stable field names, all mandatory for every
   accepted run:

   - `defect_or_inefficiency`
   - `root_cause`
   - `senior_manager_token_cost`
   - `prevention_design`
   - `cheap_verifier_owner`
   - `harness_probe_or_gate`
   - `solver_layer_only`

   The marker `solver_layer_only` is set to `true` when the defect is
   ordinary hygiene (mojibake or non-ASCII, forbidden Markdown math
   delimiters, missing packet fields, stale validation tables,
   oversized reviewer/auditor packets, malformed JSON or write
   failures, missing run-folder files) that a cheap verifier or solver
   layer should have caught and repaired before Codex or Antigravity
   ever inspected the raw worker output. When `solver_layer_only:
   true`, Codex and Antigravity must not re-inspect the same defect
   class on future runs. The six original manager / router fields
   (`manager_mode_compliance`, `model_routing_compliance`,
   `high_cost_token_minimization`, `harness_signal`,
   `repair_loop_behavior`, `next_workflow_improvement`) remain
   required for major accepted gates and are recommended for smaller
   accepted runs, but the seven post-run fields are mandatory for
   every accepted run. Historical runs do not require retroactive
   self-reflection files. The post-run layer is enforced by
   `pilot_911_dv/tests/test_coordinator_self_reflection_policy.py`.

2. **Harness Maintenance Check**: ask whether any validator, privacy scanner, convention
   checker, or project harness is relevant to the task. If yes, include a harness maintenance
   section in the audit/review packet. If no, state `harness maintenance not applicable` with
   a one-sentence reason. Protocol: `pilot_911_dv/coordination/skills/second-auditor-harness-evolver/SKILL.md`.

3. **Legacy Memory Alignment**: after updating graph-memory status, verify that the legacy
   memory system (knowledge graph, milestones, shared WebAI memory) is aligned. If the
   task changed direction, created an artifact, or changed interpretation, update the
   knowledge graph and add a milestone note. Update `memory/milestones/INDEX.md`.
   Record the decision: "memory updated" or "memory update not triggered."

4. **Validation Sweep**: run `check_project_harness.py` and scan touched Markdown for
   forbidden Obsidian math delimiters. If tests exist for the task outputs, run them.

This closeout hook replaces the need for a human to explicitly ask "update memory" or
"check harness" after every task. It is baked into all agent skill instructions.

## External RAG Ground-Truth Rule

NotebookLM, WebAI, and other external RAG systems are discovery and synthesis aids, not authority layers.

- Use external RAG to surface candidate shock families, literature themes, source leads, design concerns, and search targets.
- Treat RAG answers as untrusted external synthesis until verified against first-hand evidence.
- Trust only primary or first-hand evidence for project decisions: official data portals, agency documentation, source schemas, source metadata, reproducible code outputs, validation logs, or directly inspected project files.
- Do not approve a city, shock, panel, exposure source, model, milestone, or interpretation from RAG output alone.
- If a RAG answer cites a secondary synthesis, use it only as a pointer and chase the original paper, agency page, dataset page, official documentation, or directly reproducible artifact before formalizing.
- Label RAG-derived material as candidate leads or external synthesis until first-hand verification is complete.

## First-Hand Source and Crosswalk Semantics Rule

For any panel build, crosswalk mapping, source schema decision, or diagnostic
report that depends on public CAD/911 call-type fields, first-hand source
sanity checks are mandatory before implementation, review, audit, or senior
acceptance.

- Inspect the actual source columns and top-value distributions before writing
  or accepting a crosswalk.
- Treat arithmetic reconciliation as necessary but insufficient. A bucket sum
  equaling `total_reported_calls` does not prove that source codes were mapped
  to the right semantic categories.
- Reject source-level crosswalks whose `unknown_unmapped` share exceeds the
  current hard threshold unless a new written contract explicitly changes the
  threshold.
- Require privacy-safe semantic spot checks: agents may inspect raw source
  values locally, but persistent artifacts store hashes, field names, assigned
  buckets, and reviewer confirmations, not raw `typetext`, `typ_desc`, row-level
  examples, exact addresses, or raw narratives.
- Require citizen/officer initiation separation when source fields support it.
  For the Ida NOLA/NYC branch this means NOLA `selfinitiated` and NYC
  `radio_code` prefix semantics must be checked first-hand.
- If a prior accepted panel or model output is found to violate these rules,
  preserve it for audit provenance only and mark it superseded before any new
  interpretation or external package uses it.

## Codex Final-Gate Evidence Standard

Codex and Antigravity final-gate packets must meet the same audit-depth floor
that the project expects from reviewer and auditor packets. A final acceptance
or ratification `validation.md` must include first-hand verification actions,
file paths, line citations or equivalent command evidence, and at least three
distinct evidence patterns. A skim packet with bare claims and no citations is
not sufficient for acceptance, even if lower-layer reviewer/auditor packets
passed.

## Tool-Call Performance Logging

For new external tools, long-running MCP calls, local graph-memory pilots, and
failed or retried tool calls, keep a privacy-safe tool-call ledger. Use
`pilot_911_dv/coordination/tool_call_logging.md` as the schema and
`pilot_911_dv/src/tool_call_log.py` as the append/validate/summary utility.

The ledger may record tool name, timing, status, retry count, artifact
references, and evidence class. It must not record raw prompts, raw 911/CAD
notes, row-level records, exact addresses, personal identifiers, full
NotebookLM/WebAI answers, or unsuppressed small-cell content.

## Privacy

- Do not expose full raw 911/CAD notes in processed outputs, plots, notebooks, memos, HTML summaries, logs, or agent-run files.
- Processed classified call files must drop raw note columns such as `call_type_original_notes` and `call_type_final_notes`.
- If examples are necessary, use short redacted snippets or hashed row IDs only.

## Research Language

This pilot uses public, redacted/suppressed 911/CAD call data. Treat call counts as reporting measures, not direct incidence measures.

Allowed language:

- descriptive pattern
- event-window comparison
- consistent with / not consistent with
- requires stronger design
- reported calls

Avoid unsupported causal language:

- smoke caused
- effect of smoke
- impact estimate
- treatment effect
- DV incidence fell or rose

## Methodological Caveats

Always discuss relevant confounders and limitations:

- COVID-era behavior and mobility;
- reporting behavior and help-seeking thresholds;
- day-of-week patterns;
- holidays such as Labor Day;
- heat and weather;
- seasonality;
- county-level AQI coarseness;
- redaction/suppression of sensitive calls;
- false positives from broad text keywords such as `ro`.

## Follow-Up Responses

For follow-up questions about the research, return answers as plain Markdown only. Do not create extra HTML, image, or other files in the project folder unless explicitly requested.

## Validation

Before handing work back, run the relevant tests:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

For Markdown edits, also scan touched files for forbidden Obsidian math delimiters.

## Agent Roles & Coordination Hierarchy

This project enforces a token-economics-first hierarchy. The gold rule is:
**use the cheapest capable agent first, and reserve high-cost/frontier models
for ceiling-case decisions, hard contradictions, or explicit human requests.**

- **Codex and Antigravity (Peer Senior Managers / Coordinators)**: Govern
  research direction, task contracts, routing, acceptance criteria, compact
  synthesis, and final gate decisions. They should act as managers, not bulk
  implementers or broad file-search workers.
- **OpenCode Agents With Ollama Cloud Provider (Primary Execution Layer)**:
  Performs broad inventory, implementation, review, audit, exploration, repair,
  reducer synthesis, and repeated verification using the OpenCode harness and
  approved Ollama Cloud monthly-plan models. OpenCode supplies the tool-using
  agent runtime; Ollama Cloud supplies the models. Use
  `pilot_911_dv/coordination/ollama_swarm_model_router.md` as the active
  router. The Ollama API key must be loaded from the encrypted DPAPI secret
  with `pilot_911_dv/src/load_ollama_secret.ps1`; never print or log it.
- **OpenCode GO Swarm (Fallback Execution Layer)**: Used only when Ollama is
  unavailable or explicitly requested. It keeps the same role discipline but is
  no longer the default execution layer.
- **Cline (Optional Workhorse Implementer)**: Used only when explicitly routed
  for narrow implementation work. Cline prompts must follow the DeepSeek KV
  Cache Optimization Rules (deterministic serialization, stable static prefix at
  the beginning, variable inputs at the end) to maximize cache hit rates.

### OpenCode + Ollama Cloud Dynamic Model Routing

For swarm and loop-engineering work, prefer the OpenCode harness with Ollama
Cloud provider router:

```text
pilot_911_dv/coordination/ollama_swarm_model_router.md
```

Hard OpenCode+Ollama rules:

- Maximum concurrent OpenCode agents using Ollama Cloud models: **3**.
- Every OpenCode+Ollama launch must acquire a lease with
  `pilot_911_dv/src/ollama_swarm_limiter.py acquire`.
- Every OpenCode+Ollama completion must release its lease with
  `pilot_911_dv/src/ollama_swarm_limiter.py release`.
- If the limiter returns `blocked_concurrency`, queue the agent; do not bypass
  the cap manually.
- Default models: `minimax-m3` loop owner/implementer,
  `deepseek-v4-pro` reviewer, `minimax-m2.5` second auditor,
  `deepseek-v4-flash` explorer, and `kimi-k2.7-code` focused solver.
- A raw Ollama REST/chat call is only a planner packet. It is not a tool-using
  agent run. If OpenCode cannot host the worker, return
  `blocked_runtime_missing` rather than letting Codex execute the repair.

### OpenCode GO Fallback Model Routing

For fallback OpenCode GO swarm and loop-engineering work, use
`pilot_911_dv/coordination/opencode_go_model_router.md` as the model router.

Default assignments:

- **MiniMax M3 (`opencode-go/minimax-m3`)**: implementer and repair-loop owner.
- **DeepSeek V4 Pro (`opencode-go/deepseek-v4-pro`)**: independent reviewer.
- **Mimo v2.5 Pro (`opencode-go/mimo-v2.5-pro`)**: second senior auditor.
- **DeepSeek V4 Flash (`opencode-go/deepseek-v4-flash`)**: explorer/scouting agent for cheap real-time leads.
- **Kimi K2.7 Code (`opencode-go/kimi-k2.7-code`)**: focused code-solution agent for isolated technical problems.
- **Codex / Antigravity**: peer senior managers and final gatekeepers only.

Do not use `openrouter/...` model IDs for OpenCode GO swarm work. Do not use
`opencode-go/glm-5.2`. Ordinary implementation defects should loop back
through MiniMax, DeepSeek reviewer, and Mimo auditor before waking Codex or
Antigravity.
If an implementer stalls, fails validation, or returns an incomplete package,
the senior manager must route the issue to `opencode-go/kimi-k2.7-code` for
focused code solutions or a fresh `opencode-go/minimax-m3` repair session.
Codex and Antigravity should not manually repair implementation code or tests
except for urgent privacy/security containment or tiny deterministic metadata
cleanup after review/audit closeout.
Long-running OpenCode, harness, or data-build sessions must use sparse,
event-driven polling rather than repeated 1-2 minute chat checks.
Those sessions must self-report health every two minutes to
`agent_heartbeat.jsonl` via `pilot_911_dv/swarm_coordination/heartbeat.py`;
the heartbeat is local telemetry, not a chat wakeup. OpenCode+Ollama launches
must use `pilot_911_dv/swarm_coordination/scripts/run_opencode_headless.ps1`
with `-RunDir`, `-Role`, and `-Stage` so the launcher writes `running`,
`still_running`, and process-exit heartbeats automatically.

Signal-layer rule: Codex and Antigravity are hub interpreters, not active
pollers. Cheap monitor/explorer agents such as `deepseek-v4-flash`,
`gemma4:31b`, or another approved low-cost Ollama Cloud model inspect
heartbeat files, process status, leases, and terminal-packet paths. If no fresh
heartbeat or terminal packet appears for 30 minutes, the monitor launches a
privacy-safe self-diagnostic and writes a compact monitor packet. Routine
`still_running` reports stay in files; chat wakes only for terminal,
stale/unhealthy, blocked, privacy/security, or human-decision states.
If a monitor sees harness PASS plus an alive worker with no terminal packet,
it applies the green-gate stop rule: one bounded cleanup attempt, then terminal
packet or compact blocker packet, lease release, and stop.
Codex and Antigravity should act as managers, not problem solvers: allocate
OpenCode agents, read health/reward summaries, route anomalies to
`opencode-go/deepseek-v4-flash`, and stop loops when marginal gain stays near
zero.
Loop Owners may own transitions but must not absorb reviewer or second-auditor
roles. For accepted post-cutoff chains, implementer/Loop Owner, reviewer, and
second-auditor evidence must resolve to pairwise distinct run IDs; otherwise
the terminal status must be `blocked` or `needs_repair`, not `accepted`.

For details on coordinator roles, task delegation, and execution protocols, see [skills.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/skills.md#L107-L121).

Reusable coordination scaffolds live in `pilot_911_dv/COORDINATION.md` and
`pilot_911_dv/coordination/templates/`. New major sessions should create an
agent-run folder with `pilot_911_dv/src/scaffold_agent_run.py`, and handoffs
should run `pilot_911_dv/src/check_project_harness.py` before final review.


