#!/usr/bin/env python3
"""
Unit tests for the v0.3 hybrid classification pipeline.

Verifies:
  - Operational unclassifiable calls correctly fall back to dictionary classes.
  - Redacted (NaN text) calls are mapped to fallback classes and flagged in metadata.
  - dv_nlp_label remains "not_classifiable" for all fallback records.
  - LLM-classified records are not affected by fallback when they have a valid class.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

# Ensure the src directory is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "pilot_911_dv" / "src"
sys.path.insert(0, str(SRC_DIR))

from build_sf_orange_sky_first_order_nlp_v3 import (
    apply_hybrid_fallback,
    map_fallback_class,
    load_cad_dict,
    safe_hash,
    FIRST_ORDER_CLASSES,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def cad_dict():
    """Load the real CAD dictionary for integration-style tests."""
    return load_cad_dict()


@pytest.fixture
def sample_raw_cad_map():
    """A small synthetic raw_cad_map mirroring the real source-data structure."""
    return {
        safe_hash("CAD001"): {"call_type_original": "585", "call_type_final": "585"},
        safe_hash("CAD002"): {"call_type_original": "916", "call_type_final": "916"},
        safe_hash("CAD003"): {"call_type_original": "ZZZ99", "call_type_final": "800ST"},
        safe_hash("CAD004"): {"call_type_original": "ZZZ99", "call_type_final": "ZZZ99"},
        safe_hash("CAD005"): {"call_type_original": "585", "call_type_final": "585"},
        safe_hash("CAD006"): {"call_type_original": "585", "call_type_final": "585"},
    }


# ---------------------------------------------------------------------------
# Tests: map_fallback_class
# ---------------------------------------------------------------------------

def test_map_fallback_class_empty():
    """Empty / NaN descriptions return unclassifiable_code_context."""
    assert map_fallback_class("") == "unclassifiable_code_context"
    assert map_fallback_class(float("nan")) == "unclassifiable_code_context"


def test_map_fallback_class_traffic():
    """Traffic-related dictionary descriptions map correctly."""
    assert map_fallback_class("TRAFFIC STOP") == "traffic_vehicle"
    assert map_fallback_class("TOW TRUCK") == "traffic_vehicle"
    assert map_fallback_class("PARKING VIOLATION") == "traffic_vehicle"


def test_map_fallback_class_domestic():
    """Domestic-related descriptions map correctly."""
    assert map_fallback_class("DOMESTIC DISPUTE") == "domestic_family_conflict"
    assert map_fallback_class("FAMILY DISTURBANCE") == "domestic_family_conflict"


def test_map_fallback_class_assault():
    """Assault/threat descriptions map correctly."""
    assert map_fallback_class("ASSAULT") == "assault_threat_fight"
    assert map_fallback_class("THREATS REPORTED") == "assault_threat_fight"


def test_map_fallback_class_suspicious():
    """Suspicious/trespass descriptions map correctly."""
    assert map_fallback_class("SUSPICIOUS PERSON") == "suspicious_trespass_security"
    assert map_fallback_class("SUSPICIOUS VEHICLE") == "suspicious_trespass_security"


def test_map_fallback_class_welfare():
    """Welfare/mental health descriptions map correctly."""
    assert map_fallback_class("WELL BEING CHECK") == "welfare_mental_health"
    assert map_fallback_class("MENTALLY DISTURBED") == "welfare_mental_health"


def test_map_fallback_class_noise():
    """Noise descriptions map correctly."""
    assert map_fallback_class("LOUD NOISE") == "noise_disturbance"


def test_map_fallback_class_fire():
    """Fire/smoke descriptions map correctly."""
    assert map_fallback_class("FIRE REPORTED") == "fire_smoke_hazard"


def test_map_fallback_class_medical():
    """Medical descriptions map correctly."""
    assert map_fallback_class("MEDICAL AIDED CASE") == "medical_ems"


def test_map_fallback_class_theft():
    """Theft descriptions map correctly."""
    assert map_fallback_class("BURGLARY REPORT") == "property_theft_burglary"


def test_map_fallback_class_alarm():
    """Alarm/admin descriptions map correctly."""
    assert map_fallback_class("ALARM SOUNDING") == "alarm_admin_service"


def test_map_fallback_class_weapons():
    """Weapons descriptions map correctly."""
    assert map_fallback_class("SHOTS FIRED") == "weapons_violence_public_safety"


def test_map_fallback_class_missing():
    """Missing person descriptions map correctly."""
    assert map_fallback_class("MISSING PERSON REPORT") == "missing_person_child_custody"


def test_map_fallback_class_other():
    """Generic descriptions fall through to other_interpretable."""
    assert map_fallback_class("ADMIN DETAIL") == "other_interpretable"
    assert map_fallback_class("BEGINNING OF WATCH") == "other_interpretable"


def test_map_fallback_output_in_valid_classes():
    """Every output of map_fallback_class must be in FIRST_ORDER_CLASSES."""
    test_descriptions = [
        "TRAFFIC STOP",
        "DOMESTIC DISPUTE",
        "ASSAULT",
        "SUSPICIOUS PERSON",
        "WELL BEING CHECK",
        "LOUD NOISE",
        "FIRE REPORTED",
        "MEDICAL AIDED CASE",
        "BURGLARY REPORT",
        "ALARM SOUNDING",
        "SHOTS FIRED",
        "MISSING PERSON REPORT",
        "ADMIN DETAIL",
        "",
        "MENTALLY DISTURBED",
        "PARKING VIOLATION",
        "THEFT REPORT",
    ]
    for desc in test_descriptions:
        result = map_fallback_class(desc)
        assert result in FIRST_ORDER_CLASSES, f"map_fallback_class('{desc}') = '{result}' not in FIRST_ORDER_CLASSES"


# ---------------------------------------------------------------------------
# Tests: apply_hybrid_fallback - LLM can classify, no fallback needed
# ---------------------------------------------------------------------------

def test_no_fallback_when_llm_classified(cad_dict, sample_raw_cad_map):
    """LLM result with a valid class and available text should not trigger fallback."""
    llm_rec = {
        "first_order_class": "traffic_vehicle",
        "dv_nlp_label": "negative",
        "dv_reason_code": "non_domestic",
        "classification_confidence": 0.9,
        "domestic_relation_signal": False,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD005"),
        "text_available": 1,
        "classification_text": "Traffic stop on Market St",
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, sample_raw_cad_map, cad_dict)
    assert result["first_order_class"] == "traffic_vehicle"
    assert result["dv_nlp_label"] == "negative"
    assert result["hybrid_fallback_applied"] is False


# ---------------------------------------------------------------------------
# Tests: apply_hybrid_fallback - LLM unclassifiable, dictionary match
# ---------------------------------------------------------------------------

def test_fallback_from_unclassifiable_with_dict_match(cad_dict, sample_raw_cad_map):
    """When LLM returns unclassifiable_code_context and dictionary matches, update first_order_class."""
    llm_rec = {
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "dv_reason_code": "insufficient_text",
        "classification_confidence": 0.0,
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD001"),  # maps to code "585" = TRAFFIC STOP
        "text_available": 1,
        "classification_text": "xxx",  # short text, LLM can't classify
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, sample_raw_cad_map, cad_dict)
    assert result["first_order_class"] == "traffic_vehicle"  # from dict: "585" -> TRAFFIC STOP
    assert result["dv_nlp_label"] == "not_classifiable"
    assert result["hybrid_fallback_applied"] is True
    assert result["hybrid_fallback_reason"] == "llm_unclassifiable_dict_fallback"
    assert "matched_original" in result["hybrid_fallback_source"]


def test_fallback_from_unclassifiable_final_code_match(cad_dict, sample_raw_cad_map):
    """When original code is unknown but final code matches, use final."""
    llm_rec = {
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "dv_reason_code": "insufficient_text",
        "classification_confidence": 0.0,
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD003"),  # original ZZZ99 (no match), final 800ST (MENTALLY DISTURBED)
        "text_available": 1,
        "classification_text": "check",
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, sample_raw_cad_map, cad_dict)
    assert result["first_order_class"] == "welfare_mental_health"  # MENTALLY DISTURBED
    assert result["hybrid_fallback_applied"] is True
    assert "matched_final" in result["hybrid_fallback_source"]


def test_fallback_from_unclassifiable_no_dict_match(cad_dict, sample_raw_cad_map):
    """When neither original nor final code matches dictionary, use description mapping."""
    llm_rec = {
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "dv_reason_code": "insufficient_text",
        "classification_confidence": 0.0,
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD004"),  # ZZZ99 / ZZZ99: no dict match
        "text_available": 1,
        "classification_text": "some text",
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, sample_raw_cad_map, cad_dict)
    # No description to map, so stays unclassifiable
    assert result["first_order_class"] == "unclassifiable_code_context"
    assert result["hybrid_fallback_applied"] is True
    assert "unmatched" in result["hybrid_fallback_source"]


# ---------------------------------------------------------------------------
# Tests: apply_hybrid_fallback - Redacted / missing text
# ---------------------------------------------------------------------------

def test_fallback_redacted_text(cad_dict, sample_raw_cad_map):
    """Redacted calls (NaN text) should fall back to dictionary and be flagged."""
    llm_rec = {
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "dv_reason_code": "insufficient_text",
        "classification_confidence": 0.0,
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD002"),  # code "916" = SUSPICIOUS VEHICLE
        "text_available": 0,
        "classification_text": float("nan"),
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, sample_raw_cad_map, cad_dict)
    assert result["first_order_class"] == "suspicious_trespass_security"
    assert result["dv_nlp_label"] == "not_classifiable"
    assert result["dv_reason_code"] == "insufficient_text"
    assert result["hybrid_fallback_applied"] is True
    assert result["hybrid_fallback_reason"] == "possibly_sensitive_suppressed"


def test_fallback_empty_string_text(cad_dict, sample_raw_cad_map):
    """Empty string text (not NaN) should also trigger fallback."""
    llm_rec = {
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "dv_reason_code": "insufficient_text",
        "classification_confidence": 0.0,
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD006"),  # code "585" = TRAFFIC STOP
        "text_available": 0,
        "classification_text": "",
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, sample_raw_cad_map, cad_dict)
    assert result["first_order_class"] == "traffic_vehicle"
    assert result["hybrid_fallback_reason"] == "possibly_sensitive_suppressed"


def test_fallback_redacted_without_raw_cad_map(cad_dict):
    """Even without a raw_cad_map entry, redacted records should be handled gracefully."""
    llm_rec = {
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "dv_reason_code": "insufficient_text",
        "classification_confidence": 0.0,
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD_UNKNOWN"),
        "text_available": 0,
        "classification_text": float("nan"),
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, {}, cad_dict)
    assert result["hybrid_fallback_applied"] is True
    assert result["hybrid_fallback_reason"] == "possibly_sensitive_suppressed"
    assert result["first_order_class"] == "unclassifiable_code_context"


# ---------------------------------------------------------------------------
# Tests: DV signal integrity
# ---------------------------------------------------------------------------

def test_fallback_never_generates_dv_positive(cad_dict, sample_raw_cad_map):
    """Dictionary fallback must NEVER assign positive DV evidence."""
    llm_rec = {
        "first_order_class": "unclassifiable_code_context",
        "dv_nlp_label": "not_classifiable",
        "dv_reason_code": "insufficient_text",
        "classification_confidence": 0.0,
        "domestic_relation_signal": None,
        "legal_protection_signal": None,
        "violence_or_threat_signal": None,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD001"),
        "text_available": 1,
        "classification_text": "something",
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, sample_raw_cad_map, cad_dict)
    assert result["dv_nlp_label"] == "not_classifiable"
    assert result["dv_nlp_label"] != "positive"
    assert result["dv_nlp_label"] != "negative"

    # Also for redacted
    row_dict_redacted = {
        "record_id_hash": safe_hash("CAD001"),
        "text_available": 0,
        "classification_text": float("nan"),
    }
    result2 = apply_hybrid_fallback(llm_rec, row_dict_redacted, sample_raw_cad_map, cad_dict)
    assert result2["dv_nlp_label"] == "not_classifiable"


def test_fallback_preserves_llm_dv_when_no_fallback(cad_dict, sample_raw_cad_map):
    """When fallback does not apply, the LLM's DV label is preserved."""
    llm_rec = {
        "first_order_class": "domestic_family_conflict",
        "dv_nlp_label": "positive",
        "dv_reason_code": "intimate_partner",
        "classification_confidence": 0.85,
        "domestic_relation_signal": True,
        "legal_protection_signal": None,
        "violence_or_threat_signal": True,
    }
    row_dict = {
        "record_id_hash": safe_hash("CAD005"),
        "text_available": 1,
        "classification_text": "Domestic violence reported, partner assault",
    }
    result = apply_hybrid_fallback(llm_rec, row_dict, sample_raw_cad_map, cad_dict)
    assert result["dv_nlp_label"] == "positive"
    assert result["first_order_class"] == "domestic_family_conflict"
    assert result["hybrid_fallback_applied"] is False


# ---------------------------------------------------------------------------
# Tests: CAD dictionary integration
# ---------------------------------------------------------------------------

def test_real_dict_has_expected_codes(cad_dict):
    """Verify the real CAD dictionary loads and contains known codes."""
    assert len(cad_dict) > 100, f"Expected >100 entries in CAD dict, got {len(cad_dict)}"
    # Verify known codes from Police_Call_Types_20260529.csv
    assert "585" in cad_dict  # TRAFFIC STOP
    assert "916" in cad_dict  # SUSPICIOUS VEHICLE
    assert "917" in cad_dict  # SUSPICIOUS PERSON
    assert "800ST" in cad_dict  # MENTALLY DISTURBED
    # Check structure
    entry = cad_dict["585"]
    assert "description" in entry
    assert "priority" in entry
    assert entry["description"] == "TRAFFIC STOP"


# ---------------------------------------------------------------------------
# Integration: verify first_order_class contract
# ---------------------------------------------------------------------------

def test_all_fallback_outputs_in_first_order_classes(cad_dict):
    """Verify that map_fallback_class always returns a value in FIRST_ORDER_CLASSES when
    tested against every description in the loaded CAD dictionary."""
    for code, entry in cad_dict.items():
        desc = str(entry.get("description", ""))
        result = map_fallback_class(desc)
        assert result in FIRST_ORDER_CLASSES, (
            f"map_fallback_class('{desc}') returned '{result}' - not in FIRST_ORDER_CLASSES"
        )


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
