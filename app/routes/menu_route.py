from app.dependencies.database import get_async_session
from app.schemas.menu_schema import MenuCreate, MenuRead, MenuUpdate
from fastapi import APIRouter, Depends, status
from services.menu_service import MenuService
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

router = APIRouter(prefix="/menu", tags=["Меню"])


@router.post(
    "/",
    response_model=MenuRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать блюдо в меню"
    )
async def create_menu_item(
    item: MenuCreate,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Создает новую позицию в меню.
    """
    return await MenuService.create_menu(session, item)


@router.get(
    "/",
    response_model=List[MenuRead],
    summary="Получить список блюд меню"
    )
async def get_menu(
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Возвращает список всех блюд.
    """
    return await MenuService.list_menu(session)


@router.get(
    "/{menu_id}",
    response_model=MenuRead,
    summary="Получить блюдо по ID"
    )
async def get_menu_item(
    menu_id: int,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Получает детали блюда из меню по его ID.
    """
    return await MenuService.get_menu(session, menu_id)


@router.put(
    "/{menu_id}",
    response_model=MenuRead,
    summary="Обновить блюдо в меню"
    )
async def update_menu_item(
    menu_id: int,
    item: MenuUpdate,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Обновляет данные существующего блюда в меню.
    """
    updated_item = await MenuService.update_menu(session, menu_id, item)
    return updated_item


@router.delete(
    "/{menu_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить блюдо из меню"
    )
async def delete_menu_item(
    menu_id: int,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Удаляет блюдо из меню по его ID.
    """
    await MenuService.delete_menu(session, menu_id)
    return
