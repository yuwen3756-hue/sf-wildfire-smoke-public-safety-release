import time
import logging
from dataclasses import dataclass, field
from typing import List
from enum import Enum

logger = logging.getLogger("cache.canary")

class CacheStatus(Enum):
    HIT = "hit"
    MISS = "miss"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"

@dataclass
class CanaryProbe:
    probe_id: str
    expected_prefix_hash: str
    expected_version: str
    timestamp: float = field(default_factory=time.time)
    status: CacheStatus = CacheStatus.UNKNOWN
    latency_ms: float = 0.0
    tokens_cached: int = 0
    tokens_total: int = 0

    @property
    def cache_ratio(self) -> float:
        if self.tokens_total == 0:
            return 0.0
        return self.tokens_cached / self.tokens_total


class CacheCanaryMonitor:
    """
    Audits incoming requests and alerts on sudden drops in cache hit rate.
    """

    def __init__(self, alert_threshold: float = 0.8):
        self._probes: List[CanaryProbe] = []
        self.alert_threshold = alert_threshold

    def record(self, probe: CanaryProbe) -> None:
        self._probes.append(probe)
        if probe.status == CacheStatus.MISS:
            logger.warning(
                f"Cache MISS on probe {probe.probe_id} for version {probe.expected_version}."
            )
        self._check_alerts()

    def _check_alerts(self) -> None:
        recent = self._probes[-100:]
        if len(recent) < 10:
            return
        miss_rate = sum(1 for p in recent if p.status == CacheStatus.MISS) / len(recent)
        if miss_rate > (1.0 - self.alert_threshold):
            logger.error(
                f"CRITICAL CACHE DEGRADATION: Miss rate is {miss_rate:.1%}. "
                f"Expected hit rate: {self.alert_threshold:.1%}"
            )

    @property
    def hit_rate(self) -> float:
        if not self._probes:
            return 0.0
        hits = sum(1 for p in self._probes if p.status in (CacheStatus.HIT, CacheStatus.DEGRADED))
        return hits / len(self._probes)
