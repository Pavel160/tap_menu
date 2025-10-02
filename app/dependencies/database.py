from sqlalchemy.ext.asyncio import AsyncSession
from database.postgres import postgres_client


async def get_async_session() -> AsyncSession:
    """
    Фабрика асинхронной сессии SQLAlchemy для зависимостей FastAPI.

    Генерирует объект `AsyncSession` через `postgres_client.get_session()`,
    который используется для взаимодействия с базой данных.

    Возвращает:
        AsyncSession: Асинхронная сессия для работы с PostgreSQL.
    """
    async for session in postgres_client.get_session():
        yield session
