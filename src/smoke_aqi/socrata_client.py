"""
socrata_client.py — Socrata Open Data API client with cache-first checks.

Provides ``socrata_fetch()``, a reusable function to pull data from any
public Socrata endpoint and cache the result as a local JSON file.  On
subsequent calls the cache is used without network access.

Caching note: respects optional staleness (stale_days > 0 re-fetches).
"""

from __future__ import annotations

import json
import time
import logging
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger("smoke_aqi.socrata_client")


def socrata_fetch(
    base_url: str,
    query: str,
    cache_dir: Path,
    cache_prefix: str,
    app_token: str = "",
    timeout: int = 300,
    stale_days: int = 0,
) -> List[dict]:
    """
    Fetch all pages from a Socrata endpoint with local JSON caching.

    Parameters
    ----------
    base_url : str
        Socrata resource endpoint (e.g. ``https://data.sfgov.org/resource/gnap-fj3u.json``).
    query : str
        SoQL query string **without** leading ``?``.
    cache_dir : Path
        Directory for cached JSON files (created if missing).
    cache_prefix : str
        Filename prefix — ``.json`` is appended.
    app_token : str
        Optional Socrata application token (sent as ``X-App-Token`` header).
    timeout : int
        HTTP timeout in seconds (default 300).
    stale_days : int
        If > 0, re-download when the cache file is older than this many days.

    Returns
    -------
    list of dict
        All rows from all pages, as a list of JSON-decoded dicts.
    """
    import urllib.request
    import urllib.error

    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = cache_dir / f"{cache_prefix}.json"

    # ------ staleness check ------
    if cache_path.exists() and stale_days > 0:
        age_sec = time.time() - cache_path.stat().st_mtime
        if age_sec > stale_days * 86400:
            logger.info("Cache is stale (>%d days), re-downloading %s", stale_days, cache_prefix)
            cache_path.unlink()

    # ------ cache hit ------
    if cache_path.exists():
        logger.info("Socrata cache HIT for %s (%s)", cache_prefix, cache_path)
        with open(cache_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        logger.info("  %d rows loaded from cache", len(data))
        return data

    # ------ cache miss: download ------
    logger.info("Socrata cache MISS – downloading %s …", base_url)

    all_rows: List[dict] = []
    offset = 0
    limit = 50000
    max_retries = 3

    while True:
        paginated_query = f"{query}&$offset={offset}&$limit={limit}"
        url = f"{base_url}?{paginated_query}"
        logger.debug("Fetching offset=%d …", offset)

        for attempt in range(1, max_retries + 1):
            req = urllib.request.Request(url)
            if app_token:
                req.add_header("X-App-Token", app_token)
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    chunk = json.loads(resp.read().decode("utf-8"))
                break  # success — exit retry loop
            except Exception as exc:
                logger.warning(
                    "Attempt %d/%d for %s failed: %s",
                    attempt, max_retries, cache_prefix, exc,
                )
                if attempt == max_retries:
                    raise
                time.sleep(2 ** attempt)

        if not chunk:
            break
        all_rows.extend(chunk)
        if len(chunk) < limit:
            break
        offset += limit

    logger.info("Downloaded %d rows total.", len(all_rows))
    with open(cache_path, "w", encoding="utf-8") as fh:
        json.dump(all_rows, fh, ensure_ascii=False)

    return all_rows