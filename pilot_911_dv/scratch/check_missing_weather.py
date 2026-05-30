import pandas as pd
from pathlib import Path
import json

# Load panel dates
panel_path = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\experiments\sf_2017-01-01_2024-12-31_smoke-dv-validity-v2\data\processed\district_day_exposure_panel.csv")
panel = pd.read_csv(panel_path)
panel_dates = pd.to_datetime(panel["date"]).dt.date.unique()

# Load weather cache
noaa_weather_dir = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\source_data\noaa_weather\USW00023234")
weather_files = []
for year_dir in sorted(noaa_weather_dir.glob("*")):
    if year_dir.is_dir():
        for f in sorted(year_dir.glob("*.json")):
            if f.name == "manifest.json":
                continue
            weather_files.append(f)

all_data = []
for fpath in weather_files:
    with open(fpath, "r", encoding="utf-8") as f:
        records = json.load(f)
        all_data.extend(records)

wdf = pd.DataFrame(all_data)
weather_dates = pd.to_datetime(wdf["DATE"]).dt.date.unique()

missing = sorted(list(set(panel_dates) - set(weather_dates)))
print(f"Total panel dates: {len(panel_dates)}")
print(f"Total weather dates: {len(weather_dates)}")
print(f"Missing dates ({len(missing)}):")
for d in missing:
    print(f"  {d}")
