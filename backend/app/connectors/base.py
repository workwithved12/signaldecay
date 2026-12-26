"""Base HTTP connector with timeout, retry, backoff, and in-memory TTL cache."""

import time
from typing import Any, Dict, Optional, Tuple
import httpx
from app.core.config import get_settings
from app.core.logging import logger


class BaseConnector:
    def __init__(self, source_name: str, base_url: str):
        self.source_name = source_name
        self.base_url = base_url.rstrip("/")
        self.settings = get_settings()
        self._cache: Dict[str, Tuple[float, Any]] = {}

    def _get_cached(self, key: str) -> Optional[Any]:
        entry = self._cache.get(key)
        if not entry:
            return None
        ts, data = entry
        if time.time() - ts > self.settings.CACHE_TTL_SECONDS:
            self._cache.pop(key, None)
            return None
        return data

    def _set_cached(self, key: str, data: Any) -> None:
        self._cache[key] = (time.time(), data)

    def fetch_json(self, url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        cache_key = f"{url}:{sorted((params or {}).items())}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        last_err: Optional[Exception] = None
        for attempt in range(1, self.settings.HTTP_MAX_RETRIES + 1):
            try:
                with httpx.Client(timeout=self.settings.HTTP_TIMEOUT_SECONDS) as client:
                    resp = client.get(url, params=params)
                    if resp.status_code == 429:
                        wait = 2 ** attempt
                        logger.warning("%s rate limited (429), sleeping %ss", self.source_name, wait)
                        time.sleep(wait)
                        continue
                    resp.raise_for_status()
                    data = resp.json()
                    self._set_cached(cache_key, data)
                    return data
            except Exception as exc:
                last_err = exc
                logger.warning(
                    "%s request failed (attempt %d/%d): %s",
                    self.source_name,
                    attempt,
                    self.settings.HTTP_MAX_RETRIES,
                    exc,
                )
                if attempt < self.settings.HTTP_MAX_RETRIES:
                    time.sleep(0.5 * attempt)
        raise RuntimeError(f"{self.source_name} fetch failed: {last_err}")
