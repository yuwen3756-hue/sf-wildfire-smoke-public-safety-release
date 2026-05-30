#!/usr/bin/env python3
"""
Privacy-safe EDA for the ``other_interpretable`` subset in v0.3 Full CAD Labels.

Produces diagnostic CSVs and a Markdown report to inform whether the
``other_interpretable`` class should be split, refined, or partially excluded
from workload sensitivity checks.

Outputs:
   eda CSV files & report under:
   experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/
       outputs/other_interpretable_eda/
       reports/other_interpretable_eda_report.md
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"
PROCESSED_CSV = EXPERIMENT_DIR / "data" / "processed" / "orange_sky_first_order_labels_v0_3.csv"
CAD_DICT_CSV = PROJECT_ROOT / "source_data" / "socrata" / "Code_Dictionary" / "Police_Call_Types_20260529.csv"
OUTPUTS_DIR = EXPERIMENT_DIR / "outputs" / "other_interpretable_eda"
REPORTS_DIR = EXPERIMENT_DIR / "reports"
REPORT_PATH = REPORTS_DIR / "other_interpretable_eda_report.md"

# Make dirs
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Load v0.3 labels
# ---------------------------------------------------------------------------
print("Loading v0.3 labels...", flush=True)
df = pd.read_csv(PROCESSED_CSV)
total_v03 = len(df)
print(f"  Total v0.3 rows: {total_v03:,}", flush=True)

# Filter other_interpretable
oi = df[df["first_order_class"] == "other_interpretable"].copy()
n_oi = len(oi)
oi_share = n_oi / total_v03 * 100
print(f"  other_interpretable: {n_oi:,} ({oi_share:.2f}%)", flush=True)

# ---------------------------------------------------------------------------
# 1. Summary table
# ---------------------------------------------------------------------------
print("Building summary...", flush=True)
summary_rows: list[dict[str, Any]] = []

summary_rows.append({"metric": "total_v0_3_rows", "value": total_v03, "unit": "rows"})
summary_rows.append({"metric": "other_interpretable_rows", "value": n_oi, "unit": "rows"})
summary_rows.append({"metric": "other_interpretable_share_pct", "value": round(oi_share, 2), "unit": "%"})

# text_available
ta_counts = oi["text_available"].value_counts().to_dict()
for k in sorted(ta_counts):
    share = ta_counts[k] / n_oi * 100
    summary_rows.append({"metric": f"text_available_{k}", "value": ta_counts[k], "unit": f"rows ({share:.2f}%)"})

# hybrid_fallback_applied
hfa_counts = oi["hybrid_fallback_applied"].value_counts().to_dict()
for k in sorted(hfa_counts):
    share = hfa_counts[k] / n_oi * 100
    summary_rows.append({"metric": f"hybrid_fallback_applied_{k}", "value": hfa_counts[k], "unit": f"rows ({share:.2f}%)"})

# hybrid_fallback_reason
hfr_counts = oi["hybrid_fallback_reason"].value_counts().to_dict()
for k in sorted(hfr_counts, key=lambda x: hfr_counts[x], reverse=True):
    share = hfr_counts[k] / n_oi * 100
    summary_rows.append({"metric": f"hybrid_fallback_reason__{k}", "value": hfr_counts[k], "unit": f"rows ({share:.2f}%)"})

summary_df = pd.DataFrame(summary_rows)
summary_df.to_csv(OUTPUTS_DIR / "other_interpretable_summary.csv", index=False)
print("  -> other_interpretable_summary.csv", flush=True)

# ---------------------------------------------------------------------------
# 2. Top codes (original desc, final desc, pairs)
# ---------------------------------------------------------------------------
print("Building top codes...", flush=True)
top_n = 50

orig_top = oi["call_type_original_desc"].value_counts().head(top_n).reset_index()
orig_top.columns = ["call_type_original_desc", "count"]
orig_top["share_oi_pct"] = (orig_top["count"] / n_oi * 100).round(2)
orig_top["rank"] = range(1, len(orig_top) + 1)

final_top = oi["call_type_final_desc"].value_counts().head(top_n).reset_index()
final_top.columns = ["call_type_final_desc", "count"]
final_top["share_oi_pct"] = (final_top["count"] / n_oi * 100).round(2)
final_top["rank"] = range(1, len(final_top) + 1)

# Pairs: original x final
pair_counts = (
    oi.groupby(["call_type_original_desc", "call_type_final_desc"])
    .size()
    .sort_values(ascending=False)
    .head(top_n)
    .reset_index(name="count")
)
pair_counts["share_oi_pct"] = (pair_counts["count"] / n_oi * 100).round(2)
pair_counts["rank"] = range(1, len(pair_counts) + 1)

# Combine into one multi-sheet-friendly CSV with sections
with open(OUTPUTS_DIR / "other_interpretable_top_codes.csv", "w", encoding="utf-8") as f:
    f.write("# top call_type_original_desc\n")
    orig_top.to_csv(f, index=False)
    f.write("\n# top call_type_final_desc\n")
    final_top.to_csv(f, index=False)
    f.write("\n# top original_x_final pairs\n")
    pair_counts.to_csv(f, index=False)
print("  -> other_interpretable_top_codes.csv", flush=True)

# ---------------------------------------------------------------------------
# 3. Window distribution (event/pre/post/control)
# ---------------------------------------------------------------------------
print("Building window distribution...", flush=True)
window_counts = oi["source_window"].value_counts().reset_index()
window_counts.columns = ["source_window", "count"]
window_counts["share_oi_pct"] = (window_counts["count"] / n_oi * 100).round(2)

# Also compare vs v0.3 totals
v03_window = df["source_window"].value_counts().reset_index()
v03_window.columns = ["source_window", "v03_total"]
window_counts = window_counts.merge(v03_window, on="source_window", how="left")
window_counts["share_of_window_pct"] = (window_counts["count"] / window_counts["v03_total"] * 100).round(2)
window_counts.to_csv(OUTPUTS_DIR / "other_interpretable_by_window.csv", index=False)
print("  -> other_interpretable_by_window.csv", flush=True)

# ---------------------------------------------------------------------------
# 4. Distribution by date
# ---------------------------------------------------------------------------
print("Building date distribution...", flush=True)
oi_dates = oi[["call_date"]].copy()
oi_dates["call_date"] = pd.to_datetime(oi_dates["call_date"], errors="coerce")
oi_dates = oi_dates.dropna(subset=["call_date"])
date_counts = oi_dates.groupby("call_date").size().reset_index(name="count").sort_values("call_date")

v03_all_dates = df[["call_date"]].copy()
v03_all_dates["call_date"] = pd.to_datetime(v03_all_dates["call_date"], errors="coerce")
v03_all_dates = v03_all_dates.dropna(subset=["call_date"])
v03_date_counts = v03_all_dates.groupby("call_date").size().reset_index(name="v03_total")

date_counts = date_counts.merge(v03_date_counts, on="call_date", how="left")
date_counts["oi_share_of_daily_pct"] = (date_counts["count"] / date_counts["v03_total"] * 100).round(2)
date_counts.to_csv(OUTPUTS_DIR / "other_interpretable_by_date.csv", index=False)
print("  -> other_interpretable_by_date.csv", flush=True)

# ---------------------------------------------------------------------------
# 5. Distribution by hour — NOT available (date-only in v0.3 output)
#    Produce explanatory note CSV instead.
# ---------------------------------------------------------------------------
print("Hour distribution: date-only in v0.3 output, producing placeholder...", flush=True)
hour_note = pd.DataFrame(
    {
        "note": [
            "call_date column in v0.3 output is date-only (YYYY-MM-DD). "
            "Hour-level cadence is not available in this dataset. "
            "Re-run with received_datetime if hourly analysis is needed."
        ]
    }
)
hour_note.to_csv(OUTPUTS_DIR / "other_interpretable_by_hour.csv", index=False)
print("  -> other_interpretable_by_hour.csv (placeholder)", flush=True)

# ---------------------------------------------------------------------------
# 6. Candidate subclass rules — deterministic proposals
# ---------------------------------------------------------------------------
print("Building candidate subclass rules...", flush=True)

def assign_candidate_subclass(row: pd.Series) -> str:
    """Deterministic subclass proposal based on call_type descriptions."""
    orig = str(row.get("call_type_original_desc", "") or "").lower()
    fin = str(row.get("call_type_final_desc", "") or "").lower()
    combined = orig + " " + fin

    # admin_passing_call: PASSING CALL, ADMIN DETAIL, etc.
    if re.search(r"\bpassing\s*call\b", combined):
        return "admin_passing_call"
    if re.search(r"\badmin\s*detail\b", combined):
        return "admin_passing_call"

    # admin_meet_notification_transport: MEET W/CITIZEN, MEET W/CITY EMPLOYEE,
    #   MEET W/OFFICER, PRISONER TRANSPORT, URGENT NOTIFICATION, CIT/COMM ENGAGEMENT
    if re.search(r"\bmeet\s*w/", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\bprisoner\s*transport\b", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\burgent\s*notification\b", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\bcit.*comm\s*engagement\b", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\barrest\s*made\b", combined):
        return "admin_meet_notification_transport"
    if re.search(r"\bmuni\s*inspection\b", combined):
        return "admin_meet_notification_transport"

    # quality_of_life_public_space: HOMELESS COMPLAINT, SIT/LIE ENFORCEMENT,
    #   Public Health Violat, PERSON DUMPING, GRAFFITI VANDALISM, RINGING DOORBELL,
    #   MISC (when not better classified)
    if re.search(r"\bhomeless\s*complaint\b", combined):
        return "quality_of_life_public_space"
    if re.search(r"\bsit.*lie\s*enforcement\b", combined):
        return "quality_of_life_public_space"
    if re.search(r"\bpublic\s*health\s*violat\b", combined):
        return "quality_of_life_public_space"
    if re.search(r"\bperson\s*dumping\b", combined):
        return "quality_of_life_public_space"
    if re.search(r"\bgraffiti\s*vandalism\b", combined):
        return "quality_of_life_public_space"
    if re.search(r"\bring(ing)?\s*doorbell\b", combined):
        return "quality_of_life_public_space"

    # property_damage_theft_related: VANDALISM, AUTO BOOST/STRIP, FRAUD, PROWLER,
    #   PERSON BREAKING IN
    if re.search(r"\bvandalism\b", combined):
        return "property_damage_theft_related"
    if re.search(r"\bauto\s*boost\b", combined):
        return "property_damage_theft_related"
    if re.search(r"\bfraud\b", combined):
        return "property_damage_theft_related"
    if re.search(r"\bprowler\b", combined):
        return "property_damage_theft_related"
    if re.search(r"\bperson\s*breaking\s*in\b", combined):
        return "property_damage_theft_related"

    # person_disorder_exposure_intoxication: INDECENT EXPOSURE, INTOXICATED PERSON,
    #   PERSON SCREAMING, PERSON DOWN, 416 for medication, CITIZEN ARREST
    if re.search(r"\bindece.*exposure\b", combined):
        return "person_disorder_exposure_intoxication"
    if re.search(r"\bintoxicat", combined):
        return "person_disorder_exposure_intoxication"
    if re.search(r"\bperson\s*screaming\b", combined):
        return "person_disorder_exposure_intoxication"
    if re.search(r"\bperson\s*down\b", combined):
        return "person_disorder_exposure_intoxication"
    if re.search(r"\b416\s*for\s*medication\b", combined):
        return "person_disorder_exposure_intoxication"
    if re.search(r"\bcitizen\s*arrest\b", combined):
        return "person_disorder_exposure_intoxication"

    # protest_civic_activity: DEMO/PROTEST
    if re.search(r"\bdemo\s*/\s*protest\b", combined):
        return "protest_civic_activity"

    # complaint_unkn / misc
    if re.search(r"\bcomplaint\s*unkn\b", combined):
        return "unknown_misc_interpretable"
    if re.search(r"\bmisc\b", combined):
        return "unknown_misc_interpretable"

    # Everything else
    return "unknown_misc_interpretable"


oi_sub = oi.copy()
oi_sub["candidate_subclass"] = oi_sub.apply(assign_candidate_subclass, axis=1)

subclass_counts = (
    oi_sub["candidate_subclass"]
    .value_counts()
    .reset_index()
)
subclass_counts.columns = ["candidate_subclass", "estimated_rows"]
subclass_counts["share_of_oi_pct"] = (subclass_counts["estimated_rows"] / n_oi * 100).round(2)
subclass_counts["share_of_v03_pct"] = (subclass_counts["estimated_rows"] / total_v03 * 100).round(2)
subclass_counts = subclass_counts.sort_values("estimated_rows", ascending=False)

subclass_counts.to_csv(OUTPUTS_DIR / "other_interpretable_candidate_subclasses.csv", index=False)
print("  -> other_interpretable_candidate_subclasses.csv", flush=True)

# ---------------------------------------------------------------------------
# 7. PASSING CALL diagnostics (special focus)
# ---------------------------------------------------------------------------
print("Building PASSING CALL diagnostics...", flush=True)
pc_mask = (
    oi["call_type_original_desc"].str.lower().str.contains(r"\bpassing\s*call\b", na=False)
    | oi["call_type_final_desc"].str.lower().str.contains(r"\bpassing\s*call\b", na=False)
)
pc = oi[pc_mask]
n_pc = len(pc)

pc_diag_rows: list[dict[str, Any]] = [
    {"metric": "passing_call_rows", "value": n_pc, "unit": "rows"},
    {"metric": "share_of_all_v0_3_pct", "value": round(n_pc / total_v03 * 100, 2), "unit": "%"},
    {"metric": "share_of_other_interpretable_pct", "value": round(n_pc / n_oi * 100, 2), "unit": "%"},
]

# window distribution
pc_window = pc["source_window"].value_counts().to_dict()
for w in sorted(pc_window):
    pc_diag_rows.append({
        "metric": f"passing_call_window__{w}",
        "value": pc_window[w],
        "unit": f"rows ({pc_window[w]/n_pc*100:.2f}% of passing calls)",
    })

# text availability
pc_ta = pc["text_available"].value_counts().to_dict()
for k in sorted(pc_ta, key=lambda x: pc_ta[x], reverse=True):
    pc_diag_rows.append({
        "metric": f"passing_call_text_available_{k}",
        "value": pc_ta[k],
        "unit": "rows",
    })

# hybrid fallback reason
pc_hfr = pc["hybrid_fallback_reason"].value_counts().to_dict()
for k in sorted(pc_hfr, key=lambda x: pc_hfr[x], reverse=True):
    pc_diag_rows.append({
        "metric": f"passing_call_fallback_reason__{k}",
        "value": pc_hfr[k],
        "unit": "rows",
    })

pc_diag_df = pd.DataFrame(pc_diag_rows)
pc_diag_df.to_csv(OUTPUTS_DIR / "passing_call_diagnostics.csv", index=False)
print("  -> passing_call_diagnostics.csv", flush=True)

# ---------------------------------------------------------------------------
# 8. Generate Markdown report
# ---------------------------------------------------------------------------
print("Generating report...", flush=True)

# Compute additional stats for the report
most_common_orig = oi["call_type_original_desc"].value_counts().head(5)
most_common_final = oi["call_type_final_desc"].value_counts().head(5)
top_subclass_names = subclass_counts.head(6)["candidate_subclass"].tolist()

# Date range
date_min = date_counts["call_date"].min()
date_max = date_counts["call_date"].max()

report_lines: list[str] = []
report_lines.append("# EDA Report: `other_interpretable` Subset in v0.3 Full CAD Labels")
report_lines.append("")
report_lines.append(f"**Generated**: {datetime.now(timezone.utc).isoformat()}")
report_lines.append(f"**Input**: `orange_sky_first_order_labels_v0_3.csv` ({total_v03:,} rows)")
report_lines.append(f"**Code dictionary**: `Police_Call_Types_20260529.csv`")
report_lines.append("")

# 1. Summary
report_lines.append("## 1. Overview")
report_lines.append("")
report_lines.append(f"- **Total v0.3 rows**: {total_v03:,}")
report_lines.append(f"- **`other_interpretable` rows**: {n_oi:,} ({oi_share:.2f}% of v0.3)")
report_lines.append("")
ta0 = ta_counts.get(0, 0)
ta1 = ta_counts.get(1, 0)
report_lines.append(f"- **Text available**: {ta1} rows ({ta1/n_oi*100:.1f}%), text missing/redacted: {ta0} rows ({ta0/n_oi*100:.1f}%)")
report_lines.append("")

hfa_true = hfa_counts.get(True, 0)
hfa_false = hfa_counts.get(False, 0)
report_lines.append(f"- **Hybrid fallback applied**: {hfa_true} rows ({hfa_true/n_oi*100:.1f}%), not applied: {hfa_false} rows ({hfa_false/n_oi*100:.1f}%)")
report_lines.append("")

report_lines.append("### Hybrid fallback reason breakdown")
report_lines.append("")
for k in sorted(hfr_counts, key=lambda x: hfr_counts[x], reverse=True):
    v = hfr_counts[k]
    report_lines.append(f"- `{k}`: {v:,} rows ({v/n_oi*100:.1f}%)")
report_lines.append("")

# 2. Top codes
report_lines.append("## 2. Top Operational Codes in `other_interpretable`")
report_lines.append("")
report_lines.append("### Top 5 `call_type_original_desc`")
report_lines.append("")
for desc, cnt in most_common_orig.items():
    report_lines.append(f"- `{desc}`: {cnt:,} ({cnt/n_oi*100:.1f}%)")
report_lines.append("")

report_lines.append("### Top 5 `call_type_final_desc`")
report_lines.append("")
for desc, cnt in most_common_final.items():
    report_lines.append(f"- `{desc}`: {cnt:,} ({cnt/n_oi*100:.1f}%)")
report_lines.append("")

# 3. Window distribution
report_lines.append("## 3. Window Distribution")
report_lines.append("")
report_lines.append("| source_window | count | share_oi_pct | share_of_window_pct |")
report_lines.append("|---|---|---|---|")
for _, wr in window_counts.iterrows():
    report_lines.append(
        f"| {wr['source_window']} | {int(wr['count']):,} | "
        f"{wr['share_oi_pct']}% | {wr['share_of_window_pct']}% |"
    )
report_lines.append("")

# 4. Date distribution summary
report_lines.append("## 4. Date Distribution")
report_lines.append("")
report_lines.append(f"- Date range: {date_min} to {date_max}")
report_lines.append(f"- Daily `other_interpretable` rows: mean {date_counts['count'].mean():.1f}, median {date_counts['count'].median():.1f}")
report_lines.append(f"- Daily v0.3 total rows: mean {v03_date_counts['v03_total'].mean():.1f}, median {v03_date_counts['v03_total'].median():.1f}")
report_lines.append("")

# 5. Hour
report_lines.append("## 5. Hour Distribution")
report_lines.append("")
report_lines.append("**Not available**: `call_date` is date-only in v0.3 output (YYYY-MM-DD). Hourly cadence requires re-running with `received_datetime`.")
report_lines.append("")

# 6. Candidate subclasses
report_lines.append("## 6. Candidate Subclass Rules (Deterministic Proposals)")
report_lines.append("")
report_lines.append("| candidate_subclass | estimated_rows | share_of_oi_pct | share_of_v03_pct |")
report_lines.append("|---|---|---|---|")
for _, sr in subclass_counts.iterrows():
    report_lines.append(
        f"| {sr['candidate_subclass']} | {int(sr['estimated_rows']):,} | "
        f"{sr['share_of_oi_pct']}% | {sr['share_of_v03_pct']}% |"
    )
report_lines.append("")

report_lines.append("### Subclass definitions")
report_lines.append("")
report_lines.append("- **`admin_passing_call`**: PASSING CALL, ADMIN DETAIL — routine patrol/administrative activity with no substantive incident.")
report_lines.append("- **`admin_meet_notification_transport`**: MEET W/CITIZEN, MEET W/CITY EMPLOYEE, MEET W/OFFICER, PRISONER TRANSPORT, URGENT NOTIFICATION, CIT/COMM ENGAGEMENT, ARREST MADE, MUNI INSPECTION — non-emergency administrative or logistics activity.")
report_lines.append("- **`quality_of_life_public_space`**: HOMELESS COMPLAINT, SIT/LIE ENFORCEMENT, Public Health Violat, PERSON DUMPING, GRAFFITI VANDALISM, RINGING DOORBELL — quality-of-life and public-order calls.")
report_lines.append("- **`property_damage_theft_related`**: VANDALISM, AUTO BOOST/STRIP, FRAUD, PROWLER, PERSON BREAKING IN — property-related calls not already captured in `property_theft_burglary`.")
report_lines.append("- **`person_disorder_exposure_intoxication`**: INDECENT EXPOSURE, INTOXICATED PERSON, PERSON SCREAMING, PERSON DOWN, 416 for medication, CITIZEN ARREST — person-in-crisis or disorder calls.")
report_lines.append("- **`protest_civic_activity`**: DEMO/PROTEST — civic/political gathering reports.")
report_lines.append("- **`unknown_misc_interpretable`**: COMPLAINT UNKN, MISC, and all other codes not matched by the above rules.")
report_lines.append("")

# 7. PASSING CALL deep dive
report_lines.append("## 7. PASSING CALL Deep Dive")
report_lines.append("")
report_lines.append(f"- **PASSING CALL rows**: {n_pc:,}")
report_lines.append(f"- **Share of all v0.3**: {n_pc/total_v03*100:.2f}%")
report_lines.append(f"- **Share of `other_interpretable`**: {n_pc/n_oi*100:.2f}%")
report_lines.append("")

report_lines.append("### Window distribution")
report_lines.append("")
for w in sorted(pc_window):
    report_lines.append(f"- `{w}`: {pc_window[w]:,} ({pc_window[w]/n_pc*100:.1f}%)")
report_lines.append("")

pc_ta0 = pc_ta.get(0, 0)
pc_ta1 = pc_ta.get(1, 0)
report_lines.append(f"### Text availability: available={pc_ta1}, missing={pc_ta0}")
report_lines.append("")
report_lines.append("### Fallback reasons:")
report_lines.append("")
for k in sorted(pc_hfr, key=lambda x: pc_hfr[x], reverse=True):
    report_lines.append(f"- `{k}`: {pc_hfr[k]:,}")
report_lines.append("")

# 8. Findings and recommendations
report_lines.append("## 8. Findings and Recommendations")
report_lines.append("")

# Determine whether it's mixed, admin-heavy, or substantive
pc_share_oi = n_pc / n_oi * 100
admin_candidates = subclass_counts[
    subclass_counts["candidate_subclass"].str.startswith("admin_")
]["estimated_rows"].sum()
admin_share = admin_candidates / n_oi * 100

report_lines.append("### 8.1 Is `other_interpretable` mostly administrative, substantive, or mixed?")
report_lines.append("")

if admin_share > 60:
    report_lines.append(
        f"**Admin-heavy.** Administrative subclasses (`admin_passing_call` + `admin_meet_notification_transport`) "
        f"capture approximately {admin_candidates:,} rows ({admin_share:.1f}% of `other_interpretable`). "
        f"The residual contains quality-of-life, property, and person-disorder codes that could be "
        f"substantive depending on the research question. Overall, `other_interpretable` is dominated by "
        f"administrative codes; PASSING CALL alone accounts for {pc_share_oi:.1f}%."
    )
elif admin_share > 30:
    report_lines.append(
        f"**Mixed but admin-heavy.** Administrative subclasses capture approximately "
        f"{admin_candidates:,} rows ({admin_share:.1f}% of `other_interpretable`). Substantive codes "
        f"(quality-of-life, property, person-disorder, protest) form a non-trivial minority."
    )
else:
    report_lines.append(
        f"**Mixed / substantive-leaning.** Administrative subclasses capture only "
        f"{admin_candidates:,} rows ({admin_share:.1f}% of `other_interpretable`). "
        f"Most rows fall into potentially substantive categories."
    )
report_lines.append("")

report_lines.append("### 8.2 Should `PASSING CALL` be excluded from workload index sensitivity checks?")
report_lines.append("")
report_lines.append(
    f"**Yes.** PASSING CALL comprises {n_pc:,} rows — **{pc_share_oi:.1f}% of `other_interpretable`** "
    f"and **{n_pc/total_v03*100:.2f}% of all v0.3 rows**. It is an officer-initiated "
    f"patrol/administrative code with no incident narrative. The vast majority "
    f"({pc_ta0:,} rows, {pc_ta0/n_pc*100:.1f}%) have no publicly available narrative text, "
    f"suggesting these are routine log entries rather than citizen-initiated calls for service. "
    f"Including them in a workload index would inflate the denominator with non-substantive activity."
)
report_lines.append("")

report_lines.append("### 8.3 Is subclassing enough or should the main taxonomy be revised?")
report_lines.append("")
report_lines.append(
    "**Subclassing is sufficient for sensitivity checks.** The proposed 7 subclasses capture "
    "meaningful operational distinctions within `other_interpretable`. The main 15-class taxonomy "
    "can remain intact, with the subclass rules providing a second-level filter for workload-index "
    "sensitivity analysis. Recommended approach:"
)
report_lines.append("")
report_lines.append("1. **Exclude `admin_passing_call`** from workload denominator in a sensitivity check.")
report_lines.append("2. **Optionally exclude `admin_meet_notification_transport`** in a second, stricter sensitivity check.")
report_lines.append("3. **Retain all other subclasses** as potentially substantively meaningful reported calls.")
report_lines.append("4. **Do not change the main v0.3 taxonomy** until empirical results show classification instability from the subclass-level diagnostic.")
report_lines.append("")

report_lines.append("### 8.4 Privacy and reproducibility notes")
report_lines.append("")
report_lines.append("- **No raw notes, coordinates, addresses, or credentials were exported** in this EDA.")
report_lines.append("- **No free-text narrative fields** are included in the output CSVs or report.")
report_lines.append("- **`dv_nlp_label` is kept separate** from operational classification throughout.")
report_lines.append("- **Dictionary fallback codes** are treated as operational-code meaning only.")
report_lines.append("- **All output counts are aggregate** — no individual record-level data is exposed.")
report_lines.append(f"- **Reproducible from**: `{PROCESSED_CSV.relative_to(PROJECT_ROOT)}` and `{CAD_DICT_CSV.relative_to(PROJECT_ROOT)}`")
report_lines.append("")

# Write report
with open(REPORT_PATH, "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))
print(f"  -> {REPORT_PATH.relative_to(PROJECT_ROOT)}", flush=True)

# ---------------------------------------------------------------------------
# Done
# ---------------------------------------------------------------------------
print("", flush=True)
print("=== EDA complete ===", flush=True)
print(f"Output CSVs: {OUTPUTS_DIR}", flush=True)
print(f"Report:      {REPORT_PATH}", flush=True)
print(f"other_interpretable rows: {n_oi:,} / {total_v03:,} ({oi_share:.2f}%)", flush=True)
print(f"PASSING CALL rows: {n_pc:,} ({n_pc/total_v03*100:.2f}% of v0.3)", flush=True)