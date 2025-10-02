import logging
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.schemas.menu_schema import MenuCreate, MenuRead, MenuUpdate
from daos.postgres.menu_dao import MenuDAO
from daos.redis.cache_dao import CacheDAO
from helpers.config import settings

logger = logging.getLogger("tap_menu.services.menu_service")
CACHE_MENU_TTL = settings.CACHE_MENU_TTL


class MenuService:
    @staticmethod
    async def create_menu(session: AsyncSession, data: MenuCreate) -> MenuRead:
        """
        Создание новой позиции меню.
        """
        logger.info(f"Создание позиции меню с названием: {data.dish_name}")
        try:
            item = await MenuDAO.create(session, data)
            return MenuRead.model_validate(item)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при создании позиции меню '{data.dish_name}': {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось создать позицию меню.")

    @staticmethod
    async def get_menu(session: AsyncSession, menu_id: int) -> MenuRead:
        """
        Получение позиции меню по ID с кешированием.
        """
        logger.info(f"Получение позиции меню ID: {menu_id}")

        try:
            cache_key = f"menu:{menu_id}"
            cached = await CacheDAO.get_cached_data(cache_key)
            if cached:
                logger.info(f"Позиция меню ID: {menu_id} найдена в кеше.")
                return MenuRead.model_validate_json(cached)

            item = await MenuDAO.get(session, menu_id)
            if not item:
                logger.warning(f"Позиция меню ID: {menu_id} не найдена.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Позиция меню не найдена.")

            menu_read = MenuRead.model_validate(item)
            await CacheDAO.set_cached_data(cache_key, menu_read.model_dump_json(), ttl=CACHE_MENU_TTL)
            logger.info(f"Позиция меню ID: {menu_id} найдена в БД, добавляем в кеш.")
            return menu_read

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при получении позиции меню ID {menu_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось получить позицию меню.")

    @staticmethod
    async def list_menu(session: AsyncSession) -> List[MenuRead]:
        """
        Получение всех позиций меню.
        """
        logger.info("Получение списка всех позиций меню.")
        try:
            items = await MenuDAO.get_all(session)
            return [MenuRead.model_validate(i) for i in items]
        except Exception as e:
            logger.error(f"Ошибка при получении списка позиций меню: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось получить список позиций меню.")

    @staticmethod
    async def update_menu(session: AsyncSession, menu_id: int, data: MenuUpdate) -> MenuRead:
        """
        Обновление позиции меню.
        """
        logger.info(f"Обновление позиции меню ID: {menu_id}")
        try:
            updated = await MenuDAO.update(session, menu_id, data)
            if not updated:
                logger.warning(f"Позиция меню ID: {menu_id} не найдена для обновления.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Позиция меню не найдена.")

            menu_read = MenuRead.model_validate(updated)
            cache_key = f"menu:{menu_id}"
            await CacheDAO.set_cached_data(cache_key, menu_read.model_dump_json(), ttl=CACHE_MENU_TTL)
            logger.info(f"Позиция меню ID: {menu_id} обновлена и закеширована.")
            return menu_read

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при обновлении позиции меню ID {menu_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось обновить позицию меню.")

    @staticmethod
    async def delete_menu(session: AsyncSession, menu_id: int) -> None:
        """
        Удаление позиции меню.
        """
        logger.info(f"Удаление позиции меню ID: {menu_id}")
        try:
            deleted = await MenuDAO.delete(session, menu_id)
            if not deleted:
                logger.warning(f"Позиция меню ID: {menu_id} не найдена для удаления.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Позиция меню не найдена.")

            cache_key = f"menu:{menu_id}"
            await CacheDAO.invalidate_cache(cache_key)
            logger.info(f"Кеш позиции меню ID: {menu_id} очищен.")

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при удалении позиции меню ID {menu_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось удалить позицию меню.")
