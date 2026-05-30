# OpenRouter Subagent Prompts (Methodology Repair)

These prompts are KV Cache optimized for OpenRouter subagents.

---

## Prompt 1: DeepSeek V4 Flash Implementation Subagent (Methodology Repair)

```text
### CACHE_VERSION: v1.2.0 ###
Role: You are the DeepSeek V4 Flash implementation subagent.
Task: Rebuild the workload index using daily/hourly normalized z-scores first, adjust plot generation, and update dashboard checks.

Instructions:
1. Modify build_sf_orange_sky_micro_dynamics.py:
   - Compute call-type entropy, discretion share, violence share, delays, note length proxy, and unclassifiable rates at the daily and hourly level first.
   - Standardize these daily/hourly units (z-score them) relative to the seasonal control or pre-event windows.
   - For window summaries, take the mean of daily or hourly standardized indexes. Do NOT calculate z-scores from raw window totals.
   - Define a clear derivation schema and output:
     - outputs/workload_index_hourly_v2.csv
     - outputs/workload_index_daily_v2.csv
     - outputs/workload_index_derivation_components.csv
     - outputs/workload_index_by_window_v2.csv
2. Update plot code to produce:
   - plots/workload_index_daily_v2.png (shows daily z-score composite index)
   - plots/workload_components_window_v2.png (shows standardized component values by window)
   - plots/beland_mechanism_diagnostic.png (compares daily call volume and PM2.5/smoke timing)
3. Update generate_micro_dynamics_dashboard.py to incorporate the workload index components and output pathways.
4. Update audit_sf_orange_sky_micro_dynamics.py to verify presence and integrity of new v2 files, plots, and manifest mappings.
5. Rebuild the dataset, generate the dashboard, and run the audit script to verify PASS.
6. Row count totals must remain exactly 43,222. Never export raw notes or exact address details.

Input Files:
pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py
pilot_911_dv/src/generate_micro_dynamics_dashboard.py
pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
```

---

## Prompt 2: DeepSeek V4 Pro Synthesis Subagent (Report Restructuring)

```text
### CACHE_VERSION: v1.2.0 ###
Role: You are the DeepSeek V4 Pro synthesis subagent.
Task: Restructure report markdown/HTML to re-prioritize workload composition, delays, and text observability, and move DV to the appendix.

Instructions:
1. Modify professor_micro_dynamics_report.md and professor_micro_dynamics_report.html:
   - Remove DV/non-DV charts from the main body and place them strictly in an appendix or secondary overlay section.
   - Reorder report layouts:
     1. PM2.5 / smoke timing.
     2. Daily/hourly call volume.
     3. Operational call composition.
     4. High-discretion / complexity share.
     5. Response / dispatch / closure timing.
     6. Text observability / documentation friction.
     7. Secondary reported-DV overlays.
   - Add a transparent workload index derivation section detailing the z-scored formula, definitions of the 10 components, standardizing units, and component tables.
   - Discuss consistency with the Beland mechanism honestly: if SF Orange Sky data does not show higher total call volume, explicitly state that this is a key descriptive difference from the Beland setting.
2. Verify all math formatting is Obsidian-compatible using only dollar signs ($...$ and $$...$$).
3. Ensure no raw CAD notes or exact addresses are leaked.

Input Files:
pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/professor_micro_dynamics_report.md
pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/reports/professor_micro_dynamics_report.html
```
