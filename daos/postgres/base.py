from typing import Type, TypeVar, Generic, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from pydantic import BaseModel

T = TypeVar("T")  # SQLAlchemy модель
PK = int  # Тип первичного ключа

class BaseDAO(Generic[T]):
    model: Type[T]

    @classmethod
    async def create(cls, session: AsyncSession, schema: BaseModel) -> T:
        obj = cls.model(**schema.model_dump())
        session.add(obj)
        return obj

    @classmethod
    async def get(cls, session: AsyncSession, obj_id: PK) -> Optional[T]:
        result = await session.execute(
            select(cls.model).where(cls.model.id == obj_id)
        )
        return result.scalar_one_or_none()

    @classmethod
    async def get_all(cls, session: AsyncSession) -> List[T]:
        result = await session.execute(select(cls.model))
        return result.scalars().all()

    @classmethod
    async def update(cls, session: AsyncSession, obj_id: PK, schema: BaseModel) -> Optional[T]:
        values = schema.model_dump(exclude_unset=True)
        await session.execute(
            update(cls.model).where(cls.model.id == obj_id).values(**values)
        )
        return await cls.get(session, obj_id)

    @classmethod
    async def delete(cls, session: AsyncSession, obj_id: PK) -> None:
        result = await session.execute(
            delete(cls.model).where(cls.model.id == obj_id)
        )
        return result.rowcount > 0
