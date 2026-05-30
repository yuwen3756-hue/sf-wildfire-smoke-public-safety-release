from pathlib import Path

src_file = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\src\build_historical_exposure_bins.py")
dst_file = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi\src\build_historical_exposure_bins.py")

content = src_file.read_text(encoding="utf-8")

# Search for the block starting with PROJECT_ROOT
start_marker = "PROJECT_ROOT = Path(__file__).resolve().parents[1]"
end_marker = "YEARS = list(range(2017, 2025))"

idx_start = content.find(start_marker)
idx_end = content.find(end_marker)

if idx_start != -1 and idx_end != -1:
    idx_end += len(end_marker)
    
    new_paths_block = """RELEASE_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = RELEASE_ROOT / "data" / "processed"
METADATA_DIR = RELEASE_ROOT / "data" / "metadata"

# For raw-cache rebuild mode, locate the raw source data directory.
# Defaults to looking for source_data in release package root, falls back to workspace.
SOURCE_DATA_DIR = RELEASE_ROOT / "source_data"
if not SOURCE_DATA_DIR.exists():
    # Fallback to the main workspace root (four levels up from src)
    SOURCE_DATA_DIR = Path(__file__).resolve().parents[4] / "source_data"

SOC_DATA_DIR = SOURCE_DATA_DIR / "socrata" / "sf_2zdj-bwza"
EPA_DATA_DIR = SOURCE_DATA_DIR / "epa_aqi" / "daily_aqi_by_county"
YEARS = list(range(2017, 2025))"""

    content = content[:idx_start] + new_paths_block + content[idx_end:]
    dst_file.parent.mkdir(parents=True, exist_ok=True)
    dst_file.write_text(content, encoding="utf-8")
    print("Successfully adapted build_historical_exposure_bins.py")
else:
    print(f"Error: indices not found: idx_start={idx_start}, idx_end={idx_end}")
