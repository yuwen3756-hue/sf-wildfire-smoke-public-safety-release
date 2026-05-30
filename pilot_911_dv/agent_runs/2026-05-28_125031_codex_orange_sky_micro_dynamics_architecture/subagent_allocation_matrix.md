# Subagent Allocation Matrix

## Principle

Use cheap workhorse agents for narrow, testable artifacts. Keep methodology, interpretation, and privacy audit with Codex and Antigravity.

## Work Packages

| ID | Task | Suggested model | Inputs | Outputs | Gate |
| --- | --- | --- | --- | --- | --- |
| WP1 | Verify existing micro-dynamics pack | `deepseek/deepseek-v4-flash` | build script, audit script, manifest | validation note | audit PASS |
| WP2 | v0.3 not-classifiable secondary taxonomy | `deepseek/deepseek-v4-flash` | v0.2 labels, WebAI pack tables | secondary labels and crosswalk | 43,222 row reconciliation |
| WP3 | Figure captions and professor-readable wording | `deepseek/deepseek-v4-pro` | safe report, plot filenames, memory graph | revised Markdown draft | no causal language |
| WP4 | HTML dashboard polish | `deepseek/deepseek-v4-flash` | report markdown, plot PNGs | single HTML dashboard | local file opens and audit passes |
| WP5 | Reviewer package manifest | `deepseek/deepseek-v4-flash` | experiment folder | package checklist JSON/MD | all files exist and hashes recorded |
| WP6 | External critique prompt | `openrouter/owl-alpha` | privacy-safe report and summary tables | critique memo | no request for raw notes |

## Cache Protocol

For all OpenRouter DeepSeek tasks:

1. Put static rules, schemas, and output format at the top.
2. Put dynamic file snippets or table summaries at the bottom.
3. Normalize newlines to LF and strip trailing whitespace.
4. Pin official `DeepSeek` provider and disable fallbacks when supported.
5. Do not include API keys, raw CAD notes, or unredacted payloads in prompts or logs.
