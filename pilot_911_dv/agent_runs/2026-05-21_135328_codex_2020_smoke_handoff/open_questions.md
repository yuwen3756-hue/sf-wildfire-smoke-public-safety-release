# Open Questions

- Should every Antigravity implementation run create its own `agent_runs/<timestamp>_antigravity_<label>/` folder automatically?
- Should command outputs be stored verbatim, summarized, or only stored when a command fails?
- Should the existing 2024 pilot outputs be migrated into `experiments/sf_2024-01-01_2024-03-04_aqi_pilot/`, or left in the current root-level layout as the first prototype?
- Should future agent-run folders include environment snapshots such as package versions and OS details, or should that remain only in experiment manifests?
- Should subagent work be nested under the parent run folder or stored as sibling timestamped run folders?
