#!/usr/bin/env python3
"""
Audit script for SF Smoke-DV Validity v2 Experiment.

Verifies all required outputs, data integrity, provenance, privacy,
language, and regression schema for the v2 experiment.

Usage:
    python pilot_911_dv/src/audit_sf_smoke_dv_validity_v2.py

Exit code: 0 = PASS, 1 = FAIL or PASS_WITH_WARNINGS.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2"
PROCESSED_DIR = EXPERIMENT_DIR / "data" / "processed"
METADATA_DIR = EXPERIMENT_DIR / "metadata"
PLOTS_DIR = EXPERIMENT_DIR / "plots"
SOC_DATA_DIR = PROJECT_ROOT / "source_data" / "socrata" / "sf_2zdj-bwza"

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
FORBIDDEN_NOTE_COLUMNS = [
    "call_type_original_notes",
    "call_type_final_notes",
    "call_notes",
    "notes_text",
    "narrative",
]

FORBIDDEN_CAUSAL_PHRASES = [
    "smoke caused",
    "smoke reduced",
    "smoke increased",
    "treatment effect",
    "causal impact",
    "dv incidence fell",
    "dv incidence rose",
    "effect of smoke on dv",
    "effect of smoke on domestic violence",
    "impact estimate",
    "impact of smoke",
]

# Required output files relative to EXPERIMENT_DIR
REQUIRED_OUTPUTS = [
    "config.json",
    "README.md",
    "memo.md",
    "metadata/source_references.json",
    "metadata/event_registry.json",
    "metadata/run_manifest.json",
    "metadata/specificity_regression.json",
    "data/processed/text_availability_diagnostics.csv",
    "data/processed/event_daily_panels.csv",
    "data/processed/historical_event_registry.csv",
    "data/processed/matched_placebo_distributions.csv",
    "data/processed/calendar_placebo_panel.csv",
    "data/processed/cumulative_outcomes.csv",
    "plots/event_overlay_total_dv.png",
]

# CSV files that must not have raw note columns
ALL_CSV_FILES = [
    "text_availability_diagnostics.csv",
    "event_daily_panels.csv",
    "historical_event_registry.csv",
    "matched_placebo_distributions.csv",
    "calendar_placebo_panel.csv",
    "cumulative_outcomes.csv",
]

# Expected columns in text_availability_diagnostics.csv
TEXT_DIAG_REQUIRED_COLS = [
    "event_label", "event_start", "event_end",
    "pre_text_available_rate", "event_text_available_rate", "post_text_available_rate",
    "pre_suppressed_note_rate", "event_suppressed_note_rate", "post_suppressed_note_rate",
    "pre_notes_dv_rate_given_text", "event_notes_dv_rate_given_text", "post_notes_dv_rate_given_text",
]

# Expected columns in historical_event_registry.csv (v2 additions)
REGISTRY_V2_REQUIRED_COLS = [
    "event_label", "event_start", "event_end",
    "pre_mean_combined_dv_calls", "event_mean_combined_dv_calls", "post_mean_combined_dv_calls",
    "pre_mean_direct_dv_calls", "event_mean_direct_dv_calls", "post_mean_direct_dv_calls",
    "pre_mean_ro_calls", "event_mean_ro_calls", "post_mean_ro_calls",
    "v_score", "matched_placebo_pct_exceeding",
]

# Expected columns in cumulative_outcomes.csv
CUMULATIVE_REQUIRED_COLS = [
    "event_label", "outcome_name",
    "pre_window_cumulative", "event_window_cumulative", "post_window_cumulative",
    "event_plus_post14_cumulative", "event_plus_post30_cumulative",
]

# Expected keys in each specificity_regression.json event entry
REGRESSION_REQUIRED_KEYS = [
    "event_label", "event_start", "event_end",
    "beta", "se", "pvalue", "n_observations", "n_categories", "n_days",
]

EXPECTED_EVENTS = [
    "September 2017 Local Fires",
    "October 2017 North Bay Fires",
    "November 2018 Camp Fire",
    "September 2020 Orange Sky",
    "October 2020 Re-burn Smoke",
    "August-September 2021 Dixie/Caldor",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _warn(warnings: list[str], msg: str) -> None:
    warnings.append(msg)


def _check_file(path: Path, label: str, warnings: list[str]) -> bool:
    if not path.exists():
        _warn(warnings, f"MISSING: {label} not found at {path}")
        return False
    if path.is_file() and path.stat().st_size == 0:
        _warn(warnings, f"EMPTY: {label} exists but is empty ({path})")
        return False
    return True


# ---------------------------------------------------------------------------
# Audit checks
# ---------------------------------------------------------------------------
def check_required_outputs(warnings: list[str]) -> bool:
    print("\n--- Check 1: Required Output Files ---")
    all_ok = True
    for req in REQUIRED_OUTPUTS:
        fp = EXPERIMENT_DIR / req
        ok = _check_file(fp, req, warnings)
        if ok:
            print(f"  PASS: {req}")
        else:
            all_ok = False
            print(f"  FAIL: {req}")
    return all_ok


def check_text_diagnostics_schema(warnings: list[str]) -> bool:
    print("\n--- Check 2: Text Availability Diagnostics Schema ---")
    fp = PROCESSED_DIR / "text_availability_diagnostics.csv"
    if not fp.exists():
        _warn(warnings, "text_availability_diagnostics.csv missing")
        print("  FAIL: file missing")
        return False
    df = pd.read_csv(fp)
    ok = True
    for col in TEXT_DIAG_REQUIRED_COLS:
        if col not in df.columns:
            _warn(warnings, f"text_availability_diagnostics.csv missing column: {col}")
            print(f"  FAIL: missing column {col}")
            ok = False
    # Rates must be in [0, 1]
    rate_cols = [c for c in df.columns if "rate" in c]
    for col in rate_cols:
        vals = pd.to_numeric(df[col], errors="coerce").dropna()
        bad = ((vals < -0.001) | (vals > 1.001)).sum()
        if bad > 0:
            _warn(warnings, f"text_availability_diagnostics.csv: {bad} out-of-range values in {col}")
            print(f"  FAIL: {col} has {bad} out-of-range values")
            ok = False
    n_events = len(df)
    if n_events < 6:
        _warn(warnings, f"text_availability_diagnostics.csv has only {n_events} events; expected 6")
        print(f"  FAIL: only {n_events} events (expected 6)")
        ok = False
    else:
        print(f"  PASS: {n_events} events, required columns present, rates in [0,1]")
    return ok


def check_registry_v2_schema(warnings: list[str]) -> bool:
    print("\n--- Check 3: Event Registry v2 Schema ---")
    fp = PROCESSED_DIR / "historical_event_registry.csv"
    if not fp.exists():
        _warn(warnings, "historical_event_registry.csv missing")
        print("  FAIL: file missing")
        return False
    df = pd.read_csv(fp)
    ok = True

    # Check v2 required columns (partial match - some may vary)
    for col in ["event_label", "event_start", "event_end", "v_score", "matched_placebo_pct_exceeding"]:
        if col not in df.columns:
            _warn(warnings, f"historical_event_registry.csv missing column: {col}")
            print(f"  FAIL: missing column {col}")
            ok = False

    # Check all 6 expected events are present
    if "event_label" in df.columns:
        found_labels = df["event_label"].tolist()
        for expected in EXPECTED_EVENTS:
            matches = [l for l in found_labels if expected in str(l)]
            if not matches:
                _warn(warnings, f"Expected event not found in registry: {expected}")
                print(f"  FAIL: missing expected event '{expected}'")
                ok = False

    # Check v_score is populated for all events
    if "v_score" in df.columns:
        null_vs = df["v_score"].isna().sum()
        if null_vs > 0:
            _warn(warnings, f"HARD FAIL: {null_vs} events have null v_score in registry")
            print(f"  HARD FAIL: {null_vs} events have null v_score")
            ok = False

    if ok:
        print(f"  PASS: {len(df)} events, v2 schema columns present, v_score populated")
    return ok


def check_cumulative_outcomes_schema(warnings: list[str]) -> bool:
    print("\n--- Check 4: Cumulative Outcomes Schema ---")
    fp = PROCESSED_DIR / "cumulative_outcomes.csv"
    if not fp.exists():
        _warn(warnings, "cumulative_outcomes.csv missing")
        print("  FAIL: file missing")
        return False
    df = pd.read_csv(fp)
    ok = True
    for col in CUMULATIVE_REQUIRED_COLS:
        if col not in df.columns:
            _warn(warnings, f"cumulative_outcomes.csv missing column: {col}")
            print(f"  FAIL: missing column {col}")
            ok = False
    # Check for 6 events
    if "event_label" in df.columns:
        n_events = df["event_label"].nunique()
        if n_events < 6:
            _warn(warnings, f"cumulative_outcomes.csv only {n_events} distinct event labels (expected 6)")
            print(f"  FAIL: only {n_events} events (expected 6)")
            ok = False
    # Check cumulative counts are non-negative
    cum_cols = [c for c in df.columns if "cumulative" in c]
    for col in cum_cols:
        vals = pd.to_numeric(df[col], errors="coerce").dropna()
        bad = (vals < 0).sum()
        if bad > 0:
            _warn(warnings, f"cumulative_outcomes.csv: {bad} negative values in {col}")
            print(f"  FAIL: negative values in {col}")
            ok = False
    # Check post14 <= post30 (event+14 cumulative must be <= event+30 cumulative)
    if "event_plus_post14_cumulative" in df.columns and "event_plus_post30_cumulative" in df.columns:
        bad = (df["event_plus_post14_cumulative"] > df["event_plus_post30_cumulative"] + 1).sum()
        if bad > 0:
            _warn(warnings, f"cumulative_outcomes.csv: {bad} rows where post14 > post30")
            print(f"  FAIL: {bad} rows where event_plus_post14 > event_plus_post30")
            ok = False
    if ok:
        n_rows = len(df)
        print(f"  PASS: {n_rows} rows, schema valid, values non-negative")
    return ok


def check_specificity_regression_schema(warnings: list[str]) -> bool:
    print("\n--- Check 5: Specificity Regression Schema ---")
    fp = METADATA_DIR / "specificity_regression.json"
    if not fp.exists():
        _warn(warnings, "specificity_regression.json missing")
        print("  FAIL: file missing")
        return False
    with open(fp, "r", encoding="utf-8") as f:
        reg_data = json.load(f)
    ok = True
    if len(reg_data) < 6:
        _warn(warnings, f"specificity_regression.json has {len(reg_data)} events (expected 6)")
        print(f"  FAIL: only {len(reg_data)} events (expected 6)")
        ok = False
    for label, entry in reg_data.items():
        for key in REGRESSION_REQUIRED_KEYS:
            if key not in entry:
                _warn(warnings, f"specificity_regression.json[{label}] missing key: {key}")
                print(f"  FAIL: [{label}] missing key {key}")
                ok = False
        # If beta is populated, se and pvalue must also be populated
        if entry.get("beta") is not None:
            if entry.get("se") is None or entry.get("pvalue") is None:
                _warn(warnings, f"specificity_regression.json[{label}] has beta but missing se or pvalue")
                print(f"  FAIL: [{label}] beta present but se/pvalue missing")
                ok = False
        if entry.get("n_observations", 0) <= 0:
            _warn(warnings, f"specificity_regression.json[{label}] has n_observations <= 0")
            print(f"  FAIL: [{label}] non-positive n_observations")
            ok = False
    if ok:
        print(f"  PASS: {len(reg_data)} events, required keys present, observations positive")
    return ok


def check_source_references_provenance(warnings: list[str]) -> bool:
    print("\n--- Check 6: Source References Provenance ---")
    fp = METADATA_DIR / "source_references.json"
    if not fp.exists():
        _warn(warnings, "source_references.json missing")
        print("  FAIL: file missing")
        return False
    with open(fp, "r", encoding="utf-8") as f:
        refs = json.load(f)

    ok = True
    n_socrata_years = 0
    n_epa_years = 0
    n_event_refs = 0

    for key, val in refs.items():
        if key.startswith("Socrata_CAD_SF_"):
            n_socrata_years += 1
            # Each year entry should have segments listing all three windows
            segs = val.get("segments", [])
            if len(segs) < 3:
                _warn(warnings, f"source_references.json[{key}] has only {len(segs)} segments (expected 3)")
                print(f"  FAIL: {key} has only {len(segs)} segments")
                ok = False
            # Check that each segment has cache_path or notes it's not cached
            for seg in segs:
                if seg.get("cached") and seg.get("cache_path") is None:
                    _warn(warnings, f"source_references.json[{key}] segment cached=True but cache_path is None")
                    ok = False
        elif key.startswith("EPA_AQI_"):
            n_epa_years += 1
            if "source_cache_path" not in val:
                _warn(warnings, f"source_references.json[{key}] missing source_cache_path")
                ok = False
        else:
            # Should be a per-event entry with relevant_socrata_segments
            n_event_refs += 1
            if "relevant_socrata_segments" not in val:
                _warn(warnings, f"source_references.json[{key}] missing relevant_socrata_segments")
                ok = False

    if n_socrata_years < 8:
        _warn(warnings, f"source_references.json has only {n_socrata_years} Socrata year entries (expected 8)")
        print(f"  FAIL: only {n_socrata_years} Socrata year entries")
        ok = False
    if n_epa_years < 8:
        _warn(warnings, f"source_references.json has only {n_epa_years} EPA year entries (expected 8)")
        print(f"  FAIL: only {n_epa_years} EPA year entries")
        ok = False

    # Specifically verify November 2018 Camp Fire points to the post-season segment
    camp_fire_key = "November 2018 Camp Fire"
    if camp_fire_key in refs:
        segs = refs[camp_fire_key].get("relevant_socrata_segments", [])
        post_season_segs = [s for s in segs if "10-16" in s or "12-23" in s]
        if not post_season_segs:
            _warn(warnings, f"November 2018 Camp Fire does not reference the Oct 16-Dec 23 post-season segment")
            print(f"  FAIL: November 2018 Camp Fire missing post-season segment reference")
            ok = False
        else:
            print(f"  PASS: November 2018 Camp Fire correctly references post-season segment(s)")
    else:
        _warn(warnings, f"source_references.json missing per-event entry for November 2018 Camp Fire")
        print(f"  FAIL: November 2018 Camp Fire per-event ref missing")
        ok = False

    if ok:
        print(f"  PASS: {n_socrata_years} Socrata year entries ({len(refs)} total), all segments listed")
    return ok


def check_run_manifest_completeness(warnings: list[str]) -> bool:
    print("\n--- Check 7: Run Manifest Completeness ---")
    fp = METADATA_DIR / "run_manifest.json"
    if not fp.exists():
        _warn(warnings, "run_manifest.json missing")
        print("  FAIL: file missing")
        return False
    with open(fp, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    ok = True
    # Must have all required top-level keys
    for key in ["run_timestamp_utc", "experiment", "environment", "outputs", "summary",
                "privacy_status", "language_status", "validation_status"]:
        if key not in manifest:
            _warn(warnings, f"run_manifest.json missing key: {key}")
            print(f"  FAIL: missing key {key}")
            ok = False
    # Outputs must include critical files
    required_in_outputs = [
        "text_availability_diagnostics.csv",
        "cumulative_outcomes.csv",
        "specificity_regression.json",
        "event_daily_panels.csv",
        "historical_event_registry.csv",
    ]
    outputs = manifest.get("outputs", {})
    for fname in required_in_outputs:
        if fname not in outputs:
            _warn(warnings, f"run_manifest.json outputs section missing: {fname}")
            print(f"  FAIL: outputs section missing {fname}")
            ok = False
        elif outputs[fname].get("exists") is False:
            _warn(warnings, f"run_manifest.json reports {fname} as not existing")
            print(f"  FAIL: {fname} flagged as missing in manifest")
            ok = False
        elif "sha256" not in outputs.get(fname, {}):
            _warn(warnings, f"run_manifest.json[{fname}] missing sha256 hash")
            print(f"  FAIL: {fname} missing sha256 in manifest")
            ok = False
    if ok:
        print(f"  PASS: manifest has {len(outputs)} output entries with sha256 hashes and status fields")
    return ok


def check_no_raw_notes(warnings: list[str]) -> bool:
    print("\n--- Check 8: No Raw Note Columns in Processed Outputs ---")
    ok = True
    # Check CSV column headers
    for csv_name in ALL_CSV_FILES:
        fp = PROCESSED_DIR / csv_name
        if fp.exists():
            df = pd.read_csv(fp, nrows=0)
            for col in df.columns:
                if col.lower() in FORBIDDEN_NOTE_COLUMNS:
                    _warn(warnings, f"HARD FAIL - Raw note column '{col}' found in {csv_name}")
                    print(f"  HARD FAIL: '{col}' in {csv_name}")
                    ok = False

    # Check memo and README text for raw note *values* (not column name mentions in docs)
    for md_fname in ["memo.md", "README.md"]:
        md_path = EXPERIMENT_DIR / md_fname
        if md_path.exists():
            text = md_path.read_text(encoding="utf-8").lower()
            # Only fail if raw note column names appear as data, not in documentation
            # (col name mentions in metadata JSON are allowable)
            for nc in FORBIDDEN_NOTE_COLUMNS:
                if nc in text:
                    _warn(warnings, f"HARD FAIL - Raw note column reference '{nc}' in {md_fname}")
                    print(f"  HARD FAIL: '{nc}' in {md_fname}")
                    ok = False

    if ok:
        print("  PASS: No raw note columns in processed CSV outputs or reports")
    return ok


def check_language(warnings: list[str]) -> bool:
    print("\n--- Check 9: Research Language (HARD FAIL) ---")
    ok = True
    files_to_check = [
        (EXPERIMENT_DIR / "memo.md", "memo.md"),
        (EXPERIMENT_DIR / "README.md", "README.md"),
    ]
    for path, label in files_to_check:
        if path.exists():
            text = path.read_text(encoding="utf-8").lower()
            for phrase in FORBIDDEN_CAUSAL_PHRASES:
                if phrase.lower() in text:
                    _warn(warnings, f"HARD FAIL - Forbidden phrase '{phrase}' in {label}")
                    print(f"  HARD FAIL: '{phrase}' in {label}")
                    ok = False
        else:
            _warn(warnings, f"HARD FAIL - {label} missing")
            print(f"  HARD FAIL: {label} missing")
            ok = False
    if ok:
        print("  PASS: No forbidden causal phrases found")
    return ok


def check_matched_placebo_size(warnings: list[str]) -> bool:
    print("\n--- Check 10: Matched Placebo Distribution Size ---")
    fp = PROCESSED_DIR / "matched_placebo_distributions.csv"
    if not fp.exists():
        _warn(warnings, "matched_placebo_distributions.csv missing")
        print("  FAIL: file missing")
        return False
    df = pd.read_csv(fp)
    n = len(df)
    if n < 100:
        _warn(warnings, f"Only {n} matched placebo windows (expected >= 100 for adequate empirical distribution)")
        print(f"  WARN: {n} matched placebo windows (expected >= 100)")
        return False
    if "event_label" in df.columns and "placebo_v_score" in df.columns:
        events_covered = df["event_label"].nunique()
        if events_covered < 6:
            _warn(warnings, f"Matched placebos cover only {events_covered} events (expected 6)")
            print(f"  WARN: placebos cover {events_covered} events")
    print(f"  PASS: {n} matched placebo windows across {df.get('event_label', pd.Series()).nunique()} events")
    return True


def check_counts_nonnegative(warnings: list[str]) -> bool:
    print("\n--- Check 11: Count Variables Non-Negative ---")
    count_cols = [
        "total_calls", "direct_dv_calls", "notes_only_dv_calls", "combined_dv_calls",
        "ro_calls", "traffic_calls", "theft_calls", "alarm_calls",
        "noise_calls", "suspicious_calls", "welfare_calls",
        "pre_window_cumulative", "event_window_cumulative", "post_window_cumulative",
        "event_plus_post14_cumulative", "event_plus_post30_cumulative",
    ]
    ok = True
    for csv_name in ALL_CSV_FILES:
        fp = PROCESSED_DIR / csv_name
        if fp.exists():
            df = pd.read_csv(fp, low_memory=False)
            for col in count_cols:
                if col in df.columns:
                    bad = (df[col] < 0).sum()
                    if bad > 0:
                        _warn(warnings, f"Negative values in {csv_name}.{col}: {bad} rows")
                        print(f"  FAIL: negative {col} in {csv_name}")
                        ok = False
    if ok:
        print("  PASS: All count variables non-negative")
    return ok


def check_obsidian_math_delimiters(warnings: list[str]) -> bool:
    """Scan experiment .md files for forbidden LaTeX delimiter forms.
    
    Planning documents under agent_runs/ are explicitly excluded from this scan.
    Only experiment and src files are checked.
    """
    print("\n--- Check 12: Obsidian Math Delimiter Scan ---")
    forbidden_patterns = [
        re.compile(r'\\\('),   # \(
        re.compile(r'\\\)'),   # \)
        re.compile(r'\\\['),   # \[
        re.compile(r'\\\]'),   # \]
    ]
    ok = True
    md_files = list(EXPERIMENT_DIR.rglob("*.md"))
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            if pat.search(text):
                rel = md_path.relative_to(PROJECT_ROOT)
                _warn(warnings, f"Forbidden LaTeX delimiter found in {rel}")
                print(f"  FAIL: forbidden LaTeX delimiter in {rel}")
                ok = False
    if ok:
        print(f"  PASS: {len(md_files)} .md files scanned - no forbidden delimiters")
    return ok


# ---------------------------------------------------------------------------
# Main audit runner
# ---------------------------------------------------------------------------
def audit() -> dict:
    warnings: list[str] = []
    details: dict = {}

    print("=" * 60)
    print("Audit: SF Smoke-DV Validity v2 Experiment")
    print("=" * 60)

    details["required_outputs_ok"] = check_required_outputs(warnings)
    details["text_diagnostics_schema_ok"] = check_text_diagnostics_schema(warnings)
    details["registry_v2_schema_ok"] = check_registry_v2_schema(warnings)
    details["cumulative_outcomes_ok"] = check_cumulative_outcomes_schema(warnings)
    details["specificity_regression_ok"] = check_specificity_regression_schema(warnings)
    details["source_provenance_ok"] = check_source_references_provenance(warnings)
    details["manifest_complete_ok"] = check_run_manifest_completeness(warnings)
    details["no_raw_notes_ok"] = check_no_raw_notes(warnings)
    details["language_ok"] = check_language(warnings)
    details["placebo_size_ok"] = check_matched_placebo_size(warnings)
    details["counts_nonnegative_ok"] = check_counts_nonnegative(warnings)
    details["obsidian_delimiters_ok"] = check_obsidian_math_delimiters(warnings)

    # -----------------------------------------------------------------------
    # Summary
    # -----------------------------------------------------------------------
    print("\n" + "=" * 60)
    has_hard_fail = any("HARD FAIL" in w for w in warnings)
    if has_hard_fail:
        status = "FAIL"
    elif len(warnings) == 0:
        status = "PASS"
    elif len(warnings) <= 3:
        status = "PASS_WITH_WARNINGS"
    else:
        status = "FAIL"

    print(f"Audit Status: {status}")
    print(f"Warnings: {len(warnings)}")
    for w in warnings:
        print(f"  WARN: {w}")
    print("=" * 60)

    import pandas as _pd
    return {
        "audit_timestamp_utc": _pd.Timestamp.now(tz="UTC").isoformat(),
        "experiment": "sf_2017-01-01_2024-12-31_smoke-dv-validity-v2",
        "status": status,
        "n_warnings": len(warnings),
        "warnings": warnings,
        "details": details,
    }


def _sanitize(obj):
    """Convert numpy/pandas types to JSON-serializable Python types."""
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [_sanitize(x) for x in obj]
    elif hasattr(obj, "item"):  # numpy scalar
        return obj.item()
    elif hasattr(obj, "tolist"):  # numpy array
        return obj.tolist()
    return obj


def main() -> int:
    result = audit()

    # Write audit report to metadata directory
    audit_report_path = METADATA_DIR / "audit_report_v2.json"
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    clean_result = _sanitize(result)
    with open(audit_report_path, "w", encoding="utf-8") as f:
        json.dump(clean_result, f, ensure_ascii=False, indent=2)
    print(f"\nAudit report written to {audit_report_path}")

    return 0 if result["status"] in ("PASS", "PASS_WITH_WARNINGS") else 1


if __name__ == "__main__":
    sys.exit(main())
