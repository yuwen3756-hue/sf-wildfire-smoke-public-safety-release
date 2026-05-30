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
pilot_911_dv/agent_runs/    agent/subagent work logs
```

Shared reusable code belongs in `pilot_911_dv/src/`.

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

Each major Codex, Antigravity, or subagent work session must create a timestamped folder:

```text
pilot_911_dv/agent_runs/YYYY-MM-DD_HHMMSS_<agent>_<short-label>/
```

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

## Validation

Before handing work back, run the relevant tests:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

For Markdown edits, also scan touched files for forbidden Obsidian math delimiters.

## Agent Roles & Coordination Hierarchy

This project enforces a clear coordination hierarchy to optimize execution costs and design quality:

- **Codex (Senior Coordinator / Final Auditor)**: Governs macro research design, methodology, and final quality audits.
- **Antigravity (Mid-Level Coordinator / Planner)**: Refines plans from Codex, checks current workspace state,
  constructs `implementation_plan.md` and `task.md` checklists, decomposes work into isolated subtasks, delegates to
  workhorse subagents (e.g., Cline), and runs audit verification.
- **Cline (Workhorse Implementer)**: Calls cheap, fast models (e.g., DeepSeek-V4-Flash) to implement specific, narrow
  coding or data-processing tasks under close coordination. **All prompts sent to Cline must adhere to the DeepSeek KV Cache Optimization Rules (deterministic serialization, stable static prefix at the beginning, variable inputs at the end) to maximize cache hit rates.**

For details on coordinator roles, task delegation, and execution protocols, see [skills.md](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/skills.md#L107-L121).

Reusable coordination scaffolds live in `pilot_911_dv/COORDINATION.md` and
`pilot_911_dv/coordination/templates/`. New major sessions should create an
agent-run folder with `pilot_911_dv/src/scaffold_agent_run.py`, and handoffs
should run `pilot_911_dv/src/check_project_harness.py` before final review.
