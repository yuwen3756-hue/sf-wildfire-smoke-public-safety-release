from __future__ import annotations

import json

from conftest import project_path, read_csv_or_skip


def test_schema_report_documents_expected_fields_when_available():
    report_path = project_path("data", "metadata", "schema_report.json")
    if not report_path.exists():
        # Fallback checks processed files once implementation exists.
        sf = read_csv_or_skip("data", "interim", "sf_calls_clean.csv")
        assert any("date" in column.lower() or "time" in column.lower() for column in sf.columns)
        assert any("call" in column.lower() and "type" in column.lower() for column in sf.columns)
        return

    report = json.loads(report_path.read_text(encoding="utf-8"))
    sf = report.get("san_francisco", {})
    dallas = report.get("dallas", {})
    austin = report.get("austin", {})

    assert sf.get("timestamp_field")
    assert sf.get("structured_call_type_field")
    assert "call_type_original_notes" in sf.get("columns", []) or sf.get("notes_field_absent_reason")
    assert "offensenarrative" in dallas.get("columns", []) or dallas.get("offensenarrative_absent_reason")
    assert "text_fields" in austin


def test_classified_sf_contains_required_flags():
    df = read_csv_or_skip("data", "processed", "sf_calls_classified.csv")
    required = {
        "dv_structured_flag",
        "dv_notes_flag",
        "dv_combined_flag",
        "dv_negation_flag",
        "dv_keyword_hit",
        "text_available_flag",
        "text_redacted_flag",
    }
    assert required.issubset(df.columns), f"Missing flags: {sorted(required - set(df.columns))}"
