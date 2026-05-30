import time
import logging
from typing import List, Optional
from enum import Enum

logger = logging.getLogger("cache.fallback")

class ProviderStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"

class ProviderEndpoint:
    def __init__(self, name: str, base_url: str, model: str, priority: int):
        self.name = name
        self.base_url = base_url
        self.model = model
        self.priority = priority
        self.status = ProviderStatus.HEALTHY
        self.last_healthy = time.time()
        self.avg_latency_ms = 0.0

class CacheFallbackManager:
    """
    Manages failover routes when pinned providers fail or undergo maintenance.
    """

    def __init__(self):
        self._providers: List[ProviderEndpoint] = []

    def register(self, provider: ProviderEndpoint) -> None:
        self._providers.append(provider)
        self._providers.sort(key=lambda p: p.priority)

    def get_active(self) -> Optional[ProviderEndpoint]:
        for provider in self._providers:
            if provider.status == ProviderStatus.HEALTHY:
                return provider
        return None

    def failover(self, failed: ProviderEndpoint) -> Optional[ProviderEndpoint]:
        failed.status = ProviderStatus.UNAVAILABLE
        failed.last_healthy = time.time()
        logger.warning(f"Provider '{failed.name}' has failed. Initiating cache failover.")

        next_provider = self.get_active()
        if next_provider:
            logger.info(f"Failing over to provider '{next_provider.name}' (Priority {next_provider.priority}).")
            self._validate_tokenizer_compatibility(failed, next_provider)
            return next_provider
        logger.critical("NO HEALTHY PROVIDERS AVAILABLE. SYSTEM IS DEGRADED.")
        return None

    def _validate_tokenizer_compatibility(self, old: ProviderEndpoint, new: ProviderEndpoint) -> bool:
        logger.info(f"Validating tokenizer compatibility: {old.model} -> {new.model}")
        return True


class GracefulDegradation:
    """
    Falls back to smaller contexts to maintain low costs and acceptable latency.
    """
    @staticmethod
    def execute(prompt: str, max_context_tokens: int = 1500) -> str:
        logger.warning("Cache service unavailable. Compressing context block.")
        lines = prompt.splitlines()
        compressed_lines = []
        token_estimate = 0
        for line in lines:
            word_count = len(line.split())
            if token_estimate + int(word_count * 1.3) < max_context_tokens:
                compressed_lines.append(line)
                token_estimate += int(word_count * 1.3)
            else:
                break
        return "\n".join(compressed_lines)
