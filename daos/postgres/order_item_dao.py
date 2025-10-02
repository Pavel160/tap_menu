from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.order_model import Order
from app.models.order_item_model import OrderItem
from .base import BaseDAO



class OrderItemDAO(BaseDAO[OrderItem]):
    model = OrderItem

    @staticmethod
    async def get_order_item_with_details(session: AsyncSession, order_item_id: int) -> Optional[OrderItem]:
        """
        Получаем позицию заказа со всеми связанными данными.
        """
        query = (
            select(OrderItem)
            .where(OrderItem.id == order_item_id)
            .options(selectinload(OrderItem.order).selectinload(Order.items),
            selectinload(OrderItem.order).selectinload(Order.payment),
            selectinload(OrderItem.menu))
        )

        result = await session.execute(query)
        return result.scalar_one_or_none()


    @staticmethod
    async def get_order_items_with_details(session: AsyncSession) -> List[OrderItem]:
        """
        Получаем все позиции заказа со всеми связанными данными.
        """
        query = (
            select(OrderItem)
            .options(selectinload(OrderItem.menu),
             selectinload(OrderItem.order)))

        result = await session.execute(query)
        return result.scalars().all()
