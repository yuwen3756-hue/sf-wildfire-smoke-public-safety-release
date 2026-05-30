# Validation Notes

## Automated Tests
The validation suite is executed via:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

- **Test Suite Results**:
  - The project conventions test checks that all agent run folders contain `README.md`, `prompt.md`, `actions.md`, `files_changed.md`, `validation.md`, and `open_questions.md`.
  - The project harness checks are verified.
