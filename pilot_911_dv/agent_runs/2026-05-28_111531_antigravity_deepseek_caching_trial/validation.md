# Validation

## Trial Results Table

| Phase | Prompt Tokens | Cached Tokens | Hit Rate | Est. Cost (USD) | Cost Savings |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1 (Cold)** | 2,382 | 2,304 | 96.7% | $0.000046 | 38.5% |
| **Phase 2 (Warm)** | 2,379 | 2,304 | 96.8% | $0.000046 | 38.5% |
| **Phase 3 (Invalidated)** | 2,382 | 0 | 0.0% | $0.000075 | 0.0% |

*Note: Phase 1 starts with a high hit rate because the identical rules text prefix was cached in memory from previous test runs.*

## Pytest Output
- Command: `C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/`
- Result: `90 passed in 5.06s`
