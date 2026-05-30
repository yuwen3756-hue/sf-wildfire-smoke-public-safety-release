"""Delete truncated Socrata CAD cache files under 10MB (not labor_day or large 2020 files)."""
from pathlib import Path

base = Path(__file__).resolve().parents[1] / "source_data" / "socrata" / "sf_2zdj-bwza"
deleted = 0
kept = 0
for yr in sorted(base.iterdir()):
    if not yr.is_dir():
        continue
    for f in sorted(yr.glob("calls_*.json")):
        if f.name == "calls_labor_day_window.json":
            kept += 1
            print(f"KEPT {yr.name}/{f.name} ({f.stat().st_size} bytes) [labor_day]")
            continue
        sz = f.stat().st_size
        if sz < 10_000_000:
            print(f"DEL {yr.name}/{f.name} ({sz} bytes)")
            f.unlink()
            deleted += 1
        else:
            print(f"KEPT {yr.name}/{f.name} ({sz} bytes)")
            kept += 1
print(f"\nDeleted: {deleted}, Kept: {kept}")