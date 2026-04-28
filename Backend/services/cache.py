from cachetools import TTLCache
from typing import Optional, Any
import hashlib
import json

# In-memory cache with TTL (Time To Live)
# For production, replace with Redis
cache = TTLCache(maxsize=1000, ttl=300)  # 5 minutes TTL


def get_cache_key(*args, **kwargs) -> str:
    """Generate a unique cache key from arguments"""
    key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True, default=str)
    return hashlib.md5(key_data.encode()).hexdigest()


def get_cached(key: str) -> Optional[Any]:
    """Get value from cache"""
    return cache.get(key)


def set_cached(key: str, value: Any):
    """Set value in cache"""
    cache[key] = value


def invalidate_cache(key: str):
    """Remove specific key from cache"""
    if key in cache:
        del cache[key]


def clear_cache():
    """Clear entire cache"""
    cache.clear()
