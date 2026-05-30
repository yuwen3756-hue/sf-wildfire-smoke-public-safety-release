# Coordination Plan - Final Comprehensive Report Check and Cline Delegation (Revision 1)

This plan governs the construction of the final professor-facing synthesis report at `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/professor_synthesis_report.md`.

## Role Definition

1. **Antigravity (Mid-Level Coordinator / Planner / Quality Gate)**: Refines the plan, inspects the workspace, delegates tasks, and verifies that the output matches the harness before finalization.
2. **Cline (Workhorse Implementer)**: Executes the report compilation under Antigravity coordination.

## Proposed Steps

1. **Task Delegation (Repair Pass)**:
   - Cline is delegated the task of executing a narrow repair pass on the professor-facing synthesis report at `pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/report/professor_synthesis_report.md`.

2. **Fidelity and Content Updates**:
   - **Correct the Weather-Control Inconsistency**: State that while the primary CAD specification omits weather controls by design, Model C (incorporating SFO Airport temperature, precipitation, and wind controls) was successfully estimated across the full 2017-2021 span. Under Model C, the Unhealthy+ coefficient remains negative: $\beta = -5.94$, date-clustered $p = 0.0238$, area-clustered $p = 0.0521$.
   - **Soften Descriptive Wording**:
     - Replace "headline finding ... is unambiguous" with "main descriptive finding is consistent across specifications."
     - Replace "cross-validated" with "triangulated."
     - Replace "smoke effects" with "smoke-associated patterns."
   - **Verification Table**: Add a short "How to Verify This Package" table linking:
     - `report/index.md`
     - `report/reproduction_methodology_guide.md`
     - `notebooks/reproduce_smoke_aqi_panel.ipynb`
     - `metadata/release_manifest.json`
     - key outputs directory.
   - **Punctuation**: Normalize em dashes and unicode minus signs to ASCII hyphens.
   - **Obsidian Math Delimiters**: Ensure math delimiters remain Obsidian-safe (`$` and `$$`).

3. **Validation & Check**:
   - Run `check_project_harness.py` and `pytest` test suites.
   - Proactively inspect output for forbidden delimiters or causal language.
