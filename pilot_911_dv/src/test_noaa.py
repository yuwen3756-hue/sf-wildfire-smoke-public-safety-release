import urllib.request
import json

url = "https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00023234&startDate=2020-08-01&endDate=2020-10-15&format=json"
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as response:
        data = json.loads(response.read().decode("utf-8"))
    print("Success! Retrieved", len(data), "records.")
    print("Fields in first record:", data[0].keys())
    print("Sample record:", data[0])
    # Print records with WT09 or similar smoke indicators if present
    smoke_days = [r['DATE'] for r in data if 'WT09' in r and r['WT09'] == '1']
    print("Smoke days (WT09=1):", smoke_days)
except Exception as e:
    print("Error:", e)
