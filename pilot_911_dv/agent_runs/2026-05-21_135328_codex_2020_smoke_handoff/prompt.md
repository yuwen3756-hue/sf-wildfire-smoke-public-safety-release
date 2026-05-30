# Prompt / User Intent

The user clarified that they want agent and subagent activity itself to be archived in separate folders named by the current timeframe, similar to logs, so the project history is easy to inspect later.

Relevant user request:

> No, I mean, what the agent, and subagent did should be kept in a separate folder, with the current timeframe as the titile, like the logs, so it would be much more convinient for us to look back

Coordinator interpretation:

- Keep empirical experiments under `experiments/`.
- Keep agent work sessions under `agent_runs/`.
- Each major Codex/Antigravity/subagent run gets a timestamped folder.
- The folder should record the prompt, actions, files changed, validation, and open questions.
