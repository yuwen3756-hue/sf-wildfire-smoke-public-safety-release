# 2026-06-20 Loop-Engineering Maintenance Design Milestone

## Date

2026-06-20

## Stage

Project Loop-Engineering And Memory Reconciliation Pilot

## Decision

The project will pilot a low-cost, restartable OpenCode supervisor loop for
memory reconciliation and bounded overnight collection. Canonical Markdown
remains authoritative; Graphiti remains a derived retrieval layer. An
append-only journal, SQLite task ledger, proposal inbox, validators, leases,
budgets, and kill switch govern the loop.

## Rollout

1. deterministic one-shot dry run;
2. supervised overnight collection with staged outputs;
3. 24/7 service only after at least seven clean supervised cycles and explicit
   approval.

## Boundaries

- Graphiti cannot silently rewrite canonical Markdown.
- Overnight collection cannot promote conclusions or methodology decisions.
- Model-generated arbitrary shell commands are prohibited.
- Existing privacy, first-hand evidence, and project harness gates remain
  binding.

## Source Of Record

- `pilot_911_dv/coordination/20260620_loop_engineering_maintenance_task_contract.md`
- `pilot_911_dv/coordination/loop_engineering_architecture.md`
- `pilot_911_dv/coordination/prompts/20260620_opencode_loop_engineering_implementation_prompt.md`
