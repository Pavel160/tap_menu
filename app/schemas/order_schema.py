from datetime import datetime
from typing import List, Optional
from app.schemas.payment_schema import PaymentRead
from pydantic import BaseModel, ConfigDict
from app.schemas.status_schema import OrderStatus
from app.schemas.order_item_schema import OrderItemBase, OrderItemRead


class OrderCreate(BaseModel):
    items: List[OrderItemBase]

class OrderBaseCreate(BaseModel):
    total_amount: float
    status: OrderStatus

class OrderRead(BaseModel):
    id: int
    status: OrderStatus
    total_amount: float
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemRead]
    payment: PaymentRead

    model_config = ConfigDict(from_attributes=True)
