from pydantic import BaseModel

from app.services.cache import TTLMemoryCache, build_cache


class Payload(BaseModel):
    value: str


def test_memory_cache_stats_and_value_roundtrip() -> None:
    cache = TTLMemoryCache[Payload](ttl_seconds=60, max_items=2)
    cache.set("a", Payload(value="ok"))
    assert cache.get("a") == Payload(value="ok")
    stats = cache.stats()
    assert stats["backend"] == "memory"
    assert stats["healthy"] is True


def test_build_cache_falls_back_to_memory_when_redis_unavailable() -> None:
    cache = build_cache(
        redis_url="redis://127.0.0.1:1/0",
        namespace="test",
        model_type=Payload,
        ttl_seconds=60,
        max_items=2,
    )
    assert cache.stats()["backend"] == "memory"
