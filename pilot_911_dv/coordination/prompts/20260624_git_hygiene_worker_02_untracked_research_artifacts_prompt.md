# Worker 02 Prompt: Untracked Research Artifacts

You are an OpenCode GO worker for `GIT-HYGIENE-20260624-A`.

Model: `opencode-go/deepseek-v4-flash`

## Scope

Review untracked durable research artifacts only:

- `pilot_911_dv/agent_runs/`
- `pilot_911_dv/memory/`
- `pilot_911_dv/coordination/`
- `trials/heuristic_pattern_engine_v0_1/`
- `pilot_911_dv/Brainstorms/`
- `Literature Reviews/`

Do not review `.pytest_tmp*`, `.opencode`, `.runtime`, or Obsidian workspace
noise; those belong to another worker.

## Commands

Use read-only commands only:

```powershell
git status --porcelain=v1
Get-ChildItem <scoped-path>
git check-ignore -v <specific path>
Get-Content <small markdown path>
```

## Task

Classify untracked research artifacts into:

- `commit_now`
- `commit_later`
- `archive_outside_git`
- `ignore`
- `investigate_before_action`

Distinguish durable project evidence from bulky local logs. For `agent_runs`,
recommend whether to commit only compact final packets/indexes while ignoring
raw scratch transcripts and repetitive run folders.

## Required Output

Write:

`pilot_911_dv/agent_runs/<new-run-dir>/GIT-HYGIENE-W02_untracked_research_artifacts_packet.md`

Use the schema in:

`pilot_911_dv/coordination/prompts/20260624_git_hygiene_swarm_contract.md`
