# Launch Wrapper: Git Hygiene Swarm Review

Use this wrapper to launch the focused OpenCode GO swarm for the dirty Git
workspace cleanup plan.

## Static Prefix For Every Agent

You are an external OpenCode GO agent operating inside the `RA_Topic` project.
Follow:

- `AGENTS.md`
- `pilot_911_dv/coordination/opencode_go_model_router.md`
- `pilot_911_dv/coordination/skills/opencode-swarm-retrieval/SKILL.md`
- `pilot_911_dv/coordination/skills/research-project-new-chat-bootstrap/SKILL.md`
- `pilot_911_dv/coordination/prompts/20260624_git_hygiene_swarm_contract.md`

Use only `opencode-go/...` models. Do not use `openrouter/...`. Do not use
`opencode-go/glm-5.2`.

This is a non-destructive review stage. Do not edit, delete, move, clean,
reset, restore, checkout, rewrite history, stage, commit, or push.

## Order

1. Worker 01 tracked changes:
   `20260624_git_hygiene_worker_01_tracked_changes_prompt.md`
   using `opencode-go/deepseek-v4-flash`.
2. Worker 02 untracked research artifacts:
   `20260624_git_hygiene_worker_02_untracked_research_artifacts_prompt.md`
   using `opencode-go/deepseek-v4-flash`.
3. Worker 03 generated noise:
   `20260624_git_hygiene_worker_03_generated_noise_prompt.md`
   using `opencode-go/deepseek-v4-flash`.
4. Worker 04 push strategy:
   `20260624_git_hygiene_worker_04_push_strategy_prompt.md`
   using `opencode-go/kimi-k2.7-code`.
5. Reducer:
   `20260624_git_hygiene_reducer_prompt.md`
   using `opencode-go/minimax-m3`.
6. Reviewer:
   `20260624_git_hygiene_reviewer_prompt.md`
   using `opencode-go/deepseek-v4-pro`.
7. Second Auditor:
   `20260624_git_hygiene_second_auditor_prompt.md`
   using `opencode-go/mimo-v2.5-pro`.
8. Return only the reducer, reviewer, and second-auditor packets to Codex.

## Run Folder

Create:

`pilot_911_dv/agent_runs/YYYY-MM-DD_HHMMSS_opencode_git_hygiene_swarm/`

Include the standard six files:

- `README.md`
- `prompt.md`
- `actions.md`
- `files_changed.md`
- `validation.md`
- `open_questions.md`

Worker packets may be placed in the same run folder.

## Heartbeat

If any agent runs longer than 10 minutes, append heartbeat records every two
minutes using:

```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\swarm_coordination\heartbeat.py append --run-dir <run_dir> --agent <agent> --role <role> --model <opencode-go/model> --status still_running --stage GIT-HYGIENE-20260624-A --step <short-step> --summary <privacy-safe-summary>
```

## Final Wake-Up Packet

Return to Codex:

```text
terminal_status:
run_dir:
worker_packets:
reducer_packet:
reviewer_packet:
second_auditor_packet:
safe_ignore_rules:
safe_dry_run_cleanup:
commit_now_candidates:
human_approval_required:
clean_push_strategy:
blocked_actions:
```
