import logging
from app.schemas.metric_event_schema import(
    OrderSummary, OrdersCountMetric, TotalRevenueMetric)
from daos.clickhouse.metric_event_dao import MetricEventDAO


logger = logging.getLogger('tap_menu.service.metric_event_service')

class MetricEventService:

    @staticmethod
    async def get_recent_orders(limit: int = 20) -> list[OrderSummary]:
        """Возвращает последние заказы."""
        logger.info(f"Сервис: Получение последних {limit} заказов")
        try:
            return await MetricEventDAO.get_recent_orders(limit)
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении последних заказов: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_total_revenue(days: int = 10) -> list[TotalRevenueMetric]:
        """Возвращает общую сумму оплаченных заказов(За 10 дней)."""
        logger.info("Сервис: Получение общей суммы оплаченных заказов")
        try:
            return await MetricEventDAO.get_total_revenue(days)
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении общей выручки: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_count_orders(days: int = 10) -> list[OrdersCountMetric]:
        """Возвращает количество оплаченных заказов(За 10 дней)."""
        logger.info("Сервис: Получение количества оплаченных заказов")
        try:
            return await MetricEventDAO.get_orders_count(days)
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении количества заказов: {e}", exc_info=True)
            raise
