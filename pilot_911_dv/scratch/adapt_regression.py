from pathlib import Path

src_file = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\src\run_beland_panel_regression.py")
dst_file = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi\src\run_smoke_aqi_panel_regression.py")

content = src_file.read_text(encoding="utf-8")

# 1. Modify the paths block
start_marker = "PROJECT_ROOT = Path(__file__).resolve().parents[1]"
end_marker = "NOAA_WEATHER_DIR = PROJECT_ROOT / \"source_data\" / \"noaa_weather\" / \"USW00023234\""

idx_start = content.find(start_marker)
idx_end = content.find(end_marker)

if idx_start != -1 and idx_end != -1:
    idx_end += len(end_marker)
    new_paths_block = """RELEASE_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = RELEASE_ROOT / "data" / "processed"
OUTPUTS_DIR = RELEASE_ROOT / "outputs"
PLOTS_DIR = RELEASE_ROOT / "plots"
PANEL_PATH = PROCESSED_DIR / "district_day_exposure_panel.csv"
NOAA_WEATHER_DIR = RELEASE_ROOT / "source_data" / "noaa_weather" / "USW00023234"
if not NOAA_WEATHER_DIR.exists():
    NOAA_WEATHER_DIR = Path(__file__).resolve().parents[4] / "source_data" / "noaa_weather" / "USW00023234\""""
    content = content[:idx_start] + new_paths_block + content[idx_end:]
else:
    print("Warning: Paths block markers not found")

# 2. Perform case-sensitive string replacements to remove 'beland' branding
content = content.replace("beland", "smoke_aqi")
content = content.replace("BELAND", "SMOKE_AQI")
content = content.replace("Beland", "Smoke_AQI")

# Write adapted file
dst_file.parent.mkdir(parents=True, exist_ok=True)
dst_file.write_text(content, encoding="utf-8")
print("Successfully adapted run_beland_panel_regression.py to run_smoke_aqi_panel_regression.py")
