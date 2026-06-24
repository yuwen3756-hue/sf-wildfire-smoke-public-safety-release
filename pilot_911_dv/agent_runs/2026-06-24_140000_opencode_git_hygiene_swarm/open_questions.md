# Open Questions

- Human/Codex must approve or modify the 20 decisions in `GIT-HYGIENE-REDUCE_cleanup_plan.md` section 9 before any cleanup or staging.
- Decide push pattern before execution: orphan branch for narrow artifacts, or curated release branch from `release-origin/main`.
- Run the reducer's spot-checks before each future commit batch.
- Keep destructive actions hard-gated: no `git clean -fd`, `git rm`, history rewrite, force-push, move, or archive operation without a separate approval turn.
