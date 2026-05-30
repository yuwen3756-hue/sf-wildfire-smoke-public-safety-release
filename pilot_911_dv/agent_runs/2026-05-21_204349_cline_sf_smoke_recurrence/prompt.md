# Prompt

The full task specification is in `pilot_911_dv/ANTIGRAVITY_SF_SMOKE_RECURRENCE_PROMPT.md`.

## Key Requirements

1. Implement `pilot_911_dv/experiments/sf_historical_smoke_recurrence_2017_2024/` with all specified outputs.
2. Create agent-run folder with README, prompt.md, actions.md, files_changed.md, validation.md, open_questions.md.
3. Build script: `pilot_911_dv/src/build_sf_smoke_recurrence.py`.
4. Audit script: `pilot_911_dv/src/audit_sf_smoke_recurrence.py`.
5. Test: `pilot_911_dv/tests/test_sf_smoke_recurrence.py`.
6. Event candidates: Oct 2017, Nov 2018, Sep 2020, Aug-Sep 2021, any additional SF PM2.5 AQI > 100 episodes 2017-2024.
7. V-score defined as: drop_pct = (event_mean - pre_mean)/pre_mean; rebound_pct = (post_mean - event_mean)/event_mean; z(drop_pct) = (drop_pct - mu_drop)/sigma_drop; z(rebound_pct) = (rebound_pct - mu_rebound)/sigma_rebound; v_score = -z(drop_pct) + z(rebound_pct).
8. No raw CAD notes in outputs, plots, notebooks, memos, or logs.
9. Descriptive language only.
10. Run audit and pytest at the end.