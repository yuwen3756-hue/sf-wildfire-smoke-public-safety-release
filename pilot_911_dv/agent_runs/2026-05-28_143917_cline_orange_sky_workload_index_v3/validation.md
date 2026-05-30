# Validation

## Pre-implementation checks

- [x] All core input files read and understood
- [x] DeepSeek V4 Pro methodology prompt prepared and sent
- [ ] DeepSeek V4 Pro response received and assessed
- [ ] Methodology blueprint consistent with project rules

## Post-implementation checks

_(to be completed after implementation)_

- [ ] All v3 output files created
- [ ] Row counts reconcile to source panel
- [ ] No raw note columns exported
- [ ] No exact addresses exported
- [ ] All workload index values finite or explicitly missing with documented reason
- [ ] Baseline rows exclude event and post-event recovery days
- [ ] Robust summaries do not rely only on raw means
- [ ] Leave-one-out table includes every event date
- [ ] Spike diagnostics identify high-leverage days
- [ ] Professor report does not center DV as main outcome
- [ ] All Markdown uses only dollar-sign math delimiters
- [ ] No unsupported causal language anywhere
- [ ] `audit_sf_orange_sky_micro_dynamics.py` updated
- [ ] `generate_micro_dynamics_dashboard.py` updated
- [ ] Build script runs without errors
- [ ] Dashboard renders without errors
- [ ] Audit passes all checks
- [ ] Project harness check passes
- [ ] All pytest tests pass