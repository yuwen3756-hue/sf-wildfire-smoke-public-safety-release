# Quality Gate Checklist: SF NLP Marginal-Value Scale-Up

This checklist defines the rigorous quality gates that must be satisfied before this task can be completed and handed off to Codex.

## 1. Privacy & Redaction Checklists
- [ ] **No Raw Notes in Outputs**: Verify that no columns containing raw dispatch notes (`call_type_original_notes`, `call_type_final_notes`, `classification_text`, etc.) are written to any file in `experiments/` or `agent_runs/`.
- [ ] **No Raw Notes in Logs/Prompts**: Inspect all log files, cached classification results, and system output files to ensure no plaintext note snippets are exposed.
- [ ] **Salted Hash Record Identifiers**: Check that all record identifiers in processed outputs are hashed using `safe_hash()` (24-character hexadecimal strings), and that the hash uses the standard project salt (`pilot_911_dv_sf_nlp_marginal_value_trial_v0_1`).

## 2. Methodology & Label Classification Checklists
- [ ] **Unclassifiable & Missing Notes Accounting**:
  - [ ] Assert that records with missing notes are *not* treated as NLP negative labels.
  - [ ] Assert that `not_classifiable` records are *not* treated as negative controls (they must be tracked separately in `dv_nlp_label` counts).
- [ ] **Control Call Class Separation**:
  - [ ] Ensure `control_call_class` is preserved as a structured operational category and is *never* combined or confused with the model's `dv_nlp_label`.
  - [ ] Verify that all values in `control_call_class` map strictly to the controlled vocabulary:
    - `traffic_vehicle`
    - `noise`
    - `property_theft`
    - `welfare_mental_health`
    - `civil_standby`
    - `assault_threat_fight`
    - `suspicious_trespass`
    - `alarm`
    - `other`

## 3. Formatting & Standard Integrity Checklists
- [ ] **Obsidian-Safe Markdown Delimiters**: Scan all Markdown files (`.md`) modified or created during this run. Ensure that they contain only standard dollar-sign delimiters (`$...$` and `$$...$$`) for LaTeX math. Run checking for backslash-brackets `\[...\]` or backslash-parentheses `\(...\)`.
- [ ] **Non-Causal Language Check**: Verify that all documentation, reports, and memos use descriptive terms (e.g., "event-window comparison", "reported calls") instead of causal terms (e.g., "effect of smoke", "impact on DV").

## 4. Run-Time Verification Commands
- [ ] Build compilation test:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py
  ```
- [ ] Audit script passes:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_nlp_marginal_value_trial.py
  ```
- [ ] Project harness passes:
  ```powershell
  C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
  ```
