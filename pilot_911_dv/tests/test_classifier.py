from __future__ import annotations

import importlib

import pytest


SYNTHETIC_CASES = [
    ("RP states husband hit her", True, False),
    ("boyfriend threatened caller", True, False),
    ("not dv, verbal only", False, True),
    ("no domestic violence reported", False, True),
    ("restraining order violation by ex boyfriend", True, False),
    ("roommate argument, no weapons", False, False),
    ("wife says husband choking her", True, False),
    ("civil standby for property exchange", False, False),
]


def _classify_one(text: str) -> dict:
    module = importlib.import_module("pilot_911_dv.src.classify_dv")
    for name in ("classify_text", "classify_note_text", "classify_note"):
        fn = getattr(module, name, None)
        if callable(fn):
            result = fn(text)
            if isinstance(result, dict):
                return result
            raise AssertionError(f"{name} must return a dict of DV flags")
    raise AssertionError(
        "classifier module must expose classify_text, classify_note_text, or classify_note"
    )


@pytest.mark.parametrize("text,expected_dv,expected_negation", SYNTHETIC_CASES)
def test_synthetic_classifier_cases(text: str, expected_dv: bool, expected_negation: bool):
    result = _classify_one(text)
    assert "dv_notes_flag" in result
    assert "dv_negation_flag" in result
    assert "dv_keyword_hit" in result
    assert bool(result["dv_notes_flag"]) is expected_dv
    assert bool(result["dv_negation_flag"]) is expected_negation
    if expected_dv:
        assert str(result["dv_keyword_hit"]).strip()
