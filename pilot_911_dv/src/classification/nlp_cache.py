"""
nlp_cache.py — Prompt versioning and DeepSeek-V4 API call caching.

Provides the caching infrastructure for the LLM classification layer:
- Deterministic prompt-content hashing for cache keys
- JSONL cache index loading and record appending
- ``_call_deepseek()`` with cache-first behaviour and retries
- Prompt template constants for the first-order classifier

All API keys are read from the ``DEEPSEEK_API_KEY`` environment variable.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import time
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger("classification.nlp_cache")

# ---------------------------------------------------------------------------
# Prompt version & templates
# ---------------------------------------------------------------------------
_PROMPT_VERSION = "v3.0.1"

_CLASSIFIER_SYSTEM_PROMPT = (
    "You are an expert public-safety CAD classifier. Assign one of the "
    "following first-order classes based on the incident description: "
    + "; ".join([
        "Assault / Threat / Fight",
        "Traffic / Vehicle",
        "Theft / Property",
        "Alarm",
        "Noise / Nuisance",
        "Suspicious",
        "Welfare / Mental Health",
        "Weapons / Violence / Public Safety",
        "Medical / EMS",
        "Fire / Smoke / Hazard",
        "Administrative",
        "Civil Standby",
        "Missing Person / Child Custody",
        "Domestic / Family Conflict (Gendered DV / IPV / Conflict)",
    ])
    + ". If no class fits well, return 'Other'."
)


def _build_user_prompt(record_text: str) -> str:
    """Construct a user prompt for a single CAD record's text."""
    return (
        "Classify this CAD incident description into one first-order class:\n\n"
        f"INCIDENT: {record_text}\n\n"
        "Return ONLY the class name, nothing else."
    )


# ---------------------------------------------------------------------------
# Cache key hashing
# ---------------------------------------------------------------------------

def _hash_prompt_content(system_prompt: str, user_content: str) -> str:
    """Create a deterministic cache key from prompt content."""
    payload = json.dumps(
        {
            "system": system_prompt,
            "user": user_content,
            "version": _PROMPT_VERSION,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------------------
# Default cache directory
# ---------------------------------------------------------------------------
DEFAULT_CACHE_DIR = Path(__file__).resolve().parents[2] / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset" / "data" / "interim"


# ---------------------------------------------------------------------------
# Cache I/O
# ---------------------------------------------------------------------------

def _load_cache_index(cache_path: Path) -> Dict[str, str]:
    """Load the JSONL cache into a dict keyed by prompt hash."""
    cache: Dict[str, str] = {}
    if cache_path.exists():
        with open(cache_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    cache[entry["hash"]] = entry.get("response", "")
                except json.JSONDecodeError:
                    continue
    return cache


# ---------------------------------------------------------------------------
# DeepSeek API call
# ---------------------------------------------------------------------------

_DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
_DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")


def _call_deepseek(
    system_prompt: str,
    user_content: str,
    cache: Dict[str, str],
    cache_path: Path,
    api_key: str = "",
    model: str = "",
    temperature: float = 0.0,
) -> str:
    """
    Call DeepSeek-V4 API with cache-first behaviour.

    Returns the LLM response text. Caches by prompt-content hash in a
    JSONL file so re-runs are free.

    Parameters
    ----------
    system_prompt : str
    user_content : str
    cache : dict
        In-memory cache dict (modified in place).
    cache_path : Path
        JSONL file path for persistent cache.
    api_key : str
        DeepSeek API key (defaults to ``DEEPSEEK_API_KEY`` env var).
    model : str
        Model name (defaults to ``DEEPSEEK_MODEL`` env var).
    temperature : float
        Sampling temperature (0.0 = deterministic).

    Returns
    -------
    str
        LLM response text.
    """
    prompt_hash = _hash_prompt_content(system_prompt, user_content)

    # In-memory hit
    if prompt_hash in cache:
        return cache[prompt_hash]

    if not api_key:
        api_key = _DEEPSEEK_API_KEY
    if not model:
        model = _DEEPSEEK_MODEL

    if not api_key:
        raise RuntimeError("DEEPSEEK_API_KEY environment variable not set")

    import urllib.request
    import urllib.error

    url = "https://api.deepseek.com/v1/chat/completions"
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            "temperature": temperature,
            "max_tokens": 32,
        },
        ensure_ascii=False,
    )

    req = urllib.request.Request(
        url,
        data=payload.encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )

    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            response_text = body["choices"][0]["message"]["content"].strip()
            # Persist to cache
            cache[prompt_hash] = response_text
            with open(cache_path, "a", encoding="utf-8") as f:
                json.dump(
                    {"hash": prompt_hash, "response": response_text},
                    f,
                    ensure_ascii=False,
                )
                f.write("\n")
            return response_text
        except (urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
            if attempt == 3:
                raise RuntimeError(
                    f"DeepSeek API failed after 3 attempts: {exc}"
                ) from exc
            time.sleep(2 ** attempt)

    return "Other"