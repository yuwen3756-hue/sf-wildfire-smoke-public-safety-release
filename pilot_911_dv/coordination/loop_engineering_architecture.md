# Loop-Engineering Architecture

## Short Design

The project should run a governed loop, not an unconstrained autonomous agent:

```text
watcher -> task ledger -> bounded worker -> validator -> staging gate
        -> memory reconciler -> checkpoint -> digest -> sleep
```

Markdown is the reviewed source of truth. Graphiti is the fast shared retrieval
layer. An append-only journal connects them and makes reconciliation replayable.

## Recommended Runtime Schedule

| Loop | Default cadence | Default authority |
|---|---:|---|
| Memory fingerprint and drift detection | 15 minutes | Detect and report |
| Graphiti export | 30 minutes when changed | Privacy-safe export |
| Graphiti live ingestion | Checkpoint only | Bounded, timeout protected |
| Literature metadata collection | Overnight | Stage candidates |
| Approved public-data collection | Overnight | Stage or cache with manifest |
| Harness and reconciliation summary | After each task | Validate and quarantine |
| Morning digest | Once daily | Report only |

## Promotion Rule

```text
external lead -> staged artifact -> deterministic validation
-> independent review when required -> accepted Markdown update
-> compare-first Graphiti export
```

No graph result, model synthesis, or overnight collection becomes accepted
project memory merely because the loop completed successfully.

## Operational Recommendation

Begin with one-shot and supervised overnight modes. Enable 24/7 service only
after clean replay, crash recovery, budget, provenance, and morning-digest
evidence exists. Cheap models make repetition affordable; they do not make
unbounded permissions safe.
