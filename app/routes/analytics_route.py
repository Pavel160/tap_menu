from fastapi import APIRouter, Query
from services.analytics_service import AnalyticsService
from typing import List
from app.schemas.analylitics_schema import (
    AverageDishRevenue, BestSellingDaily, DailyQuantityMetric,
    DailyRevenueMetric, TopQuantityItem, TopRevenueItem
)

router = APIRouter(prefix="/analytics", tags=["Аналитика"])


@router.get(
    "/top-revenue",
    summary="ТОП блюд по выручке",
    response_model=List[TopRevenueItem])
async def top_dishes_by_revenue(limit: int = Query(10, ge=1, le=100)):
    """Возвращает список блюд с наибольшей суммарной выручкой."""
    return await AnalyticsService.get_top_dishes_by_revenue(limit)


@router.get(
    "/top-quantity",
    summary="ТОП блюд по количеству продаж",
    response_model=List[TopQuantityItem])
async def top_dishes_by_quantity(limit: int = Query(10, ge=1, le=100)):
    """Список блюд, которые чаще всего покупались."""
    return await AnalyticsService.get_top_dishes_by_quantity(limit)


@router.get(
    "/daily-revenue-trend", 
    summary="Динамика выручки по дням",
    response_model=List[DailyRevenueMetric])
async def daily_revenue_trend(limit: int = Query(7, ge=1, le=30)):
    """Ежедневная выручка по каждому дню за указанный период."""
    return await AnalyticsService.get_daily_revenue_trend(limit)


@router.get(
    "/daily-quantity-trend",
    summary="Динамика количества проданных позиций по дням",
    response_model=List[DailyQuantityMetric])
async def daily_quantity_trend(limit: int = Query(7, ge=1, le=30)):
    """Количество проданных позиций по дням."""
    return await AnalyticsService.get_daily_quantity_trend(limit)


@router.get(
    "/average-revenue",
    summary="Средняя выручка по каждому блюду",
    response_model=List[AverageDishRevenue])
async def average_revenue_per_dish():
    """Средняя выручка, полученная с каждого блюда."""
    return await AnalyticsService.get_average_revenue_per_dish()


@router.get(
    "/best-selling-daily", 
    summary="Самое популярное блюдо по каждому дню",
    response_model=List[BestSellingDaily])
async def best_selling_dish_by_day(limit: int = Query(7, ge=1, le=30)):
    """Самое продаваемое блюдо за каждый день указанного периода."""
    return await AnalyticsService.get_best_selling_dish_by_day(limit)
