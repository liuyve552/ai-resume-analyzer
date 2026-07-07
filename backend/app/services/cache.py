from collections import OrderedDict
from time import time
from typing import Generic, Protocol, TypeVar

from pydantic import BaseModel
from redis import Redis
from redis.exceptions import RedisError

T = TypeVar("T")


class CacheBackend(Protocol[T]):
    def get(self, key: str) -> T | None:
        ...

    def set(self, key: str, value: T) -> None:
        ...

    def stats(self) -> dict[str, int | str | bool]:
        ...


class TTLMemoryCache(Generic[T]):
    def __init__(self, ttl_seconds: int = 3600, max_items: int = 128) -> None:
        self.ttl_seconds = ttl_seconds
        self.max_items = max_items
        self._store: OrderedDict[str, tuple[float, T]] = OrderedDict()

    def get(self, key: str) -> T | None:
        item = self._store.get(key)
        if not item:
            return None
        created_at, value = item
        if time() - created_at > self.ttl_seconds:
            self._store.pop(key, None)
            return None
        self._store.move_to_end(key)
        return value

    def set(self, key: str, value: T) -> None:
        self._store[key] = (time(), value)
        self._store.move_to_end(key)
        while len(self._store) > self.max_items:
            self._store.popitem(last=False)

    def stats(self) -> dict[str, int | str | bool]:
        return {
            "backend": "memory",
            "healthy": True,
            "items": len(self._store),
            "max_items": self.max_items,
            "ttl_seconds": self.ttl_seconds,
        }


class RedisModelCache(Generic[T]):
    def __init__(self, redis_url: str, namespace: str, model_type: type[T], ttl_seconds: int = 3600) -> None:
        self.namespace = namespace
        self.model_type = model_type
        self.ttl_seconds = ttl_seconds
        self.client = Redis.from_url(redis_url, decode_responses=True, socket_connect_timeout=1, socket_timeout=1)
        self.client.ping()

    def _key(self, key: str) -> str:
        return f"{self.namespace}:{key}"

    def get(self, key: str) -> T | None:
        raw = self.client.get(self._key(key))
        if not raw:
            return None
        if not issubclass(self.model_type, BaseModel):
            raise TypeError("RedisModelCache requires a Pydantic model type")
        return self.model_type.model_validate_json(raw)

    def set(self, key: str, value: T) -> None:
        if not isinstance(value, BaseModel):
            raise TypeError("RedisModelCache only stores Pydantic model values")
        self.client.setex(self._key(key), self.ttl_seconds, value.model_dump_json())

    def stats(self) -> dict[str, int | str | bool]:
        return {"backend": "redis", "healthy": True, "ttl_seconds": self.ttl_seconds, "namespace": self.namespace}


def build_cache(
    redis_url: str,
    namespace: str,
    model_type: type[T],
    ttl_seconds: int,
    max_items: int,
) -> CacheBackend[T]:
    if redis_url:
        try:
            return RedisModelCache(redis_url, namespace, model_type, ttl_seconds)
        except RedisError:
            return TTLMemoryCache(ttl_seconds=ttl_seconds, max_items=max_items)
    return TTLMemoryCache(ttl_seconds=ttl_seconds, max_items=max_items)
