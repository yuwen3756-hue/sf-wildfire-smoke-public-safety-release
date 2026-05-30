import pytest
from pilot_911_dv.src.caching.normalizer import DeterministicSerializer
from pilot_911_dv.src.caching.prefix_registry import PrefixRegistry, VersionedPrefix
from pilot_911_dv.src.caching.cache_monitor import CacheCanaryMonitor, CanaryProbe, CacheStatus
from pilot_911_dv.src.caching.provider_manager import CacheFallbackManager, ProviderEndpoint, ProviderStatus

class TestDeterministicSerialization:
    """Verifies that serialization rules remain deterministic across executions."""

    def test_json_ordering(self):
        """Verifies JSON key sorting is deterministic."""
        obj_a = {"z": 1, "a": 2, "m": 3}
        obj_b = {"a": 2, "m": 3, "z": 1}
        assert DeterministicSerializer.stable_json(obj_a) == DeterministicSerializer.stable_json(obj_b)

    def test_unicode_normalization(self):
        """Verifies identical composition of composite characters."""
        nfc_char = "caf\u00e9"  # é as single char
        nfd_char = "cafe\u0301"  # e + accent
        assert nfc_char != nfd_char
        assert DeterministicSerializer.normalize_unicode(nfc_char) == DeterministicSerializer.normalize_unicode(nfd_char)

    def test_whitespace_truncation(self):
        """Verifies that trailing carriage returns and spaces are removed."""
        dirty_prompt = "System instructions.   \r\n\n  "
        clean = DeterministicSerializer.canonical_prompt(dirty_prompt)
        assert clean == "System instructions."

    def test_fingerprint_stability(self):
        """Verifies that identical strings consistently produce the same hash."""
        text = "DeepSeek System Prompt"
        fp_a = DeterministicSerializer.fingerprint(text)
        fp_b = DeterministicSerializer.fingerprint(text)
        assert fp_a == fp_b
        assert len(fp_a) == 64


class TestVersionedPrefixes:
    """Verifies prefix version control logic."""

    def test_cache_key_generation(self):
        prefix = VersionedPrefix(content="Instructions", version="v1.0.0")
        assert "v1.0.0" in prefix.cache_key

    def test_deprecation_on_upgrade(self):
        registry = PrefixRegistry()
        old = VersionedPrefix(content="V1 prompt", version="v1.0.0")
        new = VersionedPrefix(content="V1.1 prompt", version="v1.1.0")
        registry.register(old)
        registry.register(new)
        assert old.deprecated is True
        assert old.superseded_by == "v1.1.0"


class TestCacheCanaries:
    """Verifies canary monitoring and threshold detection."""

    def test_degraded_ratio_calculation(self):
        probe = CanaryProbe(
            probe_id="p-1",
            expected_prefix_hash="hash",
            expected_version="v1",
            status=CacheStatus.DEGRADED,
            tokens_cached=600,
            tokens_total=1000
        )
        assert probe.cache_ratio == 0.6

    def test_alert_threshold_breach(self):
        monitor = CacheCanaryMonitor(alert_threshold=0.8)
        # Record 2 hits and 8 misses
        for i in range(2):
            monitor.record(CanaryProbe("h", "x", "v", status=CacheStatus.HIT))
        for i in range(8):
            monitor.record(CanaryProbe("m", "x", "v", status=CacheStatus.MISS))
        assert monitor.hit_rate == 0.2


class TestFallbackBehavior:
    """Verifies provider failover logic."""

    def test_failover_routing(self):
        manager = CacheFallbackManager()
        p1 = ProviderEndpoint("p1", "http://p1", "ds-v3", 1)
        p2 = ProviderEndpoint("p2", "http://p2", "ds-v3", 2)
        manager.register(p1)
        manager.register(p2)

        # Trigger failover on p1
        manager.failover(p1)
        active = manager.get_active()
        assert active.name == "p2"
