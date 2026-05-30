import hashlib
import json
import unicodedata
from typing import Any

class DeterministicSerializer:
    """
    Enforces byte-identical serialization for cache-critical prompt prefixes.
    Any drift in this pipeline will result in cache invalidation.
    """

    @staticmethod
    def normalize_unicode(text: str) -> str:
        """NFC normalization prevents invisible Unicode character drift."""
        return unicodedata.normalize("NFC", text)

    @staticmethod
    def stable_json(obj: Any) -> str:
        """
        Serializes JSON deterministically: keys sorted, compact separators,
        ASCII output, and no NaN/Infinity values allowed.
        """
        return json.dumps(
            obj,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )

    @staticmethod
    def canonical_prompt(prompt: str) -> str:
        """Normalizes whitespaces, line endings, and Unicode form."""
        normalized = unicodedata.normalize("NFC", prompt)
        # Standardize line endings and strip trailing spaces from each line
        lines = [line.replace("\r\n", "\n").rstrip() for line in normalized.splitlines()]
        # Remove consecutive empty lines and trim
        return "\n".join(lines).strip()

    @staticmethod
    def fingerprint(text: str) -> str:
        """Computes the SHA-256 fingerprint of the prompt bytes."""
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
