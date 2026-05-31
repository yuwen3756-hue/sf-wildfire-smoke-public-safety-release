import pandas as pd, os
PKG = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "release_packages", "sf_wildfire_smoke_public_safety_aqi"))

rob = pd.read_csv(os.path.join(PKG, "outputs/smoke_aqi_robustness_coefficients.csv"))
print("Model families:", rob["model_family"].unique().tolist())
print("Outcomes:", rob["outcome"].unique().tolist())

# Model A Date - total_calls (primary)
m_a = rob[(rob["model_id"] == "model_a_date") & (rob["outcome"] == "total_calls")]
print("\nModel A Date - total_calls:")
print(m_a[["variable", "coefficient", "p_value"]].to_string())

# Look for incident/total outcomes for PD Incidents
inc = rob[rob["outcome"].str.contains("incident|total", case=False)]
if len(inc) > 0:
    for model in inc["model_id"].unique():
        sub = inc[inc["model_id"] == model]
        for outcome in sub["outcome"].unique():
            s2 = sub[sub["outcome"] == outcome]
            severe = s2[s2["variable"].str.contains("severe", case=False)]
            extreme = s2[s2["variable"].str.contains("extreme", case=False)]
            if len(severe) > 0:
                r = severe.iloc[0]
                print(f"\n  {model} | {outcome} | severe: coef={r['coefficient']:.4f}, p={r['p_value']:.4f}")
            if len(extreme) > 0:
                r = extreme.iloc[0]
                print(f"  {model} | {outcome} | extreme: coef={r['coefficient']:.4f}, p={r['p_value']:.4f}")

# Check for workload v3 output
wi_path = os.path.join(PKG, "outputs/workload_v3_fullcad_v03_by_window.csv")
print(f"\nWorkload v3 file exists: {os.path.exists(wi_path)}")

# List all output files
out_dir = os.path.join(PKG, "outputs")
print(f"\nAll output files: {os.listdir(out_dir)}")