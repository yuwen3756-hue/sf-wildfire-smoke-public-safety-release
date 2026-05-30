# Tasks - Orange Sky First-Order NLP Dataset Authenticity Repair (v0.2)

- [x] Create `pilot_911_dv/src/audit_sf_orange_sky_first_order_authenticity.py` with notes checks.
- [x] Run authenticity checks on existing output files.
- [x] Fix the Socrata notes assignment bug in `build_sf_orange_sky_first_order_nlp.py`.
- [x] Rename the broad control to `seasonal_non_event_control` and implement the binary indicator `matched_control_6day` with deterministic dates.
- [x] Update `config.json` with the new v0.2 versions, new cache paths, and deterministic matched-control dates.
- [x] Implement a `--dry-run-check` option in `build_sf_orange_sky_first_order_nlp.py` and run it to verify actual notes reach the payload without printing raw text.
- [x] Fix the empty model content handling / parser fallback bug (with retry once) in `build_sf_orange_sky_first_order_nlp.py`.
- [x] Implement diagnostic stratified sampling for `n=500` (oversampling high-value classes and `matched_control_6day == 1`) in `build_sf_orange_sky_first_order_nlp.py`.
- [x] Repair the matched-control wording in the authenticity audit report script `audit_sf_orange_sky_first_order_authenticity.py`.
- [x] Rerun the Stage 1: Smoke test `n=20` to verify the notes parsing and fallbacks.
- [x] Rerun the authenticity audit on smoke test outputs and verify the updated report.
- [x] STOP for user audit review (Stage 2 and 3 are NOT approved to run yet).
- [x] Run Stage 2: Validation batch `n=500` to verify performance and fallback rates (stratified diagnostic sample).
- [x] Run authenticity audit on validation batch outputs and report:
  - processed rows
  - cache rows and unique hashes
  - parse_status counts
  - empty_model_content count
  - fallback_default count
  - first_order_class counts
  - dv_nlp_label counts
  - matched_control_6day row count
  - source_window counts
  - text_present_rate
  - text_length summary
- [x] STOP for user audit review (Stage 3 is NOT approved to run yet).

- [ ] [DEFERRED] Run Stage 3: Full remaining eligible records scale-up.


- [x] Validate final deliverables with pytest and project harness checks.



