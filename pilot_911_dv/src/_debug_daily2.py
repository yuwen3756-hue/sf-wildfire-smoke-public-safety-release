"""Debug: check downloaded files."""
import json
import os
from pathlib import Path

base = Path(r"C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\source_data\socrata\sf_2zdj-bwza")

for year in ["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024"]:
    d = base / year
    if d.exists():
        for f in sorted(d.glob("*.json")):
            sz = f.stat().st_size
            if f.name != "manifest.json":
                print(f"{year}/{f.name}: {sz} bytes")
    print()