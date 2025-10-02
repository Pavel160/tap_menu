from datetime import datetime
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from daos.postgres.menu_dao import MenuDAO
from daos.redis.cache_dao import CacheDAO
from daos.postgres.order_item_dao import OrderItemDAO
from daos.postgres.order_dao import OrderDAO
from app.schemas.order_item_schema import(
    OrderItemCreate, OrderItemDBCreate, OrderItemRead,
    OrderItemUpdate)
from kafka.kafka_send import OrderCreatedMsg, OrderPaidMsg
from kafka.producer import kafka_producer
from app.schemas.status_schema import OrderStatus, PaymentStatus
import logging
from helpers.config import settings

CACHE_ORDER_ITEM_TTL = settings.CACHE_ORDER_ITEM_TTL
logger = logging.getLogger('tap_menu.services.order_item_service')


class OrderItemService:
    @staticmethod
    async def create_order_item(session: AsyncSession, data: OrderItemCreate) -> OrderItemRead:
        """
        Добавление позиции в заказ с пересчётом суммы.
        """
        logger.info(f"Создание позиции заказа для order_id: {data.order_id}")
        try:
            order = await OrderDAO.get_order_with_details(session, data.order_id)
            if not order:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заказ не найден.")

            if order.payment and order.payment.status in [PaymentStatus.paid, PaymentStatus.money_back]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Нельзя изменить позиции оплаченного заказа.")

            menu_item = await MenuDAO.get(session, data.menu_id)
            if not menu_item:
                logger.warning(f"Блюдо с ID {data.menu_id} не найдено при создании позиции заказа.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Блюдо не найдено.")
            
            if not menu_item.is_available:
                raise HTTPException(status_code=409, detail=f"Блюдо {menu_item.dish_name} недоступно")

            if data.quantity <= 0:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="Количество блюда должно быть больше 0.")

            item_payload = OrderItemDBCreate(
                order_id=data.order_id,
                menu_id=menu_item.id,
                price=menu_item.price,
                quantity=data.quantity)

            # Создаём позицию
            order_item = await OrderItemDAO.create(session, item_payload)
            await session.refresh(order)

            # Пересчитываем сумму
            order.total_amount = sum(item.price * item.quantity for item in order.items)
            if order.payment:
                order.payment.total_amount = order.total_amount

            # Отправка метрик в Kafka
                try:
                    event_order = OrderCreatedMsg(
                        order_id=order.id,
                        total_amount=order.total_amount,
                        status=OrderStatus.created,
                        timestamp=datetime.now())
                    await kafka_producer.send("order_created", event_order.model_dump())

                    if order.payment:
                        event_payment = OrderPaidMsg(
                            order_id=order.id,
                            total_amount=order.payment.total_amount,
                            status=PaymentStatus.pending,
                            timestamp=datetime.now())
                        await kafka_producer.send("order_paid", event_payment.model_dump())

                    logger.info(f"Метрики для добавление позиции в заказ {order.id} отправлены")
                except Exception as e:
                    logger.error(f"Ошибка при отправке метрик добавление позиции в заказ: {e}")
            return OrderItemRead.model_validate(order_item)

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при создании позиции заказа для order_id={data.order_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось создать позицию заказа.")

    @staticmethod
    async def get_order_item(session: AsyncSession, order_item_id: int) -> OrderItemRead:
        """
        Получение позиции заказа по ID с кэшированием.
        """
        logger.info(f"Попытка получения позиции заказа ID: {order_item_id}")
        try:
            cache_key = f"order_item:{order_item_id}"
            cached_data = await CacheDAO.get_cached_data(cache_key)
            if cached_data:
                logger.info(f"Позиция заказа ID: {order_item_id} найдена в кеше.")
                return OrderItemRead.model_validate_json(cached_data)

            item = await OrderItemDAO.get_order_item_with_details(session, order_item_id)
            if not item:
                logger.warning(f"Позиция заказа {order_item_id} не найдена.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Позиция заказа не найдена.")

            order_item_read = OrderItemRead.model_validate(item)
            await CacheDAO.set_cached_data(cache_key, order_item_read.model_dump_json(), ttl=CACHE_ORDER_ITEM_TTL)
            logger.info(f"Позиция заказа ID: {order_item_id} найдена в БД, добавляем в кеш.")
            return order_item_read

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при получении позиции заказа ID: {order_item_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось получить позицию заказа.")

    @staticmethod
    async def list_order_items(session: AsyncSession) -> list[OrderItemRead]:
        """
        Получение всех позиций заказа.
        """
        logger.info("Попытка получения списка всех позиций заказов.")
        try:
            items = await OrderItemDAO.get_order_items_with_details(session)
            return [OrderItemRead.model_validate(item) for item in items]
        except Exception as e:
            logger.error(f"Ошибка при получении списка позиций заказов: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось получить список позиций заказов.")

    @staticmethod
    async def update_order_item(session: AsyncSession, order_item_id: int, data: OrderItemUpdate) -> OrderItemRead:
        """
        Обновление данных позиции заказа с пересчётом суммы.
        """
        logger.info(f"Попытка обновления позиции ID: {order_item_id}")
        try:
            item = await OrderItemDAO.get_order_item_with_details(session, order_item_id)
            if not item:
                raise HTTPException(status_code=404, detail="Позиция заказа не найдена")

            order = item.order
            if item.order.payment and item.order.payment.status in [PaymentStatus.paid, PaymentStatus.money_back]:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="Нельзя изменить позиции оплаченного заказа.")

            # Проверка на попытку изменения блюда
            if data.menu_id and data.menu_id != item.menu_id:
                raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нельзя изменить блюдо в существующей позиции. Удалите позицию и добавьте новую.")

            updated_item = await OrderItemDAO.update(session, order_item_id, data)
            # Пересчитываем сумму заказа
            order.total_amount = sum(it.price * it.quantity for it in order.items)

            if order.payment:
                order.payment.total_amount = order.total_amount

            result = OrderItemRead.model_validate(updated_item)
            cache_key = f"order_item:{order_item_id}"
            await CacheDAO.set_cached_data(cache_key, result.model_dump_json(), ttl=CACHE_ORDER_ITEM_TTL)

            # Отправка метрик в Kafka
            try:
                event_order = OrderCreatedMsg(
                    order_id=order.id,
                    total_amount=order.total_amount,
                    status=OrderStatus.updated,
                    timestamp=datetime.now())
                await kafka_producer.send("order_created", event_order.model_dump())

                if order.payment:
                    event_payment = OrderPaidMsg(
                        order_id=order.id,
                        total_amount=order.payment.total_amount,
                        status=PaymentStatus.pending,
                        timestamp=datetime.now())
                    await kafka_producer.send("order_paid", event_payment.model_dump())

                logger.info(f"Метрики для обновления позиции в заказ {order.id} отправлены")
            except Exception as e:
                logger.error(f"Ошибка при отправке метрик обновления позиции в заказ: {e}")
            return result

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при обновлении позиции заказа ID: {order_item_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось обновить позицию заказа.")

    @staticmethod
    async def delete_order_item(session: AsyncSession, order_item_id: int) -> None:
        """
        Удаление позиции заказа с пересчётом суммы заказа.
        """
        logger.info(f"Попытка удаления позиции заказа ID: {order_item_id}")
        try:
            item = await OrderItemDAO.get_order_item_with_details(session, order_item_id)
            if not item:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Позиция заказа не найдена.")
            
            order = item.order
            if order.payment and order.payment.status in [PaymentStatus.paid, PaymentStatus.money_back]:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="Нельзя удалить позиции оплаченного заказа.")

            await OrderItemDAO.delete(session, order_item_id)
            # Обновляем состояние заказа в сессии
            await session.refresh(order)

            # Пересчёт суммы заказа
            order.total_amount = sum(it.price * it.quantity for it in order.items)
            if order.payment:
                order.payment.total_amount = order.total_amount

            cache_key = f"order_item:{order_item_id}"
            await CacheDAO.invalidate_cache(cache_key)
            logger.info(f"Кеш позиции заказа ID: {order_item_id} очищен.")

            # Отправка метрик в Kafka
            try:
                event_order = OrderCreatedMsg(
                    order_id=order.id,
                    total_amount=order.total_amount,
                    status=OrderStatus.created,
                    timestamp=datetime.now())
                await kafka_producer.send("order_created", event_order.model_dump())

                if order.payment:
                    event_payment = OrderPaidMsg(
                        order_id=order.id,
                        total_amount=order.payment.total_amount,
                        status=PaymentStatus.pending,
                        timestamp=datetime.now())
                    await kafka_producer.send("order_paid", event_payment.model_dump())

                logger.info(f"Метрики для добавление позиции в заказ {order.id} отправлены")
            except Exception as e:
                logger.error(f"Ошибка при отправке метрик добавление позиции в заказ: {e}")

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при удалении позиции заказа ID: {order_item_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось удалить позицию заказа.")
