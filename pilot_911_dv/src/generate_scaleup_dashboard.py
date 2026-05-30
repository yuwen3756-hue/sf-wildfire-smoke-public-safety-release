#!/usr/bin/env python3
"""
September 2020 Orange Sky First-Order NLP Dataset - Real-time Scale-up Dashboard.
Reads the active cache JSONL in real-time, joins with CAD metadata, and generates
a beautiful, clean Markdown dashboard at reports/scaleup_dashboard.md.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"
SOURCE_SOC_DIR = PROJECT_ROOT / "source_data" / "socrata" / "sf_2zdj-bwza"
CACHE_PATH = EXPERIMENT_DIR / "metadata" / "orange_sky_first_order_classification_cache_no_text_v0_2.jsonl"
DASHBOARD_PATH = EXPERIMENT_DIR / "reports" / "scaleup_dashboard.md"

EVENT_START = pd.Timestamp("2020-09-10")
EVENT_END = pd.Timestamp("2020-09-15")
PRE_EVENT_START = pd.Timestamp("2020-08-11")
PRE_EVENT_END = pd.Timestamp("2020-09-09")
POST_EVENT_START = pd.Timestamp("2020-09-16")
POST_EVENT_END = pd.Timestamp("2020-10-15")
CONTROL_START = pd.Timestamp("2020-08-01")
CONTROL_END = pd.Timestamp("2020-10-31")

DOW_CONTROL_DATES = {"2020-08-10", "2020-08-11", "2020-08-13", "2020-08-14", "2020-08-15", "2020-08-16"}
HASH_SALT = "pilot_911_dv_orange_sky_first_order_v0_1"

def safe_hash(value: str) -> str:
    import hashlib
    raw = f"{HASH_SALT}|{value}".encode("utf-8", errors="replace")
    return hashlib.sha256(raw).hexdigest()[:24]

def assign_source_window(date: pd.Timestamp) -> str | None:
    if pd.isna(date):
        return None
    if EVENT_START <= date <= EVENT_END:
        return "event"
    elif PRE_EVENT_START <= date <= PRE_EVENT_END:
        return "pre_30"
    elif POST_EVENT_START <= date <= POST_EVENT_END:
        return "post_30"
    elif CONTROL_START <= date <= CONTROL_END:
        if not (EVENT_START <= date <= EVENT_END) and not (PRE_EVENT_START <= date <= PRE_EVENT_END) and not (POST_EVENT_START <= date <= POST_EVENT_END):
            return "seasonal_non_event_control"
    return None

def load_source_cad_data() -> pd.DataFrame:
    frames = []
    for path in sorted(SOURCE_SOC_DIR.glob("2020/calls_2020*.json")):
        try:
            df = pd.read_json(path, convert_dates=False)
            if len(df) == 0:
                continue
            frames.append(df)
        except ValueError:
            continue
    if not frames:
        raise RuntimeError("No cached SF Socrata CAD files found for 2020.")
    df = pd.concat(frames, ignore_index=True)
    if "cad_number" in df.columns:
        df = df.drop_duplicates(subset=["cad_number"]).copy()
    else:
        df = df.drop_duplicates().copy()
    return df

def generate_dashboard(metadata: dict[str, dict[str, Any]], total_eligible: int) -> None:
    if not CACHE_PATH.exists():
        print(f"Waiting for cache file at {CACHE_PATH}...")
        return

    # Load cache records
    cache_records = []
    with CACHE_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    cache_records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    total_classified = len(cache_records)
    if total_classified == 0:
        print("Cache file is empty.")
        return

    # Compute metrics
    success_count = 0
    fallback_default_count = 0
    empty_model_content_count = 0
    other_error_count = 0
    
    first_order_classes = {}
    dv_nlp_labels = {}
    matched_control_count = 0
    source_windows = {}
    text_lengths = []

    for rec in cache_records:
        rid = rec["record_id_hash"]
        status = rec.get("parse_status", "success")
        
        if status == "success":
            success_count += 1
        elif status == "fallback_default":
            fallback_default_count += 1
        elif status == "empty_model_content":
            empty_model_content_count += 1
        else:
            other_error_count += 1

        # Class counts
        cls = rec.get("first_order_class", "unclassifiable_code_context")
        first_order_classes[cls] = first_order_classes.get(cls, 0) + 1

        # DV labels
        dv = rec.get("dv_nlp_label", "not_classifiable")
        dv_nlp_labels[dv] = dv_nlp_labels.get(dv, 0) + 1

        # Join CAD metadata
        meta = metadata.get(rid)
        if meta:
            win = meta["source_window"]
            if win:
                source_windows[win] = source_windows.get(win, 0) + 1
            if meta["matched_control_6day"] == 1:
                matched_control_count += 1
            txt = meta["classification_text"]
            if txt:
                text_lengths.append(len(txt))

    pct_complete = (total_classified / total_eligible) * 100
    error_count = fallback_default_count + empty_model_content_count + other_error_count
    overall_error_rate = (error_count / total_classified) * 100

    # Text length stats
    if text_lengths:
        mean_len = float(np.mean(text_lengths))
        median_len = float(np.median(text_lengths))
        max_len = int(np.max(text_lengths))
        text_present_rate = 100.0
    else:
        mean_len = 0.0
        median_len = 0.0
        max_len = 0
        text_present_rate = 0.0

    # Sort distributions
    sorted_classes = sorted(first_order_classes.items(), key=lambda x: x[1], reverse=True)
    sorted_dv = sorted(dv_nlp_labels.items(), key=lambda x: x[1], reverse=True)
    sorted_windows = sorted(source_windows.items(), key=lambda x: x[1], reverse=True)

    # Construct Markdown content (strictly Obsidian-friendly math)
    progress_bar_len = 30
    filled_len = int(round(progress_bar_len * total_classified / total_eligible))
    bar = "█" * filled_len + "░" * (progress_bar_len - filled_len)

    md = f"""# Real-time Scale-up Monitor: September 2020 Orange Sky NLP Dataset

## 1. Execution Progress

```text
Progress: |{bar}| {total_classified}/{total_eligible} records ({pct_complete:.2f}%)
```

- **Last Updated (UTC)**: `{pd.Timestamp.now(tz='UTC').isoformat()}`
- **Cache File**: `orange_sky_first_order_classification_cache_no_text_v0_2.jsonl`
- **Total Eligible Source Records**: ${total_eligible}$
- **Total Classified Records**: ${total_classified}$
- **Remaining Records**: ${total_eligible - total_classified}$

---

## 2. API Status & Fallback Analytics

| Parse Status | Count | Proportion |
|--------------|-------|------------|
| `success` | ${success_count}$ | ${success_count / total_classified * 100:.2f}\\%$ |
| `fallback_default` | ${fallback_default_count}$ | ${fallback_default_count / total_classified * 100:.2f}\\%$ |
| `empty_model_content` | ${empty_model_content_count}$ | ${empty_model_content_count / total_classified * 100:.2f}\\%$ |
| `other_error` | ${other_error_count}$ | ${other_error_count / total_classified * 100:.2f}\\%$ |

- **Total Fallbacks/Errors**: ${error_count}$
- **Overall Fallback/Error Rate**: ${overall_error_rate:.2f}\\%$ (Threshold: $\\le 2.0\\%$)
- **API Health**: {"🟢 HEALTHY" if overall_error_rate <= 2.0 else "🔴 ALERT: FALLBACK RATE EXCEEDS 2%"}

---

## 3. First-Order Operational Class Distribution

| Operational Class | Classified Count | Proportion |
|-------------------|------------------|------------|
"""
    for cls, count in sorted_classes:
        md += f"| `{cls}` | ${count}$ | ${count / total_classified * 100:.2f}\\%$ |\n"

    md += f"""
---

## 4. Secondary DV Label Distribution

| DV NLP Label | Classified Count | Proportion |
|--------------|------------------|------------|
"""
    for dv, count in sorted_dv:
        md += f"| `{dv}` | ${count}$ | ${count / total_classified * 100:.2f}\\%$ |\n"

    md += f"""
---

## 5. Window & Matched-Control Analytics

- **Source Window Partitioning**:
"""
    for win, count in sorted_windows:
        md += f"  - `{win}`: ${count}$ records (${count / total_classified * 100:.2f}\\%$)\n"

    md += f"""- **Matched-Control Overlay**:
  - `matched_control_6day` indicator present: ${matched_control_count}$ records (${matched_control_count / total_classified * 100:.2f}\\%$)

---

## 6. Classifier Input Richness

- **Text Present Rate**: ${text_present_rate:.2f}\\%$
- **Classification Note Lengths**:
  - **Mean**: ${mean_len:.2f}$ characters
  - **Median**: ${median_len:.1f}$ characters
  - **Max**: ${max_len}$ characters
"""

    DASHBOARD_PATH.write_text(md, encoding="utf-8")
    print(f"Updated dashboard at: {DASHBOARD_PATH} ({total_classified}/{total_eligible})")

def main() -> int:
    parser = argparse.ArgumentParser(description="Real-time Scale-up Dashboard Generator")
    parser.add_argument("--loop", action="store_true", help="Run continuously in a loop")
    parser.add_argument("--interval", type=int, default=10, help="Refresh interval in seconds (default: 10)")
    args = parser.parse_args()

    print("Loading CAD metadata once for fast lookups...")
    try:
        source_df = load_source_cad_data()
    except Exception as exc:
        print(f"Failed to load Socrata source CAD: {exc}")
        return 1

    # Pre-parse date & assign window
    if "received_datetime" in source_df.columns:
        source_df["date"] = pd.to_datetime(source_df["received_datetime"]).dt.normalize()
    elif "call_date" in source_df.columns:
        source_df["date"] = pd.to_datetime(source_df["call_date"]).dt.normalize()
    else:
        source_df["date"] = pd.NaT

    source_df["record_id_hash"] = source_df.get("cad_number", pd.Series(source_df.index, index=source_df.index)).astype(str).apply(safe_hash)

    # Reconstruct note text
    note_cols = []
    for col in ["call_type_original_notes", "call_type_final_notes"]:
        if col in source_df.columns:
            s = source_df[col].where(source_df[col].notna(), "").astype(str).str.strip()
            s = s.mask(s.str.lower().isin({"", "nan", "none"}), "")
            note_cols.append(s)
            
    if note_cols:
        text_s = note_cols[0]
        for extra in note_cols[1:]:
            text_s = np.where((text_s != "") & (extra != ""), text_s + " | " + extra, text_s + extra)
        text_s = pd.Series(text_s, index=source_df.index).astype(str)
        text = text_s.mask(text_s == "", None)
    else:
        text = pd.Series(None, index=source_df.index)

    source_df["text_available"] = text.notna().astype(int)
    source_df["classification_text"] = text
    source_df["source_window"] = source_df["date"].apply(assign_source_window)

    source_df["matched_control_6day"] = 0
    valid_dates = source_df["date"].notna()
    source_df.loc[valid_dates, "matched_control_6day"] = source_df.loc[valid_dates, "date"].dt.strftime("%Y-%m-%d").isin(DOW_CONTROL_DATES).astype(int)

    # Filter to eligible records
    eligible_source = source_df[source_df["source_window"].notna() & (source_df["text_available"] == 1)].copy()
    total_eligible = len(eligible_source)

    # Convert to lookup dict
    metadata = {}
    for idx, row in eligible_source.iterrows():
        metadata[row["record_id_hash"]] = {
            "source_window": row["source_window"],
            "matched_control_6day": row["matched_control_6day"],
            "classification_text": row["classification_text"]
        }

    print(f"CAD metadata loaded: {len(metadata)} eligible records index built.")

    # Main dashboard update loop
    DASHBOARD_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    if args.loop:
        print(f"Monitoring active cache in loop every {args.interval}s. Press Ctrl+C to exit.")
        try:
            while True:
                generate_dashboard(metadata, total_eligible)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nExiting monitor.")
    else:
        generate_dashboard(metadata, total_eligible)

    return 0

if __name__ == "__main__":
    sys.exit(main())
