from datetime import datetime
import logging
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from daos.redis.cache_dao import CacheDAO
from daos.postgres.order_dao import OrderDAO
from daos.postgres.payment_dao import PaymentDAO
from app.schemas.payment_schema import PaymentCreate, PaymentRead
from app.schemas.status_schema import OrderStatus, PaymentStatus
from helpers.config import settings
from kafka.producer import kafka_producer
from kafka.kafka_send import OrderCreatedMsg, OrderPaidMsg

logger = logging.getLogger('tap_menu.services.payment_service')
CACHE_PAYMENT_TTL = settings.CACHE_PAYMENT_TTL


class PaymentService:
    @staticmethod
    async def create_payment(session: AsyncSession, payment_data: PaymentCreate) -> PaymentRead:
        """
        Создание платежа и обновление статуса заказа в зависимости от результата оплаты.
        """
        logger.info(f"Сервис: Попытка создания платежа для заказа ID {payment_data.order_id}")
        try:
            order = await OrderDAO.get_order_with_details(session, payment_data.order_id)
            if not order:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заказ не найден.")

            if order.status != OrderStatus.created:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Заказ уже обработан.")

            payment = order.payment
            if not payment:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Платёж не найден.")

            # Проверка суммы
            if payment_data.total_amount == order.total_amount:
                payment.status = PaymentStatus.paid
                order.status = OrderStatus.prepare
                logger.info(f"Заказ {order.id} оплачен.")
            else:
                payment.status = PaymentStatus.failed
                order.status = OrderStatus.cancelled
                logger.info(f"Ошибка оплаты для заказа {order.id}.")

            # Отправка метрик в Kafka
            try:
                event_paid = OrderPaidMsg(
                    order_id=order.id,
                    total_amount=payment_data.total_amount,
                    status=payment.status,
                    timestamp=datetime.now())
                await kafka_producer.send("order_paid", event_paid.model_dump())

                event_order = OrderCreatedMsg(
                        order_id=order.id,
                        total_amount=order.total_amount,
                        status=OrderStatus.prepare,
                        timestamp=datetime.now())
                await kafka_producer.send("order_created", event_order.model_dump())

                logger.info(f"Метрики создания платежа {order.id} отправлены")
            except Exception as e:
                logger.error(f"Ошибка при отправке метрик создания платежа order_paid: {e}")
            return PaymentRead.model_validate(payment)

        except HTTPException:
            raise
        except Exception as e:
            logger.critical(f"Ошибка при создании платежа: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Не удалось обработать платеж из-за внутренней ошибки.")


    @staticmethod
    async def get_payment(session: AsyncSession, payment_id: int) -> PaymentRead:
        """
        Получение платежа по ID с кешированием.
        """
        logger.info(f"Получение платежа ID: {payment_id}")

        try:
            cache_key = f"payment:{payment_id}"
            cached = await CacheDAO.get_cached_data(cache_key)
            if cached:
                logger.info(f"Платеж ID {payment_id} найден в кеше.")
                return PaymentRead.model_validate_json(cached)

            payment = await PaymentDAO.get(session, payment_id)
            if not payment:
                logger.warning(f"Платеж ID {payment_id} не найден.")
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Платеж не найден.")

            payment_read = PaymentRead.model_validate(payment)
            await CacheDAO.set_cached_data(cache_key, payment_read.model_dump_json(), ttl=CACHE_PAYMENT_TTL)
            logger.info(f"Платеж ID {payment_id} найден в БД, добавляем в кеш")
            return payment_read

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при получении платежа ID {payment_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Ошибка при получении платежа.")

    @staticmethod
    async def list_payments(session: AsyncSession) -> List[PaymentRead]:
        """
        Получение всех платежей.
        """
        logger.info("Получение списка всех платежей.")
        try:
            items = await PaymentDAO.get_all(session)
            return [PaymentRead.model_validate(i) for i in items]
        except Exception as e:
            logger.error(f"Ошибка при получении списка платежей: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Ошибка при получении списка платежей.")
