from app.dependencies.database import get_async_session
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.order_item_schema import OrderItemCreate, OrderItemUpdate, OrderItemRead
from services.order_item_service import OrderItemService

router = APIRouter(prefix="/order-items", tags=["Позиции заказов"])


@router.post(
    "/",
    response_model=OrderItemRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создает позицию в заказе"
    )
async def create_order_item(
    data: OrderItemCreate,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Создание позиции в заказе.
    """
    return await OrderItemService.create_order_item(session, data)


@router.get(
    "/",
    response_model=list[OrderItemRead],
    summary="Получить список ВСЕХ позиций заказов"
    )
async def list_order_items(
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Получение списка всех позиций заказов.
    """
    return await OrderItemService.list_order_items(session)


@router.get(
    "/{order_item_id}",
    response_model=OrderItemRead,
    summary="Получить позицию заказа по ID"
    )
async def get_order_item(
    order_item_id: int,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Получение позиции заказа по ID.
    """
    return await OrderItemService.get_order_item(session, order_item_id)


@router.put(
    "/{order_item_id}",
    response_model=OrderItemRead,
    summary="Обновить позицию заказа по ID"
    )
async def update_order_item(
    order_item_id: int,
    data: OrderItemUpdate,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Обновление позиции заказа по ID.
    """
    return await OrderItemService.update_order_item(session, order_item_id, data)


@router.delete(
    "/{order_item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить позицию заказа по ID"
    )
async def delete_order_item(
    order_item_id: int,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Удаление позиции заказа по ID.
    """
    await OrderItemService.delete_order_item(session, order_item_id)
