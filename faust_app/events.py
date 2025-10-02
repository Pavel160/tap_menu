from app.schemas.status_schema import OrderStatus, PaymentStatus
from faust.models import Record
from datetime import datetime

class OrderCreatedEv(Record):
    order_id: int
    total_amount: float
    status: OrderStatus
    timestamp: datetime

class OrderPaidEv(Record):
    order_id: int
    total_amount: float
    status: PaymentStatus
    timestamp: datetime
