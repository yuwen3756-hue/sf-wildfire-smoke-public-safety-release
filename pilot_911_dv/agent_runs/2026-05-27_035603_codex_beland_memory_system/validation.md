# Validation

- Run: `2026-05-27_035603_codex_beland_memory_system`
- Status: Completed

## Commands

```powershell
C:\Users\zhuyw\anaconda3\python.exe C:\Users\zhuyw\.codex\skills\read-pdf\scripts\pdf_inspect.py "已严肃品鉴！！\beland ppt_260521_164810.pdf"
C:\Users\zhuyw\anaconda3\python.exe C:\Users\zhuyw\.codex\skills\read-pdf\scripts\pdf_render_pages.py "已严肃品鉴！！\beland ppt_260521_164810.pdf" --out "pilot_911_dv\agent_runs\pdf_render_beland_260521" --pages 1-19 --dpi 140
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\extract_memory_with_openrouter.py --input pilot_911_dv\memory\anchors\beland_police_workload_anchor.md pilot_911_dv\memory\knowledge_graph.md pilot_911_dv\memory\milestones\2026-05-27_nlp_orange_sky_measurement_milestone.md --output-json pilot_911_dv\memory\llm_extractions\2026-05-27_beland_workload_openrouter_deepseek_v4_pro.json --output-md pilot_911_dv\memory\llm_extractions\2026-05-27_beland_workload_openrouter_deepseek_v4_pro.md --max-tokens 2500
C:\Users\zhuyw\anaconda3\python.exe C:\Users\zhuyw\.codex\skills\project-memory-graph\scripts\extract_memory_with_openrouter.py --input pilot_911_dv\memory\knowledge_graph.md pilot_911_dv\memory\anchors\beland_police_workload_anchor.md pilot_911_dv\memory\milestones\2026-05-27_nlp_orange_sky_measurement_milestone.md pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-validity-v2\report.md pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-validity-v2\memo.md pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-validity-v2\data\processed\historical_event_registry.csv pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-validity-v2\data\processed\text_availability_diagnostics.csv pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-validity-v2\metadata\specificity_regression.json pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial\reports\supplement_nlp_marginal_value_trial_memo.md pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial\outputs\nlp_measurement_comparison_event_windows.csv pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial\outputs\event_study_code_vs_keyword_vs_nlp.csv pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-nlp-marginal-value-trial\outputs\nlp_added_cases_by_call_type.csv pilot_911_dv\plans\2026-05-26_203439_codex_beland_dv_measure_plan.md --output-json pilot_911_dv\memory\llm_extractions\2026-05-27_previous_trials_synthesis_deepseek_v4_pro.json --output-md pilot_911_dv\memory\llm_extractions\2026-05-27_previous_trials_synthesis_deepseek_v4_pro.md --max-tokens 3200
C:\Users\zhuyw\anaconda3\python.exe C:\Users\zhuyw\.codex\skills\.system\skill-creator\scripts\quick_validate.py C:\Users\zhuyw\.codex\skills\project-memory-graph
C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\extract_memory_with_openrouter.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv\tests\
```

## Results

- PDF inspection confirmed 19 image-only pages requiring visual review.
- Rendered pages were moved into `pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/`.
- OpenRouter DeepSeek V4 Pro extraction succeeded and reported about `$0.0022` cost with 2,560 cached prompt tokens.
- Previous-trials synthesis succeeded and reported about `$0.0130` cost.
- `project-memory-graph` skill validation: PASS.
- Project harness: PASS.
- Pytest: 90 passed.
- Touched Markdown delimiter and raw-note marker scan: clean.
