from pathlib import Path

# Paths
regression_src_path = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi\src\run_smoke_aqi_panel_regression.py")
target_path = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\src\run_beland_panel_regression.py")

content = regression_src_path.read_text(encoding="utf-8")

# Let's replace the paths section in the file.
# The paths section in the release package version:
release_paths = """# ---------------------------------------------------------------------------
# Paths (release-package-relative)
# ---------------------------------------------------------------------------
PKG_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PKG_ROOT / "data" / "processed"
OUTPUTS_DIR = PKG_ROOT / "outputs"
PLOTS_DIR = PKG_ROOT / "plots"
PANEL_PATH = PROCESSED_DIR / "district_day_exposure_panel.csv"
# NOAA weather cache path: user must provide via SOURCE_DATA_ROOT or default
SOURCE_DATA_ROOT = Path(os.environ.get("SOURCE_DATA_ROOT", PKG_ROOT.parents[2] / "pilot_911_dv" / "source_data"))
NOAA_WEATHER_DIR = SOURCE_DATA_ROOT / "noaa_weather" / "USW00023234\""""

# The paths section in the src version:
src_paths = """# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2"
PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"
OUTPUTS_DIR = EXPERIMENT_DIR / "outputs"
PLOTS_DIR = EXPERIMENT_DIR / "plots"
PANEL_PATH = PROCESSED_DIR / "district_day_exposure_panel.csv"
NOAA_WEATHER_DIR = PROJECT_ROOT / "source_data" / "noaa_weather" / "USW00023234\""""

# Let's replace the docstring and comments too
content = content.replace("Run SF Wildfire-Smoke AQI Panel Regressions", "Run SF Wildfire-Smoke AQI Panel Regressions (Source copy)")
content = content.replace(release_paths, src_paths)

# Write to target
target_path.write_text(content, encoding="utf-8")
print("Successfully synced and updated run_beland_panel_regression.py")
