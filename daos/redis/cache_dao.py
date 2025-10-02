import json
from typing import Optional
from database.redis import redis_client
from helpers.config import settings


CACHE_DEFAULT_TTL = settings.CACHE_DEFAULT_TTL

class CacheDAO:
    @staticmethod
    async def get_cached_data(key: str) -> Optional[dict]:
        """
        Получает данные из Redis по ключу.
        Возвращает dict, если кэш найден, иначе None.
        """
        raw = await redis_client.get(key)
        if raw:
            return json.loads(raw)
        return None

    @staticmethod
    async def set_cached_data(key: str, value: dict, ttl: Optional[int] = None) -> None:
        """
        Сохраняет данные в Redis по ключу, сериализуя в JSON.
        Можно указать TTL (время жизни) в секундах.
        """
        ttl = ttl or CACHE_DEFAULT_TTL
        await redis_client.set(key, json.dumps(value), ttl)

    @staticmethod
    async def invalidate_cache(key: str):
        """
        Удаляет данные из Redis по ключу.
        """
        await redis_client.delete(key)
