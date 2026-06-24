# GIT-HYGIENE-W01 Git Hygiene Packet

terminal_status: ready_for_reducer
model_used: opencode-go/deepseek-v4-flash
scope: tracked modified and deleted files (git status porcelain + diff)
commands_run: git status --porcelain=v1, git diff --name-status, git diff --stat, git diff -- <path>, git ls-files, git check-ignore

## Bucket Table

| path_or_pattern | current_git_status | recommended_bucket | confidence | reason | evidence_command |
|---|---|---|---|---|---|
| `.gitignore` | M | `commit_now` | high | Adds `.secrets/`, `.dpapi`, `.runtime/`, and `private_archive/` to gitignore — essential security and hygiene additions | `git diff -- .gitignore` |
| `AGENTS.md` | M | `commit_now` | high | Substantial additions: External RAG Ground-Truth Rule, Tool-Call Performance Logging, automatic task closeout hooks, Obsidian math delimiter rule — core project policy changes | `git diff -- AGENTS.md` |
| `pilot_911_dv/PROJECT_RULES.md` | M | `commit_now` | high | Added RAG ground-truth rule and tool-call logging sections — project-wide governance | `git diff -- pilot_911_dv/PROJECT_RULES.md` |
| `pilot_911_dv/COORDINATION.md` | M | `commit_now` | high | Major workflow rewrite: added OpenCode GO model router, reviewer/auditor roles, second auditor delegation, million-step mode, graph-memory protocol, automatic closeout, tool-call logging, local skill registry | `git diff -- pilot_911_dv/COORDINATION.md` |
| `pilot_911_dv/MEMORY.md` | M | `commit_now` | high | Major update: added infrastructure direction, current milestones, graph-memory hook, summary of all phases 0-7, RSCD v0.3, Ida dossier, Kircheis branch, pre-stage-2 coordination | `git diff -- pilot_911_dv/MEMORY.md` |
| `pilot_911_dv/memory/knowledge_graph.md` | M | `commit_now` | high | Substantial additions: 500+ lines of new anchors, hypotheses, experiment records, and decision points | `git diff -- pilot_911_dv/memory/knowledge_graph.md` |
| `pilot_911_dv/memory/milestones/INDEX.md` | M | `commit_now` | high | Updated milestone index reflecting new milestones from recent work | `git diff -- pilot_911_dv/memory/milestones/INDEX.md` |
| `pilot_911_dv/memory/shared_webai_memory.md` | M | `commit_now` | high | Major refresh: 897 lines changed — updated current direction, milestone list, infrastructure layer, RSCD v0.3, Ida consensus, maintenance coordination, Kircheis branch, routing guardrails | `git diff -- pilot_911_dv/memory/shared_webai_memory.md` |
| `pilot_911_dv/requirements.txt` | M | `commit_now` | high | Added PyYAML, graphiti-core, neo4j, sentence-transformers — new project dependencies | `git diff -- pilot_911_dv/requirements.txt` |
| `pilot_911_dv/skills.md` | M | `commit_now` | high | Added second reviewer/auditor roles, project-local skill registry, and expanded hierarchy from 3 to 5+ roles | `git diff -- pilot_911_dv/skills.md` |
| `pilot_911_dv/src/check_project_harness.py` | M | `commit_now` | high | Major expansion: 2103 lines added — SDK shape validation, runtime-denial evidence, role session independence, lifecycle auth, stale milestone scanner, audit depth probes, registry reachability, exemption authorization, production reachability heuristics, adversarial probes, data-registry freshness | `git diff -- pilot_911_dv/src/check_project_harness.py` |
| `pilot_911_dv/tests/test_coordination_scaffold.py` | M | `commit_now` | high | Updated scaffold tests to match new coordination rules | `git diff -- pilot_911_dv/tests/test_coordination_scaffold.py` |
| `pilot_911_dv/coordination/README.md` | M | `commit_now` | high | Added references to local skill registry and second-assistant usage | `git diff -- pilot_911_dv/coordination/README.md` |
| `pilot_911_dv/coordination/templates/codex_final_audit_template.md` | M | `commit_now` | high | Added adversarial gateway probe question to audit checklist | `git diff -- pilot_911_dv/coordination/templates/codex_final_audit_template.md` |
| `pilot_911_dv/coordination/templates/reviewer_package_checklist.md` | M | `commit_now` | high | Added adversarial gateway probes section with red-team fixture guidance | `git diff -- pilot_911_dv/coordination/templates/reviewer_package_checklist.md` |
| `p` | M | `investigate_before_action` | medium | File was completely rewritten: Python validation module replaced with Markdown actions log (Phase 6b DOW diagnostic). Content repurposing may be intentional but old `.py` content is lost. Check if this file is still needed as `p` or should be renamed to `.md` | `git diff -- p` |
| `.obsidian/graph.json` | M | `revert_only_with_human_approval` | high | Working tree change — Obsidian auto-generated graph metadata. Usually safe to commit, but Obsidian rewrites this file on graph view. Human should confirm desired state | `git diff -- .obsidian/graph.json` |
| `.obsidian/workspace.json` | M | `revert_only_with_human_approval` | high | Obsidian workspace state — auto-generated, changes on every layout change. Commit only if human explicitly wants to freeze workspace layout | `git diff -- .obsidian/workspace.json` |
| `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/webai_uploads/2026-05-28_unclassifiable_analysis_pack/context/desktop.ini` | M | `ignore` | high | Google Drive File Stream version bump in desktop.ini (125.0.0.0 -> 127.0.1.0). Auto-generated by OneDrive/Google Drive sync, no project significance | `git diff -- <path>` |
| `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/webai_uploads/2026-05-28_unclassifiable_analysis_pack/summary/desktop.ini` | M | `ignore` | high | Same Google Drive version bump, auto-generated | `git diff -- <path>` |
| `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/webai_uploads/2026-05-28_unclassifiable_analysis_pack/tables/desktop.ini` | M | `ignore` | high | Same Google Drive version bump, auto-generated | `git diff -- <path>` |
| `Literature Reviews/Wildfire_smoke_increases_assaults_evidence_from_Se.pdf` | D | `revert_only_with_human_approval` | high | Tracked PDF deleted. Literature Reviews directory now contains `Local_Knowledge_Base/` subdirectories suggesting a reorganization. Confirm with human before restoring or accepting deletion — may be intentional replacement | `git ls-files -- "Literature Reviews/"` |
| `Literature Reviews/污染对犯罪影响：基于颗粒物与臭氧的证据.pdf` | D | `revert_only_with_human_approval` | high | Tracked PDF deleted. Same reorganization pattern as above | `git ls-files -- "Literature Reviews/"` |
| `The call_notes with the prof_1.jpg` | D | `investigate_before_action` | medium | Deleting this file seems to have been renamed: a file `The_call_notes_with_the_prof_1.jpg` (underscores instead of spaces) now exists in the working tree. Confirm whether this was an intentional rename or if the space-version should be restored | `git ls-files -- "*call_notes*prof*"` |
| `pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/page_0001.png` through `page_0019.png` (19 files) | D | `revert_only_with_human_approval` | high | Entire rendered-pages directory deleted (19 PNGs + manifest.json). These were tracked assets. The directory no longer exists on disk (`Test-Path` returns `False`). May be intentional cleanup of redundant rendered PPT pages. Confirm with human — are these still needed for the Beland deck reference? | `git ls-files -- "pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/"` |
| `pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/render_manifest.json` | D | `revert_only_with_human_approval` | high | Same deletion context as above — render manifest for the Beland PPT pages | `git ls-files -- "pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/"` |

## Risk Notes

| risk_id | risk | affected_paths | recommended_guardrail |
|---|---|---|---|
| R01 | File `p` repurposed from Python to Markdown — old validation module lost | `p` | Rename to `.md` or restore `.py` content before committing. Investigate whether any imports reference `p` as a Python module |
| R02 | Three desktop.ini files modified by Google Drive sync — one-way noise | `*desktop.ini` in webai_uploads path | Add `desktop.ini` to `.gitignore` or revert these files before staging |
| R03 | Renamed `call_notes` file may break any scripts referencing the old name | `The_call_notes_with_the_prof_1.jpg` | Commit rename if intentional; otherwise restore original name |
| R04 | Literature Review PDFs deleted — may be intentional reorganization or accidental cleanup | `Literature Reviews/*.pdf` | Human must confirm whether `Local_Knowledge_Base/` directories are the intended replacement |
| R05 | Beland PPT rendered pages deleted — if these are referenced by any report or notebook, removal will break relative links | `pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/*` | Human must confirm deletion is intentional |
| R06 | `.obsidian/` changes carry Obsidian-specific workspace state — committing them without human intent can conflict across machines | `.obsidian/graph.json`, `.obsidian/workspace.json` | Add `.obsidian/workspace-*.json` to gitignore; consider reverting `workspace.json` |

## Proposed Ignore Rules

| pattern | scope | reason | risk_if_wrong |
|---|---|---|---|
| `desktop.ini` | repository-wide | OneDrive/Google Drive auto-generated shell metadata — no project value | None — `desktop.ini` has no build or runtime significance |
| `.obsidian/workspace.json` | at `.obsidian/` level | Machine-specific Obsidian window layout — should not be shared | Team members lose ability to share workspace layout, but this is a single-user project |

## Human Decisions Needed

| decision_id | question | options | recommended_default |
|---|---|---|---|
| D01 | Is the `p` file's new Markdown content (Phase 6b actions log) the intended state, or should it be restored to its original Python validation module? | `keep_markdown`, `restore_python`, `rename_to_md` | `investigate_before_action` — check if any scripts `import` from `p` |
| D02 | Were the Literature Reviews PDFs intentionally deleted as part of a `Local_Knowledge_Base` reorganization? | `yes_replaced`, `no_restore` | `yes_replaced` — `Local_Knowledge_Base/` directories now contain the restructured literature |
| D03 | Were the Beland PPT rendered pages intentionally cleaned up? | `yes_cleanup`, `no_restore` | `yes_cleanup` — rendered PNGs are redundant with original PPT; dropping them reduces repo bloat |
| D04 | Should the renamed call_notes file (`The_call_notes_with_the_prof_1.jpg`) be committed as-is or reverted to the original space-delimited name? | `commit_rename`, `restore_original` | `commit_rename` — underscores are more shell-friendly |
| D05 | Should `.obsidian/graph.json` and `.obsidian/workspace.json` changes be committed? | `commit_both`, `revert_both`, `commit_graph_only` | `revert_both` — Obsidian workspace files are user-specific |
