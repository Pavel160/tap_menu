from datetime import date
from pydantic import BaseModel


class TopRevenueItem(BaseModel):
    dish_name: str
    total_revenue: float

class TopQuantityItem(BaseModel):
    dish_name: str
    total_quantity: int

class DailyRevenueMetric(BaseModel):
    sale_date: date
    total_revenue: float

class DailyQuantityMetric(BaseModel):
    sale_date: date
    total_quantity: int

class AverageDishRevenue(BaseModel):
    dish_name: str
    avg_revenue: float

class BestSellingDaily(BaseModel):
    sale_date: date
    dish_name: str
    total_quantity: int
