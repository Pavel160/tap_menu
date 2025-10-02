from sqlalchemy import (
    Column, String, Boolean, Integer, Float,
    DateTime, func
)
from sqlalchemy.orm import relationship
from database.postgres import Base


class Menu(Base):
    __tablename__ = "menu"
    id = Column(Integer, primary_key=True)
    dish_name = Column(String, nullable=False)
    description = Column(String)
    price = Column(Float, nullable=False)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Связь "один-ко-многим" (One-to-Many).
    # Одно блюдо из меню может быть частью нескольких позиций в разных заказах.
    # `order_items` позволяет получить список всех связанных позиций заказа.
    order_items = relationship("OrderItem", back_populates="menu")
