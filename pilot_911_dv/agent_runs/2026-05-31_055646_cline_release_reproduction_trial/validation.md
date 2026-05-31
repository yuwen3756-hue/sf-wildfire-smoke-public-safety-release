# Validation

## Project Harness

- **Initial run (2026-05-31):** FAIL — missing agent-run files: `files_changed.md`, `open_questions.md`, `prompt.md`, `validation.md`
- **After creating stubs:** PASSED

## Release Verification (`check_release_outputs.py`)

- **Exit code:** 0
- **Result:** PASSED
- All 37 required files present with correct SHA-256 hashes
- All optional outputs present
- Privacy check passed

## Pytest

- **Exit code:** 0
- **Result:** 125/125 passed in 6.79s

## Notebook Execution

- **Result:** Executed successfully via `nbconvert --execute` with 900s timeout
- **Output:** 97,660 bytes written to `outputs/reviewer_reproduce_and_explore.executed.ipynb`
- **Warnings:** MissingIDFieldWarning (non-fatal), Proactor event loop (Windows zmq advisory)

## Non-NLP Result Checks

- Severe smoke total_calls coefficient: -7.3629 (expected -7.36) — PASS
- Extreme smoke total_calls coefficient: -9.3558 (expected -9.36) — PASS
- v0.2 records: 43,222 — PASS
- v0.3 records: 155,341 — PASS
- Workload v3 output file: NOT FOUND — FAIL

## Memory Update

- Memory update not triggered — this is a read-only reproduction trial, no research direction changed.