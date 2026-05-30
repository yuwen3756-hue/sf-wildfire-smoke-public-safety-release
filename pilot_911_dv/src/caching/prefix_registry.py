from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Optional
import hashlib
from .normalizer import DeterministicSerializer

@dataclass
class VersionedPrefix:
    """
    Metadata container for a cache-critical prefix.
    """
    content: str
    version: str                          # e.g., "v1.2.0"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


    content_hash: str = field(init=False)
    deprecated: bool = False
    superseded_by: Optional[str] = None

    def __post_init__(self):
        canonical = DeterministicSerializer.canonical_prompt(self.content)
        self.content_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    @property
    def cache_key(self) -> str:
        return f"{self.version}:{self.content_hash}"


class PrefixRegistry:
    """
    Registry for managing versioned prompt prefixes and deprecations.
    """

    def __init__(self):
        self._prefixes: Dict[str, VersionedPrefix] = {}

    def register(self, prefix: VersionedPrefix) -> None:
        major_v = prefix.version.split(".")[0]
        for key, existing in list(self._prefixes.items()):
            if key.startswith(major_v) and not existing.deprecated:
                existing.deprecated = True
                existing.superseded_by = prefix.version
        self._prefixes[prefix.version] = prefix

    def get_active(self, version: str) -> Optional[VersionedPrefix]:
        prefix = self._prefixes.get(version)
        if prefix and not prefix.deprecated:
            return prefix
        return None

    def get_latest(self, family: str) -> Optional[VersionedPrefix]:
        candidates = [
            p for p in self._prefixes.values()
            if p.version.startswith(family) and not p.deprecated
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda p: p.created_at)
