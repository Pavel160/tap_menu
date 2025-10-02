import logging
from typing import List
from datetime import datetime, timedelta
from app.schemas.order_item_schema import OrderItemDBCreate
from app.schemas.order_schema import OrderBaseCreate, OrderCreate, OrderRead
from app.schemas.payment_schema import PaymentCreate
from app.schemas.status_schema import OrderStatus, PaymentStatus
from daos.postgres.menu_dao import MenuDAO
from daos.postgres.order_dao import OrderDAO
from daos.postgres.order_item_dao import OrderItemDAO
from daos.postgres.payment_dao import PaymentDAO
from daos.redis.cache_dao import CacheDAO
from helpers.config import settings
from kafka.producer import kafka_producer
from kafka.kafka_send import OrderCreatedMsg, OrderPaidMsg
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status


CACHE_ORDER_TTL = settings.CACHE_ORDER_TTL
logger = logging.getLogger('tap_menu.services.order_service')


class OrderService:
    @staticmethod
    async def create_order(session: AsyncSession, data: OrderCreate) -> OrderRead:
        """
        Создание нового заказа с проверкой доступности блюд, добавлением позиций
        и расчетом итоговой суммы.
        """
        logger.info(f"Создание заказа с {len(data.items)} позициями...")

        try:
            # 1️⃣ Создаём заказ без позиций
            order_data = OrderBaseCreate(
                total_amount=0.0,
                status=OrderStatus.created
            )
            order = await OrderDAO.create(session, order_data)

            total = 0.0

            # 2️⃣ Добавляем позиции
            for item in data.items:
                menu_item = await MenuDAO.get(session, item.menu_id)
                if not menu_item:
                    raise HTTPException(status_code=404, detail=f"Блюдо с id={item.menu_id} не найдено")
                if not menu_item.is_available:
                    raise HTTPException(status_code=409, detail=f"Блюдо {menu_item.dish_name} недоступно")

                # Создаём позицию
                order_item_data = OrderItemDBCreate(
                    order_id=order.id,
                    menu_id=menu_item.id,
                    price=menu_item.price,
                    quantity=item.quantity)
                await OrderItemDAO.create(session, order_item_data)

                total += menu_item.price * item.quantity

            # 3️⃣ Обновляем общую сумму заказа
            order.total_amount = total
            session.add(order)
            await session.flush()

            # 4️⃣ Создаём платёж
            payment_data = PaymentCreate(
                order_id=order.id,
                total_amount=total)
            await PaymentDAO.create(session, payment_data)

            # 5️⃣ Получаем заказ с позициями для ответа
            order_with_details = await OrderDAO.get_order_with_details(session, order.id)
            order_read = OrderRead.model_validate(order_with_details)

            # 6️⃣ Отправка метрик (Kafka)
            try: 
                event_created = OrderCreatedMsg(
                    order_id=order.id,
                    total_amount=total,
                    status=order.status,
                    timestamp=order.created_at)
                await kafka_producer.send("order_created", event_created.model_dump())

                if order.payment:
                    event_payment = OrderPaidMsg(
                        order_id=order.id,
                        total_amount=order.payment.total_amount,
                        status=order.payment.status,
                        timestamp=datetime.now())
                    await kafka_producer.send("order_paid", event_payment.model_dump())

                logger.info(f"Метрики для создания заказа {order.id} отправлены")
            except Exception as e:
                logger.error(f"Ошибка при отправке метрик создания заказа: {e}")
            return order_read

        except HTTPException:
            raise
        except Exception as e:
            logger.critical(f"Ошибка при создании заказа: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось создать заказ из-за внутренней ошибки.")

    @staticmethod
    async def get_order(session: AsyncSession, order_id: int) -> OrderRead:
        """
        Получение заказа по ID с кэшированием.
        """
        logger.info(f"Сервис: Попытка получения заказа ID: {order_id}")
        try:
            cache_key = f"order:{order_id}"
            cached_data = await CacheDAO.get_cached_data(cache_key)
            if cached_data:
                logger.info(f"Сервис: Заказ ID: {order_id} найден в кеше.")
                return OrderRead.model_validate_json(cached_data)

            order = await OrderDAO.get_order_with_details(session, order_id)
            if not order:
                logger.warning(f"Заказ ID: {order_id} не найден.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заказ не найден.")

            order_read = OrderRead.model_validate(order)
            await CacheDAO.set_cached_data(cache_key, order_read.model_dump_json(), ttl=CACHE_ORDER_TTL)
            logger.info(f"Заказ ID: {order_id} найден в БД, добавляем в кеш.")
            return order_read

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при получении заказа ID: {order_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось получить заказ из-за внутренней ошибки.")

    @staticmethod
    async def list_orders(session: AsyncSession) -> List[OrderRead]:
        """
        Получение всех заказов без кэширования.
        """
        logger.info("Сервис: Попытка получения списка всех заказов.")
        try:
            orders = await OrderDAO.get_orders_with_details(session)
            return [OrderRead.model_validate(order) for order in orders]

        except Exception as e:
            logger.error(f"Ошибка при получении списка заказов: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось получить список заказов из-за внутренней ошибки.")

    @staticmethod
    async def delete_order(session: AsyncSession, order_id: int) -> None:
        """
        Удаление заказа и чистка кэша.
        """
        logger.info(f"Сервис: Попытка удаления заказа ID: {order_id}")
        try:
            order = await OrderDAO.get_order_with_details(session, order_id)
            if not order:
                logger.warning(f"Заказ ID: {order_id} не найден для удаления.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заказ не найден.")

            deleted = await OrderDAO.delete(session, order_id)
            if deleted:
                cache_key = f"order:{order_id}"
                await CacheDAO.invalidate_cache(cache_key)
                logger.info(f"Кеш Заказа ID: {order_id} очищен.")

                # Отправка метрик в Kafka
                try:
                    event_order = OrderCreatedMsg(
                        order_id=order.id,
                        total_amount=order.total_amount,
                        status=OrderStatus.removed,
                        timestamp=datetime.now())
                    await kafka_producer.send("order_created", event_order.model_dump())

                    if order.payment:
                        event_payment = OrderPaidMsg(
                            order_id=order.id,
                            total_amount=order.payment.total_amount,
                            status=PaymentStatus.failed,
                            timestamp=datetime.now())
                        await kafka_producer.send("order_paid", event_payment.model_dump())

                    logger.info(f"Метрики для удаленного заказа {order.id} отправлены")
                except Exception as e:
                    logger.error(f"Ошибка при отправке метрик удаления заказа: {e}")

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при удалении заказа ID: {order_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось удалить заказ из-за внутренней ошибки.")

    @staticmethod
    async def cancel_order(session: AsyncSession, order_id: int) -> OrderRead:
        """
        Отмена заказа.
        """
        logger.info(f"Попытка отмены заказа ID {order_id}")
        try:
            order = await OrderDAO.get_order_with_details(session, order_id)
            if not order:
                logger.warning(f"Заказ ID: {order_id} не найден для отмены.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заказ не найден.")

            payment = order.payment
            is_paid = payment and payment.status == PaymentStatus.paid
            time_passed = datetime.now() - order.payment.updated_at > timedelta(minutes=5)

            # Разрешаем отмену:
            # - всегда, если не оплачен
        # - в течение 5 минут, если оплачен
            if order.status not in [OrderStatus.created, OrderStatus.prepare] or (is_paid and time_passed):
                logger.warning(f"Заказ ID: {order_id} невозможно отменить, время ожидания прошло.")
                raise HTTPException(status_code=400, detail="Отмена заказа невозможна.")

            # Обновляем статус платежа, если он был оплачен
            if is_paid:
                payment.status = PaymentStatus.money_back
                logger.info(f"Возврат средств по заказу ID {order_id} выполнен.")

            # Меняем статус заказа на 'Отменён'
            order.status = OrderStatus.cancelled

            # Отправка метрик в Kafka
            try:
                event_order = OrderCreatedMsg(
                    order_id=order.id,
                    total_amount=order.total_amount,
                    status=OrderStatus.cancelled,
                    timestamp=datetime.now())
                await kafka_producer.send("order_created", event_order.model_dump())

                if payment:
                    event_payment = OrderPaidMsg(
                        order_id=order.id,
                        total_amount=payment.total_amount,
                        status=PaymentStatus.money_back,
                        timestamp=datetime.now())
                    await kafka_producer.send("order_paid", event_payment.model_dump())

                logger.info(f"Метрики для отмененного заказа {order.id} отправлены")
            except Exception as e:
                logger.error(f"Ошибка при отправке метрик отмены заказа: {e}")

            order_read = OrderRead.model_validate(order)
            logger.info(f"Заказ ID {order_id} успешно отменён.")
            return order_read

        except HTTPException:
            raise
        except Exception as e:
            logger.critical(f"Ошибка при отмене заказа ID {order_id}: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось отменить заказ из-за внутренней ошибки.")
