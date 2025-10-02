from typing import Optional
from app.schemas.menu_schema import MenuRead
from pydantic import BaseModel, ConfigDict


class OrderItemBase(BaseModel):
    menu_id: int
    quantity: int

class OrderItemCreate(OrderItemBase):
    order_id: int

class OrderItemDBCreate(OrderItemBase):
    order_id: int
    price: float

class OrderItemUpdate(BaseModel):
    menu_id: Optional[int] = None
    quantity: Optional[int] = None

class OrderItemRead(OrderItemBase):
    id: int
    order_id: int
    price: float
    menu: MenuRead

    model_config = ConfigDict(from_attributes=True)
