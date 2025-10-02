from app.dependencies.database import get_async_session
from app.schemas.order_schema import OrderCreate, OrderRead
from fastapi import APIRouter, Depends, status
from services.order_service import OrderService
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.post(
    "/",
    response_model=OrderRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать заказ"
    )
async def create_order(
    order: OrderCreate, session:
    AsyncSession = Depends(get_async_session)
    ):
    """
    Создает новый заказ
    """
    return await OrderService.create_order(session, order)


@router.post(
    "/{order_id}/cancel",
    response_model=OrderRead,
    summary="Отмена заказа",
    )
async def cancel_order_route(
    order_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Отменяет заказ по ID и возвращает деньги, если он был оплачен.
    """
    return await OrderService.cancel_order(session, order_id)


@router.get(
    "/", 
    response_model=List[OrderRead],
    summary="Получить список ВСЕХ заказов")
async def get_orders(
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Возвращает список всех заказов
    """
    return await OrderService.list_orders(session)


@router.get(
    "/{order_id}",
    response_model=OrderRead,
    summary="Получить заказ по ID")
async def get_order(
    order_id: int,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Получает детали конкретного заказа по его ID.
    """
    return await OrderService.get_order(session, order_id)


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить заказ")
async def delete_order(
    order_id: int,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Удаляет заказ по его ID.
    """
    await OrderService.delete_order(session, order_id)
    return
