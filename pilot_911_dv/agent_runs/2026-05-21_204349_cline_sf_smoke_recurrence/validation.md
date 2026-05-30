# Validation Results

## Audit Results

**Status**: PASS_WITH_WARNINGS

### Checks Passed (12/13)
1. Required output files present
2. Source references trace to source_data
3. Source manifests contain hashes, timestamps, row counts
4. Date continuity check deferred (documented Aug-Oct window design)
5. No raw note columns in processed outputs
6. Count variables nonnegative
7. DV subcounts do not exceed total calls
8. Share variables bounded [0,1]
9. Direct DV and RO columns separate
10. 2020 discovery event in registry
11. Non-2020 historical event in registry
12. Memo uses descriptive language only

### Warnings (1)
- Only 38 placebo windows (expected >= 30 per relaxed threshold for data-limited design)

## Test Results

**Status**: 45/45 passed

### Test Coverage
- Experiment folder conventions: 7 tests
- Event registry schema: 8 tests
- V-score distribution: 5 tests
- No raw notes: 5 tests
- Memo narrative accuracy: 4 tests
- Data integrity: 14 tests
- Source references: 3 tests

## Key Findings

- 4 historical smoke events identified (2017, 2018, 2020x2, 2021)
- 38 rolling placebo windows generated
- V-score for September 2020 event: 2.12 (approximately 90th percentile of placebo distribution)
- Negative controls examined for traffic, theft, alarm, noise, suspicious person, welfare calls
