import json
from threading import Lock
from typing import Any
from app.config import settings

try:
    import redis
except ImportError:  # pragma: no cover
    redis = None


class CacheService:
    def __init__(self) -> None:
        self._memory: dict[str, str] = {}
        self._lock = Lock()
        self._redis = None
        self.backend = "memory"

        if settings.cache_enabled and redis is not None:
            try:
                client = redis.Redis.from_url(
                    settings.redis_url,
                    decode_responses=True,
                    socket_connect_timeout=1,
                    socket_timeout=1,
                )
                client.ping()
                self._redis = client
                self.backend = "redis"
            except Exception:
                self._redis = None

    def get(self, key: str) -> Any | None:
        raw = self._redis.get(key) if self._redis else self._memory.get(key)
        return json.loads(raw) if raw else None

    def set(self, key: str, value: Any, ttl_seconds: int = 300) -> None:
        raw = json.dumps(value)
        if self._redis:
            self._redis.setex(key, ttl_seconds, raw)
            return
        with self._lock:
            self._memory[key] = raw

    def status(self) -> dict[str, str | bool]:
        return {
            "enabled": settings.cache_enabled,
            "backend": self.backend,
            "connected": self._redis is not None,
        }


cache = CacheService()
