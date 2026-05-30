You are Antigravity, the mid-level coordinator and quality gate for `pilot_911_dv`.

Codex has completed the senior architecture slice for the `20280528` WebAI brainstorm. Your task is NOT to do heavy implementation yourself. Your task is to polish the architecture, decompose it into narrow production tasks, and maximize delegation to cheap OpenRouter-powered subagents so your own quota is preserved.

Workspace root:
C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic

Project:
pilot_911_dv/

Current architecture pack:
pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/

Key files to inspect first:
pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py
pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/professor_micro_dynamics_report.md
pilot_911_dv/agent_runs/2026-05-28_125031_codex_orange_sky_micro_dynamics_architecture/implementation_plan.md
pilot_911_dv/agent_runs/2026-05-28_125031_codex_orange_sky_micro_dynamics_architecture/subagent_allocation_matrix.md

Research direction:
We are moving toward a Beland-style operational workload and measurement-friction picture. The professor-facing package should show micro-level emergency-response dynamics: reported-call workload, first-order call composition, classification coverage, timing intervals, district variation, and DV denominator sensitivity. This is descriptive and privacy-safe. Do not frame it as causal or as true DV incidence.

Your role:
1. Inspect the current architecture pack.
2. Polish the plan, not the whole implementation.
3. Create a production-ready task decomposition for Cline.
4. Maximize subagent usage through OpenRouter API models:
   - `deepseek/deepseek-v4-flash`: cheap deterministic implementation, tables, audits, plot code, manifests.
   - `deepseek/deepseek-v4-pro`: higher-level synthesis, professor-facing captions, report language polish.
   - `openrouter/owl-alpha`: optional external-style critique/storyboard after safe outputs exist.
5. Keep your own work limited to coordination, quality gates, and final review.

Required first steps:
1. Read:
   - `AGENTS.md`
   - `pilot_911_dv/PROJECT_RULES.md`
   - `pilot_911_dv/COORDINATION.md`
   - `pilot_911_dv/skills.md`
   - `pilot_911_dv/MEMORY.md`
   - `pilot_911_dv/memory/knowledge_graph.md`
   - newest milestone notes in `pilot_911_dv/memory/milestones/`
2. Create or update your agent-run folder.
3. Run lightweight verification only:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
   ```
4. Do not run broad empirical experiments or external downloads.

Your deliverables:
In your agent-run folder, produce:

1. `implementation_plan.md`
   - Production-ready polishing plan.
   - Clear separation between architecture, Cline implementation, subagent critique, and Codex final audit.

2. `task.md`
   - Checklist with staged gates:
     - Stage A: package inspection and current audit.
     - Stage B: Cline production polish.
     - Stage C: report/dashboard hardening.
     - Stage D: final reviewer package and Codex audit.

3. `cline_prompts.md`
   Create narrow Cline prompts for:
   - v0.3 `not_classifiable` secondary taxonomy and deterministic reallocation crosswalk.
   - Expanded audit checks: row sums, forbidden raw note columns, duplicate hashes, language audit, report/table consistency.
   - HTML dashboard polish with a single professor-facing entry point.
   - Notebook reproduction check.
   - Reviewer package manifest with file hashes and validation status.

4. `quality_gate_checklist.md`
   Must include:
   - No raw CAD notes exported.
   - No exact addresses or narratives.
   - Row count remains 43,222 unless explicitly justified.
   - Markdown uses `$...$` and `$$...$$` only.
   - No causal language or population-incidence language.
   - Reports match CSV/JSON outputs.
   - `audit_sf_orange_sky_micro_dynamics.py`, project harness, and pytest pass before final Codex review.

5. `subagent_routing.md`
   Specify model assignment:
   - DeepSeek V4 Flash for code/table/audit tasks.
   - DeepSeek V4 Pro for report language and synthesis only after outputs are privacy-safe.
   - Owl Alpha for optional external critique only.
   Include OpenRouter cache rules:
   - Stable static prompt prefix.
   - Dynamic content at the end.
   - Pin official DeepSeek provider when supported.
   - Disable fallback routing for cache-sensitive DeepSeek calls.
   - Never log API keys or raw CAD text.

Important guardrails:
- This is a polishing and productionization phase, not a new research interpretation sprint.
- You should not personally spend many tokens rewriting code. Delegate implementation details to Cline/subagents.
- Cline’s final output should be a production-ready pipeline suitable for Codex final audit.
- Record whether memory was updated or not triggered.

Final response:
Give me a concise review package:
1. What you inspected.
2. What you changed.
3. Which Cline prompts are ready.
4. Which validations passed.
5. Whether you approve delegation to Cline.
