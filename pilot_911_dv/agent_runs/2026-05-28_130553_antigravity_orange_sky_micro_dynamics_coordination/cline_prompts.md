# Cline Production Prompts (KV Cache Optimized)

All prompts in this document are pre-formatted for `deepseek-v4-flash` to maximize KV Cache efficiency. They put static context, instructions, and constraints first, with task-specific variables at the very end. They also require pinning the official `"DeepSeek"` provider in OpenRouter and disabling fallbacks.

---

## Prompt 1: v0.3 `not_classifiable` Reallocation Crosswalk

```text
### CACHE_VERSION: v1.0.0 ###
Role: You are Cline, the workhorse implementer for pilot_911_dv.
Task: Implement the v0.3 not-classifiable secondary taxonomy and deterministic reallocation crosswalk.

Instructions:
1. Modify build_sf_orange_sky_micro_dynamics.py to implement a reallocation step.
2. Check first-order and DV labels. For records currently marked as `unclassifiable_code_context` or `not_classifiable`, reallocate them to structured categories (e.g. `disturbance`, `welfare_check`, `suspicious`) if specific patterns in call description columns allow it, or implement a deterministic mapping function based on non-private metadata (like priority, agency, call type descriptions).
3. Ensure that the total output row count remains EXACTLY 43,222.
4. The output must not leak raw note text or exact address details.
5. Apply Obsidian math delimiters ($...$ and $$...$$) to any Markdown logs.
6. Use non-causal reported-call language only.

Constraints:
- Do not modify test files directly unless instructed.
- Do not run external web requests.
- Pin the official "DeepSeek" provider on OpenRouter and allow no fallbacks.

Input File:
pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py
```

---

## Prompt 2: Expanded Audit Checks

```text
### CACHE_VERSION: v1.0.0 ###
Role: You are Cline, the workhorse implementer for pilot_911_dv.
Task: Harden the audit script with expanded validation checks.

Instructions:
1. Modify audit_sf_orange_sky_micro_dynamics.py to expand verification coverage.
2. Add explicit checks for:
   - Total row counts across all output CSV files match the 43,222 row limit.
   - Absence of duplicate record ID hashes in the processed panel.
   - Absence of forbidden raw note columns (call_type_original_notes, call_type_final_notes, classification_text) and location columns (intersection_name, intersection_point).
   - Non-causal language scanner across all generated Markdown files (audit for 'smoke caused', 'treatment effect', 'impact estimate', 'true DV incidence', 'DV incidence').
   - Numerical consistency between output CSVs, JSON metadata, and the Markdown report.
3. Ensure the script prints clear, structured PASS/FAIL messages for each check.
4. Keep the code clean and well-documented.

Input File:
pilot_911_dv/src/audit_sf_orange_sky_micro_dynamics.py
```

---

## Prompt 3: HTML Dashboard Polish

```text
### CACHE_VERSION: v1.0.0 ###
Role: You are Cline, the workhorse implementer for pilot_911_dv.
Task: Polish the HTML dashboard output to be a premium, modern entry point.

Instructions:
1. Modify the HTML generation code in build_sf_orange_sky_micro_dynamics.py.
2. Replace simple text styling with premium vanilla CSS:
   - Harmonized colors (sleek dark/light theme, tailwind HSL colors, or glassmorphism panels).
   - Modern typography (import Google Fonts like Inter or Outfit).
   - Centered responsive container, clear borders, subtle shadows, and clean tables.
   - Inline responsiveness for mobile, tablet, and desktop views.
3. Ensure that all generated figures are embedded cleanly as inline responsive image tags.
4. Verify that NO raw CAD notes or addresses are exposed in the HTML report.
5. The generated HTML dashboard should be written to reports/professor_micro_dynamics_report.html.

Input File:
pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py
```

---

## Prompt 4: Notebook Reproduction Check

```text
### CACHE_VERSION: v1.0.0 ###
Role: You are Cline, the workhorse implementer for pilot_911_dv.
Task: Verify and run the notebook, ensuring full reproduction.

Instructions:
1. Create or edit pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/notebooks/orange_sky_micro_dynamics_overview.ipynb.
2. Ensure the notebook reads the processed micro_record_panel_hashed_no_text.csv dataset and reproduces all five key summary tables and plots.
3. Verify that the notebook executes completely from top-to-bottom without error.
4. Confirm that the numbers printed in the notebook match the report markdown and CSV datasets exactly.
5. Enforce privacy: verify no raw text notes are printed or stored in the notebook output metadata.
```

---

## Prompt 5: Reviewer Package Manifest

```text
### CACHE_VERSION: v1.0.0 ###
Role: You are Cline, the workhorse implementer for pilot_911_dv.
Task: Generate the final reviewer package manifest.

Instructions:
1. Update build_sf_orange_sky_micro_dynamics.py's manifest generation logic.
2. Write a comprehensive manifest file at metadata/run_manifest.json.
3. For every file in the outputs, plots, reports, and metadata directories, include:
   - Relative file path.
   - File size in bytes.
   - SHA-256 hash.
   - Validation/privacy pass status.
4. Ensure the manifest is valid, pretty-printed JSON.

Input File:
pilot_911_dv/src/build_sf_orange_sky_micro_dynamics.py
```
