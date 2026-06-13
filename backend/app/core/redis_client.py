import redis.asyncio as aioredis
from app.core.config import settings

_redis = None

async def get_redis():
    global _redis
    if _redis is None:
        _redis = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis

async def publish_event(event_id: str, event_data: dict):
    r = await get_redis()
    await r.xadd("events:stream", {
        "event_id": event_id,
        "event_type": event_data.get("event_type", ""),
        "severity": event_data.get("severity", "info"),
        "source_ip": event_data.get("source_ip") or "",
        "timestamp": event_data.get("timestamp", ""),
    }, maxlen=10000)