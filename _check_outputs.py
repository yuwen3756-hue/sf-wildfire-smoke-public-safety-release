#!/usr/bin/env python3
"""Check experiment outputs status."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
EXP_DIR = PROJECT_ROOT / "pilot_911_dv" / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"

print("=" * 60)
print("SF Orange Sky First-Order NLP - Output Status Check")
print("=" * 60)
print(f"\nExperiment directory: {EXP_DIR}")
print(f"Exists: {EXP_DIR.exists()}")

if EXP_DIR.exists():
    print("\nDirectory structure:")
    for item in sorted(EXP_DIR.rglob("*")):
        if item.is_file():
            rel = item.relative_to(EXP_DIR)
            print(f"  {rel}")
    
    # Check for output files
    outputs_dir = EXP_DIR / "outputs"
    metadata_dir = EXP_DIR / "metadata"
    data_processed = EXP_DIR / "data" / "processed"
    
    print("\n" + "-" * 40)
    print("Key outputs status:")
    
    files_to_check = [
        outputs_dir / "orange_sky_first_order_class_counts.csv",
        outputs_dir / "orange_sky_first_order_by_window.csv",
        outputs_dir / "orange_sky_first_order_dv_crosswalk.csv",
        outputs_dir / "orange_sky_classification_coverage.csv",
        outputs_dir / "intermediate_first_order_class_counts_by_stage.csv",
        outputs_dir / "intermediate_classification_coverage_by_stage.csv",
        metadata_dir / "orange_sky_first_order_classification_cache_no_text.jsonl",
        metadata_dir / "classification_progress.json",
        data_processed / "orange_sky_first_order_labels_hashed_no_text.csv",
    ]
    
    for f in files_to_check:
        status = "EXISTS" if f.exists() else "MISSING"
        print(f"  [{status}] {f.name}")
    
    # Count cache entries if exists
    cache_file = metadata_dir / "orange_sky_first_order_classification_cache_no_text.jsonl"
    if cache_file.exists():
        with open(cache_file, "r") as fh:
            lines = fh.readlines()
        print(f"\nCache entries: {len(lines)}")
else:
    print("\nExperiment directory not found!")

print("\n" + "=" * 60)
