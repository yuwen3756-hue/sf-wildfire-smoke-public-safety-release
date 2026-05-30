import urllib.request
import json

url = "https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00023234&startDate=2020-08-01&endDate=2020-10-15&format=json"
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as response:
        data = json.loads(response.read().decode("utf-8"))
    
    all_keys = set()
    for r in data:
        all_keys.update(r.keys())
    print("All unique keys across all records:", sorted(list(all_keys)))
    
    # Inspect September 8 to 15 records
    print("\nRecords for Sept 8 to Sept 15:")
    for r in data:
        dt = r['DATE']
        if "2020-09-08" <= dt <= "2020-09-15":
            print(f"Date: {dt}, TMAX: {r.get('TMAX')}, AWND: {r.get('AWND')}, PRCP: {r.get('PRCP')}")
            # print all non-missing fields in r
            non_empty = {k: v for k, v in r.items() if v.strip()}
            print("  Non-empty fields:", non_empty)
except Exception as e:
    print("Error:", e)
