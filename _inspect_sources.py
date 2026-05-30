#!/usr/bin/env python3
"""Inspect source data structures for the unclassifiable secondary analysis."""
import json
import pandas as pd
from pathlib import Path

BASE = Path("pilot_911_dv")

# --- CAD JSON structure ---
cad_file = BASE / "source_data/socrata/sf_2zdj-bwza/2020/calls_2020-08-01_2020-10-15.json"
with open(cad_file, "r") as f:
    data = json.load(f)
if isinstance(data, list):
    print("=== CAD JSON ===")
    print(f"Total records: {len(data)}")
    print(f"Keys: {list(data[0].keys())}")
    print("Sample row (truncated values):")
    for k, v in data[0].items():
        print(f"  {k}: {str(v)[:100]}")
    # Find cad_number key
    if "cad_number" in data[0]:
        print(f"Sample cad_number: {data[0]['cad_number']}")
    elif "cad_number" not in data[0]:
        # look for any ID field
        for k in data[0].keys():
            if 'id' in k.lower() or 'number' in k.lower() or 'cad' in k.lower():
                print(f"Possible ID field: {k} = {data[0][k]}")
else:
    print(f"CAD JSON is dict, keys: {list(data.keys())[:20]}")

# --- RIPA JSON structure ---
ripa_file = BASE / "source_data/socrata/sf_ubqf-aqzw/raw_window_september_2020_orange_sky.json"
with open(ripa_file, "r") as f:
    data2 = json.load(f)
if isinstance(data2, list):
    print("\n=== RIPA JSON ===")
    print(f"Total records: {len(data2)}")
    print(f"Keys: {list(data2[0].keys())}")
    print("Sample row (truncated values):")
    for k, v in data2[0].items():
        print(f"  {k}: {str(v)[:100]}")
else:
    print(f"\nRIPA JSON is dict, keys: {list(data2.keys())[:20]}")

# --- Police Call Types CSV ---
codes_file = BASE / "source_data/socrata/Code_Dictionary/Police_Call_Types_20260529.csv"
df_codes = pd.read_csv(codes_file)
print("\n=== Police Call Types CSV ===")
print(f"Columns: {list(df_codes.columns)}")
print(f"Rows: {len(df_codes)}")
print(f"Unique call_type entries: {df_codes['call_type'].nunique()}")
print(f"Sample call_type values: {df_codes['call_type'].head(20).tolist()}")
print(f"Unique priorities: {df_codes['priority'].unique()}")

# --- SDCS Lookup Excel ---
import openpyxl
xls_path = BASE / "source_data/socrata/Code_Dictionary/sdcs-look-up-table-2023.v2.xlsx"
wb = openpyxl.load_workbook(xls_path)
print(f"\n=== SDCS Lookup Excel ===")
print(f"Sheet names: {wb.sheetnames}")
for sheet_name in wb.sheetnames:
    ws = wb[sheet_name]
    print(f"\nSheet '{sheet_name}': {ws.max_row} rows x {ws.max_column} cols")
    # Print header row
    headers = [cell.value for cell in ws[1]]
    print(f"  Headers: {headers}")
    # Print first 3 data rows
    for row_idx in range(2, min(5, ws.max_row + 1)):
        row_data = {headers[i]: ws.cell(row=row_idx, column=i+1).value for i in range(len(headers))}
        print(f"  Row {row_idx}: {row_data}")