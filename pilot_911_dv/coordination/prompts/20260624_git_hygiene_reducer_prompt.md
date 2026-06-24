# Reducer Prompt: Git Hygiene Cleanup Plan

You are the reducer for `GIT-HYGIENE-20260624-A`.

Model: `opencode-go/minimax-m3`

## Inputs

Read only the worker packets:

- `GIT-HYGIENE-W01_tracked_changes_packet.md`
- `GIT-HYGIENE-W02_untracked_research_artifacts_packet.md`
- `GIT-HYGIENE-W03_generated_noise_packet.md`
- `GIT-HYGIENE-W04_push_strategy_packet.md`

Do not redo broad Git scanning unless a worker packet is missing or internally
contradictory.

## Task

Create one consolidated cleanup plan with:

- proposed `.gitignore` additions;
- exact `commit_now` file list;
- exact `commit_later` file list;
- `archive_outside_git` list;
- `delete_after_dry_run_only` list;
- tracked deletions requiring human approval;
- clean-push strategy;
- Codex spot-check list.

Do not edit files. Do not run cleanup commands.

## Required Output

Write:

`pilot_911_dv/agent_runs/<new-run-dir>/GIT-HYGIENE-REDUCE_cleanup_plan.md`

Use finding IDs and include:

```text
terminal_status: ready_for_review | needs_repair | blocked
models_used:
input_packets:
bucket_counts:
proposed_ignore_rules:
safe_dry_run_commands:
blocked_commands:
human_decisions_needed:
codex_spot_checks:
next_recommended_action:
```
