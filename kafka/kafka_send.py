from datetime import datetime
from app.schemas.status_schema import OrderStatus, PaymentStatus
from pydantic import BaseModel

class OrderCreatedMsg(BaseModel):
    order_id: int
    total_amount: float
    status: OrderStatus
    timestamp: datetime


class OrderPaidMsg(BaseModel):
    order_id: int
    total_amount: float
    status: PaymentStatus
    timestamp: datetime
