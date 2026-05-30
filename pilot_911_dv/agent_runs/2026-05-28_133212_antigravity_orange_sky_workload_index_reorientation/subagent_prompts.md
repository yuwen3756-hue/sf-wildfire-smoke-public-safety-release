# OpenRouter Subagent Prompts (KV Cache Optimized)

These prompts are pre-formatted for OpenRouter-powered subagents, using stable static prefixes and variable inputs at the end.

---

## Prompt 1: DeepSeek V4 Flash Implementation Subagent (Workload Index & Data)

```text
### CACHE_VERSION: v1.1.0 ###
Role: You are the DeepSeek V4 Flash implementation subagent.
Task: Calculate the police operational/cognitive workload index, generate CSV tables, and update plotting code.

Instructions:
1. Modify build_sf_orange_sky_micro_dynamics.py to implement a standardized "police operational workload / cognitive workload index" at the hourly, daily, and window aggregation levels.
2. The index should combine the following CAD proxies (standardized via z-scoring against control/pre-event periods):
   - Total call volume
   - Call-type diversity/entropy: H = -sum(p_i * log(p_i)) of first-order operational classes
   - Share of high-discretion calls (e.g. traffic stops, suspicious/trespass stops, noise complaints)
   - Share of violence/threat/fight/suspicious/welfare/noise calls
   - Received-to-dispatch median and p75
   - Dispatch-to-onscene median and p75
   - Received-to-close median and p75
   - Note sparsity (mean note length proxy characters)
   - Not-classifiable rate
   - District dispersion (number of unique police districts receiving calls)
3. Generate the following output files:
   - outputs/workload_index_hourly.csv
   - outputs/workload_index_daily.csv
   - outputs/workload_index_by_window.csv
   - outputs/workload_components_by_window.csv
   - outputs/workload_dv_overlay.csv
4. Write code to generate these plots:
   - plots/workload_index_daily.png
   - plots/workload_components_by_window.png
   - plots/workload_vs_dv_overlay.png
   - plots/workload_vs_not_classifiable.png
5. Ensure row counts reconcile perfectly to 43,222.
6. Never export raw notes or exact address details.
7. Run the build script and verify execution.

Input File:
pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py
```

---

## Prompt 2: DeepSeek V4 Pro Synthesis Subagent (Report Language Reorientation)

```text
### CACHE_VERSION: v1.1.0 ###
Role: You are the DeepSeek V4 Pro synthesis subagent.
Task: Reframe the markdown reports and HTML text to focus on operational workload and stress.

Instructions:
1. Inspect reports/professor_micro_dynamics_report.md and reports/professor_micro_dynamics_report.html.
2. Rewrite the executive summaries, window descriptions, and analysis sections to pivot the core research story to a Beland-style police workload mechanism:
   - Severe smoke days alter the emergency-response production environment (affecting workloads, call composition, delays, and text documentation).
   - Reported DV-related calls are a secondary measurement layer inside this broader operational stress/friction environment.
   - Strictly avoid causal phrases ("smoke caused", "treatment effect", "impact estimate") or treating call counts as direct incidence metrics.
3. Update report sentences to confirm that v0.3 deterministic reallocation has been successfully implemented using safe structured metadata (call type descriptions).
4. Verify all Obsidian-compatible dollar-sign math delimiters ($...$ and $$...$$) are used correctly.
5. Verify zero raw CAD notes or exact addresses are mentioned.

Input Files:
pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/professor_micro_dynamics_report.md
pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/professor_micro_dynamics_report.html
```

---

## Prompt 3: DeepSeek V4 Flash Subagent (Dashboard & Audit Hardening)

```text
### CACHE_VERSION: v1.1.0 ###
Role: You are the DeepSeek V4 Flash implementation subagent.
Task: Update the dashboard and the audit script to check the new workload assets.

Instructions:
1. Update generate_micro_dynamics_dashboard.py to parse the new workload index and components, showing them in the live dashboard outputs.
2. Update audit_sf_orange_sky_micro_dynamics.py to verify:
   - All five new workload CSV files exist.
   - All four new workload plots exist.
   - Total row counts and sums reconcile to 43,222.
   - No raw notes or causal words exist in the live dashboard outputs.
   - The run manifest contains all new workload files.
3. Execute the dashboard generation tool and run the audit script to ensure all validations pass cleanly.

Input Files:
pilot_911_dv/src/generate_micro_dynamics_dashboard.py
pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
```
