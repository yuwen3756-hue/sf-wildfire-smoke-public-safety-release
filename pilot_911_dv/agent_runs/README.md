# Agent Runs Moved

Historical `pilot_911_dv/agent_runs/` logs were moved out of the research repository on 2026-06-30.

New archive root:

```text
C:\AI Project\agent-run-logs\RA_Topic\pilot_911_dv\agent_runs
```

Reason: separate reusable swarm-agent workflow logs from the research repo, avoid future full-repo substrate copies, and keep research data/code boundaries clean.

Future agents must not create full C-root worktrees. Use sparse/task-local substrates and write run logs to the external archive unless a task explicitly requires a small repo-local run folder.

High-churn temporary agent I/O that should not sync through OneDrive or Git belongs under:

```text
C:\AI Project\RA_Topic_tmp
```

Use the external archive for durable session records and the temporary root only for scratch artifacts that can be regenerated or recovered from a run packet.
