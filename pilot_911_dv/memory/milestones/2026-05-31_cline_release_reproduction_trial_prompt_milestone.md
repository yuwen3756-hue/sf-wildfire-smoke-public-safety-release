# 2026-05-31 Cline Release Reproduction Trial Prompt Milestone

## Stage

External-review coordination prompt.

## Key Output

Created a copy-pasteable prompt for an external Cline reproduction trial:

`pilot_911_dv/agent_runs/2026-05-31_055244_codex_cline_release_reproduction_trial_prompt/cline_prompt_release_reproduction_trial_20260531-055244.md`

## Purpose

The prompt asks Cline to behave like a first-time external reviewer of the release package:

- start from the release `README.md` and `report/index.md`;
- run release verification and project-level validation;
- execute or attempt the consolidated reviewer notebook;
- verify key non-NLP published values from included outputs;
- audit privacy, hygiene, stale links, and reviewer usability;
- write a final reproduction-trial report.

## Guardrails

The trial explicitly excludes NLP classification reruns:

- no DeepSeek, OpenRouter, OpenAI, or other LLM API calls;
- no API keys;
- no regeneration of first-order NLP labels, DV labels, or LLM caches;
- no raw CAD notes or raw-note examples;
- no package repairs during the reproduction trial.

## Baseline Commit

Before prompt creation, the full workspace state was committed:

`aa22bc3` - `Update release package and reviewer reproducibility materials`

## Next Action

Run the Cline prompt externally and review the resulting `final_reproduction_report.md` for reproducibility blockers, stale references, and reviewer-friction points.
