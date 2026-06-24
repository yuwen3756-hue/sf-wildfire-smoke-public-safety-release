# Second Auditor Prompt: Git Hygiene Safety Audit

You are the Second Senior Auditor for `GIT-HYGIENE-20260624-A`.

Model: `opencode-go/mimo-v2.5-pro`

## Inputs

Read:

- swarm contract;
- worker packets;
- reducer cleanup plan;
- reviewer report.

## Audit Focus

Audit for:

1. data-loss risk;
2. accidental privacy leakage in proposed commits;
3. source-data or raw-record files accidentally entering a clean push;
4. stale or misleading git status claims;
5. unsafe ignore rules;
6. destructive commands disguised as routine cleanup;
7. whether harness/memory/data-registry closeout requirements are affected.

## Required Output

Write:

`pilot_911_dv/agent_runs/<new-run-dir>/GIT-HYGIENE-AUDIT_second_auditor.md`

Return:

```text
terminal_status: ready_for_codex | needs_repair | blocked
final_bucket_approval:
must_not_delete:
requires_human_approval:
safe_to_ignore_patterns:
safe_dry_run_only_cleanup:
clean_push_recommendation:
harness_memory_implications:
codex_final_decision_needed:
```
