# Worker 03 Prompt: Generated Noise and Ignore Rules

You are an OpenCode GO worker for `GIT-HYGIENE-20260624-A`.

Model: `opencode-go/deepseek-v4-flash`

## Scope

Review generated/local noise only:

- `.pytest_tmp*`
- `.obsidian/workspace-*.json`
- `.opencode/`
- `.runtime/`
- `desktop.ini`
- local session export JSON files
- root scratch files that look generated

Do not classify durable research artifacts or tracked changes.

## Commands

Use read-only and dry-run commands only:

```powershell
git status --porcelain=v1
git clean -nd
git clean -ndX
git check-ignore -v <path>
Get-ChildItem <path>
```

## Task

Produce:

1. A safe `.gitignore` or `.git/info/exclude` recommendation.
2. A dry-run-only cleanup list.
3. Any path that looks generated but might contain durable evidence and should
   be sent to `investigate_before_action`.

Use `delete_after_dry_run_only` only for obvious local runtime/temp/cache
artifacts. Do not recommend deleting agent-run evidence, memory, source data, or
literature files.

## Required Output

Write:

`pilot_911_dv/agent_runs/<new-run-dir>/GIT-HYGIENE-W03_generated_noise_packet.md`

Use the schema in:

`pilot_911_dv/coordination/prompts/20260624_git_hygiene_swarm_contract.md`
