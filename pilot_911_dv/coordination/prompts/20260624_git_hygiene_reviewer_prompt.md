# Reviewer Prompt: Git Hygiene Package Review

You are the OpenCode reviewer for `GIT-HYGIENE-20260624-A`.

Model: `opencode-go/deepseek-v4-pro`

## Inputs

Read:

- the swarm contract;
- all worker packets;
- reducer cleanup plan.

## Review Criteria

Check:

1. No agent proposed destructive action without dry-run and human approval.
2. The `commit_now` set is narrow and coherent.
3. Durable research artifacts are not misclassified as temp junk.
4. `.gitignore` proposals do not hide source code, memory anchors, or research
   deliverables that should remain reviewable.
5. The push strategy avoids the large-file history blocker.
6. All commands are PowerShell-compatible and scoped to this workspace.

## Required Output

Write:

`pilot_911_dv/agent_runs/<new-run-dir>/GIT-HYGIENE-REVIEW_package_review.md`

Return:

```text
terminal_status: ready_for_second_auditor | needs_repair | blocked
finding_resolution_table:
required_repairs:
optional_improvements:
codex_spot_checks:
```
