# Agent Run Archives

## Purpose
This folder records what each agent or subagent did during a work session. It is separate from empirical experiment folders.

Use this when we want to reconstruct:
- who did what;
- what prompt or instruction was given;
- what files were created or changed;
- what tests or audits were run;
- what issues were found;
- what remains for the next agent.

## Folder naming convention

Use the current timestamp as the folder title:

```text
agent_runs/YYYY-MM-DD_HHMMSS_<short-label>/
```

Examples:

```text
agent_runs/2026-05-21_135328_codex_2020_smoke_handoff/
agent_runs/2026-05-21_151200_antigravity_2020_smoke_implementation/
agent_runs/2026-05-21_170045_codex_post_implementation_audit/
```

## Required layout

```text
agent_runs/<run_id>/
  README.md
  prompt.md
  actions.md
  files_changed.md
  validation.md
  open_questions.md
```

Optional files:

```text
  command_outputs/
  screenshots/
  artifacts/
```

## Rules

- Do not store raw sensitive 911/CAD notes in agent run folders.
- If a command output includes sensitive note text, summarize it instead of copying it.
- Use links to project files rather than duplicating large outputs.
- Each major Codex or Antigravity session should create one run folder.
- Subagent work should either have its own run folder or a clearly labeled section inside the parent run folder.
- Prefer creating run folders with `src/scaffold_agent_run.py` so that all
  required files are initialized consistently.
