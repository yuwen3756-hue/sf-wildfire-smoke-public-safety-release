"""Debug daily panel building."""
import pandas as pd
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

df = pd.read_json(r"C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\source_data\socrata\sf_2zdj-bwza\2020\calls_2020-08-01_2020-10-15.json")
print(f"Raw rows: {len(df)}")
print(f"Columns: {list(df.columns)}")

# Normalize date
df["date"] = pd.to_datetime(df["received_datetime"]).dt.normalize()
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
print(f"Unique dates: {df['date'].nunique()}")

# Groupby
daily = df.groupby("date").agg(
    total_calls=("date", "size"),
).reset_index()
print(f"Daily rows (groupby): {len(daily)}")

# Build full date range
dr = pd.date_range(start=df["date"].min(), end=df["date"].max(), freq="D")
print(f"Full date range: {len(dr)} days")
print(f"Date range: {dr[0]} to {dr[-1]}")

# Reindex
daily = daily.set_index("date").reindex(dr).reset_index()
daily = daily.rename(columns={"index": "date"})
print(f"Final rows: {len(daily)}")