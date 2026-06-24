# 2026-06-24 Git Hygiene Swarm Contract

## Stage ID

`GIT-HYGIENE-20260624-A`

## Objective

Review the current dirty workspace and produce a safe clean-push plan that
separates changes into:

- `commit_now`
- `commit_later`
- `ignore`
- `archive_outside_git`
- `delete_after_dry_run_only`
- `revert_only_with_human_approval`
- `investigate_before_action`

This is a review and planning stage only. No worker, reviewer, reducer, or
auditor may delete, move, clean, reset, checkout, restore, or rewrite history.

## Current Situation

The VS Code Source Control view shows a very large change count. Direct Git
inspection indicates the count is not a set of pull requests; it is a dirty
workspace containing tracked modifications/deletions plus many untracked
generated folders.

Known current facts from Codex inspection:

- Current branch: `feature/loop-engineering-pilot`.
- Standalone skill-only branch already pushed:
  `research-project-new-chat-bootstrap-skill`.
- Normal push of `feature/loop-engineering-pilot` is blocked by historical
  files over GitHub's 100 MB limit.
- `git status --porcelain=v1` recently showed approximately:
  - 23 modified/other tracked entries
  - 23 deleted tracked entries
  - 876 untracked entries, many representing directories
- Major untracked groups include:
  - `pilot_911_dv/agent_runs`
  - `trials/heuristic_pattern_engine_v0_1`
  - `pilot_911_dv/memory`
  - `pilot_911_dv/coordination`
  - `.pytest_tmp*`
  - `.obsidian/workspace-*.json`
  - `.opencode`

## Ground Rules

All agents must follow:

- `AGENTS.md`
- `pilot_911_dv/coordination/opencode_go_model_router.md`
- `pilot_911_dv/coordination/skills/opencode-swarm-retrieval/SKILL.md`
- `pilot_911_dv/coordination/skills/research-project-new-chat-bootstrap/SKILL.md`

Use only `opencode-go/...` models. Do not use `openrouter/...`. Do not use
`opencode-go/glm-5.2`.

## Allowed Commands

Read-only commands only:

```powershell
git status --porcelain=v1
git status --short --branch
git diff --name-only
git diff --stat
git diff -- <path>
git ls-files <path>
git check-ignore -v <path>
Get-ChildItem <path>
Get-Item <path>
Get-Content <path>
Measure-Object
Select-String
rg
```

Dry-run commands are allowed:

```powershell
git clean -nd
git clean -ndX
```

## Blocked Commands

Do not run:

```powershell
git clean -fd
git clean -fdX
git reset
git restore
git checkout --
Remove-Item
Move-Item
Copy-Item
git filter-repo
git filter-branch
git lfs migrate
```

Do not stage or commit anything. Do not edit files.

## Required Output Schema

Each worker must write one Markdown packet with this exact structure:

```text
# <worker_id> Git Hygiene Packet

terminal_status: ready_for_reducer | needs_followup | blocked
model_used:
scope:
commands_run:

## Bucket Table

| path_or_pattern | current_git_status | recommended_bucket | confidence | reason | evidence_command |
|---|---|---|---|---|---|

## Risk Notes

| risk_id | risk | affected_paths | recommended_guardrail |
|---|---|---|---|

## Proposed Ignore Rules

| pattern | scope | reason | risk_if_wrong |
|---|---|---|---|

## Human Decisions Needed

| decision_id | question | options | recommended_default |
|---|---|---|---|
```

Reducers/reviewers/auditors must use finding IDs and a finding-resolution
table.

## Terminal Status Values

- `ready_for_reducer`
- `ready_for_review`
- `ready_for_second_auditor`
- `ready_for_codex`
- `needs_repair`
- `blocked`
