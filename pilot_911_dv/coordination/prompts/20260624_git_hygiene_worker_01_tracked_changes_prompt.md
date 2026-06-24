# Worker 01 Prompt: Tracked Changes and Deletions

You are an OpenCode GO worker for `GIT-HYGIENE-20260624-A`.

Model: `opencode-go/deepseek-v4-flash`

## Scope

Review tracked changes only:

- modified tracked files
- deleted tracked files
- staged changes, if any

Do not inspect broad untracked directories except where needed to explain a
tracked deletion or replacement.

## Commands

Use read-only commands only:

```powershell
git status --porcelain=v1
git diff --name-status
git diff --stat
git diff -- <specific tracked path>
git ls-files <specific path>
```

## Task

Classify every tracked changed/deleted path into:

- `commit_now`
- `commit_later`
- `revert_only_with_human_approval`
- `investigate_before_action`

Do not recommend deletion. For tracked deletions, determine whether the file
appears intentionally replaced by a new path or whether it may be an accidental
local deletion.

## Required Output

Write:

`pilot_911_dv/agent_runs/<new-run-dir>/GIT-HYGIENE-W01_tracked_changes_packet.md`

Use the schema in:

`pilot_911_dv/coordination/prompts/20260624_git_hygiene_swarm_contract.md`
