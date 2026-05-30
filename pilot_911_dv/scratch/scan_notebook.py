import json
from pathlib import Path

p = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi\notebooks\reviewer_reproduce_and_explore.ipynb")
with open(p, "r", encoding="utf-8") as f:
    nb = json.load(f)

terms = [
    "call_type_original_notes",
    "call_type_final_notes",
    "latitude",
    "longitude",
    "cad_number",
    "incident_number",
    "intersection_id",
    "intersection_point",
    "dup_cad_number",
    "intersection"
]

print("Checking cells in notebook:")
for i, cell in enumerate(nb.get("cells", [])):
    text = "".join(cell.get("source", []))
    cell_type = cell.get("cell_type", "")
    for term in terms:
        if term in text:
            print(f"Cell {i} ({cell_type}): contains '{term}'")
            for line in text.split("\n"):
                if term in line:
                    print("  =>", line.strip())
