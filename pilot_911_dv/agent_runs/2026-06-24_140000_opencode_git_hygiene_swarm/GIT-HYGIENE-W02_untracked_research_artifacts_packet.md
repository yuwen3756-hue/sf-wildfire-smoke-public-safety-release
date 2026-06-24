# GIT-HYGIENE-W02 Git Hygiene Packet: Untracked Research Artifacts

terminal_status: ready_for_reducer
model_used: opencode-go/deepseek-v4-flash
scope: pilot_911_dv/agent_runs/, pilot_911_dv/memory/, pilot_911_dv/coordination/, trials/heuristic_pattern_engine_v0_1/, pilot_911_dv/Brainstorms/, Literature Reviews/
commands_run: git status --porcelain=v1; Get-ChildItem <scoped-paths> -Recurse -File; Get-ChildItem <scoped-paths> -Directory; Measure-Object

## Bucket Table

| path_or_pattern | current_git_status | recommended_bucket | confidence | reason | evidence_command |
|---|---|---|---|---|---|---|
| `pilot_911_dv/agent_runs/*/` (162 dirs, 6-8 files each) | untracked | `commit_now` | high | Compact standard scaffold (README, prompt, actions, files_changed, validation, open_questions). Durable evidence of every agent session. No scratch logs except current run. | `Get-ChildItem pilot_911_dv/agent_runs -Directory \| % { (Get-ChildItem $_.FullName -File).Count }` |
| `pilot_911_dv/agent_runs/2026-06-24_140000_opencode_git_hygiene_swarm/` (49 files) | untracked | `commit_later` | high | This run is in progress; W01 packet exists. 20 stdout + 20 stderr scratch logs should be stripped before commit (add `**/W*.log` ignore rule). Only the 9 standard + W01 packet + W02 packet files belong in git. | `Get-ChildItem "pilot_911_dv/agent_runs/2026-06-24_140000_opencode_git_hygiene_swarm" -File` |
| `pilot_911_dv/memory/knowledge_graph.md` | untracked | `commit_now` | high | Canonical research knowledge graph, privacy-safe, compact Markdown. | `git status --porcelain=v1 \| Select-String "memory/knowledge_graph"` |
| `pilot_911_dv/memory/shared_webai_memory.md` | untracked | `commit_now` | high | Shared WebAI context for external tools, privacy-safe. | `git status --porcelain=v1 \| Select-String "shared_webai"` |
| `pilot_911_dv/memory/milestones/` (INDEX.md + ~110 dated .md) | untracked | `commit_now` | high | Canonical milestone record, human-readable, compact. Key for research traceability. | `Get-ChildItem pilot_911_dv/memory/milestones -File \| Measure-Object` |
| `pilot_911_dv/memory/anchors/beland_police_workload_anchor.md` | untracked | `commit_now` | high | Single anchor document, compact. | `git status --porcelain=v1 \| Select-String "anchors/"` |
| `pilot_911_dv/memory/llm_extractions/` (4 .md + 2 .json + README) | untracked | `commit_now` | high | Privacy-safe LLM-generated syntheses. Per project rules: "Store generated syntheses under memory/llm_extractions/". | `Get-ChildItem pilot_911_dv/memory/llm_extractions -File` |
| `pilot_911_dv/memory/README.md` | untracked | `commit_now` | high | Standard doc file. | `git status --porcelain=v1 \| Select-String "memory/README"` |
| `pilot_911_dv/coordination/` top-level .md files (18 files) | untracked | `commit_now` | high | Contracts, protocols, router, architecture docs. Durable coordination infrastructure. | `Get-ChildItem pilot_911_dv/coordination -File -Depth 0` |
| `pilot_911_dv/coordination/prompts/` (94 prompt .md files) | untracked | `commit_now` | high | Reusable agent prompts. Core coordination asset. Compact text. | `Get-ChildItem pilot_911_dv/coordination/prompts -File \| Measure-Object` |
| `pilot_911_dv/coordination/skills/` (14 skill dirs) | untracked | `commit_now` | high | Reusable agent skills (SKILL.md + supporting files). Project infrastructure. | `Get-ChildItem pilot_911_dv/coordination/skills -Directory` |
| `pilot_911_dv/coordination/templates/` (12 template files) | untracked | `commit_now` | high | Reusable swarm/agent templates. Core infrastructure. | `Get-ChildItem pilot_911_dv/coordination/templates -File` |
| `pilot_911_dv/coordination/reports/` (20 synthesis/audit .md) | untracked | `commit_now` | high | Codex/auditor synthesis reports. Durable research evidence. | `Get-ChildItem pilot_911_dv/coordination/reports -File` |
| `pilot_911_dv/coordination/proposals/phase0m_b_design_proposal/` (7 files) | untracked | `investigate_before_action` | medium | Contains `nyc_precinct_redaction_profile.json` and collinearity test outputs. Verify no row-level sensitive data before committing. | `Get-ChildItem pilot_911_dv/coordination/proposals -Recurse -File` |
| `pilot_911_dv/coordination/tool_call_logging.md` | untracked | `commit_now` | high | Schema doc for tool-call ledger. | `git status --porcelain=v1 \| Select-String "tool_call_logging"` |
| `pilot_911_dv/coordination/tool_call_logs/2026-06-11_notebooklm_graphiti_pilot.jsonl` | untracked | `commit_later` | medium | Single JSONL tool-call log. Small and privacy-safe, but belongs to an old pilot run. Not urgent. | `Get-ChildItem pilot_911_dv/coordination/tool_call_logs -File` |
| `trials/heuristic_pattern_engine_v0_1/reports/` (224 files, ~1.1 MB) | untracked | `commit_now` | high | Durable findings: audits, syntheses, design specs, validation reports. Core empirical output. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/reports -Recurse -File \| Measure-Object` |
| `trials/heuristic_pattern_engine_v0_1/src/` (11 files, ~59 KB) | untracked | `commit_now` | high | Reusable code. Small footprint. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/src -Recurse -File \| Measure-Object` |
| `trials/heuristic_pattern_engine_v0_1/tests/` (45 files, ~709 KB) | untracked | `commit_now` | high | Test suite for the trial code. Verifiable artifacts. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/tests -Recurse -File \| Measure-Object` |
| `trials/heuristic_pattern_engine_v0_1/configs/` (17 files) | untracked | `commit_now` | high | Model configs and parameters. Durable. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/configs -Recurse -File \| Measure-Object` |
| `trials/heuristic_pattern_engine_v0_1/coordination/` (19 files) | untracked | `commit_now` | high | Task contracts for the trial phases. Durable. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/coordination -Recurse -File \| Measure-Object` |
| `trials/heuristic_pattern_engine_v0_1/metadata/` (7 files) | untracked | `commit_now` | high | Source references and metadata. Compact. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/metadata -Recurse -File \| Measure-Object` |
| `trials/heuristic_pattern_engine_v0_1/scripts/` (34 files, ~543 KB) | untracked | `commit_later` | medium | Operational scripts. Valuable but not critical for first commit. Could be committed alongside reports. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/scripts -Recurse -File \| Measure-Object` |
| `trials/heuristic_pattern_engine_v0_1/outputs/` (118 files, ~14.7 MB) | untracked | `archive_outside_git` | high | Generated data (CSV panels, JSON validation reports, anomaly CSV, case files). Bulky generated artifacts, not source code. Archive to external store; index in data_registry or metadata. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/outputs -Recurse -File \| Measure-Object` |
| `trials/heuristic_pattern_engine_v0_1/trials/` (9 files in nested dir) | untracked | `investigate_before_action` | high | Nested trial subdir with duplicated panel CSV outputs (NYC, NOLA). Duplicate of top-level outputs/. Could be archive residue. | `Get-ChildItem trials/heuristic_pattern_engine_v0_1/trials -Recurse -File` |
| `trials/heuristic_pattern_engine_v0_1/` root files (README.md, START_PROMPT.md, implementation_plan.md, task.md) | untracked | `commit_now` | high | Standard trial metadata. | `git status --porcelain=v1 \| Select-String "trials/heuristic_pattern_engine"` |
| `trials/sf_kircheis_style_pm25_assault_count_panel_v0_1/` (3 files: README.md, implementation_plan.md, task.md) | untracked | `commit_later` | low | Sparse trial skeleton with only planning docs. No code or data. Commit when the trial has substance. | `Get-ChildItem trials/sf_kircheis_style_pm25_assault_count_panel_v0_1 -File` |
| `trials/outputs/multicity_metadata_raw/multicity_socrata_query_results.json` | untracked | `archive_outside_git` | high | Single generated JSON output. Not source code. | `Get-ChildItem trials/outputs -Recurse -File` |
| `pilot_911_dv/Brainstorms/` Markdown notes (~40 .md files) | untracked | `commit_now` | high | Research ideation, design discussions, AI/LLM brainstorming sessions. Compact text. Valuable for research traceability. | `Get-ChildItem pilot_911_dv/Brainstorms -Recurse -File -Filter *.md \| Measure-Object` |
| `pilot_911_dv/Brainstorms/` PDF files (~10 PDFs) | untracked | `commit_later` | medium | Downloaded papers and presentation PDFs. Valuable reference but may exceed GitHub size limits. | `Get-ChildItem pilot_911_dv/Brainstorms -Recurse -File -Filter *.pdf` |
| `pilot_911_dv/Brainstorms/` PNG rendered pages + JSON extraction artifacts | untracked | `ignore` | high | Generated from PDF extraction pipeline. Rebuildable from PDFs. No research value in git. | `Get-ChildItem pilot_911_dv/Brainstorms -Recurse -File -Filter *.png,*.json` |
| `Literature Reviews/Local_Knowledge_Base/` (5 files: manifests, README, script) | untracked | `commit_now` | high | Organization manifests and gap reports. Small, durable. | `Get-ChildItem "Literature Reviews/Local_Knowledge_Base" -File` |
| `Literature Reviews/Local_Knowledge_Base_Natural_Disaster/` PDFs (9 PDFs) | untracked | `commit_later` | medium | Downloaded literature PDFs. Valuable but may exceed GitHub limits. Consider LFS or external archive. | `Get-ChildItem "Literature Reviews/Local_Knowledge_Base_Natural_Disaster" -File` |

## Risk Notes

| risk_id | risk | affected_paths | recommended_guardrail |
|---|---|---|---|
| R01 | Bulky generated trial outputs (~14.7 MB) inflate repo | `trials/heuristic_pattern_engine_v0_1/outputs/`, `trials/heuristic_pattern_engine_v0_1/trials/` | Add `.gitignore` rule: `trials/**/outputs/` and `trials/**/trials/`. Archive to external durable store. |
| R02 | Nested trial subdir duplicates panel CSV data | `trials/heuristic_pattern_engine_v0_1/trials/` | Investigate whether this is intentional or archive residue. Likely should be deleted after verification. |
| R03 | Contains row-level or sensitive call data in outputs | `trials/heuristic_pattern_engine_v0_1/outputs/case_files/` | Verify `case_files/` content before any commit. These are Markdown files that may contain raw 911 notes. |
| R04 | Large binary/PDF files may exceed GitHub 100 MB limit | `pilot_911_dv/Brainstorms/` PDFs, `Literature Reviews/` PDFs | Use `git lfs` for PDFs or archive externally. Do not bulk-commit PDFs without LFS. |
| R05 | Coordination proposals may contain precinct-level privacy data | `pilot_911_dv/coordination/proposals/phase0m_b_design_proposal/` | Scan `nyc_precinct_redaction_profile.json` before committing. |
| R06 | 162 agent_run dirs create directory noise in git index | `pilot_911_dv/agent_runs/*/` | All are compact (6-8 files) so the bloat concern is minimal. The reducer may decide to commit in batches or use a subtree. |

## Proposed Ignore Rules

| pattern | scope | reason | risk_if_wrong |
|---|---|---|---|
| `trials/**/outputs/` | repo-wide | Generated data files (CSV, JSON panels) are bulky and rebuildable from source. | Researchers lose quick access to generated trial outputs in the working tree. Mitigate by documenting outputs in metadata or data_registry index. |
| `trials/**/trials/` | repo-wide | Likely duplicate/nested residue from old trial runs. | If intentional nested structure, researchers lose reproducibility context. Investigate before applying. |
| `pilot_911_dv/Brainstorms/**/*.png` | repo-wide | Generated PDF-render PNG artifacts. Rebuildable from source PDFs. | Loss of visual references for brainstorming sessions. PNGs are few (~40) and small individually. Acceptable trade-off. |
| `pilot_911_dv/Brainstorms/**/*.json` | repo-wide | PDF extraction metadata (blocks, manifest). Rebuildable. | Loss of extraction metadata. Acceptable. |
| `pilot_911_dv/agent_runs/**/W*.log` | repo-wide | Scratch stdout/stderr logs from swarm subagents. Not durable evidence. | Debugging history lost, but logs reference run artifacts in the same dir. Acceptable. |
| `pilot_911_dv/agent_runs/**/agent_heartbeat.jsonl` | repo-wide | Runtime telemetry, not durable artifact. | Loss of swarm health telemetry. Heartbeat logging is local, not shared. Acceptable. |

## Human Decisions Needed

| decision_id | question | options | recommended_default |
|---|---|---|---|
| D01 | Commit all 162 agent_run dirs at once or in batches? | `single_large_commit` / `batch_by_week` / `select_recent_only` | `batch_by_week` — split into 3-4 commits (May wk3-4, Jun wk1, Jun wk2, Jun wk3-4) to keep diffs reviewable. |
| D02 | How to handle `trials/heuristic_pattern_engine_v0_1/outputs/case_files/`? | `archive_and_index` / `commit_if_redacted` / `delete` | `archive_and_index` — archive outputs externally; store index in data_registry. |
| D03 | How to handle the nested `trials/heuristic_pattern_engine_v0_1/trials/` dir? | `delete_after_verification` / `keep_as_is` / `move_to_archive` | `delete_after_verification` — if it duplicates top-level outputs, remove to prevent confusion. |
| D04 | Git LFS for PDF literature files? | `enable_lfs` / `archive_external` / `commit_small_only` | `enable_lfs` for Literature Reviews PDFs (small set, ~9 files). For Brainstorms PDFs, `archive_external`. |
| D05 | When to commit Brainstorms Markdown notes? | `now_with_all_artifacts` / `now_separate_commit` / `later` | `now_separate_commit` — compact, valuable, low risk. Commit alongside coordination artifacts. |
