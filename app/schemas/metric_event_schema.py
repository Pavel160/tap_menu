from pydantic import BaseModel
from datetime import date, datetime


class OrderSummary(BaseModel):
    order_id: int
    total_amount: float
    status: str
    timestamp: datetime


class TotalRevenueMetric(BaseModel):
    sale_date: date
    total_revenue: float


class OrdersCountMetric(BaseModel):
    sale_date: date
    orders_count: int
