import json
from pathlib import Path

notebook_path = Path("c:/Users/zhuyw/OneDrive - Carleton University/RA_Topic/pilot_911_dv/release_packages/sf_wildfire_smoke_public_safety_aqi/notebooks/reviewer_reproduce_and_explore.ipynb")

if not notebook_path.exists():
    print(f"Error: Notebook not found at {notebook_path}")
    exit(1)

with open(notebook_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

fixed_count = 0
for idx, cell in enumerate(nb['cells']):
    src = cell.get('source', [])
    text = "".join(src)
    
    if "\x07" in text:
        print(f"Found ASCII bell character in Cell {idx}:")
        print(repr(text[:200]))
        # Replace '\x07lpha' with '\\alpha'
        text_fixed = text.replace("\x07lpha", "\\alpha")
        # In case there are other standalone '\x07'
        text_fixed = text_fixed.replace("\x07", "\\alpha")
        
        # Split back into lines
        lines = [line + "\n" for line in text_fixed.split("\n")]
        if lines and lines[-1] == "\n":
            lines.pop()
        else:
            if lines and lines[-1].endswith("\n"):
                lines[-1] = lines[-1][:-1]
                
        cell['source'] = lines
        fixed_count += 1
        print(f"  -> Fixed Cell {idx}")

if fixed_count > 0:
    # Save updated notebook
    with open(notebook_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print(f"Successfully fixed {fixed_count} cells and saved notebook.")
else:
    print("No ASCII bell characters found in the notebook.")
