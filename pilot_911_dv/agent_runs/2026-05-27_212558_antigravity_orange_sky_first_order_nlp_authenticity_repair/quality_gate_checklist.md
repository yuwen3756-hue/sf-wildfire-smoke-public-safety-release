# Quality Gate Checklist

Before handoff to Antigravity and Codex, the following items must be verified:

## 1. Privacy Checks
- [ ] No raw text columns (e.g. `call_type_original_notes`, `call_type_final_notes`) exist in any output CSVs or JSONLs.
- [ ] Anonymized record IDs are correctly formed (24-char hex strings).

## 2. Authenticity & Rebuild checks
- [ ] Standalone authenticity audit script runs cleanly and outputs JSON and MD reports.
- [ ] Exact mappings of successful classifications, cached fallbacks, and merge fallbacks are accurately counted.
- [ ] Source window definitions (`event` | `pre_30` | `post_30` | `seasonal_non_event_control`) are mutually exclusive, and `matched_control_6day` is a separate overlapping indicator, NOT a mutually exclusive source window.
- [ ] `v0.1` cache is never used as valid classification input.
- [ ] `v0.2` cache path is used for all new classifications.
- [ ] Dry-run check prints no raw text.
- [ ] Stop gates implemented: stop after `n=20` and `n=500` until audit outputs are reviewed.

## 3. Schema & Delimiters
- [ ] `dv_reason_code` is consistently named in all outputs.
- [ ] No backslash math delimiters exist in markdown files.

