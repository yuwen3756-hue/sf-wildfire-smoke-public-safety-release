# Validation

## Command

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```

## Result

```text
15 passed, 7 skipped
```

## Interpretation
- Existing 2024 pilot tests passed.
- The 7 skipped tests are the new 2020 smoke-extension tests.
- Skips are expected until Antigravity creates the 2020 smoke experiment outputs under:

```text
pilot_911_dv/experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/
```

## Markdown math delimiter check
Scanned touched Markdown files for forbidden Obsidian math delimiters. No matches were found.
