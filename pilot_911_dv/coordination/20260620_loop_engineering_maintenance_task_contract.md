# Loop-Engineering Maintenance Task Contract

## Active Stage

`2026-06-20 Project Loop-Engineering And Memory Reconciliation Pilot`

## Objective

Build a restartable, observable, low-cost agent loop that can run unattended
for bounded periods, collect approved data and literature leads, reconcile the
Markdown and Graphiti memory layers, validate each microtask, and stop safely.

The first release is a pilot. It must prove deterministic one-shot execution
and supervised overnight execution before 24/7 operation is enabled.

## Governing Principle

The model is replaceable. The loop state, task contracts, validators, leases,
provenance, and stop controls are the durable system.

## Memory Authority Model

Use three coordinated planes:

1. **Canonical reviewed memory**: Markdown files under `pilot_911_dv/memory/`
   and root `pilot_911_dv/MEMORY.md`. These remain the source of truth.
2. **Append-only operational journal**: agent-run `graph_status.jsonl`, tool-call
   ledgers, task events, hashes, and validation results.
3. **Derived retrieval memory**: Graphiti/Neo4j. It is rebuildable and may index
   accepted facts and privacy-safe operational status, but it cannot silently
   rewrite canonical Markdown.

Graph-to-Markdown output must enter a proposal inbox. Only an accepted proposal
may update canonical Markdown, after which the accepted Markdown is re-exported
to Graphiti. This avoids uncontrolled bidirectional dual writes.

## Required Loop

Each cycle must perform these steps:

```text
observe -> compare -> enqueue -> lease one task -> execute -> validate
-> stage or reject -> reconcile memory -> checkpoint -> sleep
```

Every task requires a stable ID, input hash, idempotency key, typed output,
validator, retry cap, timeout, provenance record, and acceptance state.

## Task State Machine

```text
queued -> leased -> running -> validating
       -> staged_for_review -> accepted
       -> needs_repair -> queued
       -> blocked
       -> dead_letter
```

An expired lease may be reclaimed. An accepted idempotency key may not execute
again unless its source fingerprint changes.

## Initial Loop Types

### Memory Reconciliation Loop

- fingerprint canonical Markdown, accepted agent-run status, and Graphiti sync
  state;
- detect missing, stale, orphaned, or conflicting entries;
- produce a reconciliation report and proposal files;
- run Graphiti `detect` first, then `export`, and only bounded `live` ingestion
  when configured;
- never auto-promote Graphiti-only claims into canonical memory.

### Data Collection Loop

- use an explicit domain/source allowlist;
- prefer official APIs and metadata queries;
- reuse canonical files under `source_data/` by hash;
- use conditional requests, pagination checkpoints, retry backoff, and rate
  limits;
- write manifests, query parameters, retrieval timestamps, row counts, and
  hashes;
- stage newly collected sources for review before any outcome analysis.

### Literature Collection Loop

- search approved scholarly indexes and official/publisher pages;
- collect citation metadata and publicly accessible documents only;
- preserve DOI, URL, retrieval date, source class, and local file hash;
- treat RAG and search summaries as leads, not first-hand evidence;
- stage candidate additions and deduplicate by DOI, normalized title, and hash;
- do not automatically update research conclusions.

### Validation And Maintenance Loop

- run task-specific validators after every microtask;
- run privacy, forbidden-language, delimiter, memory, and harness checks before
  acceptance;
- quarantine failed outputs rather than weakening gates;
- create compact daily status and failure summaries.

## Model Routing

The OpenCode runtime may use low-cost configured models such as DeepSeek V4
Flash, MiMo v2.5, or MiniMax 3.0. Model aliases must be configurable rather
than embedded in business logic.

- deterministic extraction, formatting, and code tasks: one cheap primary
  model plus deterministic validation;
- ambiguous classification or synthesis: independent second sample from a
  different configured model family;
- critical source, privacy, or memory-conflict decisions: stage for human or
  senior-agent review;
- no model may approve its own failed validation.

Prompts should keep a stable static prefix and place changing task payloads at
the end to support prompt caching.

## Unattended Operation Controls

Required controls:

- singleton supervisor lock;
- heartbeat and lease expiry;
- per-task and per-cycle timeout;
- maximum retries and dead-letter queue;
- daily model-call, network, and disk budgets;
- domain and command allowlists;
- exponential backoff with jitter;
- bounded concurrency;
- append-only audit log;
- `STOP` kill-switch file checked between steps;
- graceful shutdown and replay from the last accepted checkpoint;
- no raw secret values in files, prompts, logs, or Graphiti.

## Rollout Gates

### Gate A: One-Shot Dry Run

- synthetic or existing privacy-safe fixtures only;
- no external model/network calls unless explicitly enabled;
- deterministic replay returns the same accepted state;
- crash/restart and expired-lease tests pass.

### Gate B: Supervised Overnight

- collection window limited to configured sleeping hours;
- staged outputs only;
- morning digest lists accepted, staged, blocked, failed, cost, and provenance;
- no canonical research-memory mutation without an acceptance rule.

### Gate C: 24/7 Service

- enabled only after at least seven clean supervised cycles;
- Windows Scheduled Task or equivalent watchdog restarts the supervisor;
- collection remains bounded by budgets and allowlists;
- methodology decisions and final memory promotion remain outside the loop.

## Required Deliverables

Implement under `pilot_911_dv/loop_engineering/`:

- `README.md` with one-shot, overnight, daemon, stop, and recovery commands;
- configuration schema and safe example config;
- SQLite-backed task ledger and append-only event journal;
- supervisor and loop workers;
- Markdown/Graphiti reconciliation manifest and proposal inbox;
- source allowlist and collection manifests;
- Windows install, status, stop, and uninstall wrappers for scheduled operation;
- morning digest generator;
- synthetic fixtures and tests;
- tool-call performance logging integration.

Also add:

- `pilot_911_dv/coordination/skills/loop-engineering-supervisor/SKILL.md`;
- appropriate registry and coordination documentation updates;
- a timestamped OpenCode agent-run folder.

## Hard Stops

- Do not enable 24/7 mode during the initial implementation run.
- Do not allow Graphiti to overwrite canonical Markdown automatically.
- Do not download unapproved raw 911/CAD data or sensitive records.
- Do not select shock dates from outcome movements.
- Do not fit models or make methodology decisions.
- Do not weaken existing harness or privacy gates.
- Do not commit API keys, cookies, credentials, or decrypted secrets.
- Do not run arbitrary shell commands generated by a model.

## Acceptance Criteria

- one-shot dry run is deterministic and idempotent;
- restart, lease expiry, retry, dead-letter, and kill-switch tests pass;
- memory reconciliation detects stale, missing, orphaned, and conflicting state;
- canonical Markdown cannot be changed by an unaccepted graph proposal;
- Graphiti ingestion remains compare-first and timeout-bounded;
- collectors obey source allowlists, budgets, and provenance requirements;
- morning digest is complete and privacy-safe;
- relevant tests and `check_project_harness.py` pass;
- initial status is `ready_for_review`, never self-approved for 24/7 operation.
