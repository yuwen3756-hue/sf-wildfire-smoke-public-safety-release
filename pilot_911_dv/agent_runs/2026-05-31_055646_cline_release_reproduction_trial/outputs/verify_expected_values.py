"""One-off verification script for expected non-NLP values."""
import pandas as pd
import json, sys, os

PKG = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                   "release_packages", "sf_wildfire_smoke_public_safety_aqi")
PKG = os.path.normpath(PKG)

results = []

def check(label, expected, found, source, tol=0.5):
    ok = abs(found - expected) <= tol if found is not None else False
    status = "PASS" if ok else "FAIL"
    results.append((label, expected, round(found, 4) if found is not None else "N/A", source, status))
    print(f"  [{status}] {label}: expected={expected}, found={found}, source={source}")

# --- Record counts ---
v02 = pd.read_csv(os.path.join(PKG, "data/processed/orange_sky_first_order_labels_hashed_no_text.csv"))
check("v0.2 text-available records", 43222, len(v02), "orange_sky_first_order_labels_hashed_no_text.csv", tol=0)

v03 = pd.read_csv(os.path.join(PKG, "data/processed/orange_sky_first_order_labels_v0_3.csv"))
check("v0.3 full CAD records", 155341, len(v03), "orange_sky_first_order_labels_v0_3.csv", tol=0)

missing_text = v03[v03["classification_source"].str.contains("dictionary|fallback", case=False, na=False)] if "classification_source" in v03.columns else None
if missing_text is not None:
    check("v0.3 missing-text/dictionary-fallback records", 112119, len(missing_text), "v0.3 classification_source=dictionary*", tol=500)
else:
    results.append(("v0.3 missing-text records", 112119, "N/A - no classification_source col", "v0.3", "SKIP"))
    print("  [SKIP] v0.3 missing-text: classification_source column not found")

# --- Panel row counts ---
panel = pd.read_csv(os.path.join(PKG, "data/processed/district_day_exposure_panel.csv"))
check("Panel rows (Tier A denominator)", 155341, len(panel), "district_day_exposure_panel.csv", tol=500)

# Tier B: rows with non-null text-based classification
if "notes_nonmissing_rate" in panel.columns:
    tier_b = panel[panel["notes_nonmissing_rate"].notna() & (panel["notes_nonmissing_rate"] > 0)]
    check("Tier B denominator", 122690, len(tier_b), "panel notes_nonmissing_rate > 0", tol=500)
else:
    results.append(("Tier B denominator", 122690, "N/A - no notes_nonmissing_rate", "panel", "SKIP"))

# --- Workload Index v3 (Orange Sky) ---
wi_path = os.path.join(PKG, "outputs/workload_v3_fullcad_v03_by_window.csv")
if os.path.exists(wi_path):
    wi = pd.read_csv(wi_path)
    # Event composite workload index
    if "composite_z" in wi.columns:
        event_row = wi[wi.get("window", wi.get("period", pd.Series(dtype=str))) == "event"]
        if len(event_row) > 0:
            check("Event composite workload index (Tier B)", 0.057, event_row["composite_z"].values[0], "workload_v3_fullcad_v03_by_window.csv", tol=0.05)
    else:
        print(f"  [SKIP] Workload: columns are {list(wi.columns)[:10]}")
        results.append(("Event composite workload index", 0.057, f"columns: {list(wi.columns)[:5]}", wi_path, "SKIP"))
else:
    print(f"  [SKIP] {wi_path} not found")
    results.append(("Workload Index v3", 0.057, "FILE NOT FOUND", wi_path, "FAIL"))

# --- Regression coefficients ---
reg_path = os.path.join(PKG, "outputs/regression_coefficients_primary.csv")
if os.path.exists(reg_path):
    reg = pd.read_csv(reg_path)
    print(f"\n  Primary regression columns: {list(reg.columns)}")
    print(f"  First 5 rows:\n{reg.head().to_string()}\n")
    
    # Look for AQI/severe smoke coefficient
    for _, row in reg.iterrows():
        label = str(row.get("variable", row.get("term", row.get("Unnamed: 0", ""))))
        coef = row.get("coefficient", row.get("coef", row.get("Estimate", None)))
        if coef is None:
            continue
        if "severe" in label.lower() or "aqi_151_200" in label.lower() or "151" in label:
            check("Severe smoke CAD coefficient", -7.36, float(coef), reg_path, tol=1.0)
        if "extreme" in label.lower() or "aqi_200" in label.lower() or ">200" in label:
            check("Extreme smoke CAD coefficient", -9.36, float(coef), reg_path, tol=1.0)
else:
    print(f"  [FAIL] {reg_path} not found")
    results.append(("Primary regression coefficients", "N/A", "FILE NOT FOUND", reg_path, "FAIL"))

# --- Robustness coefficients ---
rob_path = os.path.join(PKG, "outputs/smoke_aqi_robustness_coefficients.csv")
if os.path.exists(rob_path):
    rob = pd.read_csv(rob_path)
    print(f"  Robustness columns: {list(rob.columns)}")
    print(f"  First 5 rows:\n{rob.head().to_string()}\n")
else:
    print(f"  [FAIL] {rob_path} not found")

# --- Summary ---
print("\n" + "="*60)
print("RESULTS SUMMARY")
print("="*60)
passed = sum(1 for r in results if r[4] == "PASS")
failed = sum(1 for r in results if r[4] == "FAIL")
skipped = sum(1 for r in results if r[4] == "SKIP")
print(f"  PASS: {passed}, FAIL: {failed}, SKIP: {skipped}")
print(f"  Total checks: {len(results)}")