from typing import Optional
from pydantic import BaseModel, ConfigDict


class MenuBase(BaseModel):
    dish_name: str
    description: str
    price: float
    is_available: bool

class MenuCreate(MenuBase):
    pass

class MenuUpdate(BaseModel):
    dish_name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    is_available: Optional[bool] = None

class MenuRead(MenuBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
