from typing import Optional
from helpers.config import settings
from redis.asyncio import Redis


REDIS_HOST = settings.REDIS_HOST
REDIS_PORT = settings.REDIS_PORT
CACHE_DEFAULT_TTL = settings.CACHE_DEFAULT_TTL

class RedisClient:
    """
    Асинхронный Redis-клиент, обёртка над aioredis.
    Используется для кэширования данных (например, пользователей, токенов и пр.).
    """

    def __init__(self):
        """
        Инициализирует Redis-клиент (отложенное подключение).
        """
        self._client: Redis | None = None

    async def connect(self):
        """
        Устанавливает соединение с Redis, если оно ещё не установлено.
        """
        if not self._client:
            self._client = await Redis.from_url(
                f"redis://{REDIS_HOST}:{REDIS_PORT}",
                encoding="utf-8",
                decode_responses=True  # возвращает str вместо bytes
            )

    async def get(self, key: str) -> str | None:
        """
        Получает значение по ключу из Redis.

        Args:
            key (str): ключ кэша.

        Returns:
            str | None: значение или None, если не найдено.
        """
        return await self._client.get(key)

    async def set(self, key: str, value: str, ttl: Optional[int] = None) -> None:
        """
        Устанавливает значение по ключу с временем жизни.

        Args:
            key (str): ключ.
            value (str): строковое значение.
            ex (int): время жизни ключа в секундах.
        """
        ttl = ttl or CACHE_DEFAULT_TTL
        await self._client.set(key, value, ttl)

    async def delete(self, key: str):
        """
        Удаляет ключ из Redis.

        Args:
            key (str): ключ для удаления.
        """
        await self._client.delete(key)

    async def close(self):
        """
        Закрывает соединение с Redis.
        """
        if self._client:
            await self._client.close()


# Глобальный экземпляр клиента, подключается при старте приложения
redis_client = RedisClient()
