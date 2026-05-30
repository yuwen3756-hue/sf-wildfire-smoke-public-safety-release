"""
classification — Reusable CAD/NLP classification pipeline library.

Provides importable modules for:
- ``cad_dictionary``       – Token dictionaries and mapping fallbacks for
                             deterministic dispatch classifications.
- ``first_order_taxonomy`` – Structured definitions of first-order call classes.
- ``hybrid_classifier``    – The hybrid classification flow (classify_cad_records),
                             combining dictionary lookups and LLM classifications
                             with text-availability correction.
- ``nlp_cache``            – Prompt versioning and DeepSeek-V4 API call caching.
- ``validation``           – Verification checks for structural validation of
                             classification outputs.

All modules are privacy-aware: note columns are stripped from outputs and
never stored in classification results.
"""

__version__ = "0.1.0"
__all__ = [
    "cad_dictionary",
    "first_order_taxonomy",
    "hybrid_classifier",
    "nlp_cache",
    "validation",
]