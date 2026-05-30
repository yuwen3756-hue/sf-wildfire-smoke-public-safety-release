import pandas as pd
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parents[2]

files_to_inspect = {
    "orange_sky_first_order_labels_hashed_no_text": PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset" / "data" / "processed" / "orange_sky_first_order_labels_hashed_no_text.csv",
    "micro_record_panel_hashed_no_text": PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload" / "data" / "processed" / "micro_record_panel_hashed_no_text.csv",
    "historical_event_registry_recurrence": PROJECT_ROOT / "experiments" / "sf_historical_smoke_recurrence_2017_2024" / "data" / "processed" / "historical_event_registry.csv",
    "historical_event_registry_validity": PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2" / "data" / "processed" / "historical_event_registry.csv",
    "text_availability_diagnostics": PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2" / "data" / "processed" / "text_availability_diagnostics.csv",
}

output = []

for name, path in files_to_inspect.items():
    if not path.exists():
        output.append(f"File {name} does not exist at {path}")
        continue
    try:
        df = pd.read_csv(path, nrows=5)
        full_df = pd.read_csv(path)
        output.append(f"=== {name} ===")
        output.append(f"Path: {path.relative_to(PROJECT_ROOT)}")
        output.append(f"Shape: {full_df.shape}")
        output.append(f"Columns: {list(full_df.columns)}")
        
        # Look at value counts for categorical columns if they exist
        for col in ["source_window", "first_order_class", "dv_nlp_label", "reallocation_applied"]:
            if col in full_df.columns:
                counts = full_df[col].value_counts(dropna=False).to_dict()
                output.append(f"Value counts for {col}: {counts}")
        output.append("\nSample rows:")
        output.append(df.to_string())
        output.append("-" * 40 + "\n")
    except Exception as e:
        output.append(f"Error reading {name}: {e}\n")

inspect_result_path = PROJECT_ROOT / "agent_runs" / "2026-05-28_163037_antigravity_scope_mismatch_beland_threshold_audit" / "data_inspection_summary.txt"
inspect_result_path.parent.mkdir(parents=True, exist_ok=True)
inspect_result_path.write_text("\n".join(output), encoding="utf-8")
print(f"Inspection summary saved to {inspect_result_path}")
