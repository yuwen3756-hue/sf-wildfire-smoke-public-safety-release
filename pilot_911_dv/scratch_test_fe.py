import pandas as pd
import numpy as np
import statsmodels.api as sm

panel_path = "pilot_911_dv/experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/district_day_exposure_panel.csv"
df = pd.read_csv(panel_path)
df = df.dropna(subset=["total_calls"]).copy()

exposure_vars = ["is_moderate_smoke", "is_severe_smoke", "is_extreme_smoke"]
for c in exposure_vars:
    df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
df["day_of_week"] = pd.to_numeric(df["day_of_week"], errors="coerce").fillna(0).astype(int)
df["total_calls"] = pd.to_numeric(df["total_calls"], errors="coerce")

df["district_fe"] = df["district_id"].astype(str)
df["dow_fe"] = df["day_of_week"].astype(str)
df["event_fe"] = df["event_label"].astype(str)
df["event_district_fe"] = df["event_fe"] + "_" + df["district_fe"]
df["my_fe"] = df["month_year"].astype(str)

y = df["total_calls"].values.astype(float)
X_main = df[exposure_vars].values.astype(float)

# Dummies
ed_dummies = pd.get_dummies(df["event_district_fe"], prefix="ed", drop_first=True).values.astype(float)
dow_dummies = pd.get_dummies(df["dow_fe"], prefix="dow", drop_first=True).values.astype(float)
my_dummies = pd.get_dummies(df["my_fe"], prefix="my", drop_first=True).values.astype(float)

X_full = np.column_stack([X_main, ed_dummies, dow_dummies, my_dummies])
X_full = sm.add_constant(X_full.astype(float))

model = sm.OLS(y, X_full).fit()

clusters = df["date"].values
cluster_ids = pd.Series(clusters).factorize()[0]
model_c = model.get_robustcov_results(cov_type="cluster", groups=cluster_ids)

print("Expanded Model Results:")
print("Moderate:", model_c.params[1], "p=", model_c.pvalues[1])
print("Severe:", model_c.params[2], "p=", model_c.pvalues[2])
print("Extreme:", model_c.params[3], "p=", model_c.pvalues[3])
print("R2 adj:", model_c.rsquared_adj)
