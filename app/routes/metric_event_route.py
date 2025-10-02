from typing import List
from fastapi import APIRouter, Query
from services.metric_event_service import MetricEventService
from app.schemas.metric_event_schema import (
    OrderSummary, OrdersCountMetric, TotalRevenueMetric
)

router = APIRouter(prefix="/metric_events", tags=["Метрики"])


@router.get(
    "/recent",
    summary="Последние заказы",
    response_model=List[OrderSummary])
async def recent_orders(limit: int = Query(20, ge=1, le=100)):
    """Возвращает список последних заказов."""
    return await MetricEventService.get_recent_orders(limit)


@router.get(
    "/total-revenue",
    summary="Общая сумма оплаченных заказов по каждому дню(за 10 дней)",
    response_model=List[TotalRevenueMetric])
async def total_revenue(days: int = 10):
    """Ежедневная общая сумма всех заказов со статусом 'оплачено'(за 10 дней) ."""
    return await MetricEventService.get_total_revenue(days)


@router.get(
    "/orders_count",
    summary="Количество заказов по каждому дню(за 10 дней)",
    response_model=List[OrdersCountMetric])
async def get_orders_count(days: int = 10):
    """Ежедневная количество заказов со статусом 'оплачено'(за 10 дней) ."""
    return await MetricEventService.get_count_orders(days)
