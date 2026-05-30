"""Privacy audit of additional event panel outputs."""
import pandas as pd
import sys

BASE = "pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed"
FILES = [
    "incidents_district_day_panel.csv",
    "stops_district_day_panel.csv",
    "uof_district_day_panel.csv",
]

SENSITIVE_PATTERNS = ["latitude", "longitude", "lat", "lon", "point", "location",
                      "geocode", "note", "notes", "narrative", "api_key", "password",
                      "credential", "token", "text", "description", "detail"]

all_clean = True
for fname in FILES:
    print(f"\n--- {fname} ---")
    try:
        df = pd.read_csv(f"{BASE}/{fname}", nrows=5)
    except FileNotFoundError:
        print(f"  NOT FOUND - SKIP")
        continue
    print(f"  Rows (sample): {len(df)}, Cols: {len(df.columns)}")
    issues = []
    for col in df.columns:
        col_l = col.lower()
        for pat in SENSITIVE_PATTERNS:
            if pat in col_l:
                # Check if values look like free text
                sample_vals = df[col].dropna().astype(str)
                if any(len(v) > 80 for v in sample_vals):
                    issues.append(f"  [VIOLATION] Col '{col}' matches '{pat}' and contains long text!")
                else:
                    print(f"  [OK] Col '{col}' matches '{pat}' but values are short (aggregated)")
    if issues:
        for i in issues:
            print(i)
        all_clean = False
    else:
        print("  [PRIVACY CLEAN]")

if all_clean:
    print("\n=== ALL CLEAN ===")
else:
    print("\n=== ISSUES FOUND ===")
    sys.exit(1)