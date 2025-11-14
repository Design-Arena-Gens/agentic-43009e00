from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class CacheItem:
    value: Any
    expires_at: float


class TTLCache:
    """Thread-safe in-memory TTL cache for lightweight result caching."""

    def __init__(self, ttl_seconds: int = 300) -> None:
        self._ttl = ttl_seconds
        self._items: Dict[str, CacheItem] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> Optional[Any]:
        now = time.time()
        with self._lock:
            item = self._items.get(key)
            if not item:
                return None
            if item.expires_at < now:
                self._items.pop(key, None)
                return None
            return item.value

    def set(self, key: str, value: Any) -> None:
        expires_at = time.time() + self._ttl
        with self._lock:
            self._items[key] = CacheItem(value=value, expires_at=expires_at)

    def clear(self) -> None:
        with self._lock:
            self._items.clear()
