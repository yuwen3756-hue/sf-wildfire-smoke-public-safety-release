"""Quick inspection of EPA AQI data columns."""
import zipfile, pandas as pd

zp = "pilot_911_dv/source_data/epa_aqi/daily_aqi_by_county/2020/daily_aqi_by_county_2020.zip"
z = zipfile.ZipFile(zp)
f = z.open("daily_aqi_by_county_2020.csv")
df = pd.read_csv(f, nrows=5)
print("Columns:", list(df.columns))
print()
print("First 2 rows:")
print(df.head(2).to_string())
print()
# Search for California / San Francisco
mask = df["State Name"].str.upper().str.contains("CALIFORNIA", na=False)
print(f"CA rows in sample: {mask.sum()}")