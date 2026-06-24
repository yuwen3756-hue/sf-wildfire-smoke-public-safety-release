# GIT-HYGIENE-REDUCE Cleanup Plan

```text
terminal_status: ready_for_review
models_used:
  - opencode-go/deepseek-v4-flash  (workers W01, W02, W03)
  - opencode-go/kimi-k2.7-code     (worker W04)
  - opencode-go/minimax-m3          (reducer -synthesis only, no Git mutations)
input_packets:
  - pilot_911_dv/agent_runs/2026-06-24_140000_opencode_git_hygiene_swarm/GIT-HYGIENE-W01_tracked_changes_packet.md
  - pilot_911_dv/agent_runs/2026-06-24_140000_opencode_git_hygiene_swarm/GIT-HYGIENE-W02_untracked_research_artifacts_packet.md
  - pilot_911_dv/agent_runs/2026-06-24_140000_opencode_git_hygiene_swarm/GIT-HYGIENE-W03_generated_noise_packet.md
  - pilot_911_dv/agent_runs/2026-06-24_140000_opencode_git_hygiene_swarm/GIT-HYGIENE-W04_push_strategy_packet.md
bucket_counts:
  commit_now:                       14 tracked + ~250+ untracked paths
  commit_later:                     6 categories (this run dir, scripts, sf_kircheis, Brainstorms PDFs, LKB_Natural_Disaster PDFs, tool_call_logs)
  archive_outside_git:              3 categories (source_data, data/, trials/**/outputs, trials/outputs)
  delete_after_dry_run_only:        6 categories (56 .pytest_tmp*, 37 .obsidian/workspace-*.json, .opencode/node_modules, .opencode/lib, 4 session_export*.json, test_output.log)
  investigate_before_action:        5 items (p, pratice, tr, report.pdf, trials/heuristic_pattern_engine_v0_1/trials, coordination/proposals/phase0m_b)
  revert_only_with_human_approval:  6 categories (.obsidian/graph.json, .obsidian/workspace.json, 2 Literature Reviews/*.pdf deletions, 20 beland_ppt rendered pages deletions, 3 tracked desktop.ini)
proposed_ignore_rules:             14 patterns (see section 2)
safe_dry_run_commands:              dry-run only - see section 7
blocked_commands:                   history rewrite, force-push, `git clean -fd`, `git rm`, large-blob push - see section 8
human_decisions_needed:             20 distinct decisions (D01..D05 from W01 + W02; W03-D01..D06; W04-D1..D4) - see section 9
codex_spot_checks:                  9 audit probes - see section 11
next_recommended_action:            see section 12
```

## 1. Executive Summary

The repository at `feature/loop-engineering-pilot` (HEAD `f1fe8fa`) carries three distinct kinds of dirt:

1. **Tracked-and-healthy churn** that should ship now (policy, harness, memory, templates, requirements).
2. **Untracked research substrate** (memory, coordination, agent_runs, trials code, brainstorms, knowledge base) that should also ship now in carefully ordered batches.
3. **Local-machine noise and large historical blobs** that must be ignored, archived outside Git, or in some cases deleted after a human dry-run review.

`feature/loop-engineering-pilot` itself contains historical blobs >100 MB, so a normal push to `release-origin` will be rejected. The push strategy (W04) requires either orphan branches (for narrow reusable artifacts such as skills and protocols) or curated release branches cut from `release-origin/main` (for review-ready code+docs). History rewrite of `feature/loop-engineering-pilot` is **out of scope** for this plan and requires separate human approval.

This plan is **synthesis only**. No files are modified, no commands are run, and no `commit_now` paths are pre-staged. Every destructive action is gated by a human decision listed in section 9.

## 2. Proposed `.gitignore` Additions

The existing root `.gitignore` already covers `.runtime/`, `.secrets/`, `.dpapi`, and `private_archive/` (W01 evidence: `git diff -- .gitignore`). The following additions consolidate W01, W02, W03, and W04 proposals. All rules go into the **root** `.gitignore` unless explicitly noted.

| # | Pattern | Source | Reason | Risk if wrong |
|---|---|---|---|---|
| IG-01 | `desktop.ini` | W01, W03 | OneDrive/Google Drive auto-generated shell metadata | None -no build or runtime significance |
| IG-02 | `.obsidian/workspace-*.json` | W01, W03, W04 | Machine-local Obsidian layout, regenerated constantly | None -single-user project |
| IG-03 | `.pytest_tmp*` | W03 | pytest scratch dirs (56 occurrences found) | Low -transient test artifacts |
| IG-04 | `session_export*.json` | W03 | OpenCode session exports (4 found at repo root) | Low -regenerable from tool logs |
| IG-05 | `test_output.log` | W03, W04 | Local test-run log | Low -regenerable |
| IG-06 | `**/W*.log` (or `pilot_911_dv/agent_runs/**/W*.log`) | W02 | Swarm subagent stdout/stderr scratch logs | Low -debugging history lost; logs reference run artifacts |
| IG-07 | `pilot_911_dv/agent_runs/**/agent_heartbeat.jsonl` | W02 | Runtime telemetry, not durable | None -local coordination only |
| IG-08 | `pilot_911_dv/source_data/**` | W04 | Raw Socrata downloads (some >100 MB) | Mitigated by `metadata/source_references.json` |
| IG-09 | `pilot_911_dv/data/raw/**` | W04 | Row-level 911/CAD data, privacy-protected | High if committed -privacy violation; never commit |
| IG-10 | `pilot_911_dv/data/processed/**` | W04 | Regenerable processed panels, includes 78 MB hashed panel and 47 MB classified calls | Reproducibility preserved via `src/` and metadata |
| IG-11 | `pilot_911_dv/experiments/*/data/**` | W04 | Experiment data folders are generated outputs | None -scripts + metadata committed instead |
| IG-12 | `pilot_911_dv/experiments/*/plots/*.png` | W04 | Plots are generated artifacts | Release branches can re-add selected small plots explicitly |
| IG-13 | `trials/**/outputs/` | W02 | Generated trial data (CSV panels, JSON reports, ~14.7 MB) | Document outputs in `data_registry` index |
| IG-14 | `trials/**/trials/` | W02 | Likely duplicate/nested residue - see investigation in W02-D03 | If intentional nested structure, researchers lose reproducibility context |
| IG-15 | `pilot_911_dv/Brainstorms/**/*.png` | W02 | PDF-render PNG artifacts, rebuildable | Low -few files |
| IG-16 | `pilot_911_dv/Brainstorms/**/*.json` | W02 | PDF extraction metadata, rebuildable | Low |

**Not added to `.gitignore`** (deliberate):

- `.opencode/` 鈫?routed to `.git/info/exclude` (W03-D02, W03-R01): `.opencode/skills/` and `.opencode/plugins/` are reusable agent skills and must remain discoverable to other tools; an uncommitted `info/exclude` rule keeps the directory local-only without hiding it from collaborators.
- `trials/**` (the parent) 鈫?not ignored; only `trials/**/outputs/` and `trials/**/trials/` are ignored so the durable code/docs/configs can still be committed.

## 3. `commit_now` -Track and Ship

These are clean and durable. They should be committed in **five ordered batches** (see section 10) to keep diffs reviewable. No human gate required beyond the push-strategy gate in section 6.

### 3.1 Tracked modifications (17 files, from W01)

| Path | Reason |
|---|---|
| `.gitignore` | Adds the four ignore families above (IG-01..IG-16) |
| `AGENTS.md` | External RAG rule, tool-call logging, auto-closeout, Obsidian math delimiter rule |
| `pilot_911_dv/PROJECT_RULES.md` | RAG rule + tool-call logging sections |
| `pilot_911_dv/COORDINATION.md` | OpenCode GO router, reviewer/auditor roles, second-auditor delegation, graph-memory protocol, closeout, logging |
| `pilot_911_dv/MEMORY.md` | Infrastructure direction, milestones, graph hook, Phases 0-7 summary, RSCD v0.3, Ida dossier, Kircheis branch |
| `pilot_911_dv/memory/knowledge_graph.md` | 500+ new lines of anchors, hypotheses, experiments, decisions |
| `pilot_911_dv/memory/milestones/INDEX.md` | Index refresh |
| `pilot_911_dv/memory/shared_webai_memory.md` | 897-line refresh: direction, milestones, RSCD v0.3, Ida consensus, Kircheis, routing guardrails |
| `pilot_911_dv/requirements.txt` | Adds `PyYAML`, `graphiti-core`, `neo4j`, `sentence-transformers` |
| `pilot_911_dv/skills.md` | Second reviewer/auditor roles, project-local skill registry, expanded hierarchy |
| `pilot_911_dv/src/check_project_harness.py` | +2103 lines: SDK shape, runtime-denial, role independence, lifecycle auth, stale milestone scanner, audit depth probes, registry reachability, exemption auth, production reachability, adversarial probes, data-registry freshness |
| `pilot_911_dv/tests/test_coordination_scaffold.py` | Updated for new coordination rules |
| `pilot_911_dv/coordination/README.md` | Local skill registry + second-assistant references |
| `pilot_911_dv/coordination/templates/codex_final_audit_template.md` | Adversarial gateway probe question |
| `pilot_911_dv/coordination/templates/reviewer_package_checklist.md` | Adversarial gateway probes section + red-team fixtures |
| `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb` | Reviewer reproduce-and-explore notebook for the sf_wildfire_smoke_public_safety_aqi release package |
| `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/02_methods_and_reproduction_guide.md` | Methods and reproduction guide for the sf_wildfire_smoke_public_safety_aqi release package |

(W01 lists 15 tracked paths; `.obsidian/graph.json` and `.obsidian/workspace.json` are intentionally moved to `revert_only_with_human_approval`, see section 5. W01 also lists `p` and the 3 `desktop.ini` files separately; see sections 5 and 6. The 2 release-package rows above were identified as missing from the W01 packet and were added during reducer repair per Second Senior Auditor's required repair #1.)

### 3.2 Untracked canonical memory (from W02)

| Path | Notes |
|---|---|
| `pilot_911_dv/memory/knowledge_graph.md` | (Also tracked in 3.1 - already covered) |
| `pilot_911_dv/memory/shared_webai_memory.md` | (Also tracked in 3.1 - already covered) |
| `pilot_911_dv/memory/milestones/INDEX.md` | (Also tracked in 3.1 - already covered) |
| `pilot_911_dv/memory/milestones/*.md` (110 dated) | New milestone files |
| `pilot_911_dv/memory/anchors/beland_police_workload_anchor.md` | Single anchor doc |
| `pilot_911_dv/memory/llm_extractions/` (README + 4 .md + 2 .json) | Privacy-safe LLM syntheses per project rules |
| `pilot_911_dv/memory/README.md` | Standard doc |

### 3.3 Untracked coordination infrastructure (from W02)

| Path | Notes |
|---|---|
| `pilot_911_dv/coordination/*.md` (18 top-level) | Contracts, protocols, router, architecture docs |
| `pilot_911_dv/coordination/prompts/*.md` (94) | Reusable agent prompts |
| `pilot_911_dv/coordination/skills/` (14 dirs) | Reusable agent skills (SKILL.md + supporting files) |
| `pilot_911_dv/coordination/templates/*` (12) | Swarm/agent templates |
| `pilot_911_dv/coordination/reports/*.md` (20) | Codex/auditor synthesis reports |
| `pilot_911_dv/coordination/tool_call_logging.md` | Schema doc for tool-call ledger |

**Exclude from this batch**: `pilot_911_dv/coordination/proposals/phase0m_b_design_proposal/` - see section 5 (`investigate_before_action`, W02-R05, W02 row).

### 3.4 Untracked agent-run evidence (from W02)

**All 162 prior agent-run directories** under `pilot_911_dv/agent_runs/*/` except the current run dir.

- Each contains the standard 6-8 file compact scaffold (README, prompt, actions, files_changed, validation, open_questions, sometimes more).
- No scratch logs, no row-level 911/CAD notes, no PII.
- Batched by week (W02-D01): 3-4 commits (May wk3-4, Jun wk1, Jun wk2, Jun wk3-4). The current run dir itself is `commit_later` (section 4.1).

### 3.5 Untracked trial code and metadata (from W02)

Under `trials/heuristic_pattern_engine_v0_1/`:

- `reports/` (224 files, ~1.1 MB) -durable findings
- `src/` (11 files, ~59 KB) -reusable code
- `tests/` (45 files, ~709 KB) -test suite
- `configs/` (17 files) -model configs
- `coordination/` (19 files) -task contracts
- `metadata/` (7 files) -source references
- Root: `README.md`, `START_PROMPT.md`, `implementation_plan.md`, `task.md`

**Exclude from this batch**: `trials/heuristic_pattern_engine_v0_1/outputs/` and `trials/heuristic_pattern_engine_v0_1/trials/` - see sections 5 and 6.

### 3.6 Untracked ideation and knowledge base (from W02)

- `pilot_911_dv/Brainstorms/*.md` (40) -research ideation
- `Literature Reviews/Local_Knowledge_Base/*` (5 files) -manifests, README, script

## 4. `commit_later` -Defer, Do Not Block First Push

| Path | Source | Why defer | Trigger to commit |
|---|---|---|---|
| `pilot_911_dv/agent_runs/2026-06-24_140000_opencode_git_hygiene_swarm/` | W02 row 2 | This run is in progress; 20 stdout + 20 stderr scratch logs (W0X_*_stdout*.log, W0X_*_stderr*.log) need to be stripped (covered by IG-06) before commit. Only the 9 standard scaffold files + W01/W02/W03/W04 packets + reducer plan belong in git. | Run closeout, then commit the 9 standard + 4 worker packets + reducer plan; scratch logs remain git-ignored. |
| `pilot_911_dv/coordination/tool_call_logs/2026-06-11_notebooklm_graphiti_pilot.jsonl` | W02 row 26 | Belongs to an old pilot run; small and privacy-safe but not urgent. | Bundle with the next tool-call logging batch. |
| `trials/heuristic_pattern_engine_v0_1/scripts/` (34 files, ~543 KB) | W02 row 33 | Operational scripts, valuable but not critical for first commit. | Bundle with `trials/heuristic_pattern_engine_v0_1/outputs/` archive (after archive, keep only code). |
| `trials/sf_kircheis_style_pm25_assault_count_panel_v0_1/` (3 files) | W02 row 37 | Skeleton with only planning docs; no code or data. | Commit when the trial has substance. |
| `pilot_911_dv/Brainstorms/*.pdf` (40) | W02 row 40 | Downloaded papers; may exceed GitHub limits. | Adopt Git LFS on a clean orphan branch (W04-D3) before bulk-adding. |
| `Literature Reviews/Local_Knowledge_Base_Natural_Disaster/*.pdf` (9) | W02 row 43 | Same as above. | Adopt Git LFS, or `archive_external` per W04-D4. |

## 5. `archive_outside_git` -Move Out of the Working Tree (Local)

These are bulky generated data, raw downloads, and the legacy branch that cannot be pushed. They are not deleted; they are moved to a local archive root, indexed via the data_registry or `metadata/source_references.json`.

| Path | Source | Why archive | Archive target |
|---|---|---|---|
| `pilot_911_dv/source_data/socrata/sf_2zdj-bwza/` (large tracked JSON) | W04 row 43 | Historical blobs >100 MB on `feature/loop-engineering-pilot` | Local `private_archive/source_data/` (already git-ignored via W01 `.gitignore` change); indexed in `metadata/source_references.json` |
| `pilot_911_dv/source_data/socrata/sf_wg3w-h783/` | W04 row 43 | Same | Same |
| `pilot_911_dv/data/processed/*.csv` (`micro_record_panel_hashed_no_text_v03_fullcad.csv` ~78 MB, `sf_calls_classified.csv` ~47 MB) | W04 row 44 | Sensitive and heavy; regenerable from `src/` | Local `private_archive/data/processed/` (already git-ignored); metadata pointer in `metadata/` |
| `pilot_911_dv/data/raw/**` | W04 row 45 | Row-level 911/CAD, privacy-protected | Local `private_archive/data/raw/` (already git-ignored) |
| `trials/heuristic_pattern_engine_v0_1/outputs/` (118 files, ~14.7 MB) | W02 row 34 | Generated trial data, bulky | Local `private_archive/trials/heuristic_pattern_engine_v0_1/outputs/`; index in `data_registry` |
| `trials/outputs/multicity_metadata_raw/multicity_socrata_query_results.json` | W02 row 38 | Single generated JSON output | Local `private_archive/trials/outputs/` |
| `feature/loop-engineering-pilot` (entire branch ref) | W04 row 40, R1 | Cannot be pushed; large historical blobs | Keep local working tree only; **do not push**; do not history-rewrite without separate human approval (W04-D1, R5) |

**Investigation required before archiving** (W02-R02, R03; W02-D02, D03):

- `trials/heuristic_pattern_engine_v0_1/outputs/case_files/` may contain raw 911 notes -must be scanned for privacy content before any move.
- `trials/heuristic_pattern_engine_v0_1/trials/` is a nested duplicate of top-level `outputs/` -likely archive residue; verify before deletion (W02-D03).

## 6. `delete_after_dry_run_only` -Remove Local Noise After a Human-Confirmed Dry Run

These are unambiguously regenerable. The reducer does **not** delete anything. Every deletion must follow a `git clean -nd` (or equivalent) dry-run preview, a human eyeball, and then a single explicit `git clean -fd <path>` or `Remove-Item` invocation.

| Path | Source | Why delete | Dry-run command |
|---|---|---|---|
| `.pytest_tmp*` (56 dirs in repo root) | W03 row 12 | pytest temp dirs, no durable evidence | `git clean -nd .pytest_tmp*` |
| `.obsidian/workspace-*.json` (37 files) | W03 row 13 | Local Obsidian workspace state, machine-local | `git clean -nd .obsidian/workspace-*.json` |
| `.opencode/node_modules/` | W03 row 14 | npm-installed deps, reproducible via `npm install` | `git clean -nd .opencode/node_modules` |
| `.opencode/lib/` | W03 row 15 | Compiled library binaries, reproducible | `git clean -nd .opencode/lib` |
| `session_export.json` | W03 row 20 | OpenCode session export, regenerable | `git clean -nd session_export.json` |
| `session_export_auditor.json` | W03 row 21 | Same | `git clean -nd session_export_auditor.json` |
| `session_export_reducer.json` | W03 row 22 | Same | `git clean -nd session_export_reducer.json` |
| `session_export_reviewer.json` | W03 row 23 | Same | `git clean -nd session_export_reviewer.json` |
| `test_output.log` | W03 row 26 | Test run log, reproducible | `git clean -nd test_output.log` |

**Hard-gated (do not even dry-run)**:

- Any path under `.opencode/skills/` or `.opencode/plugins/` (W03-R01): these are reusable agent skills. Only `.opencode/node_modules/` and `.opencode/lib/` are deleted. The directory itself stays and is routed to `.git/info/exclude` (W03-D02).

## 7. Tracked Deletions Requiring Human Approval

These are paths the W01 worker flagged as deleted in the working tree but where the deletion is **non-obvious or content-bearing**. They must not be auto-reverted or auto-accepted; the human must inspect the current state and pick the option in section 9.

| Path | Source | State on disk | Question for human |
|---|---|---|---|
| `.obsidian/graph.json` | W01 row 28, D05 | Modified, working-tree change | Commit? Or revert? |
| `.obsidian/workspace.json` | W01 row 29, D05 | Modified, working-tree change | Commit? Or revert? |
| `Literature Reviews/Wildfire_smoke_increases_assaults_evidence_from_Se.pdf` | W01 row 33, D02 | Deleted from disk; `Local_Knowledge_Base/` subdirs suggest reorganization | Was this intentional? |
| `Literature Reviews/姹℃煋瀵圭姱缃奖鍝嶏細鍩轰簬棰楃矑鐗╀笌鑷哀鐨勮瘉鎹?pdf` | W01 row 34, D02 | Same | Was this intentional? |
| `pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/page_0001.png`..`page_0019.png` (19 PNGs) | W01 row 36, D03 | Directory deleted from disk | Are these still needed as a Beland deck reference? |
| `pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/render_manifest.json` | W01 row 37, D03 | Same | Same |
| `The call_notes with the prof_1.jpg` | W01 row 35, D04 | Replaced on disk by `The_call_notes_with_the_prof_1.jpg` (underscores) | Commit the rename, or restore original? |
| `p` | W01 row 27, D01 | File repurposed from `.py` validation module to Markdown actions log | Restore `.py`, or rename the file to `.md`? See also section 5 `investigate_before_action`. |
| 3 x `desktop.ini` under `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/webai_uploads/2026-05-28_unclassifiable_analysis_pack/{context,summary,tables}/desktop.ini` | W01 rows 30-32, W03-D06 | Tracked and modified by Google Drive sync version bump | Revert? Or keep? |

The W01 worker also flagged `p` as `investigate_before_action` because the original `.py` validation module content has been overwritten; the reducer promotes this to "tracked-deletion-of-form" requiring human approval. Any code that `import`s `p` will break.

## 8. `investigate_before_action` -Inspect Before Deciding

| Path | Source | Why undecided |
|---|---|---|
| `p` (repo root) | W01 row 27, D01, R01 | Was a `.py` module, now Markdown. Need to grep for `import p` / `from p` references before deciding. |
| `pratice` (repo root) | W03 row 24, D03 | Ambiguous filename (typo for "practice"?). Could be a user document. Do not delete. |
| `tr` (repo root) | W03 row 25, D04 | Ambiguous filename. Do not delete. |
| `report.pdf` (repo root) | W03 row 26, D05 | PDF at root -could be generated or downloaded. Do not delete. |
| `trials/heuristic_pattern_engine_v0_1/trials/` | W02 row 36, R02, D03 | Nested subdir duplicates top-level `outputs/`. Verify before deleting. |
| `pilot_911_dv/coordination/proposals/phase0m_b_design_proposal/` (7 files) | W02 row 25, R05 | Contains `nyc_precinct_redaction_profile.json` and collinearity outputs. Scan for precinct-level or row-level sensitive data before committing. |

## 9. Human Decisions Needed

The reducer consolidates the decision tables from all four packets. **No** decision in this list is auto-resolved by the reducer; each one is a gate that the human must clear before the corresponding action runs.

| ID | Question | Source packet | Options | Recommended default (not auto-applied) |
|---|---|---|---|---|
| W01-D01 | Is the new Markdown content of `p` intended, or should the original `.py` validation module be restored? | W01 | `keep_markdown`, `restore_python`, `rename_to_md` | `investigate_before_action` -grep for `import p` first |
| W01-D02 | Were the two `Literature Reviews/*.pdf` deletions intentional, replaced by `Local_Knowledge_Base/`? | W01 | `yes_replaced`, `no_restore` | `yes_replaced` |
| W01-D03 | Were the Beland PPT rendered pages intentional cleanup? | W01 | `yes_cleanup`, `no_restore` | `yes_cleanup` |
| W01-D04 | Commit the `call_notes` rename (spaces 鈫?underscores) or restore original? | W01 | `commit_rename`, `restore_original` | `commit_rename` |
| W01-D05 | Commit `.obsidian/graph.json` and `.obsidian/workspace.json`? | W01 | `commit_both`, `revert_both`, `commit_graph_only` | `revert_both` |
| W02-D01 | Commit all 162 agent-run dirs in one commit or batched by week? | W02 | `single_large_commit`, `batch_by_week`, `select_recent_only` | `batch_by_week` (May wk3-4, Jun wk1, Jun wk2, Jun wk3-4) |
| W02-D02 | How to handle `trials/heuristic_pattern_engine_v0_1/outputs/case_files/`? | W02 | `archive_and_index`, `commit_if_redacted`, `delete` | `archive_and_index` after privacy scan |
| W02-D03 | How to handle nested `trials/heuristic_pattern_engine_v0_1/trials/`? | W02 | `delete_after_verification`, `keep_as_is`, `move_to_archive` | `delete_after_verification` |
| W02-D04 | Git LFS for PDF literature files? | W02 | `enable_lfs`, `archive_external`, `commit_small_only` | `enable_lfs` for `Literature Reviews/` PDFs (~9); `archive_external` for `Brainstorms/` PDFs |
| W02-D05 | When to commit Brainstorms Markdown notes? | W02 | `now_with_all_artifacts`, `now_separate_commit`, `later` | `now_separate_commit` (bundled with coordination artifacts batch) |
| W03-D01 | Add `desktop.ini` to the committed `.gitignore`? | W03 | `yes`, `no` | `yes` (IG-01) |
| W03-D02 | Add `.opencode/` to `.git/info/exclude` (local) instead of `.gitignore`? | W03 | `info/exclude`, `.gitignore`, `neither` | `info/exclude` |
| W03-D03 | Inspect `pratice` -generated or user document? | W03 | `generated`, `user_document`, `unknown` | `unknown` (investigate) |
| W03-D04 | Inspect `tr` -generated or other? | W03 | `generated`, `other` | `unknown` (investigate) |
| W03-D05 | Inspect `report.pdf` -generated or downloaded? | W03 | `generated`, `downloaded`, `unknown` | `unknown` (investigate) |
| W03-D06 | Revert the 3 tracked `desktop.ini` files to remove them from tracking? | W03 | `revert`, `keep` | `revert` (with approval) |
| W04-D1 | Should `feature/loop-engineering-pilot` ever be pushed after a history rewrite, or abandoned? | W04 | (a) Abandon and rebuild clean branches; (b) Schedule history rewrite with backup; (c) Leave unpublished indefinitely | (a) Abandon and rebuild clean branches |
| W04-D2 | Which future artifacts live in orphan branches vs. release branches? | W04 | (a) Skills/protocols as orphan, curated releases from `main`; (b) Everything from `main`; (c) Everything as orphan | (a) |
| W04-D3 | Adopt Git LFS for future release assets? | W04 | (a) Yes, on clean branches only; (b) No; (c) Migrate historical | (a) Yes, on clean branches only, 40 MB threshold |
| W04-D4 | Where does the canonical local archive for raw/processed data live? | W04 | (a) Local workspace only; (b) External encrypted; (c) Separate private repo | (a) Local workspace only, with metadata documenting provenance |

## 10. Clean Push Strategy (from W04, Adopted Verbatim)

The push strategy is unchanged from W04. The reducer's job is to ratify it, not to redesign it.

### 10.1 Do **not** push `feature/loop-engineering-pilot`

The branch contains historical blobs >100 MB (under `pilot_911_dv/source_data/socrata/`, `pilot_911_dv/data/processed/`, `pilot_911_dv/data/raw/`, and various experiment CSVs/plots). A normal push to `release-origin` will be rejected. Do not run:

```powershell
git push release-origin feature/loop-engineering-pilot   # DO_NOT_RUN
```

### 10.2 Two safe patterns for publishing future work

**Pattern A -Orphan branch for a narrow reusable artifact (skills, protocols, single contracts):**

```powershell
git checkout --orphan <artifact-name>-<version>
git rm -rf .
# Copy in only the narrow artifact files
# git add <artifact-files>
# git commit -m "Add <artifact-name> <version>"
git push -u release-origin <artifact-name>-<version>
```

**Pattern B -Curated release branch cut from `release-origin/main`:**

```powershell
git fetch release-origin
git checkout -b release/<YYYY-MM-DD>_<purpose> release-origin/main
# ... add only curated files ...
# git add <curated-paths>
# git commit -m "<message>"
git push -u release-origin release/<YYYY-MM-DD>_<purpose>
```

### 10.3 Pre-push verification (always)

```powershell
$threshold = 100MB
git rev-list --objects HEAD |
  git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' |
  Where-Object { $_ -match '^blob' } |
  ForEach-Object {
    $parts = $_ -split ' ', 4
    if ([int64]$parts[2] -gt $threshold) {
      [PSCustomObject]@{ Size = [int64]$parts[2]; Path = $parts[3] }
    }
  } |
  Sort-Object Size -Descending
```

### 10.4 Optional pre-push hook (creates `.git/hooks/pre-push`; safe to install)

See W04 section "Install a simple pre-push hook to block pushes containing large blobs". Install only after W04-D3 (LFS) and W04-D1 (branch strategy) are decided, because the hook is `100 MB` strict.

### 10.5 History rewrite -out of scope

`git filter-repo`, `git filter-branch`, `git lfs migrate import`, and any `--force` / `--force-with-lease` push are **DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL** and are not part of this plan.

## 11. Codex Spot-Check List

The following adversarial probes are derived from W01-W04 risk notes and the project's `auditor-high-risk-hooks` skill. Codex (final auditor) must run each spot-check before signing off on any commit or push in this plan.

| # | Probe | Evidence expected | Pass criterion |
|---|---|---|---|
| SC-01 | Confirm `.gitignore` additions (IG-01..IG-16) actually cover the patterns listed | `git check-ignore -v` on representative paths (e.g. `desktop.ini`, `.pytest_tmp_activity_log`, `session_export.json`, `pilot_911_dv/source_data/socrata/sf_2zdj-bwza/*.json`) | Each pattern produces a `.gitignore` match; no false-positive coverage of a real project file |
| SC-02 | Confirm no row-level 911/CAD notes are committed in any batch | `git grep -nE 'call_type_(original|final)_notes\|agency_code\|precinct'` against staged content (W01-R03, W02-R03) | Zero matches in tracked content; matches only in `pilot_911_dv/memory/llm_extractions/` and similar privacy-safe anchors |
| SC-03 | Confirm `nyc_precinct_redaction_profile.json` is **not** staged | `git status --porcelain` for `pilot_911_dv/coordination/proposals/phase0m_b_design_proposal/` | Path remains untracked until W02-R05 scan clears it |
| SC-04 | Confirm `trials/heuristic_pattern_engine_v0_1/trials/` and `outputs/` are **not** staged | `git ls-files --others --exclude-standard` after IG-13/IG-14 are applied | Both globs are git-ignored and produce no entries |
| SC-05 | Confirm `feature/loop-engineering-pilot` is not pushed | `git remote -v` + `git ls-remote release-origin` | No new ref under `refs/heads/feature/loop-engineering-pilot` |
| SC-06 | Confirm `.obsidian/workspace.json` is reverted (W01-D05 default) before any batch that includes memory files | `git diff -- .obsidian/workspace.json` after `git checkout -- .obsidian/workspace.json` | Diff is empty; only `.obsidian/graph.json` change (if any) is staged per D05 |
| SC-07 | Confirm 56 `.pytest_tmp*` dirs and 37 `.obsidian/workspace-*.json` files are **not** committed and are gated behind dry-run deletion | `git ls-files --others --exclude-standard` after IG-03/IG-04 applied | Zero entries |
| SC-08 | Confirm `requirements.txt` dependencies resolve | `pip install -r pilot_911_dv/requirements.txt` in a fresh venv + `python -c "import yaml, graphiti_core, neo4j, sentence_transformers"` | All four imports succeed; no version conflicts |
| SC-09 | Confirm `check_project_harness.py` still passes after every batch | `python pilot_911_dv/src/check_project_harness.py` | Exit code 0 |

## 12. Recommended Commit + Push Ordering (5 batches)

This sequence minimizes cross-batch contamination and keeps each diff reviewable. The reducer does **not** execute any of these; they are the human's runbook.

**Batch 1 - Policy & harness (tracked-modified only, no untracked additions):**

- All 17 paths from section 3.1. The 2 release-package files in section 3.1 were added during reducer repair per Second Senior Auditor. The `.obsidian/*` tracked modifications are not in section 3.1 and remain under `revert_only_with_human_approval`.
- After commit: run SC-09.

**Batch 2 - Canonical memory + coordination (untracked-but-durable Markdown):**

- All of section 3.2 + 3.3 (memory + coordination).
- Excludes `pilot_911_dv/coordination/proposals/phase0m_b_design_proposal/` (W02-R05).
- After commit: run SC-02 and SC-03.

**Batch 3 -Agent-run evidence (batched by week per W02-D01):**

- 3- sub-commits, oldest week first.
- After the final sub-commit: run SC-02.

**Batch 4 -Trial code and metadata (no outputs, no scripts):**

- All of section 3.5 except `scripts/` (deferred).
- Excludes `outputs/` and nested `trials/` (W02-R02, R03, D02, D03).
- After commit: run SC-04 and SC-02.

**Batch 5 -Ideation and knowledge base:**

- Section 3.6.
- Excludes `Brainstorms/*.pdf` and `Literature Reviews/Local_Knowledge_Base_Natural_Disaster/*.pdf` (deferred until W02-D04 / W04-D3).

**Push strategy** (from W04): for **each** of the five batches, choose Pattern A (orphan) or Pattern B (release from `release-origin/main`) per W04-D2. Run SC-01, SC-05, and the pre-push verification (section 10.3) before every push.

**Defer until decisions clear:** this run dir (section 4.1), Brainstorms PDFs, LKB_Natural_Disaster PDFs, `scripts/`, `sf_kircheis` skeleton, `tool_call_logs/2026-06-11_notebooklm_graphiti_pilot.jsonl`.

## 13. Risks Carried Forward

- **R-W01-R01 (carried):** `p` repurposing -must resolve before any batch that touches the repo root tree.
- **R-W01-R02 (carried):** `desktop.ini` re-tracking risk -IG-01 prevents future tracking, but already-tracked 3 files still need W03-D06.
- **R-W01-R03 (carried):** `call_notes` rename -D04 must be decided before commit.
- **R-W01-R04 (carried):** Literature Reviews reorganization -D02 must be decided before commit.
- **R-W01-R05 (carried):** Beland PPT deletion -D03 must be decided before commit.
- **R-W01-R06 (carried):** `.obsidian/*` commits -D05 must be decided before any memory batch.
- **R-W02-R01 (carried):** `trials/**/outputs/` bloat -IG-13 must be applied before first trials commit.
- **R-W02-R02 (carried):** nested `trials/heuristic_pattern_engine_v0_1/trials/` -D03 must clear.
- **R-W02-R03 (carried):** `case_files/` privacy -D02 + SC-02 must clear.
- **R-W02-R04 (carried):** PDF size limits -D04 must clear before PDF commits.
- **R-W02-R05 (carried):** `phase0m_b` precinct data -SC-03 must clear.
- **R-W02-R06 (carried):** 162 agent_run dirs -batched-by-week per D01.
- **R-W03-R01 (carried):** `.opencode/skills/` deletion -`.opencode/node_modules/` and `.opencode/lib/` are the only deletions; the rest of `.opencode/` is `info/exclude` per W03-D02.
- **R-W03-R02 (carried):** `desktop.ini` revert -W03-D06.
- **R-W03-R03 (carried):** `pratice`, `tr`, `report.pdf` -investigate (section 8).
- **R-W04-R1 (carried):** `feature/loop-engineering-pilot` push -section 10.1.
- **R-W04-R2 (carried):** clean branch inherits large blobs -section 10.2 requires explicit `--orphan` or explicit `release-origin/main` base.
- **R-W04-R3 (carried):** raw/processed data re-commit -IG-08..IG-12 plus pre-push verify.
- **R-W04-R4 (carried):** LFS after the fact -LFS only on clean branches (W04-D3).
- **R-W04-R5 (carried):** history rewrite -out of scope, requires separate human approval.

## 14. Reducer Guarantees

- This document was synthesized by reading only the four worker packets in the run directory plus the attached reducer prompt. No broad `git status`, `git log`, or `git ls-files` scan was re-run.
- No files were edited, deleted, moved, cleaned, reset, staged, committed, or pushed during the synthesis.
- No branch pointers were moved.
- All counts and paths in this plan are traced back to specific rows in W01-W04; see the section-by-section cross-references.
- Terminal status: **ready_for_review** - the human must now (a) answer the 20 decisions in section 9, then (b) execute the 5 batches in section 12 using the push strategy in section 10, with Codex running the spot-checks in section 11 before each push.

```text
next_recommended_action:
  Human: review section 9 decisions (W01-D01..D05, W02-D01..D05, W03-D01..D06, W04-D1..D4).
        Apply IG-01..IG-16 to root .gitignore.
        Apply W03-D02 (.opencode/ -> .git/info/exclude).
        Run SC-01..SC-09 between batches.
        Use Pattern A (orphan) or Pattern B (release from release-origin/main) per W04-D2 for every push.
        Do NOT push feature/loop-engineering-pilot.
        Do NOT run history-rewrite or force-push commands.
```
