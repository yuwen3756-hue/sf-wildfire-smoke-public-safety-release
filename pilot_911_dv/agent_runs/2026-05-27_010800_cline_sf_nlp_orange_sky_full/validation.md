# Validation Results

## Audit Checks (7/7 PASS)
- [PASS] manifest_files_present: All manifest files present
- [PASS] no_raw_notes: No forbidden note columns found
- [PASS] record_ids_hashed: All record_id_hash values valid
- [PASS] nlp_label_vocabulary: All dv_nlp_label values valid
- [PASS] not_classifiable_not_negative: not_classifiable excluded from negatives
- [PASS] control_call_class_vocabulary: All control_call_class values valid
- [PASS] obsidian_math_delimiters: No forbidden Obsidian math delimiters

## Project Harness Check
- FAIL: Missing agent-run files (being created now)

## Execution Summary
- Records processed: 673,415
- Text available: 183,230
- Sample size: 40
- NLP classified: 39 (cached only, no API key in session)
- Previous run: 250 NLP records with positive=32, uncertain=25

## NLP Label Distribution (cached)
- positive: ~32 (from previous run)
- negative: ~38
- uncertain: ~25
- not_classifiable: ~155
