"""Build a privacy-safe WebAI upload pack for unclassifiable NLP records.

The pack is derived only from the no-text processed Orange Sky first-order
classification dataset. It exports aggregate summaries and a hashed review
sample, but never raw CAD notes or model request payloads.
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = (
    PROJECT_ROOT
    / "experiments"
    / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"
)
PROCESSED_CSV = (
    EXPERIMENT_DIR
    / "data"
    / "processed"
    / "orange_sky_first_order_labels_hashed_no_text.csv"
)
AUTH_AUDIT_MD = EXPERIMENT_DIR / "reports" / "orange_sky_first_order_authenticity_audit.md"
MEMO_MD = EXPERIMENT_DIR / "reports" / "orange_sky_first_order_dataset_memo.md"
CONFIG_JSON = EXPERIMENT_DIR / "config.json"
OUTPUT_ROOT = EXPERIMENT_DIR / "webai_uploads" / "2026-05-28_unclassifiable_analysis_pack"

RAW_TEXT_MARKERS = {
    "call_type_original_notes",
    "call_type_final_notes",
    "classification_text",
    "public_call_text",
    "original_notes",
    "final_notes",
}

REQUIRED_COLUMNS = {
    "record_id_hash",
    "source_window",
    "matched_control_6day",
    "call_date",
    "call_type_original_desc",
    "call_type_final_desc",
    "control_call_class",
    "text_available",
    "first_order_class",
    "dv_nlp_label",
    "dv_reason_code",
    "parse_status",
    "retry_count",
    "model_version",
    "prompt_version",
    "classified_at_utc",
}


def ensure_safe_columns(df: pd.DataFrame) -> None:
    missing = sorted(REQUIRED_COLUMNS.difference(df.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    leaked = sorted(RAW_TEXT_MARKERS.intersection({c.lower() for c in df.columns}))
    if leaked:
        raise ValueError(f"Unsafe raw-text columns found: {leaked}")


def write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def count_table(df: pd.DataFrame, cols: list[str], count_name: str = "n") -> pd.DataFrame:
    return (
        df.groupby(cols, dropna=False)
        .size()
        .reset_index(name=count_name)
        .sort_values([count_name] + cols, ascending=[False] + [True] * len(cols))
    )


def add_rates(table: pd.DataFrame, numerator: str, denominator: str, rate_name: str) -> pd.DataFrame:
    out = table.copy()
    out[rate_name] = (out[numerator] / out[denominator]).where(out[denominator] != 0, 0)
    return out


def proxy_unclassifiable_reason(row: pd.Series) -> str:
    """Assign a conservative no-text proxy reason from exported safe fields only."""
    if row["parse_status"] != "success":
        return "model_failed_or_empty"

    desc = str(row.get("call_type_final_desc") or row.get("call_type_original_desc") or "").upper()
    desc = " ".join(desc.split())

    redaction_terms = ("REDACT", "SUPPRESS", "WITHHELD", "PRIVATE", "SENSITIVE")
    if any(term in desc for term in redaction_terms):
        return "redacted_or_suppressed_proxy"

    admin_terms = ("TOW", "CITE", "TRAFFIC VIOLATION", "REPORT", "ADVICE", "STANDBY")
    if any(term in desc for term in admin_terms):
        return "administrative_status"

    location_terms = ("CHECK", "PREMISE", "AREA", "STATION", "UNIT", "DETAIL")
    if any(term in desc for term in location_terms):
        return "location_or_unit_only"

    code_like_terms = ("TRAF", "AUTO", "SUSP", "INVESTIGATE")
    if any(term in desc for term in code_like_terms):
        return "code_only_no_semantic_text"

    if len(desc) <= 12:
        return "too_short_generic"

    return "ambiguous_public_safety"


def build_tables(df: pd.DataFrame, pack_dir: Path) -> dict[str, object]:
    unclass = df[df["dv_nlp_label"] == "not_classifiable"].copy()
    unclass["candidate_not_classifiable_reason_proxy"] = unclass.apply(
        proxy_unclassifiable_reason, axis=1
    )
    unclass["final_desc_length"] = unclass["call_type_final_desc"].fillna("").astype(str).str.len()

    total_n = len(df)
    unclass_n = len(unclass)

    by_window = count_table(unclass, ["source_window"])
    totals_by_window = count_table(df, ["source_window"], "total_records")
    by_window = by_window.merge(totals_by_window, on="source_window", how="left")
    by_window = add_rates(by_window, "n", "total_records", "not_classifiable_rate")
    write_csv(by_window, pack_dir / "tables" / "unclassifiable_counts_by_window.csv")

    by_desc = count_table(
        unclass,
        [
            "call_type_original_desc",
            "call_type_final_desc",
            "control_call_class",
            "first_order_class",
            "candidate_not_classifiable_reason_proxy",
        ],
    ).head(75)
    by_desc["share_of_not_classifiable"] = by_desc["n"] / unclass_n
    write_csv(by_desc, pack_dir / "tables" / "unclassifiable_by_structured_desc_top75.csv")

    by_reason_window = count_table(
        unclass,
        ["candidate_not_classifiable_reason_proxy", "source_window"],
    )
    write_csv(by_reason_window, pack_dir / "tables" / "unclassifiable_reason_proxy_by_window.csv")

    by_parse = count_table(unclass, ["parse_status", "retry_count"])
    write_csv(by_parse, pack_dir / "tables" / "unclassifiable_parse_status.csv")

    by_first_order = count_table(unclass, ["first_order_class", "source_window"])
    write_csv(by_first_order, pack_dir / "tables" / "unclassifiable_first_order_by_window.csv")

    cross_label = count_table(df, ["first_order_class", "dv_nlp_label"])
    write_csv(cross_label, pack_dir / "tables" / "first_order_by_dv_label_all_records.csv")

    matched = count_table(unclass, ["matched_control_6day", "source_window"])
    write_csv(matched, pack_dir / "tables" / "unclassifiable_matched_control_counts.csv")

    sample_cols = [
        "record_id_hash",
        "call_date",
        "source_window",
        "matched_control_6day",
        "call_type_original_desc",
        "call_type_final_desc",
        "control_call_class",
        "first_order_class",
        "dv_nlp_label",
        "dv_reason_code",
        "candidate_not_classifiable_reason_proxy",
        "parse_status",
        "retry_count",
        "model_version",
        "prompt_version",
        "classified_at_utc",
    ]
    sample = (
        unclass.sort_values(
            ["candidate_not_classifiable_reason_proxy", "source_window", "call_type_final_desc"]
        )
        .groupby("candidate_not_classifiable_reason_proxy", group_keys=False)
        .head(150)
        .loc[:, sample_cols]
    )
    write_csv(sample, pack_dir / "tables" / "hashed_unclassifiable_review_sample_no_text.csv")

    desc_len = unclass["final_desc_length"].describe(percentiles=[0.25, 0.5, 0.75, 0.95]).to_dict()
    summary = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_processed_csv": str(PROCESSED_CSV.relative_to(PROJECT_ROOT)),
        "experiment_id": EXPERIMENT_DIR.name,
        "total_records": total_n,
        "not_classifiable_records": unclass_n,
        "not_classifiable_rate": unclass_n / total_n if total_n else 0,
        "positive_dv_records": int((df["dv_nlp_label"] == "positive").sum()),
        "uncertain_dv_records": int((df["dv_nlp_label"] == "uncertain").sum()),
        "negative_dv_records": int((df["dv_nlp_label"] == "negative").sum()),
        "parse_status_counts": df["parse_status"].value_counts(dropna=False).to_dict(),
        "not_classifiable_reason_proxy_counts": unclass[
            "candidate_not_classifiable_reason_proxy"
        ]
        .value_counts(dropna=False)
        .to_dict(),
        "not_classifiable_final_desc_length_summary": {
            str(k): float(v) for k, v in desc_len.items()
        },
        "privacy": {
            "raw_text_exported": False,
            "row_ids_hashed": True,
            "raw_note_columns_included": False,
            "proxy_reasons_use_safe_exported_fields_only": True,
        },
    }
    (pack_dir / "summary").mkdir(parents=True, exist_ok=True)
    (pack_dir / "summary" / "unclassifiable_pack_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8"
    )
    return summary


def copy_context_files(pack_dir: Path) -> None:
    context_dir = pack_dir / "context"
    context_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CONFIG_JSON, context_dir / "orange_sky_first_order_config.json")
    shutil.copy2(AUTH_AUDIT_MD, context_dir / "orange_sky_first_order_authenticity_audit.md")
    if MEMO_MD.exists():
        shutil.copy2(MEMO_MD, context_dir / "orange_sky_first_order_dataset_memo.md")

    kg = PROJECT_ROOT / "memory" / "knowledge_graph.md"
    milestone = (
        PROJECT_ROOT
        / "memory"
        / "milestones"
        / "2026-05-27_orange_sky_first_order_classification_milestone.md"
    )
    if kg.exists():
        shutil.copy2(kg, context_dir / "project_knowledge_graph_excerpt.md")
    if milestone.exists():
        shutil.copy2(milestone, context_dir / "orange_sky_first_order_milestone.md")


def write_markdown_files(pack_dir: Path, summary: dict[str, object]) -> None:
    readme = f"""# WebAI Upload Pack: Orange Sky Unclassifiable Analysis

## Purpose

This folder contains a privacy-safe package for WebAI brainstorming on the
`not_classifiable` portion of the September 2020 Orange Sky first-order NLP
dataset.

The central question is whether the large `not_classifiable` share represents:

- sparse public CAD text;
- internal or administrative coding;
- public-safety categories that are interpretable only with structured fields;
- redaction or suppression proxies;
- model/parser failures; or
- a useful measurement-friction signal tied to emergency-response workload.

## Privacy Status

- Raw CAD notes are not included.
- Model request payloads are not included.
- Row-level files use hashed record IDs only.
- Structured call descriptions are included because they are already present in
  the no-text processed dataset and are needed for controlled-class analysis.

## Dataset Snapshot

- Total processed records: `{summary["total_records"]}`
- `not_classifiable` records: `{summary["not_classifiable_records"]}`
- `not_classifiable` rate: `{summary["not_classifiable_rate"]:.4f}`
- Positive reported-DV NLP labels: `{summary["positive_dv_records"]}`
- Uncertain reported-DV NLP labels: `{summary["uncertain_dv_records"]}`

## Recommended Upload Order

1. `START_PROMPT.md`
2. `summary/unclassifiable_pack_summary.json`
3. `tables/unclassifiable_counts_by_window.csv`
4. `tables/unclassifiable_by_structured_desc_top75.csv`
5. `tables/unclassifiable_reason_proxy_by_window.csv`
6. `tables/hashed_unclassifiable_review_sample_no_text.csv`
7. `context/orange_sky_first_order_authenticity_audit.md`
8. `context/orange_sky_first_order_config.json`
9. `context/project_knowledge_graph_excerpt.md`

Do not upload raw source CAD files or classification caches.
"""
    (pack_dir / "README.md").write_text(readme, encoding="utf-8")

    prompt = """# WebAI Start Prompt: Orange Sky Unclassifiable Analysis

You are WebAI assisting the `pilot_911_dv` research project.

## Role

Act as an external methodological reviewer and brainstorming partner. Analyze
the attached privacy-safe upload pack focused on `not_classifiable` records
from the September 2020 Orange Sky first-order NLP dataset.

## Project Context

The project studies public 911/CAD reported-call data. It treats counts as
reported-call measures, not true incidence. The broader research frame is
measurement friction and emergency-response workload during wildfire-smoke
days, inspired by the Beland police-workload anchor.

The current dataset uses a first-order operational classifier over event and
comparison windows. DV-related labeling is secondary. The processed dataset
contains 43,222 hashed records. The full v0.2 run passed authenticity and
privacy audits. Raw CAD notes are not included and must not be requested.

## Your Task

Focus on the `not_classifiable` share. Use the attached tables to answer:

1. What are the main empirical subtypes of `not_classifiable` records?
2. Which subtypes appear to be true text sparsity versus model/taxonomy design
   limits?
3. Which subtypes can be reallocated into controlled operational classes using
   only structured descriptions and safe metadata?
4. Which records should remain not classifiable even after secondary
   development?
5. Does the `not_classifiable` distribution itself support a measurement
   friction or police-workload interpretation?
6. What should the next implementation pass produce?

## Candidate Secondary Taxonomy

Use and critique these categories:

- `code_only_no_semantic_text`
- `too_short_generic`
- `administrative_status`
- `location_or_unit_only`
- `ambiguous_public_safety`
- `redacted_or_suppressed_proxy`
- `model_failed_or_empty`

The current pack includes a conservative proxy reason code derived only from
safe exported fields. Treat it as a starting point, not ground truth.

## Required Output

Produce a concise research memo with:

1. Diagnosis of the `not_classifiable` problem.
2. A revised controlled taxonomy if needed.
3. Rules for reallocating safe structured descriptions into first-order classes.
4. A list of categories that should remain not classifiable.
5. Implications for the Orange Sky workload and measurement-friction story.
6. A concrete next-agent task list for Antigravity and Cline.

## Language Rules

Use cautious language:

- reported calls;
- classification coverage;
- measurement friction;
- operational workload;
- event-window comparison;
- consistent with.

Avoid:

- true DV incidence;
- smoke caused;
- proof;
- all hidden cases recovered;
- police exhaustion as a proven fact.

## Privacy Rules

Do not ask for raw CAD notes. Do not attempt to infer identities or locations.
Use only hashed IDs, structured descriptions, aggregate counts, and controlled
labels from the attached files.
"""
    (pack_dir / "START_PROMPT.md").write_text(prompt, encoding="utf-8")

    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "pack_type": "webai_unclassifiable_analysis",
        "upload_files": sorted(
            str(p.relative_to(pack_dir)).replace("\\", "/")
            for p in pack_dir.rglob("*")
            if p.is_file()
        ),
        "do_not_upload": [
            "source_data/",
            "metadata/*classification_cache*.jsonl",
            "raw CAD JSON files",
            "any file containing raw note columns",
        ],
    }
    (pack_dir / "FILE_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
    )


def validate_pack(pack_dir: Path) -> None:
    unsafe_names = [p for p in pack_dir.rglob("*") if p.name.lower() in RAW_TEXT_MARKERS]
    if unsafe_names:
        raise ValueError(f"Unsafe file names found: {unsafe_names}")

    forbidden_math = ("\\(", "\\)", "\\[", "\\]")
    for md in pack_dir.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        leftovers = [marker for marker in forbidden_math if marker in text]
        if leftovers:
            raise ValueError(f"Forbidden Obsidian delimiter(s) {leftovers} in {md}")

    for file_path in pack_dir.rglob("*"):
        if not file_path.is_file():
            continue
        if "classification_cache" in file_path.name:
            raise ValueError(f"Classification cache should not be in upload pack: {file_path}")


def main() -> None:
    df = pd.read_csv(PROCESSED_CSV)
    ensure_safe_columns(df)

    if OUTPUT_ROOT.exists():
        shutil.rmtree(OUTPUT_ROOT)
    OUTPUT_ROOT.mkdir(parents=True)

    summary = build_tables(df, OUTPUT_ROOT)
    copy_context_files(OUTPUT_ROOT)
    write_markdown_files(OUTPUT_ROOT, summary)
    validate_pack(OUTPUT_ROOT)

    print(f"Built WebAI upload pack: {OUTPUT_ROOT}")
    print(f"Total records: {summary['total_records']}")
    print(f"Not classifiable: {summary['not_classifiable_records']}")


if __name__ == "__main__":
    main()
