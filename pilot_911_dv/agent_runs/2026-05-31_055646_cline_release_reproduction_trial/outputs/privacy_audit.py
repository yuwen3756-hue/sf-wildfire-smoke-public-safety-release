"""Privacy and hygiene audit for the release package."""
import os, glob, re

PKG = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "..",
                                    "release_packages", "sf_wildfire_smoke_public_safety_aqi"))

print("=" * 60)
print("PRIVACY AND HYGIENE AUDIT")
print("=" * 60)

# 1. Check for cache/temp files
bad_patterns = ["__pycache__", "*.pyc", "*.tmp", "*.bak", "*.log", ".ipynb_checkpoints"]
found_bad = []
for pat in bad_patterns:
    for root, dirs, files in os.walk(PKG):
        for d in dirs:
            if d == "__pycache__" or d == ".ipynb_checkpoints":
                found_bad.append(os.path.join(root, d))
        for f in files:
            if f.endswith(".pyc") or f.endswith(".tmp") or f.endswith(".bak") or f.endswith(".log"):
                found_bad.append(os.path.join(root, f))

print(f"\n1. Cache/tmp/checkpoint files: {'NONE' if not found_bad else found_bad}")

# 2. Check for local absolute paths in source files
print("\n2. Local absolute paths (C:\\Users\\zhuyw) in source files:")
path_pattern = re.compile(r'C:\\\\Users\\\\zhuyw|C:/Users/zhuyw|C:\\Users\\zhuyw')
hits = []
for root, dirs, files in os.walk(PKG):
    for f in files:
        if f.endswith((".py", ".md", ".json", ".yml", ".txt")):
            fpath = os.path.join(root, f)
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as fh:
                    for i, line in enumerate(fh, 1):
                        if path_pattern.search(line):
                            hits.append((os.path.relpath(fpath, PKG), i, line.strip()[:120]))
            except:
                pass
if hits:
    for h in hits[:20]:
        print(f"   {h[0]}:{h[1]}: {h[2]}")
    if len(hits) > 20:
        print(f"   ... and {len(hits) - 20} more")
else:
    print("   NONE")

# 3. Check for stale legacy references
print("\n3. Stale legacy references:")
legacy_files = [
    "notebooks/reproduce_smoke_aqi_panel.ipynb",
    "report/professor_synthesis_report.md",
    "report/reproduction_methodology_guide.md",
]
for lf in legacy_files:
    exists = os.path.exists(os.path.join(PKG, lf))
    print(f"   {lf}: {'EXISTS (STALE!)' if exists else 'not found (OK)'}")

# 4. Check for raw note columns in released CSVs
print("\n4. Raw note columns in released CSVs:")
raw_cols = ["call_type_original_notes", "call_type_final_notes", "notes"]
import pandas as pd
csv_files = glob.glob(os.path.join(PKG, "data", "**", "*.csv"), recursive=True)
for csvf in csv_files:
    try:
        df = pd.read_csv(csvf, nrows=0)
        found = [c for c in df.columns if c.lower() in raw_cols]
        if found:
            print(f"   FAIL: {os.path.relpath(csvf, PKG)} has columns: {found}")
    except:
        pass
print("   (done checking CSV headers)")

# 5. Check for raw spatial/identifier columns in row-level label files
print("\n5. Raw spatial/identifier columns in row-level label files:")
sensitive_cols = ["address", "latitude", "longitude", "coordinates", "raw_cad_number",
                  "raw_incident_number", "cad_number", "incident_number"]
for csvf in csv_files:
    try:
        df = pd.read_csv(csvf, nrows=0)
        found = [c for c in df.columns if any(s in c.lower() for s in sensitive_cols)]
        if found:
            print(f"   CHECK: {os.path.relpath(csvf, PKG)} has columns: {found}")
    except:
        pass
print("   (done checking sensitive columns)")

# 6. Report inventory - check for missing report referenced in landing page
print("\n6. Report file check:")
report_files = [
    "report/01_full_cad_classification_and_workload_report.md",
    "report/02_methods_and_reproduction_guide.md",
    "report/03_historical_aqi_panel_and_robustness.md",
    "report/index.md",
    "report/index.html",
    "report/source_data_guide.md",
]
for rf in report_files:
    exists = os.path.exists(os.path.join(PKG, rf))
    print(f"   {rf}: {'EXISTS' if exists else 'MISSING!'}")

print("\n" + "=" * 60)
print("AUDIT COMPLETE")
print("=" * 60)