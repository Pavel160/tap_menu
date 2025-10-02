import logging
from app.schemas.analylitics_schema import(
    AverageDishRevenue, BestSellingDaily, DailyQuantityMetric,
    DailyRevenueMetric, TopQuantityItem, TopRevenueItem)
from daos.clickhouse.analytics_dao import AnalyticsDAO

logger = logging.getLogger('tap_menu.services.analytics_service')


class AnalyticsService:

    @staticmethod
    async def get_top_dishes_by_revenue(limit: int = 10) -> list[TopRevenueItem]:
        """Получение ТОП блюд по выручке."""
        logger.info(f"Сервис: Получение ТОП-{limit} блюд по выручке")
        try:
            return await AnalyticsDAO.get_top_dishes_by_revenue(limit)
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении ТОП-{limit} блюд по выручке: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_top_dishes_by_quantity(limit: int = 10) -> list[TopQuantityItem]:
        """Получение ТОП блюд по количеству продаж."""
        logger.info(f"Сервис: Получение ТОП-{limit} блюд по количеству")
        try:
            return await AnalyticsDAO.get_top_dishes_by_quantity(limit)
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении ТОП-{limit} блюд по количеству: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_daily_revenue_trend(limit: int = 7) -> list[DailyRevenueMetric]:
        """Динамика выручки по дням."""
        logger.info(f"Сервис: Получение динамики выручки за последние {limit} дней")
        try:
            return await AnalyticsDAO.get_daily_revenue_trend(limit)
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении динамики выручки: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_daily_quantity_trend(limit: int = 7) -> list[DailyQuantityMetric]:
        """Динамика количества продаж по дням."""
        logger.info(f"Сервис: Получение динамики количества проданных блюд за {limit} дней")
        try:
            return await AnalyticsDAO.get_daily_quantity_trend(limit)
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении динамики количества продаж: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_average_revenue_per_dish() -> list[AverageDishRevenue]:
        """Средняя выручка по каждому блюду."""
        logger.info("Сервис: Получение средней выручки по каждому блюду")
        try:
            return await AnalyticsDAO.get_average_revenue_per_dish()
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении средней выручки по блюдам: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_best_selling_dish_by_day(limit: int = 7) -> list[BestSellingDaily]:
        """Самое популярное блюдо по каждому дню."""
        logger.info(f"Сервис: Получение самых популярных блюд за {limit} последних дней")
        try:
            return await AnalyticsDAO.get_best_selling_dish_by_day(limit)
        except Exception as e:
            logger.error(f"Ошибка сервиса при получении популярных блюд: {e}", exc_info=True)
            raise
