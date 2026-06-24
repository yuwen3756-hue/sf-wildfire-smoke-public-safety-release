# GIT-HYGIENE-W03 Git Hygiene Packet

terminal_status: ready_for_reducer
model_used: opencode-go/deepseek-v4-flash
scope: generated and local noise — .pytest_tmp*, .obsidian/workspace-*.json, .opencode/, .runtime/, desktop.ini, local session export JSON files, root scratch generated files
commands_run: git status --porcelain=v1, git clean -nd, git clean -ndX, git check-ignore -v <path>, Get-ChildItem <path>, git ls-files --others --exclude-standard

## Bucket Table

| path_or_pattern | current_git_status | recommended_bucket | confidence | reason | evidence_command |
|---|---|---|---|---|---|
| `.pytest_tmp*` (56 directories in repo root) | untracked, not ignored | delete_after_dry_run_only | high | pytest temp directories, no durable evidence | `git status --porcelain=v1` shows untracked; `git check-ignore -v .pytest_tmp_activity_log` returns nothing |
| `.obsidian/workspace-*.json` (37 files in repo root `.obsidian/`) | untracked, not ignored | delete_after_dry_run_only | high | Local Obsidian workspace state files, machine-local generated JSON | `Get-ChildItem ../.obsidian/workspace-*.json` lists 37 files; `git check-ignore -v` returns nothing |
| `.opencode/node_modules/` (within root `.opencode/`) | untracked (entire .opencode/ dir), not ignored | delete_after_dry_run_only | high | npm-installed dependencies, reproducible via `npm install` | `Get-ChildItem ../.opencode/` shows `node_modules/` present |
| `.opencode/lib/` | untracked, not ignored | delete_after_dry_run_only | high | Compiled/extracted library binaries, reproducible | `Get-ChildItem ../.opencode/` shows `lib/` present |
| `.opencode/` (other paths — skills, plugins, package.json) | untracked, not ignored | ignore | high | IDE configuration directory; local to this machine, should not be in repo | `git check-ignore -v ../.opencode` returns nothing; root `.gitignore` does not cover it. Recommend adding `.opencode/` to `.git/info/exclude` (not committed) |
| `.runtime/` | untracked, already ignored | ignore (already handled) | high | Already covered by root `.gitignore` | `git check-ignore -v ../.runtime` returns match from root `.gitignore` |
| `desktop.ini` (2 untracked) | untracked, not ignored | ignore | high | Windows shell auto-generated file, no research value | `git ls-files --others --exclude-standard \| Select-String desktop.ini` counts 2; `git check-ignore -v` returns nothing |
| `desktop.ini` (3 tracked modified) | modified (tracked) | revert_only_with_human_approval | high | Already tracked; `desktop.ini` should never be tracked. Requires human to decide revert | `git status --porcelain=v1` shows `M pilot_911_dv/experiments/sf_.../desktop.ini` (3 files) |
| `session_export.json` | untracked, not ignored | delete_after_dry_run_only | high | OpenCode session export, can be regenerated | `git status --porcelain=v1` shows `?? session_export.json` |
| `session_export_auditor.json` | untracked, not ignored | delete_after_dry_run_only | high | OpenCode session export (auditor variant), can be regenerated | `git status --porcelain=v1` shows `?? session_export_auditor.json` |
| `session_export_reducer.json` | untracked, not ignored | delete_after_dry_run_only | high | OpenCode session export (reducer variant), can be regenerated | `git status --porcelain=v1` shows `?? session_export_reducer.json` |
| `session_export_reviewer.json` | untracked, not ignored | delete_after_dry_run_only | high | OpenCode session export (reviewer variant), can be regenerated | `git status --porcelain=v1` shows `?? session_export_reviewer.json` |
| `pratice` (root) | untracked, not ignored | investigate_before_action | medium | Ambiguous filename — typo for "practice"? Contains no obvious generated suffix. Needs human inspection before delete | `git status --porcelain=v1` shows `?? pratice` |
| `tr` (root) | untracked, not ignored | investigate_before_action | medium | Ambiguous filename — abbreviation? Could be a scratch file, but name is terse. Needs human inspection before delete | `git status --porcelain=v1` shows `?? tr` |
| `report.pdf` | untracked, not ignored | investigate_before_action | medium | PDF file at root — might be a generated report or a downloaded document. Needs human inspection | `git status --porcelain=v1` shows `?? report.pdf` |
| `test_output.log` | untracked, not ignored | delete_after_dry_run_only | medium | Likely test run output log, reproducible | `git status --porcelain=v1` shows `?? test_output.log` |

## Risk Notes

| risk_id | risk | affected_paths | recommended_guardrail |
|---|---|---|---|
| W03-R01 | Deleting `.opencode/skills/` or `.opencode/plugins/` would lose reusable agent skills | `.opencode/skills/`, `.opencode/plugins/` | Only add `.opencode/` to `.git/info/exclude` (local, uncommitted), not to `.gitignore`. Do not delete any `.opencode/` paths — they are IDE configuration |
| W03-R02 | `desktop.ini` tracked modifications — reverting without confirmation could lose Windows shell customizations | `.../desktop.ini` (3 tracked modified files) | Flag for `revert_only_with_human_approval`. Do not auto-revert |
| W03-R03 | `pratice`, `tr`, `report.pdf` are ambiguous — may contain user content | `pratice`, `tr`, `report.pdf` | Do not delete. Route to `investigate_before_action` for human inspection |

## Proposed Ignore Rules

| pattern | scope | reason | risk_if_wrong |
|---|---|---|---|
| `.pytest_tmp*` | repo root `.gitignore` | All pytest temp directories should be ignored globally | Low — these are transient test artifacts |
| `.obsidian/workspace-*.json` | repo root `.gitignore` | Local workspace state files, machine-specific | Low — completely regenerable |
| `desktop.ini` | repo root `.gitignore` | Windows shell auto-generated; prevents future tracking | Low — standard practice |
| `session_export*.json` | repo root `.gitignore` | OpenCode session exports, not project artifacts | Low — can be regenerated from tool logs |
| `.opencode/` | repo root `.git/info/exclude` | IDE configuration directory (not a project concern) | Low for info/exclude (uncommitted); would be wrong in committed `.gitignore` since it would hide opencode config from other contributors |

Note: `.runtime/` is already covered by existing root `.gitignore`. No action needed.

## Human Decisions Needed

| decision_id | question | options | recommended_default |
|---|---|---|---|
| W03-D01 | Should `desktop.ini` be added to the committed `.gitignore`? | yes / no | yes — prevents future tracking. Already-tracked desktop.ini files would still need manual handling |
| W03-D02 | Should `.opencode/` be added to `.git/info/exclude` (local, uncommitted) instead of `.gitignore`? | info/exclude / .gitignore / neither | info/exclude — local IDE config should not be in committed ignores |
| W03-D03 | Inspect `pratice` — is it a generated file or a user document? | generated / user document / unknown | unknown (investigate) |
| W03-D04 | Inspect `tr` — is it a generated scratch file or something else? | generated / other | unknown (investigate) |
| W03-D05 | Inspect `report.pdf` — is it a generated report or a downloaded document? | generated / downloaded / unknown | unknown (investigate) |
| W03-D06 | The 3 tracked `desktop.ini` files — revert to remove from tracking? | revert / keep | revert (with approval) |
