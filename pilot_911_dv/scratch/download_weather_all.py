import urllib.request
import json
from pathlib import Path

url = "https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00023234&startDate=2017-01-01&endDate=2021-12-31&dataTypes=TMAX,TMIN,PRCP,AWND&format=json"
print("Requesting NOAA API for 2017-2021...")
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as response:
        data = response.read().decode('utf-8')
        records = json.loads(data)
        print(f"Successfully retrieved {len(records)} records.")
except Exception as e:
    print(f"Error: {e}")
    import sys
    sys.exit(1)

# Split by year and save
records_by_year = {}
for r in records:
    date_str = r.get("DATE", "")
    if not date_str:
        continue
    year = date_str.split("-")[0]
    records_by_year.setdefault(year, []).append(r)

base_dir = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\source_data\noaa_weather\USW00023234")

# Save all years from 2017 to 2021
target_years = ["2017", "2018", "2019", "2020", "2021"]
for y in target_years:
    if y in records_by_year:
        year_dir = base_dir / y
        year_dir.mkdir(parents=True, exist_ok=True)
        file_path = year_dir / "USW00023234.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(records_by_year[y], f, indent=2)
        print(f"Saved {len(records_by_year[y])} records for {y} to {file_path}")
    else:
        print(f"Warning: No records found for year {y}")
