# app/utils/redis_cache.py
import redis
import json
from app.core.config import settings

# Connect to Redis (simple global client)
r = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

def get_cache(key: str):
    value = r.get(key)
    return json.loads(value) if value else None

def set_cache(key: str, data, ex: int = 300):
    """Set cache with expiration in seconds (default 5 minutes)."""
    r.set(key, json.dumps(data, default=str), ex=ex)

def delete_cache(key: str):
    r.delete(key)
