# Validation Results

## 1. Unit Tests
Executed:
```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
```
Result:
- 74/74 tests passed.
- Time taken: 4.71s

## 2. Visual Verification
- Standalone case plots (`case_2017_09_01.png`, `case_2017_10_10.png`, `case_2018_11_09.png`, `case_2020_09_10.png`, `case_2020_10_01.png`, `case_2021_08_15.png`) generated in `plots/` and verified with the image viewer.
- Plotted trends match the expected 3-day centered rolling mean format.
- Independent axes are correctly aligned without extra spaces.

## 3. Delimiter and Line-Length Compliance
- Scanned `report.md` for forbidden LaTeX math delimiters (`\(`, `\)`, `\[`, `\]`). Only standard Obsidian-compatible `$$` block equations are present.
- Line lengths in sections mentioning domestic violence are well below the 180-character limit (~110-120 characters max).
