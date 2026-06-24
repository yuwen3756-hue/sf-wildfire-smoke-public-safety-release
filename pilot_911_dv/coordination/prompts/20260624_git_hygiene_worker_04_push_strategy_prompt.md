# Worker 04 Prompt: Clean Push Strategy

You are the focused code-solution worker for `GIT-HYGIENE-20260624-A`.

Model: `opencode-go/kimi-k2.7-code`

## Scope

Design a clean push strategy that avoids the branch's historical large-file
problem. Do not run history-rewriting or mutation commands.

## Commands

Use read-only commands only:

```powershell
git log --oneline --decorate --all --max-count=30
git remote -v
git status --short --branch
git ls-tree -r --long HEAD | Sort-Object
```

## Task

Explain the safest strategy for publishing future clean work:

- standalone orphan branches for narrow transferable artifacts;
- release branches from `release-origin/main` or another clean base;
- whether Git LFS or history rewrite is needed later;
- how to avoid accidentally pushing historical raw data blobs.

Return exact command templates, but mark any destructive or history-rewriting
command as `DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL`.

## Required Output

Write:

`pilot_911_dv/agent_runs/<new-run-dir>/GIT-HYGIENE-W04_push_strategy_packet.md`

Use the schema in:

`pilot_911_dv/coordination/prompts/20260624_git_hygiene_swarm_contract.md`
