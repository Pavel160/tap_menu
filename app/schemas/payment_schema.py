from datetime import datetime
from app.schemas.status_schema import PaymentStatus
from pydantic import BaseModel, ConfigDict


class PaymentBase(BaseModel):
    order_id: int
    total_amount: float

class PaymentCreate(PaymentBase):
    pass

class PaymentRead(PaymentBase):
    id: int
    status: PaymentStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
