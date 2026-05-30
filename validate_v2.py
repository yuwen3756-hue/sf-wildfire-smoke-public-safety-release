#!/usr/bin/env python3
"""Validate build_sf_smoke_dv_validity_v2.py - test imports and core functions."""
import sys
sys.path.insert(0, r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic")

# Test 1: Can import the module
print("Test 1: Importing build_sf_smoke_dv_validity_v2...")
try:
    import pilot_911_dv.src.build_sf_smoke_dv_validity_v2 as v2
    print("  PASS: Module imported successfully")
except Exception as e:
    print(f"  FAIL: Import error: {e}")
    sys.exit(1)

# Test 2: Check all expected functions exist
print("\nTest 2: Checking expected functions...")
expected = [
    'download_epa_aqi_data', 'load_epa_aqi_sf', 'download_cad_window',
    'process_cad_dataframe', 'build_daily_panel', 'identify_smoke_events',
    'add_known_events', 'compute_text_availability_diagnostics',
    'compute_all_text_availability_diagnostics', 'compute_vscore',
    'compute_rolling_placebo_vscores', 'compute_calendar_placebo',
    'generate_plots', 'write_memo', 'write_readme', 'main'
]
for fn in expected:
    if hasattr(v2, fn):
        print(f"  PASS: {fn}")
    else:
        print(f"  FAIL: {fn} not found")

# Test 3: Test classify_text function
print("\nTest 3: Testing classify_text...")
test_cases = [
    ("Domestic violence incident", True, False),
    ("Husband and wife argument", True, False),
    ("RO violation - restraining order", False, True),
    ("Traffic accident", False, False),
    (None, False, False),
    ("", False, False),
]
all_pass = True
for text, exp_dv, exp_ro in test_cases:
    result = v2.classify_text(text)
    if result["dv_notes_flag"] != exp_dv:
        print(f"  FAIL: classify_text({text!r}) dv={result['dv_notes_flag']}, expected {exp_dv}")
        all_pass = False
    if result["ro_flag"] != exp_ro:
        print(f"  FAIL: classify_text({text!r}) ro={result['ro_flag']}, expected {exp_ro}")
        all_pass = False
if all_pass:
    print("  PASS: All classify_text tests")

# Test 4: Test process_cad_dataframe with mock data
print("\nTest 4: Testing process_cad_dataframe with mock data...")
import pandas as pd
mock_data = pd.DataFrame([
    {"received_datetime": "2020-09-10T12:00:00", "call_type_original_desc": "DOMESTIC DISTURBANCE DV", 
     "call_type_original_notes": "domestic violence incident", "sensitive_call": False},
    {"received_datetime": "2020-09-10T13:00:00", "call_type_original_desc": "TRAFFIC STOP",
     "call_type_original_notes": "routine traffic stop", "sensitive_call": False},
])
processed = v2.process_cad_dataframe(mock_data)
if "dv_structured_flag" in processed.columns and "dv_notes_flag" in processed.columns:
    dv_struct = processed["dv_structured_flag"].sum()
    dv_notes = processed["dv_notes_flag"].sum()
    print(f"  PASS: Processed {len(processed)} rows, dv_structured={dv_struct}, dv_notes={dv_notes}")
else:
    print("  FAIL: Missing expected columns in processed data")

# Test 5: Test build_daily_panel
print("\nTest 5: Testing build_daily_panel...")
daily = v2.build_daily_panel(processed)
expected_cols = ["total_calls", "non_missing_notes_count", "redacted_notes_count", "notes_dv_calls",
                 "combined_dv_calls", "text_available_rate"]
for col in expected_cols:
    if col in daily.columns:
        print(f"  PASS: Column {col} present")
    else:
        print(f"  FAIL: Column {col} missing")

# Test 6: Test compute_text_availability_diagnostics
print("\nTest 6: Testing compute_text_availability_diagnostics...")
diag = v2.compute_text_availability_diagnostics(daily, "2020-09-01", "2020-09-30", pre_days=30, post_days=30)
if diag:
    print(f"  PASS: Got diagnostics keys: {list(diag.keys())[:5]}...")
else:
    print("  Note: No CAD data for 2020 window - this is expected if cache doesn't exist")

print("\n" + "="*60)
print("Validation complete!")
print("="*60)
