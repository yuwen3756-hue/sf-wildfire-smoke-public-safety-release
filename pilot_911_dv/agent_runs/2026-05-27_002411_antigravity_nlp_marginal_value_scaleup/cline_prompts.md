# Cline Workhorse Prompts: SF NLP Marginal-Value Scale-Up

This file contains the precise decomposed prompts for Cline to implement the three stages of the NLP marginal-value scale-up.

---

## Prompt 1: Implement Stratified Sampling Controls

**Objective**:
Modify [build_sf_nlp_marginal_value_trial.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py) to support advanced sampling controls via CLI arguments and implement a stratified sampling algorithm.

**CLI Options to Add**:
- `--sample-size`: integer (default: 40; this is a deliberate small-trial default change from the existing 80 to 40), replaces or aliases `--max-llm-records`.
- `--negative-control-share`: float (default `0.10`), controls the target share of the sample allocated to negative controls (`traffic_vehicle`).
- `--event-window-share`: float (default `0.50`), target share of the sample allocated to smoke event days.
- `--random-seed`: integer (default `42`), for reproducibility of pandas sampling.

**Stratified Sampling Implementation Requirements**:
- **Eligible Envelope**: Filter to records where `text_available == 1` and `dv_structured_code == 0` (prioritize non-structured-DV calls).
- **Target Call Classes**: Oversample the following categories:
  - Leslie-Wilson keyword hits (`dv_lw_keyword == 1`)
  - Expanded-dictionary hits (`dv_expanded_dictionary == 1`)
  - Specific `control_call_class` buckets: `welfare_mental_health`, `assault_threat_fight`, `civil_standby`, `suspicious_trespass`, `noise` (disturbance).
- **Temporal Stratification**: Bounded by `--event-window-share`, sample from:
  - Event Windows: Dates falling within the wildfire smoke event registry days.
  - Matched Non-Event Windows: Control days drawn from the same calendar year, strictly outside event windows and post-event recovery windows (exclude event days and the 30-day post-event window). Control pools should match the seasonal envelope (August-October) and maintain a similar day-of-week composition where feasible.
- **Negative Controls**: Downweight `traffic_vehicle` calls such that they are only used to fill the `--negative-control-share` quota, acting as clean negative controls.
- **Strict Separation**: Keep `control_call_class` strictly as an operational class (computed using the structured description via `control_call_class()`) and do not mix it with the model's `dv_nlp_label`.
- **Privacy Constraint**: Never output raw notes or note text columns in any export or caching step.
- **Default Preservation**: Ensure that running `python pilot_911_dv/src/build_sf_nlp_marginal_value_trial.py` without arguments preserves the small-trial default of 40 records for backward compatibility.

**Verification**:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m py_compile pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py --sample-size 40
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
```

---

## Prompt 2: Create a Supplement Audit Script

**Objective**:
Create a new script [audit_sf_nlp_marginal_value_trial.py](file:///c:/Users/zhuyw/OneDrive%20-%20Carleton%20University/RA_Topic/pilot_911_dv/src/audit_sf_nlp_marginal_value_trial.py) to audit the integrity, privacy, and validity of the NLP experiment outputs.

**Checks to Implement**:
1. **Required Outputs Check (Manifest Scope)**: Verify that all files listed in the experiment run manifest (loaded from `metadata/run_manifest.json`) exist relative to the experiment root folder (e.g. across `reports/`, `plots/`, `metadata/`, `data/`, etc.), not just the `outputs/` directory.
2. **Privacy Audit (No Raw Note Export)**:
   - Confirm that columns containing notes (`call_type_original_notes`, `call_type_final_notes`, `classification_text`, etc.) are completely absent from all CSV and JSON files in `outputs/` and `data/`.
   - Scan files to ensure no raw text notes or snippets have leaked.
3. **Record ID Hash Verification**: Ensure all record IDs are hashed using a salted SHA-256 function (check for length 24 hex string).
4. **NLP Label Constraints**:
   - Ensure `dv_nlp_label` values only contain: `positive`, `negative`, `uncertain`, `not_classifiable`.
   - Verify that `not_classifiable` records are *not* treated as negative controls (they must be excluded from negative classification counts).
   - Ensure that calls with missing notes are *not* coded as NLP negative.
5. **Control Call Class Vocabulary Audit**: Check that all values in `control_call_class` are restricted to:
   - `traffic_vehicle`, `noise`, `property_theft`, `welfare_mental_health`, `civil_standby`, `assault_threat_fight`, `suspicious_trespass`, `alarm`, `other`.
6. **Obsidian-Safe Math Delimiters Check**:
   - Scan all Markdown files in the experiment folder for forbidden Obsidian math delimiters (`\(` or `\)` or `\[` or `\]`). All math must use `$...$` or `$$...$$`.
7. **Audit Report Output**:
   - Save the audit report as `outputs/nlp_trial_external_audit.json` to prevent overwriting the builder's own run audit.
   - Structure must include:
     - `raw_notes_exported` (boolean)
     - `missing_notes_treated_as_non_dv` (boolean)
     - `all_outputs_aggregate_only` (boolean)
     - `control_call_class_vocabulary_ok` (boolean)
     - `manifest_files_present` (boolean)

**Verification**:
```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_nlp_marginal_value_trial.py
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\check_project_harness.py
```

---

## Prompt 3: Run the 150-250 Record Scale-Up (Requires Prior Approval)

**Objective**:
Run the classification scale-up after receiving explicit planning approval from Antigravity.

**Execution Script**:
```powershell
$env:OpenrouterAPI='<provided-key-at-runtime-only>'
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\build_sf_nlp_marginal_value_trial.py --sample-size 200
Remove-Item Env:OpenrouterAPI -ErrorAction SilentlyContinue
```

**Constraints**:
- Do not write the OpenRouter API key to any file, log, command line history, or prompt text.
- Verify that the audit script runs and passes immediately after the build completes.
- Report only aggregated numbers:
  - Total records processed
  - Number of positive labels
  - Number of negative labels
  - Number of not_classifiable labels
  - Number of uncertain labels
- Indicate which case fits the results:
  - **Case A**: NLP adds substantial positives and significantly alters event-window patterns.
  - **Case B**: NLP adds positives but event-window patterns remain stable/similar.
  - **Case C**: NLP added rate is low/zero, meaning minimal marginal value over structured codes.
  - **Case D**: Results are too noisy or class imbalance is high.
