from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.order_item_model import OrderItem
from app.models.order_model import Order
from .base import BaseDAO


class OrderDAO(BaseDAO[Order]):
    model = Order


    @staticmethod
    async def get_order_with_details(session: AsyncSession, order_id: int) -> Optional[Order]:
        """
        Получаем заказ со всеми связанными данными.
        """
        query = select(Order).where(Order.id == order_id).options(
            selectinload(Order.items).selectinload(OrderItem.menu),
            selectinload(Order.payment))

        result = await session.execute(query)
        return result.scalar_one_or_none()


    @staticmethod
    async def get_orders_with_details(session: AsyncSession) -> List[Order]:
        """
        Получаем все заказы со всеми связанными данными.
        """
        query = select(Order).options(
                selectinload(Order.items).selectinload(OrderItem.menu),
                selectinload(Order.payment))

        result = await session.execute(query)
        return result.scalars().all()
