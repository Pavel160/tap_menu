from typing import Optional
from sqlalchemy.ext.declarative import declarative_base
from helpers.config import settings
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    AsyncEngine,
)
from sqlalchemy.orm import sessionmaker

POSTGRES_URL = settings.POSTGRES_URL

Base = declarative_base()


class PostgresClient:
    """
    Асинхронный клиент PostgreSQL на основе SQLAlchemy.
    Предоставляет сессии для работы с базой данных.
    """

    def __init__(self):
        """
        Инициализирует атрибуты как None, чтобы они были готовы к подключению.
        """
        self.engine: Optional[AsyncEngine] = None
        self.session_factory: Optional[sessionmaker] = None

    async def connect(self):
        """
        Устанавливает соединение с базой данных.
        """
        if self.engine is None:
            self.engine = create_async_engine(
                POSTGRES_URL,
                echo=False
            )
            self.session_factory = sessionmaker(
                self.engine,
                expire_on_commit=False,
                class_=AsyncSession
            )

    async def get_session(self) -> AsyncSession:
        """
        Генератор асинхронной сессии для работы с PostgreSQL.
        """
        if self.session_factory is None:
            raise RuntimeError("PostgresClient не подключен. Сначала вызовите .connect()")
            
        async with self.session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    async def disconnect(self):
        """
        Полностью закрывает пул соединений.
        """
        if self.engine:
            await self.engine.dispose()
            self.engine = None
            self.session_factory = None

    def get_engine(self) -> AsyncEngine:
        """
        Возвращает движок SQLAlchemy.
        """
        return self.engine


# Глобальный экземпляр клиента
postgres_client = PostgresClient()
