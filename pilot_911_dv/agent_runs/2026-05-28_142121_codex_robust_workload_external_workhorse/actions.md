# Actions

- Created a privacy-safe aggregate prompt for DeepSeek V4 Pro.
- Called OpenRouter with `deepseek/deepseek-v4-pro` using the project memory
  extraction helper.
- Saved the external workhorse response as Markdown and JSON.
- Implemented winsorized daily workload, robust by-window summaries,
  leave-one-event-day-out sensitivity, and spike diagnostics.
- Added robust plots and moved robust workload summaries into the
  professor-facing report and live dashboard.
- Hardened the audit to require robust sensitivity outputs.
- Updated project memory with the robust workload sensitivity milestone.

- Run: `2026-05-28_142121_codex_robust_workload_external_workhorse`
- Status: Initialized
