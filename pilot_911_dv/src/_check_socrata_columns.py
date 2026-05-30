"""Quick script to discover Socrata column names."""
import requests, json, sys

for ds in ["ubqf-aqzw", "hrt5-562g", "wg3w-h783"]:
    print(f"\n{'='*40}\n{ds}\n{'='*40}")
    try:
        r = requests.get(f"https://data.sfgov.org/api/views/{ds}/columns.json", timeout=30)
        cols = r.json()
        for c in cols:
            fn = c.get("fieldName", "")
            nm = c.get("name", "")
            dt = c.get("dataTypeName", "")
            print(f"  {fn:40s} {nm:50s} {dt}")
    except Exception as e:
        print(f"  Error: {e}")