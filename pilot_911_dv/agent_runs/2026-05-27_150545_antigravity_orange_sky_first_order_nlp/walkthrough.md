# Walkthrough - September 2020 Orange Sky First-Order NLP Classification

Created the September 2020 Orange Sky first-order classification dataset, implemented the audit check script, and verified all outputs successfully.

## Changes Made

### 1. Build Script
- Implemented `pilot_911_dv/src/build_sf_orange_sky_first_order_nlp.py` to handle dataset building.
- Added strict provider selection to query only the official DeepSeek provider:
  ```json
  "provider": {
    "only": ["deepseek"],
    "allow_fallbacks": false
  }
  ```
- Handled merging and export logic to safely map defaults for unclassified records.

### 2. Standalone Audit Script
- Implemented `pilot_911_dv/src/audit_sf_orange_sky_first_order_nlp.py` to verify:
  - Zero raw note columns leaked.
  - Salted SHA-256 hashes are correct.
  - Taxonomy values comply with the 15-class controlled vocabulary.
  - Obsidian math delimiters are formatted properly.

### 3. Target Windows & Config
- Fixed target windows to align on exact calendar dates (6-day event window, 30-day pre/post windows).
- Corrected config schema keys in `config.json`.

## Verification Results

### Audit Script
```powershell
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv\src\audit_sf_orange_sky_first_order_nlp.py
# [PASS] All audit checks passed successfully!
#   - Verified 43222 records in processed dataset.
#   - Zero raw note columns found.
#   - Taxonomy and vocabulary values compliant.
#   - Obsidian math delimiters compliant.
```

### Pytest & Harness
- `check_project_harness.py` passes cleanly.
- All `90` unit tests pass successfully.
